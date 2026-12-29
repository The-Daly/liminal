"""PIE field weapons, target plates and sound. Traces stop at solid scenery."""
import math

import unreal as u

import expedition_range as annex
import expedition_scene as scene
import threshold
import expedition_viewmodel as model
from shot_motion import motion, reload_pose, slide_travel
from ld_shot_smoke import Smoke
from expedition_dummy import Dummy
from expedition_firearm import Firearm, PISTOL
from field_attachments import LIGHT, compatible_parts
from ld_long_gun_view import LongGunView
from ld_range_mount import MountStation


class FieldSound:
    def __init__(self, world):
        self.world = world
        self.clips = {key: u.load_asset("/Game/Expedition/Audio/" + key)
                      for key in ("hum", "threshold_hum", "shot", "dry", "reload", "hit", "step", "flicker", "bang", "cry")}
        # Both loops belong to this world. The mixer can stop a silent voice
        # during a long visit to the other side of the threshold.
        self.hum = u.GameplayStatics.spawn_sound2d(world, self.clips["hum"], .22, auto_destroy=False)
        self.office = u.GameplayStatics.spawn_sound2d(world, self.clips["threshold_hum"], .28, auto_destroy=False)
        self.distance = 0
        self.last = None
        self.dark = False
        self.striking = False

    def play(self, key, gain=.55, pitch=1.0):
        u.GameplayStatics.play_sound2d(self.world, self.clips[key], gain, pitch)

    @staticmethod
    def _mix_loop(component, gain):
        if component is None:  # -nosound
            return
        component.set_volume_multiplier(gain)
        if gain > 0 and not component.is_playing():
            component.play()

    def tick(self, x, y, hunter, depth=0.):
        mix = min(1.,max(0.,(threshold.EDGE+3-y)/6))*(1.-depth)
        if self.last:
            step = math.dist(self.last, (x,y))
            if step < 1:
                self.distance += step
            if self.distance >= 1.25:
                self.distance %= 1.25
                self.play("step", .25-.16*mix,1.-.12*mix)
        self.last = (x,y)
        dark = hunter.flicker and math.dist((x,y), scene.ZONES[scene.FLICKER]) < 26
        court = max(0., min(1., (x-70)/10)) if -140<y<-118 else 0.
        self._mix_loop(self.hum, .03 if dark else .22*(1.-mix))
        self._mix_loop(self.office, .28*mix*(1.-.82*court))
        if dark != self.dark:
            if dark:
                self.play("flicker")
            self.dark = dark
        striking = "striking" in hunter.warning
        if striking and not self.striking:
            self.play("cry")
        self.striking = striking


def hittable(obj):
    # Visibility traces see the exact mesh. Neither the pawn nor its sweeps collide.
    comp = obj.get_component_by_class(u.StaticMeshComponent)
    obj.set_actor_enable_collision(True)
    comp.set_collision_enabled(u.CollisionEnabled.QUERY_ONLY)
    comp.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
    comp.set_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY,
                                            u.CollisionResponseType.ECR_BLOCK)


class Combat:
    def __init__(self, session):
        self.s = session
        self.camera = u.GameplayStatics.get_player_camera_manager(session.world, 0)
        self.sound = FieldSound(session.world)
        self.gun = [session.actors["LD_ServicePistol"],session.actors["LD_FieldGlove"]]
        # Only the local camera prop is articulated. Keep the level asset intact.
        pistol = self.gun[0]
        frame = pistol.get_component_by_class(u.StaticMeshComponent)
        frame.set_static_mesh(u.load_asset("/Game/Expedition/Models/SM_LD_PistolFrame"))
        self.slide = pistol.call_method("AddComponentByClass", (
            u.StaticMeshComponent.static_class(), False, u.Transform(), False))
        self.slide.set_mobility(u.ComponentMobility.MOVABLE)
        self.slide.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        self.slide.set_cast_shadow(False)
        self.slide.set_static_mesh(u.load_asset("/Game/Expedition/Models/SM_LD_PistolSlide"))
        self.long_view = LongGunView(session)
        self.smoke = Smoke(session.world)
        self.shot = 0
        self.pistol_visible = False
        self.burst = session.actors["LD_Burst"]
        card = self.burst.get_component_by_class(u.StaticMeshComponent)
        card.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        card.set_cast_shadow(False)
        card.set_static_mesh(u.load_asset("/Engine/BasicShapes/Plane"))
        self.flare = card.create_dynamic_material_instance(0,u.load_asset("/Game/Expedition/M_LD_MuzzleSmoke"))
        self.flare.set_vector_parameter_value("Tint",u.LinearColor(19.,8.,1.8,1.))
        self.lower = 0
        self.flash = session.actors["LD_Flash"].get_component_by_class(u.PointLightComponent)
        self.plates = [[session.actors[f"LD_Plate_{i}_{j}"] for j in range(len(annex.PLATE))]
                       for i in range(len(annex.TARGETS))]
        for obj in session.parts + [p for plate in self.plates for p in plate]:
            hittable(obj)
        for plate in self.plates:
            plate[0].get_component_by_class(u.StaticMeshComponent).set_collision_response_to_channel(
                u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
        self.visible = False
        self.muzzle = None
        self.reset()

    def reset(self):
        self.aim = self.lower = self.cooldown = 0.
        self.field = Firearm(self.s.run)
        self.station = MountStation()
        self.loan = None
        self.kick = self.hit = 0
        self.shot_age = 1.
        self.shot_item = None
        self.shot_interval = 1.
        self.smoke.pending = False
        self.down = [0] * len(self.plates)
        self.dummy = Dummy()
        self.dress_dummy()
        for i in range(len(self.plates)):
            self.plate(i, False)

    @property
    def weapon(self):
        return self.loan or self.field

    def borrow(self):
        if not self.s.run.active:
            return "Deploy first."
        self.loan = Firearm(self.s.run, practice=True)
        return "Loan returns on exit. [L] Load. Armor dummy beside the lockers. [V] Cycle protection."

    def dress_dummy(self):
        for part, key in (("Hard","front"),("Soft","soft_front")):
            self.s.actors["LD_Calibration"+part].set_actor_hidden_in_game(key not in self.dummy.equipped)

    def plate(self, index, down):
        for part in self.plates[index]:
            part.set_actor_hidden_in_game(down)
            part.set_actor_enable_collision(not down)
        self.down[index] = 1.35 if down else 0

    def sightline(self, across=0., above=0.):
        origin = self.camera.get_camera_location()
        rotation = self.camera.get_camera_rotation()
        direction = u.MathLibrary.get_forward_vector(rotation)
        if across or above:
            direction += (u.MathLibrary.get_right_vector(rotation) * across
                          + u.MathLibrary.get_up_vector(rotation) * above)
        hit = u.SystemLibrary.line_trace_single(
            self.s.world, origin, origin + direction * 12500,
            u.TraceTypeQuery.TRACE_TYPE_QUERY1, False,
            [self.s.pawn, self.s.actors["LD_CalibrationStand"]], u.DrawDebugTrace.NONE, True)
        if hit:
            values = hit.to_tuple()
            return values[9],origin,values[5]
        return None,origin,origin + direction * 12500

    def trace(self):
        return self.sightline()[0]

    def fire(self, x, y):
        weapon = self.weapon
        if self.cooldown > 0:
            return
        # The reticle can clear the jamb while the barrel is still behind it.
        if self.s.lean.amount and self.visible and self.muzzle is not None:
            blocked = u.SystemLibrary.sphere_trace_single(
                self.s.world, self.camera.get_camera_location(), self.muzzle, 2.,
                u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [self.s.pawn],
                u.DrawDebugTrace.NONE, True)
            if blocked:
                self.s.notify("Muzzle obstructed.")
                return
        if reason := weapon.fire():
            self.sound.play("dry")
            self.s.notify(reason)
            return
        profile = model.HANDLING[weapon.item_id]
        self.cooldown = profile.cycle
        self.sound.play("shot", pitch=profile.pitch)
        self.kick = .17
        self.shot += 1
        self.shot_interval = self.shot_age if self.shot_item == weapon.item_id else 1.
        self.shot_age = 0.
        self.shot_item = weapon.item_id
        self.smoke.pending = True
        # Collect before mutating targets: a falling plate must still block every
        # ray of this shell. A target with several hit proxies gets one response.
        rays = [self.sightline(*offset) for offset in model.pattern(weapon, self.aim)]
        # Office shots stop at the first surface. Do not dispatch hits, alerts
        # or practice scores into another region of the shared PIE map.
        if not self.s.run.active:
            return
        self.s.noise_until = self.s.time + .6
        feedback = self.resolve_hits(rays, annex.inside(x,y))
        if feedback:
            self.hit = .2
            self.sound.play("hit")
            self.s.notify(feedback)
        if self.loan:
            return
        self.s.field.noise_until = self.s.time + 1.6
        if weapon.noise == "EntityApproach":
            fx,fy = scene.ZONES[scene.FLICKER]
            self.s.hunter.hear(x-fx,y-fy)
        if weapon.noise in ("DistantCreature","Banging","Scream","EntityApproach"):
            self.sound.play("cry" if weapon.noise == "Scream" else "bang", .19, .82)

    def resolve_hits(self, rays, on_range):
        results, struck = [], set()
        transform = self.s.actors["LD_Calibration"].get_actor_transform() if on_range else None
        for obj, start, end in rays:
            if on_range:
                if "dummy" not in struck:
                    segment = [u.MathLibrary.inverse_transform_location(transform,p) for p in (start,end)]
                    contact = self.dummy.strike(*((p.x/100,p.y/100,p.z/100) for p in segment))
                    if contact:
                        struck.add("dummy")
                        results.append(contact)
                        continue
                lane = next((i for i, parts in enumerate(self.plates) if obj in parts), None)
                if lane is not None and lane not in struck:
                    struck.add(lane)
                    self.plate(lane, True)
                    results.append(f"Lane {lane+1}  /  Hit")
            if self.loan or not obj:
                continue
            stalker = obj in self.s.parts
            key = "stalker" if stalker else obj
            if key in struck:
                continue
            struck.add(key)
            response = self.s.hunter.hit() if stalker else self.s.party.shot(obj) or self.s.field.shot(obj)
            if response:
                results.append(response)
        return results[0] if results else ""

    def display(self, show):
        gun = self.weapon
        if not show or self.shot_item != gun.item_id:
            self.shot_age = 1.
            self.smoke.pending = False
        pistol = show and gun.item_id == PISTOL
        if self.pistol_visible != pistol:
            for obj in self.gun:
                obj.set_actor_hidden_in_game(not pistol)
            self.pistol_visible = pistol
        if not show or (pistol and not self.lower):
            self.long_view.hide()
        if not show:
            if self.visible:
                self.flash.set_intensity(0)
                self.burst.set_actor_hidden_in_game(True)
                self.s.hud.set(self.s.hud.reticle, "")
                if not self.s.inspect.view:
                    self.s.hud.set(self.s.hud.weapon, "")
            self.visible = False
            self.aim = self.kick = self.hit = 0.
            return
        self.visible = True
        name = "LOAN / RANGE ONLY" if self.loan else gun.name.upper()
        if gun.reloading:
            action = f"Loading {int(gun.reload_progress*100)}%    L Cancel"
        elif pistol:
            action = "L Load   RMB Aim   LMB Fire"
        else:
            sight = f"K {gun.optic if gun.optic != 'None' else 'Iron'}   " if len(gun.optics)>1 else ""
            light = f"X {'Fitted' if gun.light else 'Light'}   " if LIGHT in compatible_parts(gun.item_id) else ""
            action = sight + light + "L Load"
        self.s.hud.set(self.s.hud.weapon, f"{name}    {gun.loaded}/{gun.capacity}  |  {gun.reserve}     {action}")
        marker = "" if pistol else "\u2022"
        reflex = not pistol and not self.hit and self.aim == 1 and gun.optic == "Reflex"
        self.s.hud.set(self.s.hud.reticle, "X" if self.hit else marker if self.aim == 1 else "+",
                       reflex=reflex)
        movement = motion(gun.item_id, self.shot_age, self.aim, self.shot, self.shot_interval)
        if pistol:
            loc, pose = self.pistol_pose(movement)
        else:
            loc, pose = self.long_view.show(gun, self.camera, self.aim, self.kick, self.lower,
                                            movement, self.shot_age)
        quiet = not pistol and "Hush" in self.long_view.active
        self.muzzle_effects(loc,pose,gun.item_id,quiet)

    def muzzle_effects(self, loc, pose, item, quiet):
        self.muzzle = loc
        if self.smoke.pending:
            self.smoke.emit(loc, pose, quiet, self.shot, item, self.aim)
            self.smoke.pending = False
        lit = self.shot_age < .042
        self.burst.set_actor_hidden_in_game(not lit or quiet)
        if lit:
            face = u.MathLibrary.make_rot_from_z(self.camera.get_camera_location()-loc)
            self.burst.set_actor_location_and_rotation(loc,face,False,True)
            phase = self.shot_age/.042
            size = .108+.052*phase
            self.burst.set_actor_scale3d(u.Vector(size,size*.84,1))
            self.flare.set_scalar_parameter_value("Density",1.25*(1-phase))
            self.flare.set_scalar_parameter_value("Age",phase)
            self.s.actors["LD_Flash"].set_actor_location(loc,False,True)
        self.flash.set_intensity((65 if quiet else 540)*max(0.,1-self.shot_age/.042)**2)

    def pistol_pose(self, movement):
        origin = self.camera.get_camera_location()
        rot = self.camera.get_camera_rotation()
        fwd = u.MathLibrary.get_forward_vector(rot)
        up = u.MathLibrary.get_up_vector(rot)
        # Both meshes share a camera-local pivot. Aim remains on the reticle.
        right = u.MathLibrary.get_right_vector(rot)
        blend = self.aim*self.aim*(3-2*self.aim)
        origin -= (right*model.SIGHT[1]+up*model.SIGHT[2]) * (100*blend)
        push, lift, twist = movement
        origin += up * (lift*1.2) - fwd * (push*4)
        reload_blend = self.lower/.9
        tilt = u.Rotator(pitch=lift*4.6+8*reload_blend, yaw=twist*.7-20*reload_blend,
                         roll=54*reload_blend-twist*1.6)
        pose = u.MathLibrary.compose_rotators(tilt,rot)
        if reload_blend:
            # Rotate about the palm instead of swinging the gun around the camera.
            palm = u.Vector(36.7,14.3,-18.6)
            target = palm + u.Vector(6,-8,14)*reload_blend
            origin += u.MathLibrary.transform_location(u.Transform(rotation=rot), target)
            origin -= u.MathLibrary.transform_location(u.Transform(rotation=pose), palm)
            self.long_view.pistol_reload(origin, pose, self.weapon.reload_progress)
        for obj in self.gun:
            obj.set_actor_location_and_rotation(origin,pose,False,True)
        self.slide.set_relative_location(u.Vector(-slide_travel(self.shot_age),0,0),False,True)
        loc = u.MathLibrary.transform_location(
            u.Transform(location=origin, rotation=pose), u.Vector(*model.MUZZLE)*100)
        return loc, pose

    def tick(self, dt, x, y, pressed, panel):
        self.s.lean.update(dt, panel)
        self.sound.tick(x,y,self.s.hunter,float(self.s.run.active))
        self.cooldown = max(0, self.cooldown - dt)
        self.kick = max(0, self.kick - dt)
        self.shot_age = min(1., self.shot_age+dt)
        self.hit = max(0, self.hit - dt)
        for i, pending in enumerate(self.down):
            if pending:
                self.down[i] -= dt
                if self.down[i] <= 0:
                    self.plate(i, False)
        if self.loan and (not self.s.run.active or not annex.inside(x,y)):
            self.loan = None
            if self.s.run.active:
                self.s.notify("Range loan returned. Your field pack is unchanged.")
        self.field.tick(dt)
        if self.loan:
            self.loan.tick(dt)
        controls = (self.s.run.active or self.s.run.in_office) and not panel
        selection = next((key for key in model.WEAPON_KEYS if key in pressed), None)
        if controls and selection:
            item = model.WEAPON_KEYS[selection]
            if self.s.run._inventory.carried.quantity(item):
                self.loan = None
                self.aim = self.kick = self.lower = 0.
            self.s.notify(self.field.equip(item))
        if self.station.update(self,dt,x,y,pressed,panel):
            self.smoke.tick(dt if self.shot_age else 0.,self.camera)
            return
        usable = controls and self.weapon.owned
        if usable and not selection:
            if "V" in pressed and self.s.run.active and annex.inside(x,y):
                self.s.notify("Armor dummy reset: " + self.dummy.reset())
                self.dress_dummy()
            if "K" in pressed and not self.loan:
                self.s.notify(self.weapon.cycle_optic())
            elif "X" in pressed:
                self.s.notify(self.weapon.toggle_light())
            elif "L" in pressed:
                was_loading = self.weapon.reloading
                result = self.weapon.cancel_reload() if was_loading else self.weapon.reload()
                if self.weapon.reloading and not was_loading:
                    self.sound.play("reload")
                    # The live ammo panel already shows the reload state.
                    self.s.until = self.s.time
                else:
                    self.s.notify(result)
            elif "LeftMouseButton" in pressed:
                self.fire(x, y)
        self.lower = reload_pose(self.weapon.item_id, self.weapon.pose_progress)[0] if usable else 0.
        aim = "RightMouseButton" in self.s.held and not self.weapon.reloading
        handling = 1 - self.s.run.injuries.health.handling_penalty
        handling *= model.HANDLING[self.weapon.item_id].aim_speed
        self.aim = model.aim_fraction(self.aim,aim,dt*handling if aim else dt) if usable else 0
        self.display(usable)
        self.smoke.tick(dt if self.shot_age else 0., self.camera)

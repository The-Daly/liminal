"""PIE pistol, target plates and field sound. Unreal traces against actual scenery."""
import math

import unreal as u

import expedition_range as annex
import expedition_scene as scene
import expedition_viewmodel as model
from expedition_firearm import Firearm


class FieldSound:
    def __init__(self, world):
        self.world = world
        self.clips = {key: u.load_asset("/Game/Expedition/Audio/" + key)
                      for key in ("hum", "shot", "dry", "reload", "hit", "step", "flicker", "bang", "cry")}
        self.hum = u.GameplayStatics.spawn_sound2d(world, self.clips["hum"], .22)
        self.distance = 0
        self.last = None
        self.dark = False
        self.striking = False

    def play(self, key, gain=.55, pitch=1.0):
        u.GameplayStatics.play_sound2d(self.world, self.clips[key], gain, pitch)

    def tick(self, x, y, hunter):
        if self.last:
            step = math.dist(self.last, (x,y))
            if step < 1:
                self.distance += step
            if self.distance >= 1.25:
                self.distance %= 1.25
                self.play("step", .25)
        self.last = (x,y)
        dark = hunter.flicker and math.dist((x,y), scene.ZONES[scene.FLICKER]) < 26
        if dark != self.dark:
            if self.hum:
                self.hum.set_volume_multiplier(.03 if dark else .22)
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
        self.burst = session.actors["LD_Burst"]
        self.lower = 0
        self.flash = session.actors["LD_Flash"].get_component_by_class(u.PointLightComponent)
        self.plates = [[session.actors[f"LD_Plate_{i}_{j}"] for j in range(len(annex.PLATE))]
                       for i in range(len(annex.TARGETS))]
        for obj in session.parts + [p for plate in self.plates for p in plate]:
            hittable(obj)
        self.visible = False
        self.reset()

    def reset(self):
        self.aim = 0
        self.field = Firearm(self.s.run)
        self.loan = None
        self.kick = self.hit = 0
        self.down = [0] * len(self.plates)
        for i in range(len(self.plates)):
            self.plate(i, False)

    @property
    def weapon(self):
        return self.loan or self.field

    def borrow(self):
        if not self.s.run.active:
            return "Deploy first."
        self.loan = Firearm(self.s.run, practice=True)
        return "Range only. Face the striped lanes. [L] Load  /  Left click to shoot. Loan returns on exit."

    def plate(self, index, down):
        for part in self.plates[index]:
            part.set_actor_hidden_in_game(down)
            part.set_actor_enable_collision(not down)
        self.down[index] = 1.35 if down else 0

    def trace(self):
        origin = self.camera.get_camera_location()
        direction = u.MathLibrary.get_forward_vector(self.camera.get_camera_rotation())
        hit = u.SystemLibrary.line_trace_single(
            self.s.world, origin, origin + direction * 12500,
            u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [self.s.pawn], u.DrawDebugTrace.NONE, True)
        return hit.to_tuple()[9] if hit else None

    def fire(self, x, y):
        weapon = self.weapon
        if reason := weapon.fire():
            self.sound.play("dry")
            self.s.notify(reason)
            return
        self.sound.play("shot")
        self.kick = .17
        obj = self.trace()
        for i, parts in enumerate(self.plates):
            if obj in parts:
                self.plate(i, True)
                self.hit = .2
                self.sound.play("hit")
                self.s.notify(f"Lane {i+1}  /  Hit")
                break
        if self.loan:
            return
        if obj in self.s.parts:
            self.hit = .2
            self.sound.play("hit")
            self.s.notify(self.s.hunter.hit())
        if weapon.noise == "EntityApproach":
            fx,fy = scene.ZONES[scene.FLICKER]
            self.s.hunter.hear(x-fx,y-fy)
        if weapon.noise in ("DistantCreature","Banging","Scream","EntityApproach"):
            self.sound.play("cry" if weapon.noise == "Scream" else "bang", .19, .82)

    def display(self, show):
        if show != self.visible:
            for obj in self.gun:
                obj.set_actor_hidden_in_game(not show)
            self.visible = show
            if not show:
                self.flash.set_intensity(0)
                self.burst.set_actor_hidden_in_game(True)
                self.s.hud.set(self.s.hud.reticle, "")
                self.s.hud.set(self.s.hud.weapon, "")
        if not show:
            return
        gun = self.weapon
        name = "LOAN / RANGE ONLY" if self.loan else "SERVICE PISTOL"
        action = "Loading..." if gun.reloading else "L Load   RMB Aim   LMB Fire"
        self.s.hud.set(self.s.hud.weapon, f"{name}    {gun.loaded}  |  {gun.reserve}      {action}")
        self.s.hud.set(self.s.hud.reticle, "X" if self.hit else "" if self.aim == 1 else "+")
        origin = self.camera.get_camera_location()
        rot = self.camera.get_camera_rotation()
        fwd = u.MathLibrary.get_forward_vector(rot)
        up = u.MathLibrary.get_up_vector(rot)
        # Both meshes share a camera-local pivot. Aim remains on the reticle.
        right = u.MathLibrary.get_right_vector(rot)
        blend = self.aim*self.aim*(3-2*self.aim)
        origin -= (right*model.SIGHT[1]+up*model.SIGHT[2]) * (100*blend)
        origin += up * (-7*self.lower + self.kick*16) - fwd * (self.kick*20)
        tilt = u.Rotator(pitch=self.kick*21-8*self.lower,yaw=self.kick*3,roll=-19*self.lower)
        pose = u.MathLibrary.compose_rotators(tilt,rot)
        for obj in self.gun:
            obj.set_actor_location_and_rotation(origin,pose,False,True)
        lit = self.kick > .11
        self.burst.set_actor_hidden_in_game(not lit)
        if lit:
            x,y,z = model.MUZZLE
            loc = (origin + u.MathLibrary.get_forward_vector(pose)*(100*x)
                   + u.MathLibrary.get_right_vector(pose)*(100*y)
                   + u.MathLibrary.get_up_vector(pose)*(100*z))
            self.burst.set_actor_location_and_rotation(loc,pose,False,True)
            self.s.actors["LD_Flash"].set_actor_location(loc,False,True)
        self.flash.set_intensity(540 if lit else 0)

    def tick(self, dt, x, y, pressed, panel):
        self.sound.tick(x,y,self.s.hunter)
        self.kick = max(0, self.kick - dt)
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
        usable = self.s.run.active and not panel and self.weapon.owned
        if usable:
            if "L" in pressed:
                self.s.notify(self.weapon.reload())
                if self.weapon.reloading:
                    self.sound.play("reload")
            elif "LeftMouseButton" in pressed:
                self.fire(x, y)
        self.lower += (float(usable and self.weapon.reloading) - self.lower) * min(1,dt*12)
        aim = "RightMouseButton" in self.s.held and not self.weapon.reloading
        self.aim = model.aim_fraction(self.aim,aim,dt) if usable else 0
        self.display(usable)

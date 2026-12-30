"""Local field view only. No preview actors, game traces, inventory or zoom."""
import unreal as u

from armory_catalog import ANIMATED_ACTION, CASE_CONTACTS, MODERN_ACTION, DRUM_CONTACTS
from long_gun_view import FIXED_FEED, REAR_FEED
from shot_motion import handle_cycle, pistol_reach, round_exchange
from field_attachments import MUZZLES, compatible_parts
from shot_motion import SHOTGUNS, forearm_travel, pistol_exchange, reload_pose, shell_hand, shell_pose
from long_gun_view import (OPTIC_MESH, PROFILES, loading, magazine_mesh, magazine_transform,
                           mounted, muzzle_offset, optic_offset, pose, scope_projection)


def _spawn(session):
    # Use the play world and the same pawn ownership as the first-person body.
    call = u.get_default_object(u.GameplayStatics).call_method
    scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
    start = u.Transform(location=session.pawn.get_actor_location())
    actor = call("BeginDeferredActorSpawnFromClass", (
        session.world, u.Actor.static_class(), start,
        u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, session.pawn, scale))
    if not actor:
        raise RuntimeError("Could not spawn the local long gun view")
    call("FinishSpawningActor", (actor, start, scale))
    actor.set_actor_hidden_in_game(True)
    actor.set_actor_enable_collision(False)
    # Never make a particular weapon the root: it must be possible to hide
    # the rifle and keep its independently mounted field light visible.
    root = actor.call_method("AddComponentByClass", (
        u.SceneComponent.static_class(), False, u.Transform(), False))
    root.set_mobility(u.ComponentMobility.MOVABLE)
    return actor


class LongGunView:
    """One rig per session. parts caches components; active names visible ones."""

    def __init__(self, session):
        self.session = session
        self.actor = _spawn(session)
        self.parts = {}
        self.active = set()
        self._hand_offsets = {}

    def _part(self, name):
        if name in self.parts:
            return self.parts[name]
        hand = name in ("Glove", "Support", "CycleGlove")
        asset = {"Glove":"FieldGlove", "Support":"SupportGlove"}.get(name, OPTIC_MESH.get(name, name))
        if name in ("ClassicHandle", "ModernHandle"):
            asset = "Study_"+name
        elif name.removeprefix("Study_") in ANIMATED_ACTION:
            asset += "_Body"
        elif name in ("PipeShotgun", "SawedOff"):
            asset += "Body"
        mesh = u.load_asset("/Game/Expedition/Models/SM_LD_" + asset)
        if not mesh:
            raise RuntimeError("Missing field view mesh: " + asset)
        if name.startswith("Study_"):
            # A changing selection only needs one component, even after a menu
            # hides the weapon and clears active. Do not retain every mesh.
            old = next((key for key in self.parts if key.startswith("Study_")
                        and key.endswith("_Mag") == name.endswith("_Mag")), None)
            if old:
                part = self.parts.pop(old)
                self.active.discard(old)
                part.set_static_mesh(mesh)
                self.parts[name] = part
                return part
        local = u.Transform()
        if hand:
            # FieldGlove is authored around the pistol's camera pivot. Mirror
            # the support sleeve, then register each palm, not the FBX origin.
            local = (u.Transform(rotation=u.Rotator(pitch=22, yaw=12, roll=-22), scale=[1., -.82, .78])
                     if name == "Support" else u.Transform(scale=[.83, .83, .83]))
            self._hand_offsets[name] = u.MathLibrary.transform_location(
                local, u.Vector(36.7, 14.3, -18.6))
        part = self.actor.call_method("AddComponentByClass", (
            u.StaticMeshComponent.static_class(), False, local, False))
        part.set_mobility(u.ComponentMobility.MOVABLE)
        part.set_visibility(False)
        part.set_static_mesh(mesh)
        part.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        part.set_cast_shadow(False)
        part.set_only_owner_see(True)
        self.parts[name] = part
        return part

    def light_pose(self):
        """Front glass of model_display_carbine.field_light, in world space."""
        light = self.parts["FieldLight"]
        rotation = light.get_world_rotation()
        transform = u.Transform(location=light.get_world_location(), rotation=rotation)
        return u.MathLibrary.transform_location(transform, u.Vector(31.5, -5., -1.8)), rotation

    def hide(self):
        if self.active:
            self.actor.set_actor_hidden_in_game(True)
            for name in self.active:
                self.parts[name].set_visibility(False)
            self.active.clear()

    def pistol_support(self, origin, rotation, progress):
        self.actor.set_actor_location_and_rotation(origin, rotation, False, True)
        # The hand rides the actor during aim and recoil. Only reload or
        # switching from another weapon requires a new local wrist transform.
        if not progress and self.active == {"Support"}:
            return
        mag, palm = pistol_exchange(progress)
        reach = pistol_reach(progress)
        visible = {"Support"}
        if reach:
            self._part("PistolMagazine").set_relative_location(u.Vector(*mag), False, True)
            visible.add("PistolMagazine")
        hand = self._part("Support")
        wrist = u.Rotator(pitch=22-4*reach, yaw=29-17*reach, roll=-12-41*reach)
        offset = u.MathLibrary.transform_location(
            u.Transform(rotation=wrist, scale=[1., -.82, .78]), u.Vector(36.7,14.3,-18.6))
        hand.set_relative_rotation(wrist, False, True)
        hand.set_relative_location(u.Vector(*palm)-offset, False, True)
        self._wrist_turned = True
        self._show_parts(visible)

    def mount_reload(self, origin, rotation, palm, reach, press, case):
        """Seat the case on the mount even when the support hand is offscreen."""
        self.actor.set_actor_location_and_rotation(origin,rotation,False,True)
        self._part("TrainingCase").set_relative_location(u.Vector(*case),False,True)
        if not reach:
            self._show_parts({"TrainingCase"})
            return
        hand = self._part("Support")
        wrist = u.Rotator(pitch=16+18*reach, yaw=24-8*press, roll=-38-22*reach)
        offset = u.MathLibrary.transform_location(
            u.Transform(rotation=wrist, scale=[1.,-.82,.78]),u.Vector(36.7,14.3,-18.6))
        hand.set_relative_rotation(wrist,False,True)
        hand.set_relative_location(u.Vector(*palm)-offset,False,True)
        self._wrist_turned = True
        self._show_parts({"Support","TrainingCase"})

    def _show_parts(self, visible):
        for name in self.active ^ visible:
            self.parts[name].set_visibility(name in visible)
        if not self.active:
            self.actor.set_actor_hidden_in_game(False)
        self.active = visible

    def show(self, gun, camera, aim, kick, lower, motion=None, shot_age=1.):
        """Place the whole assembly in camera space and return the world FX pose."""
        profile = PROFILES.get(gun.item_id)
        if profile is None or not (self.session.run.active or self.session.run.in_office):
            self.hide()
            return None
        optic = gun.optic if gun.optic in gun.optics else "None"
        fitted = self.session.run.fittings.get(gun.fit_key, ())
        tip = next((MUZZLES[key] for key in fitted
                    if key in MUZZLES and key in compatible_parts(gun.item_id)), None)
        visible = mounted(profile, optic, gun.light, tip)
        changed = profile.mesh not in self.active
        model = profile.mesh.removeprefix("Study_")
        origin_x = ANIMATED_ACTION.get(model)
        if changed and origin_x is not None:
            self._part("CycleGlove")  # Avoid loading a mesh mid-shot.
        modern = model in MODERN_ACTION
        cycle = handle_cycle(shot_age, origin_x, profile.grip, modern=modern) if origin_x is not None else None
        # Carry the rifle away from the eye as the glove passes the rear sight.
        away = cycle[2]*aim*(1-lower) if cycle else 0.
        view_aim = aim*(1-.55*away)
        for name in visible - self.active:
            self._part(name)
        # The actor supplies all camera motion. Re-seat a reused part on model changes.
        if optic == "Scope":
            seat, depth = scope_projection(profile, view_aim, lower)
            scope = self.parts[optic]
            scope.set_relative_scale3d(u.Vector(depth, 1., 1.))
            scope.set_relative_location(u.Vector(*seat), False, True)
        elif optic in OPTIC_MESH and (changed or optic not in self.active):
            self.parts[optic].set_relative_location(u.Vector(*optic_offset(profile)), False, True)
        if tip and (changed or tip not in self.active):
            self.parts[tip].set_relative_location(u.Vector(*muzzle_offset(profile)), False, True)
        offset, (pitch, yaw, roll) = pose(profile, optic, view_aim, kick, lower, motion, tip)
        if away:
            offset = (offset[0]+12*away, offset[1]-4*away, offset[2]-4*away)
            yaw -= 6*away
        view = camera.get_camera_rotation()
        origin = u.MathLibrary.transform_location(
            u.Transform(location=camera.get_camera_location(), rotation=view), u.Vector(*offset))
        rotation = u.MathLibrary.compose_rotators(u.Rotator(pitch=pitch, yaw=yaw, roll=roll), view)
        self.actor.set_actor_location_and_rotation(origin, rotation, False, True)

        phase = gun.hand_progress if lower else 0.
        _, reach, insert = reload_pose(gun.item_id, phase) if lower else (0.,0.,0.)
        drop, support = loading(profile, reach, insert)
        grip = profile.grip
        right = "Glove"
        if cycle:
            x, angle, approach, palm = cycle
            handle_name = "ModernHandle" if modern else "ClassicHandle"
            handle = self._part(handle_name)
            handle.set_relative_location(u.Vector(x,0,0),False,True)
            handle.set_relative_scale3d(u.Vector(1,-1,1))
            handle.set_relative_rotation(u.Rotator(roll=-angle),False,True)
            visible.add(handle_name)
            if not lower:
                grip = palm
                if approach > .5:
                    right = "CycleGlove"
                    visible.remove("Glove")
                    visible.add(right)
                    # Rotate around the contact point, not the FBX camera origin.
                    # Match the open wrist at the mesh swap in both directions.
                    turn = 2*approach-1
                    turn = turn*turn*(3-2*turn)
                    # The sleeve extends along -X. Positive pitch keeps the
                    # forearm below the bolt instead of lifting it into view.
                    wrist = u.Rotator(pitch=10*turn, yaw=-18*turn, roll=-angle*.58*turn)
                    self._part(right).set_relative_rotation(wrist, False, True)
                    self._hand_offsets[right] = u.MathLibrary.transform_location(
                        u.Transform(rotation=wrist), self._hand_offsets["Glove"])
        if lower and gun.item_id in FIXED_FEED:
            support, prop = round_exchange(phase, profile.support, pose_time=gun.pose_progress)
            # Keep wrist rotation continuous as the per-round clock wraps.
            reach = reload_pose(gun.item_id, gun.pose_progress)[1]
            if prop:
                location, tilt = prop
                part = self._part("ReloadRound")
                part.set_relative_location(u.Vector(*location), False, True)
                part.set_relative_rotation(u.Rotator(pitch=tilt), False, True)
                visible.add("ReloadRound")
        magazine = magazine_mesh(profile)
        if magazine:
            mag_location, mag_pitch = magazine_transform(profile, drop)
        if gun.item_id in SHOTGUNS:
            forearm = profile.mesh + "Forearm"
            visible.add(forearm)
            travel = forearm_travel(gun.item_id, shot_age) * (1-reach)
            self._part(forearm).set_relative_location(u.Vector(-travel,0,0), False, True)
            support = (support[0]-travel, support[1], support[2])
        if lower:
            support = shell_hand(gun.item_id, phase, support)
        if lower and (shell := shell_pose(gun.item_id, phase, support)):
            location, tilt = shell
            part = self._part("ReloadShell")
            part.set_relative_location(u.Vector(*location), False, True)
            part.set_relative_rotation(u.Rotator(pitch=tilt), False, True)
            visible.add("ReloadShell")
        if changed or reach or getattr(self, "_wrist_turned", False):
            # Recompute the offset around the palm, not the distant camera pivot.
            wrist = u.Rotator(pitch=22-18*reach, yaw=12-19*reach, roll=-22+28*reach)
            if profile.mesh == "Study_aug_a3":
                # Unroll from the vertical grip into the shared magazine pose.
                wrist = u.Rotator(pitch=23-19*reach, yaw=8-15*reach, roll=-3+9*reach)
            elif gun.item_id in SHOTGUNS:
                wrist = u.Rotator(pitch=22+14*reach, yaw=12+32*reach, roll=-22-18*reach)
            elif gun.item_id in FIXED_FEED:
                wrist = u.Rotator(pitch=22+12*reach, yaw=12+37*reach, roll=-22-20*reach)
            elif profile.mesh.removeprefix("Study_") in CASE_CONTACTS:
                # Keep the cuff below the case instead of across its visible face.
                wrist = u.Rotator(pitch=22+18*reach, yaw=12-30*reach, roll=-22+28*reach)
            elif profile.mesh.removeprefix("Study_") in DRUM_CONTACTS:
                # Reach over the broad drum from its side rather than
                # obscuring the exchange with the support sleeve.
                wrist = u.Rotator(pitch=22+12*reach, yaw=12-32*reach, roll=-22+28*reach)
            if profile.mesh in REAR_FEED:
                # Bring the support elbow down and out around the firing wrist.
                wrist.pitch += 34 * reach
                wrist.yaw -= 19 * reach
            if magazine and mag_pitch:
                # Rock the entire grip in the insert's frame. Adding Euler
                # pitch directly would twist the fingers away from the shell.
                wrist = u.MathLibrary.compose_rotators(wrist, u.Rotator(pitch=mag_pitch))
            self.parts["Support"].set_relative_rotation(wrist, False, True)
            self._hand_offsets["Support"] = u.MathLibrary.transform_location(
                u.Transform(rotation=wrist, scale=[1., -.82, .78]), u.Vector(36.7,14.3,-18.6))
            self._wrist_turned = bool(reach)
        for name, anchor in ((right, grip), ("Support", support)):
            self.parts[name].set_relative_location(
                u.Vector(*anchor) - self._hand_offsets[name], False, True)
        if magazine:
            part = self.parts[magazine]
            part.set_relative_location(u.Vector(*mag_location), False, True)
            if changed or mag_pitch or getattr(self, "_mag_tilt", 0.):
                part.set_relative_rotation(u.Rotator(pitch=mag_pitch), False, True)
                self._mag_tilt = mag_pitch
        self._show_parts(visible)
        reach, _, height = muzzle_offset(profile)
        if tip:
            bounds = self.parts[tip].static_mesh.get_bounds()
            reach += bounds.origin.x + bounds.box_extent.x
        muzzle = origin + u.MathLibrary.get_forward_vector(rotation)*reach
        if height:
            muzzle += u.MathLibrary.get_up_vector(rotation)*height
        return muzzle, rotation

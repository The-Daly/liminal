"""Local field view only. No preview actors, game traces, inventory or zoom."""
import unreal as u

from long_gun_view import OPTIC_MESH, PROFILES, loading, mounted, pose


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
        hand = name in ("Glove", "Support")
        asset = "FieldGlove" if hand else OPTIC_MESH.get(name, name)
        mesh = u.load_asset("/Game/Expedition/Models/SM_LD_" + asset)
        if not mesh:
            raise RuntimeError("Missing field view mesh: " + asset)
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

    def hide(self):
        if self.active:
            self.actor.set_actor_hidden_in_game(True)
            for name in self.active:
                self.parts[name].set_visibility(False)
            self.active.clear()

    def show(self, gun, camera, aim, kick, lower):
        """Place the whole assembly in camera space and return the world FX pose."""
        profile = PROFILES.get(gun.item_id)
        if profile is None or not (self.session.run.active or self.session.run.in_office):
            self.hide()
            return None
        optic = gun.optic if gun.optic in gun.optics else "None"
        visible = mounted(profile, optic, gun.light)
        for name in visible - self.active:
            self._part(name)
        offset, (pitch, yaw, roll) = pose(profile, optic, aim, kick, lower)
        view = camera.get_camera_rotation()
        origin = u.MathLibrary.transform_location(
            u.Transform(location=camera.get_camera_location(), rotation=view), u.Vector(*offset))
        rotation = u.MathLibrary.compose_rotators(u.Rotator(pitch=pitch, yaw=yaw, roll=roll), view)
        self.actor.set_actor_location_and_rotation(origin, rotation, False, True)

        drop, support = loading(profile, lower)
        for name, anchor in (("Glove", profile.grip), ("Support", support)):
            self.parts[name].set_relative_location(
                u.Vector(*anchor) - self._hand_offsets[name], False, True)
        if "SurveyMagazine" in visible:
            self.parts["SurveyMagazine"].set_relative_location(u.Vector(0, 0, -drop), False, True)
        for name in self.active ^ visible:
            self.parts[name].set_visibility(name in visible)
        if not self.active:
            self.actor.set_actor_hidden_in_game(False)
        self.active = visible
        muzzle = origin + u.MathLibrary.get_forward_vector(rotation) * profile.muzzle_x
        return muzzle, rotation

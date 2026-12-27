"""Owner-only ladder gloves. Body metres in, camera-local centimetres out."""
import math

import unreal as u

from expedition_scene import EYE
from ladder_motion import RUNG_X, sample


_GLOVE = "/Game/Expedition/Models/SM_LD_FieldGlove"
_GRIP = (36.7, 14.3, -18.6)  # Same palm registration as ld_long_gun_view.


def _pose(pose, side, camera_pitch):
    x, y, z = pose.hands[side]
    hx, hy, hz = pose.head_xyz
    forward, up = x - hx, z - EYE - hz

    # A literal eye projection puts both grips above the frame looking down
    # the shaft. Keep the full lateral solve but compress reach and blend in
    # just the vertical parallax from looking up or down the ladder.
    tilt = math.radians(camera_pitch)
    view_up = up * math.cos(tilt) - forward * math.sin(tilt)
    palm = (40. + 50. * (forward - RUNG_X), 100. * (y - hy),
            -5.5 + 35. * up + 11. * view_up)

    # The solver's forearm and wrist lag the grip. Rotate about the fingers
    # so follow-through never moves a planted hand or drifts while paused.
    ex, ey, ez = pose.joints[side]["elbow"]
    wx, wy, wz = pose.joints[side]["wrist"]
    incline = math.degrees(math.atan2(wz - ez, math.hypot(wx - ex, wy - ey)))
    bend = pose.angles[side]["wrist"]
    peel = 0. if pose.hand_planted[side] else min(1., max(0., (RUNG_X - x) / .11))
    pitch = .60 * incline + .30 * bend - 8.
    yaw = 25. * (wy - ey) - side * (13. + 5. * peel)
    roll = -side * (87. - 16. * peel - .5 * bend)
    return palm, (pitch, yaw, roll)


def _spawn(s, mesh, side):
    call = u.get_default_object(u.GameplayStatics).call_method
    scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
    start = u.Transform(location=s.pawn.get_actor_location())
    actor = call("BeginDeferredActorSpawnFromClass", (
        s.world, u.Actor.static_class(), start,
        u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, s.pawn, scale))
    if not actor:
        raise RuntimeError("Could not spawn ladder glove")
    call("FinishSpawningActor", (actor, start, scale))
    actor.set_actor_hidden_in_game(True)
    actor.set_actor_enable_collision(False)
    root = actor.call_method("AddComponentByClass", (
        u.SceneComponent.static_class(), False, u.Transform(), False))
    root.set_mobility(u.ComponentMobility.MOVABLE)

    # Place the actor pivot inside the curled fingers, not at the pistol's
    # camera origin. Mirror only the child so both wrist rotations stay rigid.
    size = [.94, side * .87, .87]
    offset = u.Vector(*(-v * k for v, k in zip(_GRIP, size)))
    local = u.Transform(location=offset, scale=size)
    glove = actor.call_method("AddComponentByClass", (
        u.StaticMeshComponent.static_class(), False, local, False))
    glove.set_mobility(u.ComponentMobility.MOVABLE)
    glove.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    glove.set_cast_shadow(False)
    glove.set_only_owner_see(True)
    glove.set_static_mesh(mesh)
    return actor


class LadderHands:
    """One lazy pair per play session. No animation clock or gameplay state."""

    def __init__(self, session):
        self.session = session
        self.hands = None
        self.visible = False

    def show(self, rungs, descending=False):
        """Travel in rungs from mount; decrease to reverse without flipping gait."""
        if self.hands is None:
            try:
                mesh = u.load_asset(_GLOVE)
                if not mesh:
                    raise RuntimeError("Missing " + _GLOVE)
                self.hands = {side: _spawn(self.session, mesh, side) for side in (-1, 1)}
            except Exception as exc:
                # A missing cosmetic must not strand the player or retry every tick.
                self.hands = {}
                u.log_warning(f"Ladder gloves unavailable: {exc}")
        if not self.hands:
            return

        pose = sample(rungs, descending)
        camera = self.session.combat.camera
        view = camera.get_camera_rotation()
        frame = u.Transform(location=camera.get_camera_location(), rotation=view)
        for side, actor in self.hands.items():
            palm, (pitch, yaw, roll) = _pose(pose, side, view.pitch)
            position = u.MathLibrary.transform_location(frame, u.Vector(*palm))
            wrist = u.Rotator(pitch=pitch, yaw=yaw, roll=roll)
            rotation = u.MathLibrary.compose_rotators(wrist, view)
            actor.set_actor_location_and_rotation(position, rotation, False, True)
            if not self.visible:
                actor.set_actor_hidden_in_game(False)
        self.visible = True

    def hide(self):
        if self.visible:
            for actor in self.hands.values():
                actor.set_actor_hidden_in_game(True)
            self.visible = False

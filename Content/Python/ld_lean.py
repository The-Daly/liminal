"""A shoulder peek moves the eyes, never the pawn, pickup range or floor test."""
import math

import unreal as u


REACH_CM = 42.
ROLL_DEG = 11.
LEAN_SECONDS = .19


class ShoulderLean:
    def __init__(self, session):
        self.s = session
        self.lens = None
        self.amount = 0.

    def reset(self):
        if self.lens and self.amount:
            self.lens.deactivate()
        self.amount = 0.

    def update(self, dt, blocked):
        s = self.s
        if blocked or s.sprinting or not (s.run.in_office or s.run.active):
            self.reset()
            return
        target = int("E" in s.held) - int("Q" in s.held)
        step = max(0., dt) / LEAN_SECONDS
        delta = target - self.amount
        amount = target if abs(delta) <= step else self.amount + math.copysign(step, delta)
        if not amount:
            self.reset()
            return

        view = s.pc.get_control_rotation()
        side = u.MathLibrary.get_right_vector(u.Rotator(yaw=view.yaw))
        start = s.pawn.get_actor_location()
        offset = side * (REACH_CM * amount) - u.Vector(0, 0, 4 * amount**2)
        # Turning into a jamb must retract the lens immediately.
        hit = u.SystemLibrary.sphere_trace_single_by_profile(
            s.world, start, start + offset, 16., "Pawn", False, [s.pawn],
            u.DrawDebugTrace.NONE, True)
        if hit:
            distance = hit.to_tuple()[3]  # BreakHitResult.Distance, cm to the safe sphere centre
            fraction = max(0., (distance - 1.) / offset.length())
            amount *= fraction
            offset *= fraction
        if not amount:
            self.reset()
            return

        if not self.lens:
            self.lens = s.pawn.call_method("AddComponentByClass", (
                u.CameraComponent.static_class(), False, u.Transform(), False))
            # Editor property writes rebuild dynamically added PIE components.
            self.lens.set_constraint_aspect_ratio(False)
            self.lens.set_post_process_blend_weight(0.)
        # Use the same Hor+ projection and zoom as the normal pawn view.
        camera = s.combat.camera
        self.lens.set_field_of_view(camera.get_editor_property("default_fov"))
        self.lens.set_aspect_ratio(camera.get_editor_property("default_aspect_ratio"))
        rotation = u.Rotator(yaw=view.yaw, pitch=view.pitch, roll=ROLL_DEG * amount)
        self.lens.set_world_location_and_rotation(start + offset, rotation, False, True)
        if not self.amount:
            self.lens.activate()
        self.amount = amount

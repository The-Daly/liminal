"""Short, view-centered interactions. Geometry is in metres; Unreal traces use cm."""
import math

import unreal as u

from interaction_sight import entry, nearest


class Sight:
    def __init__(self, session):
        self.session = session
        camera = session.combat.camera
        self.origin = camera.get_camera_location()
        self.direction = u.MathLibrary.get_forward_vector(camera.get_camera_rotation())
        v = self.origin
        self.eye = v.x/100, v.y/100, v.z/100
        d = self.direction
        self.forward = d.x, d.y, d.z

    def clear(self, distance):
        if not math.isfinite(distance):
            return False
        # Stop just before the target's own collision surface.
        end = self.origin + self.direction * max(0., distance*100 - 2.)
        s = self.session
        return not u.SystemLibrary.line_trace_single(
            s.world, self.origin, end, u.TraceTypeQuery.TRACE_TYPE_QUERY1,
            False, [s.pawn], u.DrawDebugTrace.NONE, True)

    def station(self, candidates, cabinet):
        place, distance = nearest(self.eye, self.forward, candidates, cabinet)
        if place and self.clear(distance):
            return place

    def prop(self, actor, padding=.04):
        origin, half = actor.get_actor_bounds(False)
        center = origin.x/100, origin.y/100, origin.z/100
        extent = half.x/100+padding, half.y/100+padding, half.z/100+padding
        return self.clear(entry(self.eye, self.forward, center, extent))

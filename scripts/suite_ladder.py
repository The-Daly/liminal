"""Reversible, rung-driven first-person motion for the two M.E.G. ladders."""
from dataclasses import dataclass

import meg_plan as hq
from ladder_motion import RUNG_X, RUNG_PITCH, cadence
from threshold_travel import smooth


def blend(a, b, t):
    return a + (b-a)*t


@dataclass
class Climb:
    key: str
    start: tuple  # world x, y, floor height (metres), yaw, pitch
    grip: float = 0.
    progress: float = 0.
    cancel: bool = False

    @property
    def descending(self):
        return self.key != "hq_up"

    @property
    def complete(self):
        return self.grip == 0. if self.cancel else self.progress >= 1.

    def advance(self, dt, drive):
        # Releasing mid-span retraces the path rather than dropping the camera
        # through the edge of a floor or stranding it in the containment cut.
        if self.cancel:
            if self.progress > 0.:
                self.progress = max(0., self.progress - dt*1.35)
            else:
                self.grip = max(0., self.grip - dt/.35)
        elif self.grip < 1.:
            self.grip = min(1., self.grip + dt/.42)
        elif drive:
            direction = -drive if self.descending else drive
            distance = 3.85 if self.key == "hq_shaft" else hq.DECK / .83
            duration = distance / (RUNG_PITCH * cadence(self.descending))
            self.progress = min(1., max(0., self.progress+direction*dt/duration))
            if direction < 0 and self.progress == 0.:
                self.cancel = True

    def pose(self):
        t = self.progress
        if self.key == "hq_shaft":
            center = hq.SITES[self.key][1]
            x, y = center[0], center[1]+RUNG_X
            rise, yaw, pitch = -3.85*t, -90., -52.
        else:
            x = hq.X+hq.LADDER[0]
            height = 1.-t if self.descending else t
            step = smooth((height-.83)/.17)
            y = hq.LADDER[1]-RUNG_X + (RUNG_X+.90)*step
            rise = hq.DECK * min(1., height/.83)
            yaw = 90.
            pitch = -46. if self.descending else 38.-51.*step
        heading = self.start[3]
        yaw = heading + (yaw-heading+180.)%360.-180.
        return tuple(blend(src,dst,smooth(self.grip))
                     for src,dst in zip(self.start,(x,y,rise,yaw,pitch)))

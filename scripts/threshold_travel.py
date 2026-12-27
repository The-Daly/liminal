"""A single camera path for each Level 0 crossing. Positions in metres, speeds in cm/s."""
import math
from dataclasses import dataclass, field

import threshold as floor

WALK = 250.
SPRINT = 550.
FALL_TIME = 1.35
CLIMB_TIME = 2.75
_MOUNT = .18
_FADE_IN, _BLACK, _REVEAL, _CLEAR = .52, .60, .72, .80
# Leave the 35 cm pawn overlapping the low-prop collision rails at the apex.
JUMP_HEIGHT = .40
JUMP_TIME = .58


def jump_height(seconds):
    """Height in metres since take-off, independent of frame rate."""
    t = min(1., max(0., seconds / JUMP_TIME))
    return 4 * JUMP_HEIGHT * t * (1. - t)


def smooth(t):
    v = min(1.,max(0.,t))
    return v*v*(3-2*v)


def ladder_target(layer,x,y,yaw,pitch):
    # Ray against the plane of the rungs. Both faces are usable.
    vx,vy = math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
    for a,b in floor.ladders(layer):
        if math.hypot(x-a,y-b)>2. or abs(vx)<.20:
            continue
        distance = (a-x)/vx
        height = 1.58+distance*math.tan(math.radians(pitch))
        if distance>0 and abs(y+distance*vy-b)<.49 and .03<height<2.77:
            return a,b


@dataclass
class Travel:
    x: float
    y: float
    a: float
    b: float
    start: int
    yaw: float
    pitch: float
    climb: bool
    progress: float = 0.
    cancel: bool = False
    _direction: int = field(default=1, init=False, repr=False)

    @property
    def visible(self):
        # Change the liner, ladder and office state only under full black.
        if self.climb:
            return self.start-int(self.progress>=.65)
        return self.start+int(self.progress>=.64)

    def _climb_progress(self, dt, drive):
        t = self.progress
        if dt <= 0:
            return t
        if self.cancel:
            return max(0., t-1.4*dt)
        delta = dt/CLIMB_TIME
        if drive:
            self._direction = 1 if drive > 0 else -1
            t = min(1., max(0., t+self._direction*delta))
            # Reversing equal frame counts can leave a rounding error at a stop.
            if drive > 0 and math.isclose(t, 1.):
                return 1.
            if drive < 0 and (t <= _MOUNT or math.isclose(t, _MOUNT)):
                self.cancel = True  # Step off instead of auto-mounting again.
        elif t < _MOUNT:
            t = min(_MOUNT, t+delta)
        elif _FADE_IN < t < _CLEAR:
            # Coast only to the next visible hold, including in reverse.
            t = min(_CLEAR, max(_FADE_IN, t+self._direction*delta))
        return t

    def advance(self,dt,drive=0):
        """Seconds and signed ladder input (-1 down, 0 rest, +1 up). Falls ignore input."""
        if self.climb:
            self.progress = self._climb_progress(dt, drive)
            t = self.progress
            side = 1 if self.x>=self.a else -1
            grip = smooth(t/_MOUNT)
            step = smooth((t-_CLEAR)/(1.-_CLEAR))
            x = self.x+(self.a+.48*side-self.x)*grip-1.38*side*step
            y = self.y+(self.b-self.y)*grip
            # Three 30 cm rungs below the hatch, two above. Vary lift speed
            # by rung without drifting on pause or bouncing on reversal.
            lower = smooth((t-_MOUNT)/(_BLACK-_MOUNT))
            upper = smooth((t-_REVEAL)/(.88-_REVEAL))
            rungs = 3*lower+2*upper
            lift = .30*rungs-.012*math.sin(math.tau*rungs)
            crossing = smooth((t-_BLACK)/(_REVEAL-_BLACK))
            depth = self.start-(lift+(floor.DEPTH-1.50)*crossing)/floor.DEPTH
            fade = (smooth((t-_FADE_IN)/(_BLACK-_FADE_IN)) *
                    (1.-smooth((t-_REVEAL)/(_CLEAR-_REVEAL))))
            pitch = self.pitch+(62.-self.pitch)*grip*(1.-smooth((t-_REVEAL)/(1.-_REVEAL)))
            return x,y,depth,pitch,fade,t>=1 or (self.cancel and t==0)

        self.progress = min(1.,self.progress+dt/FALL_TIME)
        t = self.progress
        drift = smooth(t/.22)
        # Never expose the volume between decks. Keep looking up at the same
        # aperture on arrival; the player gets control of the view immediately.
        fade = smooth((t-.42)/.17)*(1.-smooth((t-.76)/.21))
        pitch = self.pitch+(81.-self.pitch)*smooth(t/.47)
        return (self.x+(self.a-self.x)*drift, self.y+(self.b-self.y)*drift,
                self.start+smooth(t), pitch, fade, t>=1)

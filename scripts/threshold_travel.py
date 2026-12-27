"""A single camera path for each Level 0 crossing. Positions in metres, speeds in cm/s."""
import math
from dataclasses import dataclass

import threshold as floor

WALK = 250.
SPRINT = 550.
FALL_TIME = 1.35
CLIMB_TIME = 2.75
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

    @property
    def visible(self):
        # Change the liner, ladder and office state only under full black.
        if self.climb:
            return self.start-int(self.progress>=.65)
        return self.start+int(self.progress>=.64)

    def advance(self,dt,held):
        if self.climb:
            self.cancel |= not held
            self.progress = min(1.,max(0.,self.progress+dt*(-1.4 if self.cancel else 1./CLIMB_TIME)))
            t = self.progress
            side = 1 if self.x>=self.a else -1
            grip = smooth(t/.18)
            step = smooth((t-.80)/.20)
            x = self.x+(self.a+.48*side-self.x)*grip-1.38*side*step
            y = self.y+(self.b-self.y)*grip
            depth = self.start-smooth((t-.15)/.69)
            fade = smooth((t-.26)/.12)*(1.-smooth((t-.78)/.15))
            pitch = self.pitch+(62.-self.pitch)*grip*(1.-step)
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

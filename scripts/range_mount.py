"""Temporary center-lane training controls. No inventory or save references."""
from dataclasses import dataclass
from armory_catalog import STUDIES
from expedition_range import FIRING_LINE

EXHIBITS = tuple(key for key, entry in STUDIES.items() if entry.family == "Mounted")
RELOAD = 2.2
CAPACITY = 12

# Height of the visible aperture above the model origin, in Unreal cm.
# Uncalibrated exhibits keep the unobstructed over-the-top view.
SIGHT_HEIGHT = {"m60d": 9.04}

# Palm contact on the left panel of each centered Blender study (UE cm).
PALMS = {
    "nsv": (-27,-8,0), "m2hb": (-44,-9,2), "kpvt": (-50,-9,1),
    "m240": (-23,-7,1), "m242": (-63,-16,4), "pkmt": (-31,-7,1),
    "m60d": (-25,-7,0),
}


def reload_track(key, t):
    """Hand off the shared case below the frame between removal and insertion."""
    def ease(start, end):
        v = min(1., max(0.,(t-start)/(end-start)))
        return v*v*(3-2*v)

    dip = ease(0,.18)*(1-ease(.82,1))
    grasp = ease(.01,.18)*(1-ease(.81,.99))
    carry = ease(.21,.41)*(1-ease(.48,.72))
    pull = ease(.18,.27)*(1-ease(.66,.78))
    x,y,z = PALMS[key]
    case = (x-6*carry, y+2-13*pull, z-1+9*pull-74*carry)
    palm = (case[0]-3,case[1]-10-14*(1-grasp),case[2]-56*(1-grasp))
    return dip,grasp,1-pull,palm,case


def at_mount(x, y, yaw, pitch):
    dx, dy = x-FIRING_LINE[0], y-FIRING_LINE[1]
    return (-1.25 <= dx <= .25 and abs(dy) <= .65
            and abs((yaw+180)%360-180) < 24 and abs((pitch+180)%360-180) < 18)


@dataclass
class RangeMount:
    key: str
    loaded: int = 0
    remaining: float = 0.
    cooldown: float = 0.

    def tick(self, dt):
        self.cooldown = max(0.,self.cooldown-dt)
        if self.remaining:
            self.remaining = max(0.,self.remaining-dt)
            if not self.remaining:
                self.loaded = CAPACITY

    def reload(self):
        if self.remaining or self.loaded == CAPACITY:
            return False
        self.remaining = RELOAD
        return True

    def shoot(self):
        if self.remaining or self.cooldown or not self.loaded:
            return False
        self.loaded -= 1
        self.cooldown = .25
        return True

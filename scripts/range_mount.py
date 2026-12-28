"""Temporary center-lane training controls. No inventory or save references."""
from dataclasses import dataclass
from armory_catalog import STUDIES
from expedition_range import FIRING_LINE

EXHIBITS = tuple(key for key, entry in STUDIES.items() if entry.family == "Mounted")
RELOAD = 1.4
CAPACITY = 12

# Palm contact on the left panel of each centered Blender study (UE cm).
PALMS = {
    "nsv": (-27,-8,0), "m2hb": (-44,-9,2), "kpvt": (-50,-9,1),
    "m240": (-23,-7,1), "m242": (-63,-16,4), "pkmt": (-31,-7,1),
    "m60d": (-25,-7,0),
}


def reload_track(key, t):
    """Lower first, reach, press against the side, then retract before settling."""
    def ease(start, end):
        v = min(1., max(0.,(t-start)/(end-start)))
        return v*v*(3-2*v)

    dip = ease(0,.23)*(1-ease(.75,1))
    reach = ease(.08,.46)*(1-ease(.64,.94))
    press = ease(.42,.54)*(1-ease(.58,.7))
    x,y,z = PALMS[key]
    palm = (x-12*(1-reach), y-21*(1-reach)-3*(1-press), z-64*(1-reach))
    return dip,reach,press,palm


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

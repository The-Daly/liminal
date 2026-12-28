"""Temporary center-lane training controls. No inventory or save references."""
from dataclasses import dataclass
from armory_catalog import STUDIES
from expedition_range import FIRING_LINE

EXHIBITS = tuple(key for key, entry in STUDIES.items() if entry.family == "Mounted")
RELOAD = 1.4
CAPACITY = 12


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

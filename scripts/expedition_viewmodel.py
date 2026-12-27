"""Presentation tuning and trace patterns for the expedition's field weapons."""
from dataclasses import dataclass
from math import cos, sin, tau
from armory_catalog import PORTABLE

WEAPON_KEYS = {"One": "weapon_survey_rifle", "Two": "weapon_pipe_shotgun",
               "Three": "weapon_sawed_off", "Four": "weapon_service_pistol"}


@dataclass(frozen=True)
class Handling:
    cycle: float
    pitch: float
    aim_speed: float
    spread: float = 0.


# Game timing in seconds, playback pitch, ADS multiplier and spread at unit depth.
HANDLING = {
    "weapon_service_pistol": Handling(.10, 1., 1.),
    "weapon_survey_rifle": Handling(.16, .86, .78),
    "weapon_pipe_shotgun": Handling(.65, .67, .70, .035),
    "weapon_sawed_off": Handling(.39, .74, .96, .060),
}
_CLASS_FEEL = {
    "Field": HANDLING["weapon_survey_rifle"],
    "Compact": Handling(.15, .94, .89),
    "Marksman": Handling(.25, .81, .72),
    "Long": Handling(.52, .72, .64),
    "Support": Handling(.18, .77, .56),
}
HANDLING.update({key: _CLASS_FEEL[entry.family] for key, entry in PORTABLE.items()})


def pattern(weapon, aim):
    """Centre ray and one symmetric ring per shell; no extra ammunition rolls."""
    yield 0., 0.
    ring = weapon.pellets - 1
    radius = HANDLING[weapon.item_id].spread * (1. - .30*aim)
    for i in range(ring):
        angle = tau*(i+.5)/ring
        yield radius*cos(angle), radius*sin(angle)

MUZZLE = (.605, .143, -.088)
SIGHT = (.5535, .143, -.043)
ADS_SECONDS = .24


def aim_fraction(current, held, dt):
    """Travel between point firing and the authored sight picture."""
    step = max(0,dt) / ADS_SECONDS
    return min(1,current+step) if held else max(0,current-step)

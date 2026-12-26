"""Flicker Stalker, in meters from the center of flicker_corridor."""

import json
from math import hypot
from pathlib import Path


# Center-based boxes facing -X: stilt legs, hunched shoulders, a slit of light
# under the brow and long, uneven arms ending in forward hooks.
PARTS = [
    (-.17, -.17, .055, .37, .13, .11, "ink"),
    ( .05,  .17, .055, .35, .13, .11, "ink"),
    (-.07, -.17, .68, .14, .11, 1.20, "ink"),
    ( .12,  .17, .68, .14, .11, 1.20, "ink"),
    ( .03, 0, 1.30, .31, .47, .22, "ink"),
    ( .08, 0, 1.67, .23, .29, .61, "metal"),
    (-.02, 0, 1.99, .42, .81, .26, "ink"),
    (-.16, 0, 2.15, .20, .18, .27, "metal"),
    (-.29, 0, 2.30, .33, .29, .30, "ink"),
    (-.46, 0, 2.28, .025, .23, .035, "glow"),
    (-.11, -.40, 1.18, .15, .13, 1.61, "ink"),
    ( .05,  .40, 1.26, .15, .13, 1.45, "ink"),
    (-.26, -.40, .40, .39, .12, .09, "bone"),
    (-.08,  .40, .56, .34, .12, .09, "bone"),
]

# LDFlickerStalker.h distances and speeds converted from centimeters.
_PATROL_SPEED = 1.8
_CHASE_SPEED = 4.2
_DETECT = 12.0
_LOSE = 18.0
_REACH = 1.6
_WINDUP = 1.25
_PATROL_END = 18.0
_FLICKER_PERIOD = 6.0
_FLICKER_DURATION = 1.5
_SANITY = Path(__file__).resolve().parents[1] / "data/seed/sanity.seed.json"
_LOW_SANITY = next(
    rule["low_sanity_threshold"]
    for rule in json.loads(_SANITY.read_text(encoding="utf-8"))
    if rule["sanity_rule_id"] == "sanity_level1_service_halls_v0"
)


class Stalker:
    def __init__(self):
        self.x = self.y = 0.0
        self.warning = ""
        self.flicker = False
        self._phase = 0.0
        self._waypoint = -_PATROL_END
        self._chasing = False
        self._windup = None

    def _move(self, x, y, step):
        # Both endpoints are inside the corridor; never overshoot either one.
        dx, dy = x - self.x, y - self.y
        distance = hypot(dx, dy)
        if distance <= step:
            self.x, self.y = x, y
            return True
        self.x += dx * (step / distance)
        self.y += dy * (step / distance)
        return False

    def tick(self, dt: float, player_x: float, player_y: float, sanity: float) -> bool:
        """Advance by seconds. Only the instant a warned strike lands returns True."""
        if dt <= 0:
            return False

        self._phase = (self._phase + dt) % _FLICKER_PERIOD
        self.flicker = self._phase >= _FLICKER_PERIOD - _FLICKER_DURATION
        distance = hypot(player_x - self.x, player_y - self.y)
        inside = abs(player_x) <= 24 and abs(player_y) <= 8
        radius = _LOSE if self._chasing or self.flicker else _DETECT
        self.warning = ""

        if not inside or distance > radius:
            if self._chasing:
                self._waypoint = 0.0
            self._chasing = False
            self._windup = None
            if self._move(self._waypoint, 0.0, _PATROL_SPEED * dt):
                self._waypoint = -_PATROL_END if self._waypoint >= 0 else _PATROL_END
            if distance <= _LOSE + 2:
                self.warning = "Flicker Stalker nearby"
            elif sanity <= _LOW_SANITY and self.flicker and distance <= 26:
                self.warning = "A shape in the lights?"
            return False

        self._chasing = True
        if distance > _REACH:
            self._windup = None
            self.warning = "Stalker chasing you!"
            self._move(player_x, player_y, _CHASE_SPEED * dt)
            return False

        # Show the warning for at least one rendered tick, even after a hitch.
        # Zero latches the strike until the player leaves reach.
        if self._windup == 0:
            return False
        self.warning = "Stalker striking! Move!"
        if self._windup is None:
            self._windup = _WINDUP
            return False
        self._windup = max(0.0, self._windup - dt)
        return self._windup == 0

"""Range-only Patrol mannequin. Supply local meters, -X forward, +Y left, Z up.

Each Dummy owns its fixture health. It is not a target adapter for crew or
players and has no access to roster, inventory, session or save state.
"""

from character_health import MAX_HP, ZONE_TO_POOL, Health
from character_lab import HARD, resolve


_VEST = frozenset({"soft_front", "soft_back", "soft_l", "soft_r"})
_LOADOUTS = (
    ("Hard + soft + helmet", _VEST | {"front", "back", "side_l", "side_r", "helmet"}),
    ("Soft vest", _VEST),
    ("Bare", frozenset()),
)
_GEAR = {
    "front": "front plate",
    "back": "back plate",
    "side_l": "left plate",
    "side_r": "right plate",
    "helmet": "helmet",
    "soft_front": "soft front panel",
    "soft_back": "soft back panel",
    "soft_l": "soft left panel",
    "soft_r": "soft right panel",
}


def _name(key):
    if key.endswith(("_l", "_r")):
        side = "Left" if key.endswith("_l") else "Right"
        return f"{side} {key[:-2]}"
    return key.replace("_", " ").capitalize()


class Dummy:
    """One calibration station. Reset advances the kit and refills all pools."""

    def __init__(self):
        self._index = 0
        self.health = Health()

    @property
    def label(self) -> str:
        return _LOADOUTS[self._index][0]

    @property
    def equipped(self) -> frozenset[str]:
        return _LOADOUTS[self._index][1]

    def reset(self) -> str:
        """Cycle hard to soft to bare to hard; return the new HUD label."""
        self._index = (self._index + 1) % len(_LOADOUTS)
        self.health = Health()
        return self.label

    def _state(self, pool):
        if pool in self.health.blacked:
            return "blacked out"
        if not self.health.hp[pool]:
            return "depleted"
        states = []
        if pool in self.health.fractured:
            states.append("fractured")
        if pool in self.health.bleeding:
            states.append("bleeding")
        return ", ".join(states) or "stable"

    def strike(self, start_xyz, end_xyz) -> str:
        """Return HUD feedback, or an empty string for no body contact."""
        # The lab's zero-budget comparison stops at the first pool. The only
        # recipient here is this station's own non-character test fixture.
        contacts = resolve(self.health, start_xyz, end_xyz, self.equipped,
                           points=20, budget=0, friendly=False, squad=False)
        if not contacts:
            return ""
        hit = contacts[0]
        pool = ZONE_TO_POOL[hit.zone]
        layer = hit.layers[0] if hit.layers else None
        if layer in HARD:
            outcome = f"{_GEAR[layer]} stopped the hit"
        else:
            # A depleted pool can lose zero HP without armor stopping the hit.
            outcome = f"{_GEAR.get(layer, 'uncovered')}, {hit.lost:g} HP lost"
        target = _name(pool) + " " if pool != hit.zone else ""
        remaining = f"{self.health.hp[pool]:g}/{MAX_HP[pool]:g} HP"
        return f"{_name(hit.zone)}: {outcome}. {target}{remaining}, {self._state(pool)}."

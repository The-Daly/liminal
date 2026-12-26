"""Character lab only: fictional post-armor damage units, not live combat rules."""

from math import isfinite


MAX_HP = {
    "head": 40.0,
    "thorax": 100.0,
    "stomach": 80.0,
    "arm_l": 60.0,
    "arm_r": 60.0,
    "leg_l": 70.0,
    "leg_r": 70.0,
}

# Detail zones identify a surface, not additional reservoirs of HP.
ZONE_TO_POOL = {
    **{pool: pool for pool in MAX_HP},
    "crown": "head",
    "nape": "head",
    "ears": "head",
    "eyes": "head",
    "jaws": "head",
    "throat": "thorax",
    "neck": "thorax",
    "upper_back": "thorax",
    "armpit_l": "thorax",
    "armpit_r": "thorax",
    "shoulder_l": "arm_l",
    "shoulder_r": "arm_r",
    "lower_back": "stomach",
    "groin": "stomach",
    "buttocks": "stomach",
}

ARMS = ("arm_l", "arm_r")
LEGS = ("leg_l", "leg_r")
LIMBS = ARMS + LEGS
BLEED_THRESHOLD = 0.75
FRACTURE_THRESHOLD = 0.50


class Health:
    """Seven independent pools. Statuses are snapshots; there is no implicit clock."""

    def __init__(self):
        self.hp = MAX_HP.copy()

    def apply(self, zone: str, damage: float, *, friendly: bool, squad: bool) -> float:
        """Return HP lost. A hit never spills into another pool or bypasses team safety."""
        if not isinstance(friendly, bool) or not isinstance(squad, bool):
            raise ValueError("Team flags must be booleans")
        if friendly or squad:
            return 0.0
        if not isinstance(zone, str) or zone not in ZONE_TO_POOL:
            raise ValueError(f"Unknown hit zone: {zone!r}")
        if type(damage) not in (int, float) or damage < 0 or not isfinite(damage):
            raise ValueError("Damage must be a finite non-negative number")

        pool = ZONE_TO_POOL[zone]
        before = self.hp[pool]
        self.hp[pool] = max(0.0, before - damage)
        return before - self.hp[pool]

    @property
    def bleeding(self) -> frozenset[str]:
        return frozenset(p for p in MAX_HP if self.hp[p] <= MAX_HP[p] * BLEED_THRESHOLD)

    @property
    def fractured(self) -> frozenset[str]:
        return frozenset(p for p in LIMBS if self.hp[p] <= MAX_HP[p] * FRACTURE_THRESHOLD)

    @property
    def blacked(self) -> frozenset[str]:
        return frozenset(p for p in LIMBS if self.hp[p] == 0)

    def _penalty(self, limbs: tuple[str, str]) -> float:
        # A blacked limb replaces its fracture cost rather than adding to it.
        blacked, fractured = self.blacked, self.fractured
        return sum(0.35 if p in blacked else 0.15 if p in fractured else 0.0 for p in limbs)

    @property
    def handling_penalty(self) -> float:
        """Fraction of handling lost to arm injuries."""
        return self._penalty(ARMS)

    @property
    def movement_penalty(self) -> float:
        """Fraction of movement lost to leg injuries."""
        return self._penalty(LEGS)

"""Player-only consequences of a warned Stalker contact in the Service Halls."""

from math import cos, isfinite, radians, sin

from character_health import MAX_HP, Health
from character_lab import resolve


VEST = "armor_scrap_padded_vest"
_PANELS = frozenset(("soft_front", "soft_back"))
_HEIGHT = 1.28
_POINTS = 52


def _label(zone: str) -> str:
    if zone.endswith(("_l", "_r")):
        side = "Left" if zone.endswith("_l") else "Right"
        return f"{side} {zone[:-2]}"
    return zone.replace("_", " ").capitalize()


class Injuries:
    """Create one per deployment. The caller owns warnings, rearming and hard loss."""

    def __init__(self):
        self.health = Health()

    @property
    def fatal(self) -> bool:
        return self.health.hp["thorax"] <= 0 or self.health.hp["head"] <= 0

    def summary(self, vest: bool) -> str:
        """Short HUD readout. A blacked limb supersedes its fracture label."""
        health = self.health
        parts = [
            f"Thorax HP {health.hp['thorax']:g}/{MAX_HP['thorax']:g}",
            "Padded vest" if vest else "No vest",
        ]
        bleeding = len(health.bleeding)
        if bleeding:
            parts.append(f"Bleeding x{bleeding}")
        blacked = health.blacked
        for limb in sorted(health.fractured):
            parts.append(f"{_label(limb)} {'blacked' if limb in blacked else 'fractured'}")
        if self.fatal:
            parts.append("Fatal")
        return " | ".join(parts)

    def strike(self, relative_degrees: float, vest: bool) -> str:
        """Consume one hostile Stalker contact, never a player or crew attack."""
        if self.fatal:
            return "Already down."
        if not isfinite(relative_degrees):
            raise ValueError("Stalker bearing must be finite")

        # Patrol local -X is forward, +Y is wearer left. End inside the thorax
        # from every bearing, never crossing into the far-side panel or arm.
        angle = radians(relative_degrees % 360)
        start = (-0.5 * cos(angle), -0.5 * sin(angle), _HEIGHT)
        end = (0.0, 0.0, _HEIGHT)
        # One fixture token crosses a soft panel (39 HP) OR continues past
        # the near arm (26 thorax HP), even when that arm is already blacked.
        contacts = resolve(self.health, start, end, _PANELS if vest else set(),
                           points=_POINTS, budget=1, friendly=False, squad=False)
        armor = "Vest gap" if vest else "No vest"
        wounds = []
        for contact in contacts:
            if contact.layers:
                armor = "Vest " + contact.layers[0].removeprefix("soft_")
            effect = f"-{contact.lost:g} HP" if contact.lost else "blacked"
            wounds.append(f"{_label(contact.zone)} {effect}")
        message = f"Stalker: {', '.join(wounds)} | {armor}"
        return message + " | Fatal" if self.fatal else message

"""Optional Service Halls dens. Local metres, seconds and +X-forward UE yaw."""

from dataclasses import dataclass
from math import atan2, degrees, hypot, isfinite


KINDS = ("Hound", "Clump", "Duller", "Smiler", "Weaver", "Mimic")
_LEASH = 3.45
_DANGER = 4.8
_RECOVERY = 2.5
_STAGGER = 2.0
_GAZE_DEGREES = 32.
_ECHO_SECONDS = .65
_SEAM_WIDTH = 1.35  # Distance from the partition on either side of local X=0.
_LURE_RADIUS = 2.8


@dataclass(frozen=True)
class _Behavior:
    alert: float
    speed: float
    reach: float
    windup: float
    tell: str
    strike: str


_BEHAVIOR = {
    "Hound": _Behavior(9, 3.8, 1.5, 1.25, "Hound growling: face it and back away",
                       "Hound pouncing! Look straight at it"),
    "Clump": _Behavior(10, 4.5, 1.6, 1.35, "Clump: many footsteps. Move quietly",
                       "Clump rushing! Stop making noise"),
    "Duller": _Behavior(8, 2.8, 1.65, 1.4, "Duller scraping: avoid the partition",
                        "Duller reaching! Step away from the wall"),
    "Smiler": _Behavior(9, 3.1, 1.55, 1.25, "Smiler: teeth in the dark. Light off",
                        "Smiler closing! Switch off your light"),
    "Weaver": _Behavior(7.5, 0, 2.1, 1.6, "Weaver above: skirt the hanging web",
                        "Web dropping! Get out from under it"),
    "Mimic": _Behavior(9.5, 2.2, 1.4, 1.5, "Mimic: 'Help! Help!' Keep your distance",
                       "Mimic lunging! Back away from the call"),
}


class Encounter:
    def __init__(self, kind: str):
        if kind not in KINDS:
            raise ValueError(f"Unknown encounter: {kind}")
        self.kind = kind
        self._spec = _BEHAVIOR[kind]
        self.z = 3.9 if kind == "Weaver" else 0.
        self.x = self.y = self.yaw = 0.
        self.phase = "idle"
        self.warning = ""
        self._remaining = 0.
        self._echo = 0.
        self._sound = (0., 0.)

    def _move(self, x, y, step):
        # Both endpoints are inside the leash, so the whole step stays inside.
        scale = _LEASH / max(_LEASH, hypot(x, y))
        dx, dy = x * scale - self.x, y * scale - self.y
        distance = hypot(dx, dy)
        if distance <= step:
            self.x, self.y = x * scale, y * scale
        else:
            self.x += step * dx / distance
            self.y += step * dy / distance

    def _pause(self, phase, duration, warning):
        self.phase = phase
        self._remaining = duration
        self.warning = warning
        self._echo = 0.

    def hit(self) -> str:
        """Interrupt, never kill. Repeated hits cannot extend a stagger."""
        if self.phase not in ("stagger", "cooldown"):
            self._pause("stagger", _STAGGER, f"{self.kind} staggered! Move away")
        return self.warning

    def _response(self, dt, px, py, yaw, light_on, noisy, radius):
        """Return the current approach and target. None means no strike allowed."""
        if self.kind == "Hound":
            # Creature yaw points at the player; the reverse is the player's gaze.
            if abs((yaw - self.yaw) % 360 - 180) <= _GAZE_DEGREES:
                return "cowed", None
            return "chase", (px, py)
        if self.kind == "Clump":
            if noisy:
                self._sound = (px, py)
                self._echo = _ECHO_SECONDS
                return "rush", self._sound
            self._echo = max(0., self._echo - dt)
            if self._echo:
                self._move(*self._sound, self._spec.speed * dt)
                return "investigate", None
            return "listen", None
        if self.kind == "Duller":
            # The Duller slides along the partition, never across the open aisle.
            if abs(px) > _SEAM_WIDTH:
                return "hide", None
            return "scrape", (0., py)
        if self.kind == "Smiler":
            return ("stalk", (px, py)) if light_on else ("watch", None)
        if self.kind == "Weaver":
            return "hang", (0., 0.)
        if radius > _LURE_RADIUS:
            return "lure", None
        return "lunge", (px, py)

    def tick(self, dt: float, px: float, py: float, yaw: float,
             light_on: bool, noisy: bool) -> bool:
        """Emit one contact per uninterrupted warning; the caller owns damage."""
        if dt <= 0 or not all(map(isfinite, (dt, px, py, yaw))):
            return False
        radius = hypot(px, py)
        spec = self._spec
        if radius > spec.alert:
            self._pause("idle", 0., "")
            self._move(0., 0., 3. * dt)
            self.yaw = 0. if not (self.x or self.y) else degrees(atan2(-self.y, -self.x))
            return False
        if self.phase in ("stagger", "cooldown"):
            self._move(0., 0., 3. * dt)
            self._remaining -= dt
            if self._remaining <= 1e-9:
                self._pause("idle", 0., "")
            return False

        dx, dy = px - self.x, py - self.y
        if dx or dy:
            self.yaw = degrees(atan2(dy, dx))
        approach, target = self._response(dt, px, py, yaw, light_on, noisy, radius)
        self.warning = spec.tell
        if target is None or radius > _DANGER or hypot(dx, dy) > spec.reach:
            self.phase = approach
            self._remaining = 0.
            if target is not None:
                self._move(*target, spec.speed * dt)
            elif approach != "investigate":
                self._move(0., 0., spec.speed * dt)
            return False

        # Never spend the first warning frame's dt, even on a long frame hitch.
        self.warning = spec.strike
        if self.phase != "windup":
            self._pause("windup", spec.windup, spec.strike)
            return False
        self._remaining -= dt
        if self._remaining > 1e-9:
            return False
        self._pause("cooldown", _RECOVERY, f"{self.kind} recovering! Get clear")
        return True

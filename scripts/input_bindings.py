"""Translate one PIE input sample into logical held keys and action triggers."""
import json
from math import isfinite
from pathlib import Path
from string import ascii_uppercase


DOUBLE_CLICK_SECONDS = .20  # Config/DefaultInput.ini: DoubleClickTime
_MAX_BYTES = 32 * 1024
# Include these in the PIE adapter's key dictionary before taking tuple(KEYS).
MENU_KEYS = ("Escape", "RightMouseButton", "R", "Enter", "W", "S",
             "Up", "Down", "Left", "Right")
_RESERVED = {"Escape", "F9", "F10"}
_MOVEMENT = frozenset("WASD")
_MODES = {"Press", "Release", "Continuous", "Double-click"}
_DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()
_KEYS = {
    *ascii_uppercase, *_DIGITS, *("NumPad" + digit for digit in _DIGITS),
    *(f"F{i}" for i in range(1, 9)), "F12",
    "Left", "Right", "Up", "Down", "Home", "End", "PageUp", "PageDown",
    "Insert", "Delete", "BackSpace", "Enter", "Tab", "SpaceBar", "CapsLock",
    "Comma", "Period", "LeftBracket", "RightBracket",
    "LeftShift", "RightShift", "LeftControl", "RightControl", "LeftAlt", "RightAlt",
    "LeftMouseButton", "RightMouseButton", "MiddleMouseButton",
    "ThumbMouseButton", "ThumbMouseButton2",
}


def menu_pressed(pressed: set[str]) -> set[str]:
    """Translate one modal panel's navigation only. Back wins over confirmation."""
    if "Escape" in pressed:
        return {"Escape"}
    aliases = {"W": "Up", "S": "Down"}
    return {aliases.get(name, name) for name in pressed}


def _unique_object(pairs):
    # json.loads normally discards all but the last occurrence of a name.
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate field: {key!r}")
        obj[key] = value
    return obj


def _load(path, defaults):
    with Path(path).open("rb") as stream:
        data = stream.read(_MAX_BYTES + 1)
    if len(data) > _MAX_BYTES:
        raise ValueError("Key bindings exceed 32 KiB")
    config = json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique_object)
    if not isinstance(config, dict):
        raise ValueError("Expected an object keyed by logical UE key name")
    for name in config:
        if name in _RESERVED or name in _MOVEMENT or name not in defaults:
            raise ValueError(f"Unknown or reserved action: {name!r}")

    # Check the final assignment (including unchanged defaults), allowing swaps.
    bindings = {}
    for name in defaults:
        value = config.get(name, name)
        if isinstance(value, str):
            physical, mode = value, "Press"
        elif isinstance(value, dict) and value.keys() <= {"key", "mode"}:
            physical, mode = value.get("key"), value.get("mode", "Press")
        else:
            raise ValueError(f"{name}: expected a key name or a key/mode object")
        if not isinstance(physical, str) or not isinstance(mode, str) or mode not in _MODES:
            raise ValueError(f"{name}: invalid key or trigger mode")
        if name in config:
            if physical in _RESERVED or physical not in _KEYS:
                raise ValueError(f"{name}: unsupported or reserved key {physical!r}")
            if physical in _MOVEMENT:
                raise ValueError(f"{name}: {physical} is used by native movement")
        if physical in bindings:
            raise ValueError(f"{physical} conflicts: {bindings[physical][0]} and {name}")
        bindings[physical] = name, mode
    return bindings


class InputBindings:
    """Read once. Invalid files leave the entire default mapping intact."""

    def __init__(self, path, defaults):
        self.error = ""
        self._bindings = {name: (name, "Press") for name in defaults}
        if path is not None:
            try:
                self._bindings = _load(path, defaults)
            except FileNotFoundError:
                pass
            except (OSError, ValueError, RecursionError) as exc:
                self.error = f"Using default keys: {exc}"
        # Add direct pack access only after resolving custom assignments. Tab
        # bound to I (or any other action) keeps its original name and trigger.
        self._pack_keys = set()
        if "I" in defaults and "Tab" not in defaults and "Tab" not in self._bindings:
            self._bindings["Tab"] = ("Tab", "Press")
            self._pack_keys = {key for key, (action, mode) in self._bindings.items()
                               if action in ("Tab", "I") and mode == "Press"}
        self.keys = tuple(self._bindings)
        self._down = set()
        self._physical_down = set()
        self.physical_presses = set()
        self._pending = {}

    def keycaps(self):
        short = {"LeftMouseButton": "M1", "RightMouseButton": "M2", "MiddleMouseButton": "M3",
                 "ThumbMouseButton": "M4", "ThumbMouseButton2": "M5", "BackSpace": "BK",
                 "LeftShift": "LS", "RightShift": "RS", "LeftControl": "LC", "RightControl": "RC"}
        return {action: short.get(key, key) for key, (action, _) in self._bindings.items()}

    def update(self, raw_held: set[str], dt: float) -> tuple[set[str], set[str]]:
        """Take a physical snapshot and elapsed seconds. Only triggers depend on mode."""
        # Transaction screens need one physical edge, even with continuous fire.
        self.physical_presses = raw_held - self._physical_down
        self._physical_down = raw_held.copy()
        down = self._bindings.keys() & raw_held
        held = {self._bindings[key][0] for key in down}
        pressed = set()
        for key, elapsed in tuple(self._pending.items()):
            elapsed += dt
            if not isfinite(dt) or dt < 0 or elapsed > DOUBLE_CLICK_SECONDS + 1e-9:
                del self._pending[key]
            else:
                self._pending[key] = elapsed

        for key in down | self._down:
            name, mode = self._bindings[key]
            if key not in down:
                if mode == "Release":
                    pressed.add(name)
            elif mode == "Continuous":
                pressed.add(name)
            elif key not in self._down:
                if mode == "Press":
                    pressed.add(name)
                elif mode == "Double-click":
                    if key in self._pending:
                        del self._pending[key]
                        pressed.add(name)
                    else:
                        self._pending[key] = 0.
        # Keep held names distinct for UI routing and drills. Two overlapping
        # press shortcuts toggle once; direct pack wins a simultaneous press.
        if len(self._pack_keys) == 2:
            if not self._pack_keys.isdisjoint(self._down):
                pressed.difference_update(("I", "Tab"))
            elif "Tab" in pressed:
                pressed.discard("I")
        self._down = down
        return held, pressed

import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from input_bindings import InputBindings, MENU_KEYS, menu_pressed


DEFAULTS = (
    "E", "Q", "N", "I", "J", "K", "F", "T", "L", "C", "P",
    "Z", "U", "LeftMouseButton", "V", "O", "G", "H", "B",
    "LeftShift", "RightShift", "M", "X", "SpaceBar", "F9", "F10", *MENU_KEYS,
)


def load(data, defaults=DEFAULTS):
    if not isinstance(data, bytes):
        data = json.dumps(data).encode()
    with patch.object(Path, "open", return_value=io.BytesIO(data)):
        return InputBindings("bindings.json", defaults)


class InputBindingsTests(unittest.TestCase):
    def test_trade_click_is_a_physical_edge_not_continuous_fire(self):
        bindings = load({"LeftMouseButton": {"key": "Y", "mode": "Continuous"}})
        self.assertFalse(bindings.error)
        for _ in range(2):
            self.assertIn("LeftMouseButton", bindings.update({"Y"}, .01)[1])
            self.assertNotIn("LeftMouseButton", bindings.physical_presses)
        bindings.update({"LeftMouseButton"}, .01)
        self.assertEqual(bindings.physical_presses, {"LeftMouseButton"})
        bindings.update({"LeftMouseButton"}, .01)
        self.assertFalse(bindings.physical_presses)

    def test_prompt_keycaps_use_the_physical_button(self):
        caps = load({"E": "ThumbMouseButton", "C": "Y", "I": "Tab"}).keycaps()
        self.assertEqual((caps["E"], caps["C"], caps["I"]), ("M4", "Y", "Tab"))

    def test_missing_file_preserves_live_controls_and_edges(self):
        with patch.object(Path, "open", side_effect=FileNotFoundError):
            bindings = InputBindings("missing.json", DEFAULTS)
        self.assertFalse(bindings.error)
        self.assertEqual(bindings.keys, (*DEFAULTS, "Tab"))
        raw = set(DEFAULTS)
        held, pressed = bindings.update(raw, .01)
        self.assertEqual((held, pressed), (raw, raw))
        held.clear()
        pressed.clear()
        self.assertEqual(bindings.update(raw, .01), (set(DEFAULTS), set()))
        raw.clear()
        self.assertEqual(bindings.update(raw, .01), (set(), set()))
        self.assertEqual(bindings.update({"E", "MouseX"}, .01), ({"E"}, {"E"}))

    def test_tab_is_an_independent_direct_pack_action(self):
        for bindings in (InputBindings(None, DEFAULTS), load({}), load({"F": "Y"})):
            self.assertEqual(bindings.keys.count("Tab"), 1)
            self.assertEqual(bindings.keycaps()["I"], "I")
            self.assertEqual(bindings.keycaps()["Tab"], "Tab")
            raw = {"Tab"}
            self.assertEqual(bindings.update(raw, .01), ({"Tab"}, {"Tab"}))
            self.assertEqual(raw, {"Tab"})
            self.assertEqual(bindings.update(raw, .01), ({"Tab"}, set()))
            self.assertEqual(bindings.update(set(), .01), (set(), set()))
            self.assertEqual(bindings.update({"I"}, .01), ({"I"}, {"I"}))

    def test_inventory_aliases_share_one_edge_until_both_released(self):
        for first in ({"I"}, {"Tab"}, {"Tab", "I"}):
            bindings = load({})
            self.assertEqual(bindings.update(first, .01), (first, {"Tab"} if "Tab" in first else {"I"}))
            for keys in ({"Tab", "I"}, {"Tab"}, {"I"}, {"I", "Tab"}):
                self.assertEqual(bindings.update(keys, .01), (keys, set()))
            self.assertEqual(bindings.update(set(), .01), (set(), set()))
            self.assertEqual(bindings.update({"Tab"}, .01), ({"Tab"}, {"Tab"}))

    def test_explicit_tab_or_inventory_bindings_take_priority(self):
        for config, action in (({"I": "Tab"}, "I"), ({"Enter": "Tab"}, "Enter")):
            bindings = load(config)
            self.assertFalse(bindings.error)
            self.assertEqual(bindings.keys.count("Tab"), 1)
            self.assertEqual(bindings.update({"Tab"}, .01), ({action}, {action}))
            self.assertEqual(bindings.keycaps()[action], "Tab")
            self.assertNotIn("Tab", bindings.keycaps())
        for config in ({"I": "Y"}, {"I": {"key": "I", "mode": "Release"}},
                       {"I": "U", "U": "I"}):
            bindings = load(config)
            self.assertEqual(bindings.update({"Tab"}, .01), ({"Tab"}, {"Tab"}))
        separate = load({}, (*DEFAULTS, "Tab"))
        both = {"I", "Tab"}
        self.assertEqual(separate.update(both, .01), (both, both))
        moved = load({"Tab": "Y"}, (*DEFAULTS, "Tab"))
        self.assertNotIn("Tab", moved.keys)
        self.assertEqual(moved.update({"Y"}, .01), ({"Tab"}, {"Tab"}))

    def test_spacebar_is_remappable_and_conflicts_still_fail_atomically(self):
        bindings = load({"SpaceBar": "F", "F": "SpaceBar"})
        self.assertFalse(bindings.error)
        self.assertEqual(bindings.update({"SpaceBar"}, .01), ({"F"}, {"F"}))
        self.assertEqual(bindings.update({"F"}, .01), ({"SpaceBar"}, {"SpaceBar"}))
        bindings = load({"SpaceBar": "Tab"})
        self.assertFalse(bindings.error)
        self.assertEqual(bindings.update({"Tab"}, .01), ({"SpaceBar"}, {"SpaceBar"}))
        self.assertNotIn("Tab", bindings.keycaps())
        bad = load({"I": "SpaceBar"})
        self.assertIn("conflicts", bad.error)
        both = {"SpaceBar", "Tab"}
        self.assertEqual(bad.update(both, .01), (both, both))

    def test_documented_example_and_held_semantics(self):
        doc = (ROOT / "docs/technical/INPUT_BINDINGS.md").read_text(encoding="utf-8")
        example = doc.split("```json")[1].split("```")[0]
        bindings = load(example.encode())
        self.assertFalse(bindings.error)
        self.assertNotIn("F", bindings.keys)
        self.assertIn("ThumbMouseButton", bindings.keys)
        raw = {"ThumbMouseButton", "Tab", "MiddleMouseButton", "Down", "Y", "LeftShift"}
        held = {"F", "I", "Z", "Down", "U", "LeftShift"}
        self.assertEqual(bindings.update(raw, .01), (held, held - {"I", "U"}))
        self.assertEqual(bindings.update(raw, .04), (held, {"Down"}))
        self.assertEqual(bindings.update(set(), .04), (set(), {"I"}))
        self.assertEqual(bindings.update({"Y"}, .04), ({"U"}, {"U"}))
        self.assertEqual(bindings.update(set(), .04), (set(), set()))

    def test_complete_swap_and_reserved_passthrough(self):
        bindings = load({"E": "LeftMouseButton", "LeftMouseButton": "E"})
        self.assertFalse(bindings.error)
        raw = {"LeftMouseButton", "F9", "F10"}
        logical = {"E", "F9", "F10"}
        self.assertEqual(bindings.update(raw, .01), (logical, logical))
        self.assertEqual(bindings.update(raw, .01), (logical, set()))
        self.assertEqual(bindings.update({"E"}, .01),
                         ({"LeftMouseButton"}, {"LeftMouseButton"}))

    def test_escape_is_fixed_and_cancels_before_any_menu_action(self):
        for override in ({"Escape": "Tab"}, {"Escape": "Escape"}, {"R": "Escape"},
                         {"Escape": {"key": "Escape", "mode": "Continuous"}}):
            self.assertTrue(load(override).error)
        bindings = load({"I": "Tab"})
        self.assertFalse(bindings.error)
        raw = {"Escape", "Enter", "R", "LeftMouseButton", "W", "LeftShift"}
        held, pressed = bindings.update(raw, .01)
        self.assertEqual(held, raw)
        self.assertEqual(menu_pressed(pressed), {"Escape"})
        self.assertEqual(pressed, raw)
        self.assertEqual(bindings.update(raw, .01), (raw, set()))
        self.assertEqual(bindings.update(set(), .01), (set(), set()))
        self.assertEqual(bindings.update({"Escape"}, .01), ({"Escape"}, {"Escape"}))

    def test_menu_navigation_does_not_change_field_controls(self):
        bindings = load({})
        self.assertTrue({"Escape", "RightMouseButton", "R", "Enter", "W", "S",
                         "Up", "Down", "Left", "Right"}.issubset(bindings.keys))
        for key in MENU_KEYS:
            held, pressed = bindings.update({key}, .01)
            expected = {"W": "Up", "S": "Down"}.get(key, key)
            self.assertEqual(menu_pressed(pressed), {expected})
            self.assertEqual((held, pressed), ({key}, {key}))
            self.assertEqual(bindings.update({key}, .01), ({key}, set()))
            bindings.update(set(), .01)
        self.assertEqual(menu_pressed({"W", "Up", "Left"}), {"Up", "Left"})
        for override in ({"W": "X"}, {"W": "S", "S": "W"}, {"W": "Tab", "R": "W"}):
            self.assertTrue(load(override).error)

    def test_rebound_pack_actions_still_use_logical_names(self):
        bindings = load({"R": "Y", "RightMouseButton": "ThumbMouseButton",
                         "Enter": "Tab", "Left": "J", "J": "Left"})
        self.assertFalse(bindings.error)
        held, pressed = bindings.update({"Y", "ThumbMouseButton", "Tab", "J", "S"}, .01)
        self.assertEqual(menu_pressed(pressed), {"R", "RightMouseButton", "Enter", "Left", "Down"})
        self.assertEqual(held, {"R", "RightMouseButton", "Enter", "Left", "S"})

    def test_double_click_is_per_key_timed_and_non_overlapping(self):
        bindings = load({k: {"key": k, "mode": "Double-click"} for k in ("E", "I")})
        tick = bindings.update
        self.assertEqual(tick({"E"}, .01), ({"E"}, set()))
        self.assertEqual(tick({"E"}, .05)[1], set())
        self.assertEqual(tick({"I"}, .05)[1], set())
        self.assertEqual(tick({"E"}, .10)[1], {"E"})
        self.assertEqual(tick({"I"}, .04)[1], {"I"})
        self.assertEqual(tick({"E"}, .01)[1], set())
        tick(set(), .201)
        self.assertEqual(tick({"E"}, .01)[1], set())
        tick(set(), .01)
        self.assertEqual(tick({"E"}, .01)[1], {"E"})

    def test_invalid_file_rejects_every_override(self):
        for bad in (
            b'{', b'\xff', b' ' * 32769, [], None, {"Crouch": "X"},
            b'{"E":"X","E":"Tab"}', b'{"E":{"key":"X","key":"Y"}}',
            {"I": "Tab", "E": "I", "Q": "Tab"}, {"I": "E"}, {"E": "W"},
            {"E": {"mode": "Release"}}, {"E": {"key": [], "mode": "Press"}},
            {"E": {"key": "Tab", "mode": {}}}, {"E": {"key": "Tab", "mode": "Toggle"}},
            {"E": {"key": "Tab", "repeat": True}}, {"E": "NotAKey"}, {"E": 9},
            {"E": "F9"}, {"E": "F10"}, {"F9": "Tab"}, {"F10": "Tab"},
            {"F9": "F10", "F10": "F9"}, {"F9": {"key": "F9", "mode": "Release"}},
        ):
            with self.subTest(config=str(bad)[:60]):
                bindings = load(bad)
                self.assertTrue(bindings.error)
                self.assertEqual(bindings.keys, (*DEFAULTS, "Tab"))
                self.assertEqual(bindings.update({"I", "Tab"}, .1), ({"I", "Tab"}, {"Tab"}))

    def test_unreadable_file_and_settings_not_in_defaults(self):
        with patch.object(Path, "open", side_effect=PermissionError):
            bindings = InputBindings("unreadable.json", ("E",))
        self.assertTrue(bindings.error)
        self.assertEqual(bindings.keys, ("E",))
        for key in ("Escape", "F9", "F10"):
            self.assertTrue(load({"E": key}, ("E",)).error)


if __name__ == "__main__":
    unittest.main()

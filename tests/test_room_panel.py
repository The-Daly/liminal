import sys
import unittest
from pathlib import Path
from textwrap import wrap
from types import SimpleNamespace
from unittest.mock import Mock, call

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from room_catalog import CATALOG
from room_model import COOKER, STORAGE, Home
from room_panel import RoomPanel


class RoomPanelTests(unittest.TestCase):
    def setUp(self):
        self.home = Home()
        self.run = SimpleNamespace(home=self.home, pouch={}, finds=[],
                                   craft=Mock(side_effect=self.home.craft))
        self.panel = RoomPanel(self.run)

    def press(self, key):
        return self.panel.handle({key})

    def check_display(self):
        header, title, labels, details, prompt = self.panel.display()
        self.assertLessEqual(len(labels), 7)
        self.assertEqual(sum(s.startswith(">  ") for s in labels), int(bool(labels)))
        self.assertEqual(len(details), 5)
        # The HUD wraps only the description. Other slots must fit one line.
        for s in (header, title, prompt):
            self.assertLessEqual(len(s), 80, s)
        for s in [*labels, *details[:3], details[4]]:
            self.assertLessEqual(len(s), 38, s)
            self.assertNotIn("\n", s)
        self.assertLessEqual(len(wrap(details[3], 34)), 3)
        return details

    def test_workbench_transactions_read_back_live_home(self):
        self.assertEqual(self.panel.mode, "room")
        self.assertIsNone(self.panel.layout)
        header, title, labels, details, prompt = self.panel.display()
        self.assertIn("WORKBENCH", title)
        self.assertIn("Scrap 6", header)
        self.assertTrue(labels[0].startswith(">  Storage"))
        self.assertIn("2 scrap, 1 cloth", labels[0])
        self.assertIn(STORAGE[1], details[2])
        self.assertIn("+4 slots", details[2])
        for binding in ("Left", "Right", "Up", "Down", "J/K", "[E]", "[C]"):
            self.assertIn(binding, prompt)
        for key in ("storage", "cooker", "cook", "eat", "refine"):
            self.assertTrue(self.press("E"))
            self.run.craft.assert_called_with(key)
            current = self.check_display()
            if key == "storage":
                self.assertEqual(current[0], STORAGE[1])
                self.assertIn("Scrap 4", self.panel.display()[0])
            if key == "cooker":
                self.assertEqual(current[0], COOKER[1])
            if key == "cook":
                self.assertIn("Meals 2", self.panel.display()[0])
            self.press("Down")
        self.assertEqual(self.panel.index, 0)
        self.assertEqual(self.home.meals, 1)
        self.assertEqual(self.home.stock["wire"], 2)

    def test_unbanked_items_do_not_fund_recipes_or_enter_collection(self):
        self.home.stock["scrap"] = 0
        self.run.pouch = {"scrap": 8}
        self.run.finds = [next(k for k,v in CATALOG.items() if v.kind == "print")]
        before = self.home.to_dict()
        self.assertIn("Unbanked: 8 scrap, 1 find", self.check_display()[3])
        self.assertIn("Need", self.press("E"))
        self.press("Left")
        self.assertIn("COLLECTION", self.panel.display()[1])
        self.assertFalse(self.panel.display()[2])
        for key in ("Up", "Down", "E", "J", "K", "C"):
            self.assertEqual(self.press(key), "")
        self.assertEqual(self.home.to_dict(), before)
        self.assertEqual(self.run.craft.call_args_list, [call("storage")])

    def test_pages_wrap_and_clamp_to_last_short_page(self):
        self.panel.handle({"Right", "E"})
        self.assertIn("BEDDING", self.panel.display()[1])
        self.press("Down")
        self.press("K")
        self.assertEqual(self.panel.index, 8)
        self.assertTrue(self.panel.display()[2][1].startswith(">  "))
        self.press("J")
        self.assertEqual(self.panel.index, 1)
        self.press("J")
        self.assertEqual(self.panel.index, len(self.panel.rows())-1)
        self.assertTrue(self.panel.display()[2][-1].startswith(">  "))
        self.press("Down")
        self.assertEqual(self.panel.index, 0)
        self.press("Up")
        self.press("K")
        self.assertEqual(self.panel.index, 0)
        self.press("Down")
        self.press("Right")
        self.assertEqual(self.panel.index, 0)
        self.run.craft.assert_not_called()

    def test_make_equip_replace_and_remove_from_collection(self):
        self.home.stock["cloth"] = 25
        self.press("Right")
        first, second = self.panel.rows()[:2]
        self.assertIn("3 cloth", self.check_display()[4])
        self.press("E")
        self.assertIn("In use", self.panel.display()[2][0])
        self.press("Down")
        self.assertIn(CATALOG[first].label, self.check_display()[3])
        self.press("E")
        remaining = self.home.stock.copy()
        self.press("Left")
        self.press("Left")
        self.assertEqual(self.panel.rows(), (first, second))
        self.assertIn("Place", self.check_display()[4])
        self.press("E")
        self.assertEqual(self.home.equipped["bedding"], first)
        self.assertIn("Remove", self.check_display()[4])
        self.press("E")
        self.assertNotIn("bedding", self.home.equipped)
        self.assertEqual(self.home.stock, remaining)
        self.assertEqual(self.home.owned, {first, second})

    def test_print_discovery_and_run_failure(self):
        self.press("Right")
        self.press("Right")
        key = self.panel.rows()[0]
        self.assertIn("Find", self.check_display()[4])
        self.run.finds.append(key)
        self.assertIn("pouch", self.check_display()[3])
        self.home.claim({}, self.run.finds)
        self.run.finds.clear()
        self.assertIn("Place", self.check_display()[4])
        self.run.craft.side_effect = None
        self.run.craft.return_value = "Save failed."
        self.assertEqual(self.press("E"), "Save failed.")
        self.run.craft.assert_called_once_with(key)
        self.assertFalse(self.home.equipped)

    def test_entire_catalog_and_collection_fit_the_hud(self):
        seen = set()
        for kind in ("bedding","print","lamp","lights","coat","sweater","hat","curio"):
            self.press("Right")
            self.assertIn(f"[ {kind.upper()} ]", self.panel.display()[1])
            for key in self.panel.rows():
                self.assertEqual(CATALOG[key].kind, kind)
                self.assertEqual(self.check_display()[0], CATALOG[key].label)
                seen.add(key)
                self.press("Down")
        self.assertEqual(seen, set(CATALOG))
        self.home.owned.update(seen)
        self.press("Right")
        self.assertEqual(set(self.panel.rows()), seen)
        for key in self.panel.rows():
            self.assertEqual(self.check_display()[0], CATALOG[key].label)
            self.press("Down")
        self.press("Right")
        self.assertIn("[ WORKBENCH ]", self.panel.display()[1])
        self.run.craft.assert_not_called()

    def test_upgrade_caps_and_blocked_actions(self):
        self.run.pouch = dict.fromkeys(self.home.stock, 25)
        self.home.stock.update(self.run.pouch)
        for tier in range(len(STORAGE)):
            self.home.storage_tier = self.home.cooker_tier = tier
            for key in self.panel.rows():
                self.assertIn(self.home.recipe(key).partition(" / ")[0], self.check_display())
                self.press("Down")
        self.assertIn("fully upgraded", self.check_display()[2])
        self.press("Up")
        self.assertIn("full", self.check_display()[2])
        self.press("Up")
        self.assertIn("Cook a meal", self.check_display()[2])


if __name__ == "__main__":
    unittest.main()

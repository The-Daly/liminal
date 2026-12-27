"""Bottle transactions in real faction profiles, independent of world input."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_run import EMPTY_BOTTLE, SCRAP, WATER, ExpeditionRun
from pack_layout import PackLayout


class RefillTests(unittest.TestCase):
    def profile(self, team="meg"):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return ExpeditionRun(Path(directory.name) / f"{team}.json")

    def assert_bottles(self, run, full, empty):
        pack = run._inventory.carried
        self.assertEqual((pack.quantity(WATER), pack.quantity(EMPTY_BOTTLE)), (full, empty))

    def assert_unchanged(self, run, action, reason):
        before = run.pack, run.sanity, run._path.read_bytes()
        self.assertIn(reason, action())
        self.assertEqual((run.pack, run.sanity, run._path.read_bytes()), before)

    def test_office_drink_then_hub_refill_persists_for_each_faction(self):
        for team in ("meg", "bntg", "clippers"):
            with self.subTest(team=team):
                run = self.profile(team)
                self.assert_unchanged(run, lambda: run.refill("hub"), "empty bottle")
                run.in_office = True
                run.search_office(1, "zero-1-0")
                run.office_tick(300, 1)
                before = run.sanity
                self.assertIn("Drank", run.office_drink())
                self.assertGreater(run.sanity, before)
                self.assert_bottles(run, 0, 1)
                self.assert_unchanged(run, lambda: run.refill("hub"), "Visit")

                hub = ExpeditionRun(run._path)
                self.assert_bottles(hub, 0, 1)
                self.assert_unchanged(hub, lambda: hub.refill("office"), "Visit")
                self.assertIn("Refilled", hub.refill("hub"))
                self.assert_bottles(hub, 1, 0)
                self.assert_unchanged(hub, lambda: hub.refill("hub"), "empty bottle")
                restored = ExpeditionRun(run._path)
                self.assertEqual(restored.team, team)
                self.assertEqual(restored.pack, hub.pack)
                self.assertTrue(restored.office_searched("zero-1-0"))
                self.assert_bottles(restored, 1, 0)

    def test_one_swap_merges_then_next_starts_a_new_stack(self):
        run = self.profile()
        limit = run._registry.item(WATER)["max_stack"]
        run._inventory.carried.add_item(run._registry, WATER, limit-1)
        run._inventory.carried.add_item(run._registry, EMPTY_BOTTLE, 2)
        run._sanity.current = 42
        self.assertEqual(run._swap_bottle(EMPTY_BOTTLE, WATER), "")
        self.assert_bottles(run, limit, 1)
        self.assertEqual(len(run._inventory.carried.stacks), 2)
        self.assertIn("Refilled", run.refill("hub"))
        self.assertEqual(run.sanity, 42)
        restored = ExpeditionRun(run._path)
        self.assert_bottles(restored, limit+1, 0)
        self.assertCountEqual([s.quantity for s in restored._inventory.carried.stacks], [limit, 1])
        self.assertFalse(restored.recovery)

    def test_split_requires_another_two_cell_footprint_not_a_pocket(self):
        run = self.profile()
        pack = run._inventory.carried
        capacity = PackLayout.COLUMNS * pack.pack_rows // 2
        limit = run._registry.item(EMPTY_BOTTLE)["max_stack"]
        pack.add_item(run._registry, EMPTY_BOTTLE, capacity * limit)
        run._save()
        self.assertLess(len(pack.stacks), pack.max_slots)
        self.assertLess(pack.total_weight(run._registry) + run._registry.item(WATER)["weight"],
                        pack.max_weight)
        self.assert_unchanged(run, lambda: run.refill("hub"), "Bottle unchanged")
        pack.remove_item(EMPTY_BOTTLE, limit)
        self.assertIn("Refilled", run.refill("hub"))
        self.assert_bottles(ExpeditionRun(run._path), 1, (capacity-1)*limit-1)

    def test_overweight_refill_keeps_empty_and_other_cargo(self):
        run = self.profile()
        pack = run._inventory.carried
        pack.add_item(run._registry, EMPTY_BOTTLE)
        remaining = pack.max_weight - pack.total_weight(run._registry)
        scrap = int(remaining / run._registry.item(SCRAP)["weight"])
        pack.add_item(run._registry, SCRAP, scrap)
        run._save()
        self.assert_unchanged(run, lambda: run.refill("hub"), "Bottle unchanged")
        pack.remove_item(SCRAP)
        self.assertIn("Refilled", run.refill("hub"))
        restored = ExpeditionRun(run._path)
        self.assert_bottles(restored, 1, 0)
        self.assertEqual(restored._inventory.carried.quantity(SCRAP), scrap-1)

    def test_failed_atomic_save_rolls_back_both_directions_and_sanity(self):
        run = self.profile()
        run._inventory.carried.add_item(run._registry, WATER)
        run._sanity.current = 40
        run._save()
        for action, success, counts in ((run.office_drink, "Drank", (0, 1)),
                                         (lambda: run.refill("hub"), "Refilled", (1, 0))):
            with self.subTest(action=success):
                with patch.object(Path, "replace", side_effect=OSError("write failed")):
                    self.assert_unchanged(run, action, "Could not save")
                self.assertIn(success, action())
                self.assert_bottles(ExpeditionRun(run._path), *counts)
        self.assertEqual(run.sanity, 40 + run._sanity.almond_water_restore)

    def test_field_bottle_requires_successful_extraction(self):
        for exit_kind in ("stable", "hidden", "death"):
            with self.subTest(exit=exit_kind):
                run = self.profile()
                run.deploy()
                run.loot("arrival")
                run.tick(300)
                saved = run._path.read_bytes()
                self.assertIn("Drank", run.drink())
                self.assert_bottles(run, 0, 1)
                self.assertEqual(run._path.read_bytes(), saved)
                self.assert_unchanged(run, lambda: run.refill("hub"), "Visit")
                if exit_kind == "death":
                    run.die()
                    self.assert_bottles(ExpeditionRun(run._path), 0, 0)
                    continue
                self.assertIn("Extracted", run.extract(hidden=exit_kind == "hidden"))
                hub = ExpeditionRun(run._path)
                self.assert_bottles(hub, 0, 1)
                self.assertIn("Refilled", hub.refill("hub"))
                self.assert_bottles(ExpeditionRun(run._path), 1, 0)


if __name__ == "__main__":
    unittest.main()

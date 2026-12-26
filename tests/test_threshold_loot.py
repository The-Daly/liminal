import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_locker import contents, transfer
from expedition_run import BATTERY, SCRAP, TICKET, WATER, ExpeditionRun


class ThresholdLootTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"
        self.run = ExpeditionRun(self.path)

    def test_increasing_guarantees_and_deposit_before_first_deploy(self):
        expected = (
            {TICKET: 2, WATER: 1},
            {TICKET: 4, WATER: 1, BATTERY: 1},
            {TICKET: 7, WATER: 1, BATTERY: 2, SCRAP: 2},
        )
        for layer, items in enumerate(expected, 1):
            run = ExpeditionRun(self.path)
            self.assertTrue(run.search_office(layer, f" desk-{layer} ").startswith("Looted"))
            run = ExpeditionRun(self.path)
            self.assertEqual({key: n for key, _, n in run.pack}, items)
            self.assertIn("already", run.search_office(1, f"desk-{layer}"))
            self.assertEqual(run.deposit(), "Loot deposited.")
            self.assertEqual(run.deposit(), "Nothing to deposit.")
        run = ExpeditionRun(self.path)
        self.assertEqual(run._profile.run_history, [])
        self.assertEqual({key: n for key, _, n in contents(run)},
                         {TICKET: 13, WATER: 3, BATTERY: 3, SCRAP: 2})
        self.assertIn("already", run.search_office(3, "desk-1"))

    def test_capacity_rejection_does_not_pay_or_burn_cache(self):
        pack = self.run._inventory.carried
        slots, weight = pack.max_slots, pack.max_weight
        saved = self.path.read_bytes()
        for pack.max_slots, pack.max_weight in ((2, weight), (slots, .3)):
            self.assertIn("full", self.run.search_office(3, "cabinet"))
            self.assertEqual(self.run.pack, [])
            self.assertEqual(self.path.read_bytes(), saved)
        pack.max_slots, pack.max_weight = slots, weight
        self.assertTrue(self.run.search_office(3, "cabinet").startswith("Looted"))

    def test_only_successful_deploy_reopens_caches_and_kit_never_persists(self):
        run = self.run
        run.search_office(1, "arrival")
        pack = run._inventory.carried
        pack.max_slots = len(pack.stacks)
        self.assertIn("Deposit", run.deploy())
        self.assertIn("already", run.search_office(3, "arrival"))
        run = ExpeditionRun(self.path)
        self.assertIn("already", run.search_office(1, "arrival"))
        self.assertTrue(run.deploy().startswith("Deployed"))
        self.assertTrue(run.loot("arrival").startswith("Looted"))
        run.tick(60)
        before = run.pack, run.sanity
        self.assertFalse(run.search_office(1, "other").startswith("Looted"))
        self.assertEqual(run.office_tick(9000, 3), "")
        self.assertFalse(run.office_drink().startswith("Drank"))
        self.assertEqual((run.pack, run.sanity), before)
        self.assertEqual(ExpeditionRun(self.path).pack, [])
        run.extract(False)
        run = ExpeditionRun(self.path)
        self.assertTrue(run.search_office(1, "arrival").startswith("Looted"))
        self.assertEqual({key: n for key, _, n in run.pack}, {TICKET: 9, WATER: 3, SCRAP: 1})

    def test_office_water_and_warning_use_existing_sanity(self):
        run = self.run
        run.search_office(1, "desk")
        self.assertIn("full", run.office_drink())
        for layer, remaining in ((1, 94), (2, 86), (3, 74)):
            self.assertEqual(run.office_tick(60, layer), "")
            self.assertEqual(run.sanity, remaining)
        self.assertIn("Low", run.office_tick(220, 3))
        self.assertEqual(run.office_tick(5, 3), "")
        self.assertTrue(run.office_drink().startswith("Drank"))
        self.assertEqual(run.sanity, 54)
        self.assertEqual(run.office_drink(), "No Almond Water.")
        self.assertEqual(ExpeditionRun(self.path).pack, run.pack)

    def test_office_death_keeps_locker_and_claims_without_faking_field_history(self):
        run = self.run
        run.search_office(3, "drawer")
        self.assertTrue(transfer(run, TICKET, 3, withdraw=False).startswith("Stored"))
        self.assertTrue(run.office_tick(500, 3).startswith("You died"))
        for state in (run, ExpeditionRun(self.path)):
            self.assertFalse(state.active)
            self.assertEqual(state.sanity, 100)
            self.assertEqual(state.pack, [])
            self.assertEqual(contents(state), [(TICKET, "Old Movie Ticket", 3)])
            self.assertIn("already", state.search_office(3, "drawer"))
            self.assertEqual(state._profile.run_history, [])

    def test_invalid_inputs_do_not_mutate_inactive_state(self):
        run = self.run
        saved = self.path.read_bytes()
        for layer in (0, 4, True, 1.0, "1", None, []):
            self.assertFalse(run.search_office(layer, "desk").startswith("Looted"))
            self.assertEqual(run.office_tick(120, layer), "")
        for key in ("", "   ", None, 2, []):
            self.assertFalse(run.search_office(2, key).startswith("Looted"))
        for seconds in (0, -1, float("nan"), float("inf"), True, None):
            self.assertEqual(run.office_tick(seconds, 2), "")
        self.assertEqual((run.sanity, run.pack), (100, []))
        self.assertEqual(self.path.read_bytes(), saved)

    def test_failed_save_preserves_retry_and_does_not_reset_claims(self):
        run = self.run
        with patch.object(run, "_save", side_effect=OSError("disk full")):
            self.assertFalse(run.search_office(1, "box").startswith("Looted"))
            self.assertEqual(run.pack, [])
        self.assertTrue(run.search_office(1, "box").startswith("Looted"))
        run.office_tick(60, 1)
        before = run.pack, run.sanity, self.path.read_bytes()
        with patch.object(run, "_save", side_effect=OSError("disk full")):
            self.assertFalse(run.office_drink().startswith("Drank"))
            self.assertFalse(run.office_tick(9000, 2).startswith("You died"))
            self.assertFalse(run.deploy().startswith("Deployed"))
        self.assertFalse(run.active)
        self.assertEqual((run.pack, run.sanity, self.path.read_bytes()), before)
        self.assertIn("already", run.search_office(1, "box"))


if __name__ == "__main__":
    unittest.main()

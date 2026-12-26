import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_run import BOARD, SCRAP, TICKET, WATER, ExpeditionRun
from inventory_model import InventoryContainer, InventoryError
from item_registry import load_registry
from persistence_model import load_profile, new_local_profile, save_profile


class ExpeditionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "slot" / "safe.json"
        self.registry = load_registry()
        self.run = ExpeditionRun(self.path)

    def profile(self):
        return load_profile(self.registry, self.path)

    def test_cache_and_exit_guards(self):
        run = self.run
        self.assertFalse(run.active)
        self.assertFalse(run.lamp)
        self.assertEqual(self.profile().faction_id, "meg")
        self.assertIsInstance(run.sanity, float)
        self.assertEqual(run.tick(60), "")
        empty = run.status
        for result in (run.loot("arrival"), run.drink(), run.die(), run.extract(False)):
            self.assertIsInstance(result, str)
        self.assertEqual(run.status, empty)
        run.deploy()
        self.assertIn("Ticket", run.extract(hidden=True))
        self.assertTrue(run.active)
        run.loot("arrival")
        loaded = run.status
        self.assertIn("Tickets 5  Scrap 1  Water 1", loaded)
        run.deploy()
        run.loot("arrival")
        run.loot(" ")
        run.drink()  # Full sanity should not waste water.
        run.deposit()
        run.contribute()
        self.assertEqual(run.status, loaded)
        self.assertEqual(ExpeditionRun(self.path).status, empty)
        run.extract(hidden=True)
        self.assertFalse(run.active)
        self.assertEqual(run.status, loaded)
        restored = ExpeditionRun(self.path)
        self.assertEqual(restored.status, loaded)
        restored.deposit()
        restored.deposit()
        profile = self.profile()
        self.assertEqual(profile.personal.quantity(TICKET), 5)
        self.assertEqual(profile.personal.quantity(SCRAP), 1)
        self.assertEqual(profile.personal.quantity(WATER), 1)
        self.assertEqual(len(profile.personal.stacks), 3)
        self.assertEqual(len(profile.run_history), 1)
        self.assertEqual(profile.run_history[0].extraction_id, "extract_level1_hidden_ticket_booth")
        self.assertIn("Storage 7", restored.status)
        other = ExpeditionRun(self.path.with_name("other.json"))
        self.assertEqual(other.status, empty)

    def test_stable_without_ticket_and_hard_loss_after_redeployment(self):
        run = self.run
        run.deploy()
        run.extract(False)
        self.assertFalse(run.active)
        run.deploy()
        run.loot("arrival")
        run.extract(False)
        run.deposit()
        run.contribute()
        safe = run.status
        self.assertIn("Storage 1", safe)
        self.assertIn("T 5/25 S 1/5", safe)
        run.deploy()
        run.loot("arrival")
        run.extract(False)
        run.deploy()  # Undeposited loot is no longer in the safe snapshot.
        self.assertEqual(ExpeditionRun(self.path).status, safe)
        run.loot("arrival")
        run.die()
        run.die()
        run.deposit()
        self.assertEqual(run.status, safe)
        self.assertEqual(ExpeditionRun(self.path).status, safe)
        profile = self.profile()
        self.assertEqual(len(profile.run_history), 4)
        self.assertTrue(profile.run_history[-1].died)
        self.assertEqual(profile.personal.quantity(WATER), 1)
        self.assertEqual(profile.hub_progress.contributions[BOARD][TICKET], 5)

    def test_lamp_persists_and_never_overcharges(self):
        for _ in range(6):
            run = ExpeditionRun(self.path)
            run.deploy()
            run.loot("arrival")
            run.extract(False)
            run.deposit()
            run.contribute()
            run.contribute()
        restored = ExpeditionRun(self.path)
        self.assertTrue(restored.lamp)
        self.assertIn("T 25/25 S 5/5", restored.status)
        profile = self.profile()
        self.assertEqual(profile.personal.quantity(TICKET), 5)
        self.assertEqual(profile.personal.quantity(SCRAP), 1)
        self.assertEqual(profile.personal.quantity(WATER), 6)
        self.assertIn(BOARD, profile.run_history[4].completed_upgrades)

    def test_sanity_warns_on_crossing_and_kills_at_zero(self):
        run = self.run
        run.deploy()
        run.loot("arrival")
        self.assertEqual(run.tick(60), "")
        self.assertEqual(run.sanity, 96)
        self.assertIn("Low", run.tick(990))
        self.assertEqual(run.tick(15), "")
        run.drink()
        self.assertEqual(run.sanity, 54)
        self.assertIn("Water 0", run.status)
        run.drink()
        self.assertEqual(run.sanity, 54)
        self.assertIn("Low", run.tick(360))
        self.assertIn("died", run.tick(450))
        self.assertFalse(run.active)
        self.assertEqual(run.tick(60), "")
        self.assertEqual(self.profile().run_history[-1].remaining_sanity, 0)
        run.deploy()
        self.assertEqual(run.sanity, 100)
        self.assertIn("Tickets 0", run.status)

    def test_partial_deposit_leaves_overflow_in_hand(self):
        profile = new_local_profile(self.registry)
        profile.personal.add_item(self.registry, TICKET, 4998)
        save_profile(self.path, profile)
        run = ExpeditionRun(self.path)
        run.deploy()
        run.loot("arrival")
        run.extract(False)
        self.assertIn("Partial", run.deposit())
        self.assertEqual(self.profile().personal.quantity(TICKET), 5000)
        restored = ExpeditionRun(self.path)
        self.assertIn("Tickets 3", restored.status)
        restored.deposit()
        self.assertEqual(restored.status, run.status)
        restored.contribute()
        restored.deposit()
        self.assertEqual(self.profile().personal.quantity(TICKET), 4978)
        self.assertIn("Tickets 0", restored.status)

    def test_frame_ticks_match_seed_boundaries(self):
        self.run.deploy()
        events = []
        for frame in range(1, 1500 * 30 + 1):
            if self.run.tick(1 / 30):
                events.append(frame)
        self.assertEqual(events, [1050 * 30, 1500 * 30])
        self.assertFalse(self.run.active)

    def test_repeated_relics_and_pack_capacity(self):
        relic = "relic_golden_admit_one_ticket"
        run = self.run
        run.deploy()
        with patch("expedition_run.roll_loot", return_value=relic) as roll:
            for i in range(9):
                run.loot(str(i))
            self.assertIn("full", run.loot("arrival"))
            self.assertIn("Tickets 0", run.status)
            run.loot("last")
            self.assertIn("full", run.loot("extra"))
            self.assertIn("full", run.loot("extra"))
            self.assertEqual(roll.call_count, 11)
        run.extract(False)
        restored = ExpeditionRun(self.path)
        restored.deposit()
        self.assertEqual(self.profile().personal.quantity(relic), 10)
        self.assertEqual(ExpeditionRun(self.path).status, restored.status)

    def test_partial_stack_commits_only_if_weight_allows(self):
        pack = InventoryContainer("small", max_slots=1, max_weight=0.5)
        pack.add_item(self.registry, WATER)
        pack.add_item(self.registry, WATER)
        self.assertEqual(pack.quantity(WATER), 2)
        with self.assertRaises(InventoryError):
            pack.add_item(self.registry, WATER)
        self.assertEqual(pack.quantity(WATER), 2)


if __name__ == "__main__":
    unittest.main()

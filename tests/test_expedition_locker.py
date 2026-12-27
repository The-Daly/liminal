import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_locker import contents, transfer
from expedition_run import SCRAP, TICKET, WATER, ExpeditionRun


RELIC = "relic_golden_admit_one_ticket"


class ExpeditionLockerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"
        self.run = ExpeditionRun(self.path)

    def assert_refused(self, item_id, qty=1, *, withdraw=True):
        before = deepcopy(self.run._inventory)
        saved = self.path.read_bytes()
        message = transfer(self.run, item_id, qty, withdraw=withdraw)
        self.assertTrue(message)
        self.assertFalse(message.startswith(("Withdrew", "Stored")), message)
        self.assertEqual(self.run._inventory, before)
        self.assertEqual(self.path.read_bytes(), saved)
        self.assertIs(self.run._inventory.personal, self.run._profile.personal)

    def test_partial_stack_persists_both_ways_and_only_carried_items_die(self):
        run = self.run
        self.assertEqual(contents(run), [])
        run.deploy()
        run.loot("arrival")
        run.extract(hidden=False)
        self.assertTrue(transfer(run, TICKET, 3, withdraw=False).startswith("Stored"))

        run = ExpeditionRun(self.path)
        self.assertEqual(contents(run), [(TICKET, "Old Movie Ticket", 3)])
        self.assertEqual(run._inventory.carried.quantity(TICKET), 2)
        self.assertTrue(transfer(run, TICKET).startswith("Withdrew"))
        run._save()

        run = ExpeditionRun(self.path)
        self.assertEqual(run._inventory.carried.quantity(TICKET), 3)
        self.assertEqual(run._profile.personal.quantity(TICKET), 2)
        run.deploy()
        self.assertEqual(ExpeditionRun(self.path)._inventory.carried.quantity(TICKET), 0)
        run.die()
        restored = ExpeditionRun(self.path)
        self.assertFalse(restored._inventory.carried.stacks)
        self.assertEqual(contents(restored), [(TICKET, "Old Movie Ticket", 2)])

    def test_aggregated_rows_preserve_separate_relics_and_stack_limits(self):
        run = self.run
        locker = run._inventory.personal
        locker.add_item(run._registry, TICKET, 102)
        for _ in range(2):
            locker.add_item(run._registry, RELIC)
        rows = [(TICKET, "Old Movie Ticket", 102), (RELIC, "Golden Admit-One Ticket", 2)]
        self.assertCountEqual(contents(run), rows)
        self.assertEqual(len(locker.stacks), 4)
        self.assertTrue(transfer(run, RELIC, 2).startswith("Withdrew"))
        self.assertTrue(transfer(run, TICKET, 101).startswith("Withdrew"))

        run = ExpeditionRun(self.path)
        self.assertEqual(contents(run), [(TICKET, "Old Movie Ticket", 1)])
        self.assertEqual(len(run._inventory.carried.stacks), 4)
        for item_id, qty in ((RELIC, 2), (TICKET, 101)):
            self.assertTrue(transfer(run, item_id, qty, withdraw=False).startswith("Stored"))
        self.assertCountEqual(contents(ExpeditionRun(self.path)), rows)

    def test_active_run_refuses_both_directions_including_field_kit(self):
        self.run._inventory.personal.add_item(self.run._registry, TICKET)
        self.run.deploy()
        self.run.loot("arrival")
        self.assert_refused(TICKET)
        self.assert_refused(TICKET, withdraw=False)
        self.assert_refused(self.run._kit.item_ids[0], withdraw=False)

    def test_invalid_requests_do_not_mutate_either_balance(self):
        run = self.run
        run._inventory.personal.add_item(run._registry, TICKET, 2)
        run._inventory.carried.add_item(run._registry, TICKET, 2)
        run._save()
        for withdraw in (True, False):
            for qty in (0, -1, 0.5, True, "1", None, 3):
                with self.subTest(qty=qty, withdraw=withdraw):
                    self.assert_refused(TICKET, qty, withdraw=withdraw)
            for item in ("missing", "", None, [], WATER):
                self.assert_refused(item, withdraw=withdraw)
        self.assert_refused(TICKET, withdraw="false")

    def test_partial_class_capacity_keeps_entire_request_in_pack(self):
        run = self.run
        locker = run._inventory.personal
        cap = locker.class_caps["MovieTickets"]
        locker.add_item(run._registry, TICKET, cap - 1)
        run._inventory.carried.add_item(run._registry, TICKET, 2)
        run._save()
        self.assert_refused(TICKET, 2, withdraw=False)
        self.assertTrue(transfer(run, TICKET, withdraw=False).startswith("Stored"))
        self.assert_refused(TICKET, withdraw=False)
        self.assertEqual(ExpeditionRun(self.path)._profile.personal.quantity(TICKET), cap)

    def test_partial_slot_capacity_does_not_duplicate_relics(self):
        run = self.run
        pack = run._inventory.carried
        # Single-cell relics cannot fill the two dedicated gun mounts.
        for _ in range(pack.max_slots - 3):
            pack.add_item(run._registry, RELIC)
        for _ in range(2):
            run._inventory.personal.add_item(run._registry, RELIC)
        run._save()
        self.assert_refused(RELIC, 2)
        self.assertTrue(transfer(run, RELIC).startswith("Withdrew"))
        self.assert_refused(RELIC)
        self.assertEqual(ExpeditionRun(self.path)._inventory.personal.quantity(RELIC), 1)

    def test_weight_refusal_even_when_a_stack_has_room(self):
        run = self.run
        run._inventory.carried.add_item(run._registry, SCRAP, 198)
        run._inventory.personal.add_item(run._registry, WATER, 2)
        run._save()
        self.assert_refused(WATER, 2)
        self.assertTrue(transfer(run, WATER).startswith("Withdrew"))
        self.assert_refused(WATER)
        self.assertEqual(ExpeditionRun(self.path)._inventory.carried.quantity(WATER), 1)

    def test_save_failure_restores_both_containers_before_retry(self):
        run = self.run
        run._inventory.personal.add_item(run._registry, WATER)
        run._save()
        with patch.object(run, "_save", side_effect=OSError("disk full")) as save:
            self.assert_refused(WATER)
            save.assert_called_once_with()
        self.assertTrue(transfer(run, WATER).startswith("Withdrew"))
        restored = ExpeditionRun(self.path)
        self.assertEqual(contents(restored), [])
        self.assertEqual(restored._inventory.carried.quantity(WATER), 1)


if __name__ == "__main__":
    unittest.main()

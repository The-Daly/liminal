import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_run import BATTERY, BOARD, SCRAP, TICKET, TURNSTILE, WATER, ExpeditionRun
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
        run._inventory.carried.max_slots = 12  # Isolate the stack limit from geometry.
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

    def test_turnstile_hud_snapshots_use_seed_order_and_aggregate_stacks(self):
        run = self.run
        offers = self.registry.traders[TURNSTILE]["stock"]
        expected = [
            (row["item_id"], self.registry.item(row["item_id"])["display_name"],
             row["price_tickets"], row["max_quantity"])
            for row in offers
        ]
        self.assertEqual(run.stock, expected)
        run.stock.clear()
        self.assertEqual(run.stock, expected)
        self.assertEqual(run.pack, [])
        run.deploy()
        run._inventory.carried.add_item(self.registry, TICKET, 105)
        run.pack.clear()
        self.assertEqual([row for row in run.pack if row[0] == TICKET],
                         [(TICKET, self.registry.item(TICKET)["display_name"], 105)])
        self.assertTrue(run.buy(WATER, qty=2).startswith("Bought "))
        self.assertIn((WATER, "Almond Water", 25, 3), run.stock)
        run.extract(False)
        restored = ExpeditionRun(self.path)
        self.assertEqual({key: n for key, _, n in restored.pack}, {TICKET: 55, WATER: 2})

    def test_turnstile_only_trades_carried_items_on_active_runs(self):
        run = self.run
        run.deploy()
        run.loot("arrival")
        run.extract(False)
        before = run.pack, run.stock
        self.assertFalse(run.buy("item_chalk_bundle").startswith("Bought "))
        self.assertFalse(run.sell(SCRAP).startswith("Sold "))
        self.assertEqual((run.pack, run.stock), before)
        run.deposit()
        run.deploy()
        before = run.pack, run.stock
        self.assertFalse(run.buy("item_chalk_bundle").startswith("Bought "))
        self.assertFalse(run.sell(SCRAP).startswith("Sold "))
        self.assertEqual((run.pack, run.stock), before)
        run.die()
        self.assertEqual(self.profile().personal.quantity(TICKET), 5)
        self.assertEqual(self.profile().personal.quantity(SCRAP), 1)

    def test_turnstile_sell_rates_and_stock_only_reset_on_new_run(self):
        run = self.run
        initial = run.stock
        run.deploy()
        run.loot("arrival")
        self.assertTrue(run.sell(SCRAP).startswith("Sold "))
        self.assertIn("Tickets 8 ", run.status)
        self.assertTrue(run.buy(BATTERY).startswith("Bought "))
        self.assertIn("Tickets 0 ", run.status)
        self.assertIn("Ticket", run.extract(True))
        self.assertTrue(run.sell(BATTERY).startswith("Sold "))
        self.assertIn("Tickets 8 ", run.status)
        run._inventory.carried.add_item(self.registry, TICKET, 72)
        self.assertFalse(run.buy(BATTERY, 10).startswith("Bought "))
        self.assertTrue(run.buy(BATTERY, 9).startswith("Bought "))
        self.assertTrue(run.sell(BATTERY, 9).startswith("Sold "))
        run.deploy()
        self.assertIn((BATTERY, "Battery Pack", 8, 0), run.stock)
        self.assertFalse(run.buy(BATTERY).startswith("Bought "))
        self.assertIn("Tickets 80 ", run.status)
        run.die()
        self.assertEqual(run.pack, [])
        run.deploy()
        self.assertEqual(run.stock, initial)

    def test_bad_trades_never_change_stock_or_pack(self):
        run = self.run
        run.deploy()
        run.loot("arrival")
        before = run.pack, run.stock
        for qty in (0, -1, True, 0.5, "1", None):
            with self.subTest(qty=qty):
                self.assertTrue(run.buy("item_chalk_bundle", qty))
                self.assertTrue(run.sell(SCRAP, qty))
        for item_id in (TICKET, WATER, "item_flashlight", "tool_meg_entity_scanner",
                        "relic_golden_admit_one_ticket", "unknown"):
            self.assertFalse(run.sell(item_id).startswith("Sold "))
        self.assertFalse(run.sell(SCRAP, 2).startswith("Sold "))
        self.assertFalse(run.buy("unknown").startswith("Bought "))
        self.assertFalse(run.buy(WATER).startswith("Bought "))
        self.assertEqual((run.pack, run.stock), before)

    def test_purchase_is_atomic_for_slot_and_weight_limits(self):
        run = self.run
        run.deploy()
        pack = run._inventory.carried
        pack.add_item(self.registry, TICKET, 10)
        pack.max_slots = len(pack.stacks)
        before = run.pack, run.stock
        run.buy("item_chalk_bundle")
        self.assertEqual((run.pack, run.stock), before)
        pack.max_slots += 1
        pack.max_weight = pack.total_weight(self.registry)
        run.buy(BATTERY)
        self.assertEqual((run.pack, run.stock), before)
        pack.max_slots -= 1
        pack.max_weight = None
        # Spending the last tickets frees a slot for the purchase.
        self.assertTrue(run.buy("item_chalk_bundle", 2).startswith("Bought "))
        self.assertIn("Tickets 0 ", run.status)

    def test_sale_is_atomic_when_payment_needs_another_stack(self):
        run = self.run
        run.deploy()
        pack = run._inventory.carried
        pack.add_item(self.registry, TICKET, 100)
        pack.add_item(self.registry, SCRAP, 2)
        pack.max_slots = len(pack.stacks)
        before = run.pack, run.stock
        self.assertFalse(run.sell(SCRAP).startswith("Sold "))
        self.assertEqual((run.pack, run.stock), before)
        self.assertTrue(run.sell(SCRAP, 2).startswith("Sold "))
        self.assertIn("Tickets 106  Scrap 0", run.status)


if __name__ == "__main__":
    unittest.main()

import random
import sys
import tempfile
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from economy_model import sell_preview
from expedition_locker import transfer
from expedition_panel import Row
from expedition_run import ExpeditionRun, TICKET
from item_registry import load_registry
from loot_model import roll_loot
from pack_layout import FOOTPRINTS, LONG_GUNS, PackLayout
from validate_seed_data import check_references, load_json


PARTS = {
    "attachment_reflex": ("Reflex Sight", 65, 2),
    "attachment_scope": ("Survey Scope", 110, 1),
    "attachment_light": ("Field Light", 40, 3),
    "attachment_hush": ("Hush Suppressor", 90, 1),
    "attachment_drift": ("Drift Dampener", 55, 2),
}


class AttachmentSuppliesTests(unittest.TestCase):
    def test_fittings_are_single_cell_items_not_weapons_or_issue_gear(self):
        registry = load_registry()
        weapons = {row["item_id"] for row in registry.weapons.values()}
        for faction in registry.factions.values():
            self.assertTrue(PARTS.keys().isdisjoint(faction["starting_items"]))
        for key, (name, price, _) in PARTS.items():
            with self.subTest(key=key):
                item = registry.item(key)
                self.assertEqual((item["display_name"], item["category"]), (name, "Attachment"))
                self.assertEqual((item["stackable"], item["max_stack"]), (False, 1))
                self.assertEqual(FOOTPRINTS[key], (1, 1))
                grid = PackLayout()
                grid.sync([Row(key, name, 1), Row(key, name, 1)])
                self.assertEqual((grid.origin(0), grid.origin(1)), (0, 1))
                self.assertEqual(grid.size(0), (1, 1))
                self.assertNotIn(key, LONG_GUNS)
                self.assertNotIn(key, weapons)
                self.assertTrue(item["can_be_lost_on_death"])
                self.assertIsNone(item["faction_restriction"])
                self.assertGreater(item["weight"], 0)
                self.assertTrue(0 < sell_preview(registry, key, 1) < price)

    def test_turnstile_sells_separate_copies_and_only_banked_parts_survive(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "meg.json"
            run = ExpeditionRun(path)
            run.deploy()
            offers = {key: (name, price, count) for key, name, price, count in run.stock}
            for key, expected in PARTS.items():
                self.assertEqual(offers[key], expected)
                _, price, count = expected
                self.assertEqual(run._inventory.carried.quantity(key), 0)
                self.assertIn("Need", run.buy(key))
                run._inventory.carried.add_item(run._registry, TICKET, count * price)
                for _ in range(count):
                    self.assertIn("Bought", run.buy(key))
                self.assertEqual(run._inventory.carried.quantity(TICKET), 0)
                copies = [s.quantity for s in run._inventory.carried.stacks if s.item_id == key]
                self.assertEqual(copies, [1] * count)
                self.assertIn("Not enough stock", run.buy(key))

            run.extract(False)
            for key in PARTS:
                self.assertIn("Stored", transfer(run, key, withdraw=False))
            run = ExpeditionRun(path)
            run.deploy()
            run.die()
            run = ExpeditionRun(path)
            for key in PARTS:
                self.assertEqual(run._inventory.carried.quantity(key), 0)
                self.assertEqual(run._inventory.personal.quantity(key), 1)
                self.assertIn("Withdrew", transfer(run, key))

    def test_multiple_lights_are_separate_and_the_order_is_atomic(self):
        with tempfile.TemporaryDirectory() as folder:
            run = ExpeditionRun(Path(folder) / "meg.json")
            run.deploy()
            key = "attachment_light"
            pack = run._inventory.carried
            pack.add_item(run._registry, TICKET, 81)
            pack.max_slots = len(pack.stacks) + 1
            stock = run.stock
            self.assertIn("full", run.buy(key, 2))
            self.assertEqual(run.stock, stock)
            self.assertEqual(run._inventory.carried.quantity(TICKET), 81)
            self.assertEqual(run._inventory.carried.quantity(key), 0)
            pack.max_slots += 1
            self.assertIn("Bought", run.buy(key, 2))
            self.assertEqual(run._inventory.carried.quantity(TICKET), 1)
            self.assertEqual([s.quantity for s in run._inventory.carried.stacks if s.item_id == key], [1, 1])

    def test_fittings_share_the_personal_weapon_cap_without_losing_overflow(self):
        with tempfile.TemporaryDirectory() as folder:
            run = ExpeditionRun(Path(folder) / "meg.json")
            locker = run._inventory.personal
            cap = locker.class_caps["Weapons"]
            locker.store_with_overflow(run._registry, "weapon_service_pistol", cap - 1)
            for key in PARTS:
                self.assertEqual(locker.cap_key_for_item(run._registry, key), "Weapons")
                run._inventory.carried.add_item(run._registry, key)
            self.assertIn("Stored", transfer(run, "attachment_reflex", withdraw=False))
            self.assertEqual(locker.class_quantity(run._registry, "Weapons"), cap)
            self.assertIn("Locker full", transfer(run, "attachment_scope", withdraw=False))
            self.assertEqual(run._inventory.carried.quantity("attachment_scope"), 1)
            self.assertEqual(locker.quantity("attachment_scope"), 0)

    def test_open_cache_rolls_are_single_claim_and_keep_table_totals(self):
        for site, seed, key, total in (
            ("utility_room_cluster", 46, "attachment_reflex", 41),
            ("utility_room_cluster", 20, "attachment_scope", 41),
            ("fogged_storage_bay", 20, "attachment_light", 43),
            ("utility_room_cluster", 105, "attachment_hush", 41),
            ("fogged_storage_bay", 46, "attachment_drift", 43),
        ):
            with self.subTest(key=key), tempfile.TemporaryDirectory() as folder:
                run = ExpeditionRun(Path(folder) / "meg.json")
                run.deploy()
                table = run._registry.loot_tables[run._zone_tables[site]]
                self.assertAlmostEqual(sum(entry["weight"] for entry in table["entries"]), total)
                with patch("expedition_run.roll_loot", partial(roll_loot, rng=random.Random(seed))):
                    run.loot(site)
                    run.loot(site)
                self.assertEqual(run._inventory.carried.quantity(key), 1)

    def test_validation_rejects_free_or_weapon_classified_parts(self):
        def broken_seed(path):
            rows = load_json(path)
            if path.name == "factions.seed.json":
                rows[0]["starting_items"].append("attachment_scope")
            elif path.name == "traders.seed.json":
                for offer in rows[0]["stock"]:
                    if offer["item_id"] in ("attachment_light", "attachment_hush", "attachment_drift"):
                        offer["price_tickets"] = 0
            elif path.name == "weapons.seed.json":
                rows[0]["item_id"] = "attachment_reflex"
            return rows

        with patch("validate_seed_data.load_json", broken_seed), self.assertRaises(ValueError) as error:
            check_references()
        for key in PARTS:
            self.assertIn(key, str(error.exception))

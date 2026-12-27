import random
import sys
import tempfile
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_run import ExpeditionRun, TICKET
from item_registry import load_registry
from loot_model import is_level1_weapon_armor_sparse, roll_loot
from validate_seed_data import check_references, load_json
from weapon_model import ammo_for_weapon


class WeaponSuppliesTests(unittest.TestCase):
    def test_single_round_ammo_and_capacities(self):
        registry = load_registry()
        for item, kind, size, ammo in (
            ("weapon_service_pistol", "Pistol", 8, "9mm"),
            ("weapon_survey_rifle", "Rifle", 12, "rifle"),
            ("weapon_pipe_shotgun", "Shotgun", 1, "shell"),
            ("weapon_sawed_off", "Shotgun", 2, "shell"),
        ):
            with self.subTest(item=item):
                key = item + "_v0"
                weapon = registry.weapons[key]
                self.assertEqual((weapon["item_id"], weapon["weapon_type"], weapon["magazine_size"]),
                                 (item, kind, size))
                self.assertNotIn("salvage only", registry.item(item)["description"].lower())
                self.assertEqual(weapon["ammo_type_id"], f"ammo_type_{ammo}_crude")
                supply = ammo_for_weapon(registry, key)
                self.assertIn(key, supply["compatible_weapon_ids"])
                self.assertEqual((supply["item_id"], supply["rounds_per_item"]), (f"ammo_{ammo}_crude", 1))
                rounds = registry.item(supply["item_id"])
                self.assertEqual(rounds["category"], "Ammo")
                self.assertTrue(rounds["can_be_lost_on_death"])
                self.assertGreaterEqual(rounds["max_stack"], size)

    def test_validator_rejects_one_sided_compatibility(self):
        def changed_ammo(path):
            rows = load_json(path)
            if path.name == "ammo.seed.json":
                shells = next(row for row in rows if row["item_id"] == "ammo_shell_crude")
                shells["compatible_weapon_ids"] = ["weapon_pipe_shotgun_v0", "weapon_survey_rifle_v0"]
            return rows

        with patch("validate_seed_data.load_json", changed_ammo), self.assertRaises(ValueError) as error:
            check_references()
        self.assertIn("does not list compatible weapon weapon_sawed_off_v0", str(error.exception))
        self.assertIn("lists incompatible weapon weapon_survey_rifle_v0", str(error.exception))

    def test_turnstile_sales_are_paid_finite_and_deployment_only(self):
        with tempfile.TemporaryDirectory() as folder:
            run = ExpeditionRun(Path(folder) / "meg.json")
            self.assertIn("expedition", run.buy("weapon_pipe_shotgun"))
            run.deploy()
            offers = {key: (price, count) for key, _, price, count in run.stock}
            self.assertEqual(len(offers), len(run.stock))
            for item, minimum in (("weapon_pipe_shotgun", 1), ("ammo_rifle_crude", 12), ("ammo_shell_crude", 2)):
                with self.subTest(item=item):
                    price, count = offers[item]
                    self.assertGreater(price, 0)
                    self.assertGreaterEqual(count, minimum)
                    self.assertIn("Need", run.buy(item))
                    run._inventory.carried.add_item(run._registry, TICKET, price * count)
                    self.assertIn("Bought", run.buy(item, count))
                    self.assertEqual(run._inventory.carried.quantity(TICKET), 0)
                    self.assertEqual(run._inventory.carried.quantity(item), count)
                    self.assertIn("Not enough stock", run.buy(item))
            run.extract(False)
            run.deploy()
            self.assertEqual(offers, {key: (price, count) for key, _, price, count in run.stock})

    def test_open_field_containers_roll_long_guns_and_loose_ammo(self):
        self.assertTrue(is_level1_weapon_armor_sparse(load_registry()))
        # Keep the old pistol and rifle rolls. Only the tail of each table changed.
        for site, seed, item in (
            ("utility_room_cluster", 85, "weapon_service_pistol"),
            ("utility_room_cluster", 90, "weapon_survey_rifle"),
            ("utility_room_cluster", 153, "weapon_pipe_shotgun"),
            ("utility_room_cluster", 468, "weapon_sawed_off"),
            ("utility_room_cluster", 2, "ammo_rifle_crude"),
            ("fogged_storage_bay", 2, "ammo_shell_crude"),
        ):
            with self.subTest(item=item), tempfile.TemporaryDirectory() as folder:
                run = ExpeditionRun(Path(folder) / "meg.json")
                run.deploy()
                with patch("expedition_run.roll_loot", partial(roll_loot, rng=random.Random(seed))):
                    run.loot(site)
                    run.loot(site)
                self.assertEqual(run._inventory.carried.quantity(item), 1)

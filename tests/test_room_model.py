import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from room_catalog import CATALOG
from room_model import COOKER, STORAGE, Home


def first(kind):
    return next(row.key for row in CATALOG.values() if row.kind == kind)


class HomeTests(unittest.TestCase):
    def assert_refused(self, home, key):
        before = home.to_dict()
        self.assertTrue(home.recipe(key))
        self.assertTrue(home.craft(key))
        self.assertEqual(home.to_dict(), before)

    def test_new_room_is_independent_and_does_not_restock_on_reload(self):
        home = Home.from_dict({})
        self.assertEqual(set(home.stock), {"scrap", "cloth", "wire", "food", "paint"})
        self.assertEqual(home.stock["paint"], 0)
        self.assertTrue(all(0 < home.stock[k] < 25 for k in ("scrap", "cloth", "wire", "food")))
        self.assertEqual((home.storage_tier, home.cooker_tier, home.meals, home.bonus_slots),
                         (0, 0, 0, 0))
        home.craft("cook")
        self.assertEqual(home.meals, 1)
        self.assertEqual(Home().meals, 0)
        empty = Home.from_dict({"stock": {}})
        self.assertFalse(any(Home.from_dict(empty.to_dict()).stock.values()))

    def test_partial_claim_returns_only_excess_and_unaccepted_keys(self):
        home = Home.from_dict({"stock": {"cloth": 23, "wire": 25}})
        art, hat = first("print"), first("hat")
        stock = {"cloth": 5, "wire": 4, "paint": 1, "other": 3}
        keys = [art, "unknown", hat, art]
        snapshot = stock.copy(), keys.copy()
        leftovers = home.claim(stock, keys)
        self.assertEqual((stock, keys), snapshot)
        self.assertEqual(leftovers, ({"cloth": 3, "wire": 4, "other": 3}, ["unknown", art]))
        self.assertEqual(home.stock, {"cloth": 25, "wire": 25, "food": 0, "paint": 1, "scrap": 0})
        self.assertEqual(home.owned, {art, hat})
        self.assertEqual(home.equipped, {})
        saved = home.to_dict()
        self.assertEqual(home.claim(*leftovers), leftovers)
        self.assertEqual(home.to_dict(), saved)

    def test_all_materials_capped_and_invalid_counts_cannot_create_stock(self):
        home = Home.from_dict({"stock": {}})
        extra, _ = home.claim(dict.fromkeys(home.stock, 26), [])
        self.assertEqual(extra, dict.fromkeys(home.stock, 1))
        self.assertEqual(home.stock, dict.fromkeys(home.stock, 25))
        bad = {"cloth": -2, "wire": .5, "paint": True}
        self.assertEqual(home.claim(bad, []), (bad, []))
        self.assertEqual(home.stock, dict.fromkeys(home.stock, 25))

    def test_storage_is_cumulative_and_stops_at_four(self):
        self.assertEqual(len(STORAGE), 5)
        home = Home()
        home.claim({"scrap": 25, "cloth": 25, "wire": 25}, [])
        for tier, slots in enumerate((4, 10, 18, 30), 1):
            self.assertIn(STORAGE[tier], home.recipe("storage"))
            before = home.stock["scrap"]
            home.craft("storage")
            self.assertLess(home.stock["scrap"], before)
            self.assertEqual((home.storage_tier, home.bonus_slots), (tier, slots))
        self.assert_refused(home, "storage")

    def test_cooker_improves_yield_and_eating_spends_one_meal(self):
        self.assertEqual(len(COOKER), 5)
        home = Home()
        self.assert_refused(home, "eat")
        home.claim({"scrap": 25, "wire": 25, "food": 5}, [])
        for tier in range(5):
            if tier:
                self.assertIn(COOKER[tier], home.recipe("cooker"))
                home.craft("cooker")
            self.assertEqual(home.cooker_tier, tier)
            food, meals = home.stock["food"], home.meals
            home.craft("cook")
            self.assertEqual(home.stock["food"], food - 1)
            self.assertEqual(home.meals, meals + tier + 1)
            home.craft("eat")
            self.assertEqual(home.meals, meals + tier)
        self.assert_refused(home, "cooker")

    def test_shortages_unknowns_and_full_refinery_are_atomic(self):
        home = Home.from_dict({"stock": {"scrap": 8}})
        for key in ("storage", "cooker", "cook", "eat", "unknown"):
            self.assert_refused(home, key)
        home.craft("refine")
        self.assertEqual((home.stock["scrap"], home.stock["wire"]), (6, 1))
        home.claim({"wire": 24}, [])
        self.assert_refused(home, "refine")
        self.assert_refused(Home.from_dict({"stock": {}}), "refine")

    def test_catalog_items_charge_once_and_prints_require_discovery(self):
        for key, row in CATALOG.items():
            with self.subTest(key=key):
                home = Home()
                home.claim(dict.fromkeys(home.stock, 25), [])
                before = home.to_dict()
                self.assertTrue(home.recipe(key))
                self.assertEqual(home.to_dict(), before)
                if row.kind == "print":
                    self.assert_refused(home, key)
                    self.assertEqual(home.claim({}, [key]), ({}, []))
                home.craft(key)
                self.assertEqual(home.owned, {key})
                self.assertEqual(home.equipped, {row.kind: key})
                spent = sum(before["stock"].values()) - sum(home.stock.values())
                self.assertEqual(spent, 0 if row.kind == "print" else row.cost)
                saved = home.to_dict()
                home.craft(key)
                self.assertFalse(home.equipped)
                home.craft(key)
                self.assertEqual(home.to_dict(), saved)

    def test_found_items_replace_only_their_kind_and_round_trip(self):
        home = Home.from_dict({"stock": {}})
        prints = [k for k, entry in CATALOG.items() if entry.kind == "print"]
        hat = first("hat")
        keys = [prints[0], hat, prints[1]]
        home.claim({"wire": 3, "scrap": 6, "cloth": 3, "food": 1}, keys)
        for key in ("storage", "cooker", "cook", *keys):
            home.craft(key)
        self.assertEqual(home.equipped, {"print": prints[1], "hat": hat})
        self.assertEqual(home.owned, set(keys))
        snapshot = home.to_dict()
        restored = Home.from_dict(json.loads(json.dumps(snapshot)))
        self.assertEqual(restored, home)
        snapshot["owned"].clear()
        snapshot["equipped"].clear()
        snapshot["stock"].clear()
        self.assertEqual(restored, home)

    def test_invalid_saved_values_do_not_grant_unowned_equipment(self):
        hat, art = first("hat"), first("print")
        home = Home.from_dict({
            "stock": {"food": -1, "wire": 95, "paint": True, "unknown": 9},
            "owned": [hat, hat, "unknown"], "equipped": {"coat": hat, "print": art},
            "meals": -5, "storage_tier": 80, "cooker_tier": -1,
        })
        self.assertEqual(home.owned, {hat})
        self.assertFalse(home.equipped)
        self.assertEqual((home.meals, home.storage_tier, home.cooker_tier), (0, 4, 0))
        self.assertEqual(sum(home.stock.values()), 25)
        self.assertNotIn("unknown", home.stock)


if __name__ == "__main__":
    unittest.main()

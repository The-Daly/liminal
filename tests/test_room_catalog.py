import sys
import unittest
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from room_catalog import CATALOG, Entry, find


KINDS = {"print", "bedding", "hat", "coat", "sweater", "lamp", "lights", "curio"}
COLORS = {"red", "teal", "ochre", "blue", "white", "olive", "rust", "mint"}


class RoomCatalogTests(unittest.TestCase):
    def test_cosmetic_contract(self):
        self.assertGreaterEqual(len(CATALOG), 400)
        labels = set()
        designs = set()
        for key, item in CATALOG.items():
            with self.subTest(key=key):
                self.assertIsInstance(item, Entry)
                self.assertEqual(item.key, key)
                self.assertRegex(key, r"^[a-z][a-z0-9_]+$")
                self.assertTrue(0 < len(item.label) <= 36)
                self.assertEqual(item.label.strip(), item.label)
                self.assertNotIn(item.label.casefold(), labels)
                labels.add(item.label.casefold())
                self.assertIn(item.kind, KINDS)
                self.assertIn(item.color, COLORS)
                for value in (item.depth, item.pattern, item.cost):
                    self.assertIs(type(value), int)
                self.assertIn(item.depth, (1, 2, 3))
                self.assertGreater(item.cost, 0)
                self.assertIn(item.pattern, range(4))
                designs.add((item.kind, item.color, item.pattern))
        self.assertEqual(designs, set(product(KINDS, COLORS, range(4))))

    def test_holiday_and_print_availability(self):
        hats = [item for item in CATALOG.values() if item.kind == "hat"]
        self.assertTrue(any("Santa Hat" in item.label and item.depth == 1 for item in hats))
        self.assertEqual({x.depth for x in CATALOG.values() if x.kind == "print"}, {2, 3})

    def test_drops_are_gated_and_reachable(self):
        for floor in (1, 2, 3):
            with self.subTest(floor=floor):
                drops = {find(floor, "office", cycle) for cycle in range(12000)}
                eligible = {k for k, x in CATALOG.items() if x.depth <= floor}
                self.assertEqual(drops, eligible)
        with self.assertRaises(ValueError):
            find(0, "office", 0)

    def test_visiting_other_caches_does_not_reroll_a_find(self):
        tokens = ("Sump Gallery", "case:2:1", "Relay Choir")
        visits = list(product((1, 2, 3), tokens, range(5)))
        first = {args: find(*args) for args in visits}
        self.assertEqual(first, {args: find(*args) for args in reversed(visits)})
        self.assertGreater(len({first[2, token, 1] for token in tokens}), 1)
        self.assertGreater(len({first[2, tokens[0], cycle] for cycle in range(5)}), 1)


if __name__ == "__main__":
    unittest.main()

import json
import sys
import unittest
from collections import deque
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from service_halls_plan import CELL, DECK, GALLERY, RANGE, WINGS, _base_plan, build_plan


CARDINAL = ((1, 0), (-1, 0), (0, 1), (0, -1))


def distances(cells, start, *, allow_corner_cuts=False):
    """Flood every shared edge, without relying on the authored route graph."""
    moves = list(CARDINAL)
    if allow_corner_cuts:
        # Stress test: even a diagonal past a blocked corner costs just one step.
        moves.extend(product((-1, 1), repeat=2))
    steps = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in moves:
            point = x + dx, y + dy
            if point in cells and point not in steps:
                steps[point] = steps[x, y] + 1
                queue.append(point)
    return steps


def room(center):
    x, y = center
    return set(product(range(x - 1, x + 2), range(y - 1, y + 2)))


class ServiceHallsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        layouts = json.loads((ROOT / "data/seed/level_layouts.seed.json").read_text(encoding="utf-8"))
        cls.layout = next(row for row in layouts if row["level_id"] == "level1_service_halls")
        cls.cells, cls.zones = build_plan()
        cls.base, _ = _base_plan()
        cls.annex = set(distances(cls.cells - cls.base, RANGE))
        cls.added = cls.cells - cls.base - cls.annex

    def test_range_is_a_short_single_entry_annex(self):
        self.assertNotIn(RANGE, self.zones.values())
        self.assertNotIn(RANGE, WINGS.values())
        self.assertEqual(RANGE, (5, 4))
        rectangle = set(product(range(3, 8), range(3, 6)))
        self.assertEqual(self.annex, rectangle | {(3, 1), (3, 2)})
        original = self.cells - self.annex
        self.assertEqual(len(original-GALLERY), 1594)
        joins = [(x + dx, y + dy) for x, y in self.annex for dx, dy in CARDINAL
                 if (x + dx, y + dy) in original]
        self.assertEqual(joins, [(3, 0)])
        steps = distances(self.cells, self.zones["hub_arrival_gate"])
        self.assertLessEqual(max(steps[p] for p in rectangle) * CELL, 120)

    def test_deck_extent_access_and_preserved_walks(self):
        self.assertEqual(len(GALLERY),282)
        self.assertTrue(GALLERY <= self.cells)
        self.assertEqual(len(DECK),23*7)
        entrances = {(x+i,y+j) for x,y in GALLERY for i,j in CARDINAL
                     if (x+i,y+j) in self.cells-GALLERY}
        self.assertEqual(entrances,{(-1,1),(-3,0)})
        for origin in self.zones.values():
            old = distances(self.cells-GALLERY,origin)
            new = distances(self.cells,origin)
            self.assertTrue(all(old[z]==new[z] for z in self.zones.values()))

    def test_seed_rooms_and_floor(self):
        self.assertEqual(CELL, 8.0)
        self.assertEqual(len(self.zones), 13)
        self.assertEqual(set(self.zones), {z["zone_id"] for z in self.layout["zones"]})
        self.assertLess(len(self.cells), 2500)
        self.assertEqual(set(distances(self.cells, (0, 0))), self.cells)
        for zone in self.layout["zones"]:
            center = self.zones[zone["zone_id"]]
            self.assertTrue(room(center) <= self.cells, zone["zone_id"])
            self.assertEqual(center, tuple(round(zone["center_meters"][axis] / CELL) for axis in "xy"))

    def test_wing_rooms_and_spacing(self):
        self.assertEqual(len(self.base-GALLERY), 1307)
        self.assertTrue(self.base <= self.cells)
        self.assertEqual(len(self.added), 287)
        self.assertIn(len(WINGS), (3, 4))
        self.assertTrue(WINGS.keys().isdisjoint(self.zones))
        reachable = distances(self.cells, self.zones["hub_arrival_gate"])
        for name, center in WINGS.items():
            with self.subTest(wing=name):
                self.assertTrue(0 < len(name.strip()) <= 18)
                self.assertTrue(room(center) <= self.added)
                self.assertIn(center, reachable)
                x, y = center
                self.assertGreaterEqual(min(abs(x - u) + abs(y - v) for u, v in self.base), 12)
        for (x, y), (u, v) in combinations(WINGS.values(), 2):
            self.assertGreaterEqual(abs(x - u) + abs(y - v), 30)

    def test_wings_are_independent_two_arm_detours(self):
        # Flood new floor only: each component must have two doors on one
        # short stretch of old corridor, with no incidental shared edges.
        covered = set()
        for name, center in WINGS.items():
            with self.subTest(wing=name):
                steps = distances(self.added, center)
                self.assertTrue(covered.isdisjoint(steps))
                covered.update(steps)
                doors = []
                for x, y in steps:
                    for dx, dy in CARDINAL:
                        old = x + dx, y + dy
                        if old in self.base:
                            doors.append(((x, y), old))
                self.assertEqual(len(doors), 2)
                (first, start), (last, end) = doors
                self.assertTrue(3 <= distances(self.base, start)[end] <= 8)
                self.assertGreaterEqual(min(steps[first], steps[last]) + 1, 20)
                # Both arms go all the way to the room, not to a shared stem.
                self.assertNotIn(last, distances(self.added - room(center), first))
        self.assertEqual(covered, self.added)

    def test_optional_areas_do_not_shorten_seed_routes(self):
        for cuts in (False, True):
            for name, start in self.zones.items():
                with self.subTest(start=name, corner_cuts=cuts):
                    before = distances(self.base, start, allow_corner_cuts=cuts)
                    after = distances(self.cells, start, allow_corner_cuts=cuts)
                    for end in self.zones.values():
                        self.assertEqual(before[end], after[end], end)

    def test_condensate_court_approaches(self):
        center = WINGS["Condensate Court"]
        court = set(distances(self.added, center))
        self.assertEqual(len(court), 97)
        self.assertEqual(len(self.cells - court - GALLERY), 1514)
        north, south = (34, 7), (34, 1)
        steps = distances(court | {north, south}, center)
        self.assertEqual((steps[north], steps[south]), (38, 54))
        # Neither entrance should expose a long, straight view of the court.
        for x, y in court:
            for dx, dy in ((1, 0), (0, 1)):
                self.assertFalse(all((x + i * dx, y + i * dy) in court for i in range(11)))

    def test_seed_routes_do_not_require_other_rooms(self):
        for route in self.layout["routes"]:
            with self.subTest(route=route["route_id"]):
                start = self.zones[route["from_zone_id"]]
                end = self.zones[route["to_zone_id"]]
                available = self.cells.copy()
                for center in self.zones.values():
                    if center not in (start, end):
                        available.difference_update(room(center))
                self.assertIn(end, distances(available, start))

    def test_shortest_walks(self):
        factions = [entry["zone_id"] for entry in self.layout["faction_footholds"]]
        self.assertEqual(len(factions), 3)
        walks = [(a, b, 9, 14) for a, b in combinations(factions, 2)]
        walks.append(("hub_arrival_gate", "stable_extraction", 7, 10))
        for a, b, minimum, maximum in walks:
            with self.subTest(start=a, end=b):
                start, end = self.zones[a], self.zones[b]
                steps = distances(self.cells, start)[end]
                fast_steps = distances(self.cells, start, allow_corner_cuts=True)[end]
                # Even entering/leaving at the closest corners saves at most four steps.
                self.assertGreaterEqual((fast_steps - 4) * CELL / 2.5, minimum * 60)
                self.assertGreaterEqual(steps, fast_steps)
                self.assertLessEqual(steps * CELL / 2.5, maximum * 60)

    def test_protected_south_spur(self):
        self.assertEqual(self.zones["hub_arrival_gate"], (0, 0))
        reserve = set(product(range(-8, 9), range(-32, -1)))
        self.assertEqual(self.cells & reserve, {(0, -i) for i in range(2, 8)})


if __name__ == "__main__":
    unittest.main()

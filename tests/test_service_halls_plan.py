import json
import sys
import unittest
from collections import deque
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from service_halls_plan import CELL, build_plan


def distances(cells, start, *, allow_corner_cuts=False):
    """Flood every shared edge, without relying on the authored route graph."""
    moves = [(1, 0), (-1, 0), (0, 1), (0, -1)]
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

    def test_seed_rooms_and_floor(self):
        self.assertEqual(CELL, 8.0)
        self.assertEqual(len(self.zones), 13)
        self.assertEqual(set(self.zones), {z["zone_id"] for z in self.layout["zones"]})
        self.assertLess(len(self.cells), 2500)
        self.assertEqual(set(distances(self.cells, (0, 0))), self.cells)
        for zone in self.layout["zones"]:
            center = self.zones[zone["zone_id"]]
            self.assertTrue(room(center) <= self.cells, zone["zone_id"])
            for coordinate, axis in zip(center, ("x", "y")):
                self.assertLessEqual(abs(coordinate * CELL - zone["center_meters"][axis]), CELL / 2)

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

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_guide import Guide
from service_halls_plan import CELL, WINGS, build_plan


GATE = "hub_arrival_gate"
SPINE = "main_service_spine"


class ExpeditionGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.floor, cls.zones = build_plan()
        cls.zones.update(WINGS)

    def setUp(self):
        self.guide = Guide()

    def test_cycle_covers_every_marker_once_then_wraps(self):
        first = self.guide.next_target(None)
        self.assertEqual(first, GATE)
        self.assertEqual(self.guide.next_target("old_marker"), first)
        self.assertEqual(self.guide.next_target(first), SPINE)
        seen = []
        target = first
        for _ in self.zones:
            seen.append(target)
            target = self.guide.next_target(target)
        self.assertCountEqual(seen, self.zones.keys())
        self.assertEqual(target, first)

    def test_arrival_at_every_marker(self):
        for name, (i, j) in self.zones.items():
            with self.subTest(name=name):
                self.assertEqual(self.guide.hint(i * CELL, j * CELL, 123, name), "On site")
        self.assertEqual(self.guide.hint(220, 70, 0, SPINE), "On site")

    def test_south_spur_uses_unreal_yaw_and_meters(self):
        for yaw, direction in [(0, "Turn right"), (90, "Ahead"), (180, "Turn left"),
                               (-90, "Turn around"), (450, "Ahead"), (-270, "Ahead")]:
            with self.subTest(yaw=yaw):
                self.assertEqual(self.guide.hint(0, -56, yaw, GATE), f"{direction} | 56 m")
        self.assertEqual(self.guide.hint(0, -42, 90, GATE), "Ahead | 42 m")

    def test_distance_follows_winding_route_and_reverses(self):
        self.assertEqual(self.guide.hint(0, 0, 359, SPINE), "Ahead | 376 m")
        # The return path crosses the open bay toward its southwest corner.
        self.assertEqual(self.guide.hint(224, 72, 207, GATE), "Ahead | 376 m")
        self.assertEqual(self.guide.hint(0, 0, 0, "stable_extraction"),
                         "Turn around | 1352 m")

    def test_no_early_diagonal_at_first_blind_bend(self):
        # Wall immediately north of (64, 0); turn only inside the (72, 0) cell.
        self.assertNotIn((8, 1), self.floor)
        self.assertEqual(self.guide.hint(64, 0, 0, SPINE), "Ahead | 312 m")
        for x in (67.9, 68.1, 67.9, 68.1):
            self.assertTrue(self.guide.hint(x, 0, 0, SPINE).startswith("Ahead |"))
        self.assertEqual(self.guide.hint(72, 0, 0, SPINE), "Turn right | 304 m")
        self.assertEqual(self.guide.hint(72, 0, 90, SPINE), "Ahead | 304 m")
        self.assertEqual(self.guide.hint(72, 48, 90, SPINE), "Turn left | 256 m")

    def test_lookahead_smooths_lateral_offset_and_small_yaw_jitter(self):
        # Aiming at the very next center would demand a needless correction.
        for x in (35.8, 36.2, 35.9):
            self.assertTrue(self.guide.hint(x, 3.5, 0, SPINE).startswith("Ahead |"))
        for yaw in (24, 26, 24, 26):
            self.assertTrue(self.guide.hint(32, 0, yaw, SPINE).startswith("Ahead |"))
        self.assertTrue(self.guide.hint(32, 0, 35, SPINE).startswith("Turn left |"))

    def test_off_grid_steers_to_floor_before_following_route(self):
        self.assertEqual(self.guide.hint(0, -120, 90, GATE), "Ahead | 120 m")
        self.assertEqual(self.guide.hint(-20, -56, 0, GATE), "Ahead | 76 m")
        self.assertRegex(self.guide.hint(100000, -100000, 0, SPINE), r".+ \| \d+ m$")
        self.assertEqual(self.guide.hint(0, 0, 0, "missing"), "Unknown target")
        self.assertEqual(self.guide.hint(math.nan, 0, 0, GATE), "Position unavailable")

    def test_all_lookaheads_progress_and_stay_over_floor(self):
        for goal in self.zones.values():
            route = self.guide._route(goal)
            self.assertEqual(route.keys(), self.floor)
            for start in self.floor - {goal}:
                aim = self.guide._lookahead(start, route)
                self.assertLess(route[aim][1], route[start][1])
                x1, x2 = sorted((start[0], aim[0]))
                y1, y2 = sorted((start[1], aim[1]))
                for x in range(x1, x2 + 1):
                    for y in range(y1, y2 + 1):
                        self.assertIn((x, y), self.floor, (start, aim))


if __name__ == "__main__":
    unittest.main()

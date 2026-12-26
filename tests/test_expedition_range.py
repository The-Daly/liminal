import ast
import math
import sys
import unittest
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from expedition_range import BENCH, FIRING_LINE, TARGETS, scenery
from expedition_scene import shell
from service_halls_plan import CELL, RANGE


def overlaps(a, b):
    return all(abs(a[i] - b[i]) < (a[i + 3] + b[i + 3]) / 2 - 1e-8 for i in range(3))


class ExpeditionRangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boxes = scenery()
        # Include the actual structural columns, door inserts and ceiling trays.
        # Ignore the thin floor expansion seams under the painted markings.
        cls.structure = [p for p in shell() if 18 <= p[0] <= 62 and -4 <= p[1] <= 46
                         and p[2] + p[5] / 2 > .006]

    def assert_clear(self, volume):
        for part in self.structure + self.boxes:
            self.assertFalse(overlaps(part, volume), (part, volume))

    def test_world_geometry_and_materials(self):
        source = (ROOT / "scripts/unreal_expedition_build.py").read_text(encoding="utf-8")
        palette = next(ast.literal_eval(node.value) for node in ast.parse(source).body
                       if isinstance(node, ast.Assign) and node.targets[0].id == "PALETTE")
        self.assertIsInstance(self.boxes, list)
        self.assertTrue(self.boxes)
        self.assertEqual(self.boxes, scenery())
        self.assertIsNot(self.boxes, scenery())
        for box in self.boxes:
            self.assertIsInstance(box, tuple)
            x, y, z, dx, dy, dz, color = box
            self.assertIn(color, palette)
            self.assertTrue(all(math.isfinite(value) for value in box[:6]))
            self.assertGreater(min(dx, dy, dz), 0)
            self.assertLessEqual(abs(x - RANGE[0] * CELL) + dx / 2, 2.5 * CELL)
            self.assertLessEqual(abs(y - RANGE[1] * CELL) + dy / 2, 1.5 * CELL)
            self.assertGreaterEqual(z - dz / 2, 0)
            self.assertLessEqual(z + dz / 2, 4.4)
            for solid in self.structure:
                self.assertFalse(overlaps(box, solid), (box, solid))
        for a, b in combinations(self.boxes, 2):
            self.assertFalse(overlaps(a, b), (a, b))

    def test_open_cell_centers(self):
        for dx, dy in product(range(-2, 3), range(-1, 2)):
            x, y = (RANGE[0] + dx) * CELL, (RANGE[1] + dy) * CELL
            self.assert_clear((x, y, 1.05, 1, 1, 2))

    def test_walk_to_counter_and_firing_positions(self):
        bx, by = BENCH
        fx, fy = FIRING_LINE
        self.assertEqual(BENCH, (24, 36))
        self.assertEqual(FIRING_LINE, (32, 32))
        # Meter-wide swept walking paths, above the low floor paint.
        self.assert_clear((bx, by / 2, 1.05, 1, by + 1, 2))
        self.assert_clear(((bx + fx) / 2, fy, 1.05, fx - bx + 1, 1, 2))
        self.assert_clear((fx - 2.5, fy, 1.05, 1, 6, 2))
        for _, y, _ in TARGETS:
            self.assert_clear((fx - 1, y, 1.05, 3, 1, 2))
        # The interaction point is beside the counter, not inside it.
        self.assertTrue(any(overlaps(box, (bx, by + 1, 1, .5, .5, .3)) for box in self.boxes))

    def test_three_clear_sightlines_and_moving_target_space(self):
        fx, fy = FIRING_LINE
        self.assertEqual(len(TARGETS), 3)
        self.assertEqual(len({p[1] for p in TARGETS}), 3)
        self.assertEqual(sum(y == fy for _, y, _ in TARGETS), 1)
        for x, y, z in TARGETS:
            self.assertEqual(z, 1.58)
            self.assertGreater(x, fx)
            self.assert_clear((x, y, z, 2, 1.5, 2.5))
            wall = (RANGE[0] + 2.5) * CELL
            self.assertLess(x, wall)
            self.assertTrue(any(p[5] == 4.4 and overlaps(p, (wall + .1, y, z, .1, .1, .1))
                                for p in self.structure))
        # Bound the entire fan: narrow through the firing bay, then all seven
        # meters between the pillar rows, including the target travel area.
        self.assert_clear((fx + 1.25, fy, 1.58, 2.5, 1.4, 1))
        self.assert_clear((46, fy, 1.55, 23, 7, 3))


if __name__ == "__main__":
    unittest.main()

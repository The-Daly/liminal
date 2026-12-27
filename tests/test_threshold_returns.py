"""Check the new partitions against emitted walls, fitting rows and walking space."""

from collections import defaultdict
from itertools import combinations
from pathlib import Path
import math
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scripts"), str(HERE)]

import test_office_sites as walk
import threshold as floor
import threshold_ceiling as ceiling
import threshold_maze as maze
import threshold_returns as returns
import threshold_stack as stack


def overlaps(a, b):
    return all(abs(a[i]-b[i]) < (a[i+3]+b[i+3])/2 - 1e-6 for i in range(3))


class ReturnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boxes = [tuple(returns.pieces(layer)) for layer in floor.LAYERS]

    def test_deterministic_world_space_and_budget(self):
        for layer, boxes in enumerate(self.boxes):
            self.assertEqual(boxes, tuple(returns.pieces(layer)))
            self.assertLess(len(boxes), 2200)
            self.assertEqual({b[-1] for b in boxes},
                             {"skirting", "acoustic", "wallpaper", "paper_pale"})
            for x, y, z, w, d, h, key in boxes:
                self.assertTrue(all(map(math.isfinite, (x, y, z, w, d, h))))
                self.assertGreater(min(w, d, h), 0)
                local = z + layer*floor.DEPTH
                self.assertGreater(local-h/2, -.01)
                self.assertLess(local+h/2, maze.HEIGHT+.02)
                if local-h/2 > 2:
                    self.assertGreater(local-h/2, 2.17)
        for layer in (-1, 4, False, 1.5):
            with self.assertRaises(ValueError):
                tuple(returns.pieces(layer))

    def test_clear_quadrants_and_existing_fittings(self):
        for layer, boxes in enumerate(self.boxes):
            old = defaultdict(list)
            for b in maze.scenery(layer):
                if b[-1] in {"wallpaper", "skirting"} or b[-1].startswith("ballast"):
                    old[returns._cell(*b[:2])].append(b)
            _, halls, pools = maze._plan(layer, maze.Random(maze._SEEDS[layer]))
            protected = returns._reserved(layer) | halls.keys() | pools.keys()
            cells = set()
            for x, y, z, w, d, h, key in boxes:
                if y > maze.NORTH:
                    self.assertEqual(layer, 0)
                    continue
                cell = returns._cell(x, y)
                cells.add(cell)
                self.assertNotIn(cell, protected)
                cx, cy = maze.center(cell)
                for offset, span in ((abs(x-cx), w), (abs(y-cy), d)):
                    self.assertGreater(offset-span/2, 1.50)
                    self.assertLess(offset+span/2, 7.10)
                local = x, y, z + layer*floor.DEPTH, w, d, h, key
                for other in old[cell]:
                    self.assertFalse(overlaps(local, other), (layer, local, other))
            self.assertGreater(len(cells), 75)
            self.assertEqual(len({(i < 15, j < 15) for i, j in cells}), 4)

    def test_no_coincident_faces_at_joints(self):
        for boxes in self.boxes:
            groups = defaultdict(list)
            for b in boxes:
                groups[returns._cell(*b[:2]) if b[1] < maze.NORTH else None].append(b)
            for parts in groups.values():
                for a, b in combinations(parts, 2):
                    if overlaps(a, b):
                        for axis in range(3):
                            for sign in (-1, 1):
                                delta = a[axis]-b[axis] + sign*(a[axis+3]-b[axis+3])/2
                                self.assertGreater(abs(delta), 1e-6, (a, b))

    def test_approach_lenses_and_home_sweep(self):
        approach = [b for b in self.boxes[0] if b[1] > maze.NORTH]
        self.assertTrue(approach)
        home = [floor.center(cell) for cell in floor.HOME]
        lights = [b for i, j in floor.layout()
                  for b in ceiling.fixtures(i, j, *floor.center((i, j)))
                  if b[-1].startswith("ballast")]
        for b in approach:
            self.assertFalse(any(overlaps(b, lamp) for lamp in lights), b)
            for (x, y), (u, v) in zip(home, home[1:]):
                sweep = (x+u)/2, (y+v)/2, 1.05, abs(x-u)+2, abs(y-v)+2, 2.1
                self.assertFalse(overlaps(b, sweep), b)

    def test_furnished_walk_with_new_blockers(self):
        # Reuse the geometric flood, not the route graph. Include cap overhangs.
        for layer, boxes in enumerate(self.boxes):
            blockers = list(walk.blockers(layer))
            for x, y, z, w, d, h, key in boxes:
                if y < maze.NORTH and z+layer*floor.DEPTH-h/2 < 2.1:
                    blockers.append((key, x-w/2, y-d/2, x+w/2, y+d/2))
            with patch.object(walk, "blockers", return_value=blockers):
                reached = walk.annex_walk(layer)
            for i in range(maze.SIZE):
                for j in range(maze.SIZE):
                    self.assertTrue(reached(*maze.center((i, j))), (layer, i, j))
            for kind, name, x, y in stack.fixtures(layer):
                if kind == "case" and y < maze.NORTH:
                    self.assertTrue(reached(x, y), (layer, name))


if __name__ == "__main__":
    unittest.main()

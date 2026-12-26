import math
import sys
import unittest
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import threshold_maze as maze


def walk_grid(boxes):
    """Half-metre lattice, expanded obstacles, no diagonal corner cutting."""
    size = maze.WIDTH*2 + 1
    stride = size + 2
    floor = bytearray(stride*stride)
    for i in range(1, size+1):
        floor[i*stride+1:i*stride+1+size] = b"\1"*size
    for x, y, z, w, d, h, _ in boxes:
        if z-h/2 >= 2 or z+h/2 <= 0:
            continue
        x, y = x-maze.WEST, maze.NORTH-y
        rx, ry = w/2+.40, d/2+.40
        lo = max(0, math.ceil(2*(x-rx)))
        hi = min(size-1, math.floor(2*(x+rx)))
        for j in range(max(0, math.ceil(2*(y-ry))), min(size, math.floor(2*(y+ry))+1)):
            start = (j+1)*stride+1+lo
            floor[start:start+hi-lo+1] = bytes(hi-lo+1)
    return floor, stride


class ThresholdMazeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = [list(maze.scenery(i)) for i in range(4)]

    def test_box_contract_and_repeatability(self):
        allowed = {"wallpaper", "skirting", "trim_zero", "carpet", "acoustic",
                   "ballast", "ballast_dim"}
        for i, boxes in enumerate(self.layers):
            self.assertLess(len(boxes), 12000)
            self.assertEqual(boxes, list(maze.scenery(i)))
            self.assertEqual({b[-1] for b in boxes}, allowed)
            for b in boxes:
                self.assertIsInstance(b, tuple)
                self.assertEqual(len(b), 7)
                self.assertTrue(all(map(math.isfinite, b[:6])))
                self.assertGreater(min(b[3:6]), 0)
        for layer in (-1, 4, True, 1.5):
            with self.assertRaises(ValueError):
                list(maze.scenery(layer))

    def test_continuous_slabs_and_one_north_door(self):
        self.assertGreaterEqual(maze.WIDTH, 540)
        self.assertEqual(maze.NORTH, -228)
        self.assertEqual(maze.center(maze.ENTRY),(0.,-237.))
        for boxes in self.layers:
            for material, elevation, sign in (("carpet", 0, 1), ("acoustic", 2.78, -1)):
                slabs = [b for b in boxes if b[-1] == material]
                self.assertEqual(sum(w*d for _, _, _, w, d, _, _ in slabs), maze.WIDTH**2)
                for i, (x, y, z, w, d, h, _) in enumerate(slabs):
                    self.assertAlmostEqual(z+sign*h/2, elevation)
                    self.assertGreaterEqual(x-w/2, maze.WEST)
                    self.assertLessEqual(x+w/2, maze.EAST)
                    self.assertLessEqual(y+d/2, maze.NORTH)
                    self.assertGreaterEqual(y-d/2, maze.SOUTH)
                    for u, v, _, a, b, _, _ in slabs[:i]:
                        self.assertTrue(abs(x-u) >= (w+a)/2 or abs(y-v) >= (d+b)/2)
            walls = [(x, y, w, d) for x, y, z, w, d, h, mat in boxes
                     if mat == "wallpaper" and z-h/2 <= 0 and z+h/2 >= 2.78]
            north = sorted((x-w/2, x+w/2) for x, y, w, d in walls if y == maze.NORTH)
            self.assertEqual(north, [(maze.WEST, -2), (2, maze.EAST)])
            self.assertIn((maze.MID, maze.SOUTH, maze.WIDTH, .18), walls)
            for side in (maze.WEST, maze.EAST):
                self.assertIn((side, maze.NORTH-maze.WIDTH/2, .18, maze.WIDTH), walls)

    def test_no_shared_floor_with_service_halls(self):
        from service_halls_plan import build_plan, CELL
        for i,j in build_plan()[0]:
            x,y = i*CELL,j*CELL
            margin = CELL/2+1
            self.assertFalse(maze.WEST-margin<x<maze.EAST+margin and
                             maze.SOUTH-margin<y<maze.NORTH+margin,(i,j))

    def test_every_walkable_sample_connects_to_door(self):
        for i, boxes in enumerate(self.layers):
            with self.subTest(layer=i):
                grid, stride = walk_grid(boxes)
                entrance = stride + 1 + int(-2*maze.WEST)
                self.assertTrue(grid[entrance])
                grid[entrance] = 0
                stack = [entrance]
                while stack:
                    p = stack.pop()
                    for q in (p-1, p+1, p-stride, p+stride):
                        if grid[q]:
                            grid[q] = 0
                            stack.append(q)
                self.assertEqual(grid.count(1), 0)

    def test_cell_routes_and_depth_from_emitted_geometry(self):
        previous = (0, 0, 0)
        for boxes in self.layers:
            grid, stride = walk_grid(boxes)
            step = maze.STEP*2
            cells = {(1+step//2+step*j)*stride + 1+step//2+step*i
                     for i in range(maze.SIZE) for j in range(maze.SIZE)}
            start = (1+step//2)*stride + 1+int(-2*maze.WEST)
            distance = {start: 0}
            queue = deque([start])
            edges = 0
            while queue:
                p = queue.popleft()
                for delta in (1, -1, stride, -stride):
                    q = p+step*delta
                    if q not in cells or not all(grid[p+k*delta] for k in range(step+1)):
                        continue
                    edges += 1
                    if q not in distance:
                        distance[q] = distance[p]+1
                        queue.append(q)
            self.assertEqual(set(distance), cells)
            self.assertGreater(edges//2, len(cells))  # multiple independent loops
            current = (sum(distance.values()), max(distance.values()), len(cells)*4-edges)
            for before, after in zip(previous, current):
                self.assertGreater(after, before)
            previous = current


if __name__ == "__main__":
    unittest.main()

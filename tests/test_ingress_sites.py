"""Test the emitted annex, including objects at their largest proposed size."""
from itertools import combinations
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_run import OFFICE_CASES
from ingress_sites import FINDS, LOCKERS, SCENES
from office_traces import TRACES
import threshold as floor
import threshold_fluorescence as lights
import threshold_furniture as furniture
import threshold_maze as maze
from threshold_stack import fixtures


SITES = (*SCENES, *LOCKERS, *FINDS.values())


def size(site):
    if site in SCENES:
        return 1.20, 2.50
    if site in LOCKERS:
        return 1.15, 1.10
    return .40, .51


def bay(x, y):
    return int((x-maze.WEST)/maze.STEP), int((maze.NORTH-y)/maze.STEP)


def bounds(box):
    x, y, _, w, d, *_ = box
    return x-w/2, y-d/2, x+w/2, y+d/2


def walk(layer, boxes):
    """Half-metre flood with .40 m player clearance plus half a grid interval."""
    last = maze.WIDTH * 2
    stride = last + 3
    grid = bytearray(stride * stride)
    for j in range(last+1):
        start = (j+1)*stride + 1
        grid[start:start+last+1] = b"." * (last+1)

    def block(left, bottom, right, top):
        lo = max(0, math.ceil(2*(left-maze.WEST-.65)))
        hi = min(last, math.floor(2*(right-maze.WEST+.65)))
        if lo > hi:
            return
        strip = bytes(hi-lo+1)
        for j in range(max(0, math.ceil(2*(maze.NORTH-top-.65))),
                       min(last, math.floor(2*(maze.NORTH-bottom+.65)))+1):
            start = (j+1)*stride + lo+1
            grid[start:start+len(strip)] = strip

    for box in boxes:
        if box[2]-box[5]/2 < 2 and box[2]+box[5]/2 > 0:
            block(*bounds(box))
    # A conservative square covers the entire rotated office furniture.
    for _, x, y, _ in furniture.offices(layer):
        block(x-2, y-2, x+2, y+2)
    for kind, key, x, y in fixtures(layer):
        if kind != "case" or key in FINDS or (layer, key) not in OFFICE_CASES:
            continue
        if key in TRACES:
            trace = TRACES[key]
            block(trace.x-trace.width/2, trace.target[1], trace.x+trace.width/2, trace.wall_y)
        else:
            block(x-.75, y-.75, x+.75, y+.75)
    for site in SITES:
        if site.layer == layer:
            half, depth = size(site)
            block(site.x-half, site.y-depth, site.x+half, site.y)

    def index(x, y):
        return (1+round(2*(maze.NORTH-y)))*stride + 1+round(2*(x-maze.WEST))

    entry = index(0, maze.NORTH)
    if not grid[entry]:
        raise AssertionError("Blocked entry")
    grid[entry] = 1
    pending = [entry]
    while pending:
        p = pending.pop()
        for q in (p-1, p+1, p-stride, p+stride):
            if grid[q] == ord("."):
                grid[q] = 1
                pending.append(q)
    return lambda x, y: grid[index(x, y)] == 1


class IngressSitesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geometry = {layer: list(maze.scenery(layer)) for layer in (1, 2, 3)}

    def test_sparse_cast_uses_only_existing_claims_in_their_original_bays(self):
        self.assertCountEqual([p.name for p in SCENES], ["Ingress"+name for name in
                              ("Couch", "Table", "Chair", "Sedan", "Burnt", "Lamp", "Stop", "Crossing")])
        self.assertEqual(len(LOCKERS), 6)
        self.assertEqual(len({p.name for p in SITES}), len(SITES))
        self.assertEqual(len(FINDS), 2)
        self.assertTrue(FINDS.keys().isdisjoint(TRACES))
        for key, site in FINDS.items():
            self.assertIn((site.layer, key), OFFICE_CASES)
            _, level, i, j = key.split("-")
            self.assertEqual(site.layer, int(level))
            self.assertEqual(bay(site.x, site.y), (3+8*int(i), 3+8*int(j)))
        for a, b in combinations(SITES, 2):
            if a.layer == b.layer:
                self.assertGreater(math.hypot(a.x-b.x, a.y-b.y), 115, (a, b))
        for site in SITES:
            self.assertIn(site.layer, self.geometry)
            for trace in TRACES.values():
                if site.layer == trace.layer:
                    self.assertGreater(math.hypot(site.x-trace.x, site.y-trace.wall_y), 100, site)
            for _, x, y, _ in furniture.offices(site.layer):
                self.assertGreater(math.hypot(site.x-x, site.y-y), 50, site)
            for _, key, x, y in fixtures(site.layer):
                if FINDS.get(key) != site:
                    self.assertGreater(math.hypot(site.x-x, site.y-y), 25, site)

    def test_wall_face_corner_and_clear_approach_on_carpet(self):
        for site in SITES:
            with self.subTest(site=site):
                x, y = site.x, site.y
                half, depth = size(site)
                boxes = self.geometry[site.layer]
                walls = [bounds(b) for b in boxes if b[6] == "wallpaper" and b[5] >= maze.HEIGHT]
                self.assertTrue(any(abs(s-y) < .0001 and l < x-half and r > x+half
                                    for l, s, r, n in walls))
                if site not in SCENES:
                    # A joined return alongside the object, not a free wall end.
                    self.assertTrue(any(s < y-4 and n >= y and r-l < .25
                                        and .15 < max(l-x, x-r)-half < .50
                                        for l, s, r, n in walls))
                cx, cy = maze.center(bay(x, y))
                self.assertGreater(abs(x-cx)-half, 1.5)
                self.assertGreater(y-depth-cy, 1.5)
                # The wall's own skirting extends .015 m in front of the paper.
                width = half + (1.5 if site in SCENES else .15)
                front = y-depth-3.5
                covered = 0.
                for box in boxes:
                    l, s, r, n = bounds(box)
                    overlap = max(0, min(r,x+width)-max(l,x-width)) * max(0, min(n,y)-max(s,front))
                    if box[6] == "carpet" and abs(box[2]+box[5]/2) < .0001:
                        covered += overlap
                    elif box[2]-box[5]/2 < 2.4 and box[2]+box[5]/2 > 0 and s < y-.016:
                        self.assertAlmostEqual(overlap, 0, msg=box)
                self.assertAlmostEqual(covered, 2*width*(y-front))
                self.assertTrue(any(key.startswith("ballast") and py < y
                                    and math.hypot(px-x, py-y) < 6
                                    and lights.fixture_state(px, py, z-floor.DEPTH*site.layer, key) == "Bright"
                                    for px, py, z, _, _, _, key in boxes))

    def test_all_fronts_and_bay_crossings_connected_with_full_blockers(self):
        for layer, boxes in self.geometry.items():
            reached = walk(layer, boxes)
            for site in SITES:
                if site.layer == layer:
                    self.assertTrue(reached(site.x, site.y-size(site)[1]-1.25), site)
            for i in range(maze.SIZE):
                for j in range(maze.SIZE):
                    x, y = maze.center((i, j))
                    # Some original supply boxes stand at the actual crossing.
                    self.assertTrue(any(reached(x+dx, y+dy) for dx, dy in
                                        ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))),
                                    (layer, i, j))

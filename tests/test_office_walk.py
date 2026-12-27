"""Standing clearance on the Level 0 walk guide, PIE crossings and annex routes."""
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import expedition_scene as scene
import threshold as floor
import threshold_maze as maze
import threshold_returns as returns
import threshold_stack as stack


# Allow 5 cm beyond the 35 cm flying pawn. Include the body below its eye
# sphere: being able to fly over a partition does not make it a walk line.
RADIUS = .35
HEAD = scene.EYE + RADIUS + .05


def buckets(left, right, bottom, top):
    for i in range(int(left // maze.STEP), int(right // maze.STEP) + 1):
        for j in range(int(bottom // maze.STEP), int(top // maze.STEP) + 1):
            yield i, j


def geometry(layer):
    yield from stack.landing(layer) if layer else floor.walls()
    for x, y, z, w, d, h, key in maze.scenery(layer):
        yield x, y, z - floor.DEPTH * layer, w, d, h, key
    yield from returns.pieces(layer)  # Already in world Z, unlike maze.scenery.


class OfficeWalkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = {}
        for layer in floor.LAYERS:
            index = cls.blocks[layer] = defaultdict(list)
            base = -layer * floor.DEPTH
            for x, y, z, w, d, h, key in geometry(layer):
                if z + h/2 <= base + .02 or z - h/2 >= base + HEAD:
                    continue
                bounds = x-w/2, x+w/2, y-d/2, y+d/2
                for cell in buckets(*bounds):
                    index[cell].append((*bounds, key))

    def walk(self, layer, *points, clearance=RADIUS+.05):
        for a, b in pairwise(points):
            self.assertTrue(a[0] == b[0] or a[1] == b[1], (a, b))
            x, u = sorted((a[0], b[0]))
            y, v = sorted((a[1], b[1]))
            # Falls trigger at the feet, not the pawn's outer radius.
            if layer < len(floor.OFFSETS):
                dx = floor.OFFSETS[layer]
                for west, east, south, north in floor.OPENINGS:
                    if x < east+dx and u > west+dx and y < north and v > south:
                        self.fail(f"Layer {layer}: {a} to {b} crosses drop at {(west+dx,south)}")
            for cell in buckets(x-clearance, u+clearance, y-clearance, v+clearance):
                for left, right, south, north, key in self.blocks[layer].get(cell, ()):
                    if max(left-u, x-right, south-v, y-north) <= clearance:
                        self.fail(f"Layer {layer}: {a} to {b} blocked by {key} "
                                  f"at {(left,right,south,north)}")

    def test_spawn_to_station_and_court(self):
        home = list(map(floor.center, floor.HOME))
        self.assertEqual(home[0], floor.START)
        self.walk(0, *home, (0, floor.EDGE+1))
        # Walk guide turns, not a newly computed path around a blocked turn.
        self.walk(0, floor.START, (0,-159), (42,-159), (42,-171), (36,-171),
                  (36,-177), (42,-177), (42,-207), (36,-207), (36,-219),
                  (24,-219), (24,-225), (0,-225), (0,-237), (4,-237))

    def test_bridge_grid_and_switchback_approaches(self):
        self.walk(0, floor.START, (57, floor.BRIDGE_Y))
        # The existing pier at the grid entrance is only 38.55 cm off-axis.
        self.walk(0, (19,-131), (19,-136), (23,-136), (23,-145), clearance=RADIUS)
        self.walk(0, floor.START, (0,-159), (54,-159), (54,stack.RAMPS[0]), (57,stack.RAMPS[0]))
        for layer, y in enumerate(stack.RAMPS, 1):
            self.walk(layer, (65,y), (67,y), (67,y+6), (54,y+6))
            if layer < len(stack.RAMPS):
                down = stack.RAMPS[layer]
                self.walk(layer, (54,y+6), (54,down), (57,down))

    def test_ladder_approaches_and_exits(self):
        for layer in floor.LAYERS:
            for x, y in floor.ladders(layer):
                for side in (-1, 1):
                    self.walk(layer, (x+side*1.45,y), (x,y))
                    self.walk(layer-1, (x,y), (x-side*.9,y))

    def test_annex_door_and_every_seeded_connection(self):
        for layer in floor.LAYERS:
            self.walk(layer, (0,maze.NORTH+3), maze.center(maze.ENTRY))
            graph, _, _ = maze._plan(layer, Random(maze._SEEDS[layer]))
            for cell, neighbors in graph.items():
                for other in neighbors:
                    if cell < other:
                        self.walk(layer, maze.center(cell), maze.center(other))

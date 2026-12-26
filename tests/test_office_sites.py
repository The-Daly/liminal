"""Check the furnished offices from their emitted geometry, without Unreal."""
import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import expedition_scene as scene
import threshold as floor
import threshold_fluorescence as lights
import threshold_furniture as furniture
import threshold_maze as maze
import threshold_stack as stack


CLEARANCE = .40


def blockers(layer):
    """Conservative world bounds of each rotated collision box, not the artwork."""
    for name, x, y, yaw in furniture.offices(layer):
        angle = math.radians(yaw)
        c, s = math.cos(angle), math.sin(angle)
        for u, v, w, d, h in furniture.BLOCKS[name]:
            cx, cy = x + c*u - s*v, y + s*u + c*v
            rx = (abs(c)*w + abs(s)*d)/2
            ry = (abs(s)*w + abs(c)*d)/2
            yield name, cx-rx, cy-ry, cx+rx, cy+ry


def annex_walk(layer):
    """Flood from the north door on a half-metre grid, without the maze graph."""
    side = maze.WIDTH * 2 + 1
    stride = side + 2
    grid = bytearray(stride * stride)
    for row in range(1, side+1):
        start = row*stride + 1
        grid[start:start+side] = b"." * side

    def block(west, south, east, north):
        left = max(0, math.ceil(2*(west - CLEARANCE - maze.WEST)))
        right = min(side-1, math.floor(2*(east + CLEARANCE - maze.WEST)))
        top = max(0, math.ceil(2*(maze.NORTH - north - CLEARANCE)))
        bottom = min(side-1, math.floor(2*(maze.NORTH - south + CLEARANCE)))
        if left > right or top > bottom:
            return
        fill = bytes(right-left+1)
        for j in range(top, bottom+1):
            start = (1+j)*stride + 1 + left
            grid[start:start+len(fill)] = fill

    for x, y, z, w, d, h, _ in maze.scenery(layer):
        if z-h/2 < 2 and z+h/2 > 0:
            block(x-w/2, y-d/2, x+w/2, y+d/2)
    for _, *bounds in blockers(layer):
        block(*bounds)

    def index(x, y):
        return (1 + round(2*(maze.NORTH-y))) * stride + 1 + round(2*(x-maze.WEST))

    door = index(0, maze.NORTH)
    if not grid[door]:
        raise AssertionError(f"Blocked annex doorway on layer {layer}")
    grid[door] = 1
    pending = [door]
    while pending:
        p = pending.pop()
        for q in (p-1, p+1, p-stride, p+stride):
            if grid[q] == ord("."):
                grid[q] = 1
                pending.append(q)
    return lambda x, y: grid[index(x, y)] == 1


class OfficeSiteTests(unittest.TestCase):
    def test_placed_assets_and_materials_exist(self):
        names = {name for layer in floor.LAYERS for name, *_ in furniture.offices(layer)}
        self.assertEqual(names, set(furniture.BLOCKS))
        for name, boxes in furniture.BLOCKS.items():
            self.assertTrue(boxes, name)
            for box in boxes:
                self.assertTrue(all(map(math.isfinite, box)), name)
                self.assertGreater(min(box[2:]), 0, name)
        names.update(name for name, *_ in furniture.waymarks(scene.ZONES))
        for name in sorted(names | {"SupplyBox", "ServiceLadder"}):
            with self.subTest(model=name):
                mesh = ROOT / "Content/Expedition/Models" / f"SM_LD_{name}.uasset"
                refs = set(re.findall(rb"/Game/(Expedition/\w+/M_\w+)", mesh.read_bytes()))
                self.assertTrue(refs, mesh)
                for ref in refs:
                    asset = ROOT / "Content" / (ref.decode("ascii") + ".uasset")
                    self.assertTrue(asset.is_file(), asset)
                if name.endswith("Tape"):
                    self.assertIn(b"Expedition/Models/M_Field_hazard", refs)

    def test_tape_only_on_final_approaches_and_points_home(self):
        # Allowed strips: the two station approaches and three faction entries.
        hubs = ("meg_archive_office", "bntg_broken_trader_kiosk", "clippers_route_wall")
        seen = set()
        for name, x, y, z, yaw in furniture.waymarks(scene.ZONES):
            self.assertIn(name, ("HomeTape", "WallTape"))
            if abs(x) <= 3 and 0 < floor.EDGE-y <= 15:
                approach, target = "office", (0, floor.EDGE)
            elif abs(x) <= 1 and 0 < y-scene.DOOR_Y <= 15:
                approach, target = "receiving", (0, scene.DOOR_Y)
            else:
                matches = [hub for hub in hubs if abs(y-scene.ZONES[hub][1]) <= 1
                           and 0 < abs(x-scene.ZONES[hub][0]) <= 20]
                self.assertEqual(len(matches), 1, (name, x, y))
                approach = matches[0]
                target = scene.ZONES[approach]
            seen.add(approach)
            if name == "WallTape":
                self.assertEqual(approach, "office")
                self.assertGreater(z, 0.5)
            else:
                self.assertTrue(0 < z < .02)
                angle = math.radians(yaw)
                toward = (target[0]-x)*math.cos(angle) + (target[1]-y)*math.sin(angle)
                self.assertGreater(toward, .9*math.dist(target, (x, y)), (name, x, y, yaw))
        self.assertEqual(seen, {"office", "receiving", *hubs})

    def test_home_route_and_interaction_points_clear_of_furniture(self):
        home = [floor.center(cell) for cell in floor.HOME] + [scene.HUB]
        for layer in floor.LAYERS:
            points = [(x, y) for _, _, x, y in stack.fixtures(layer)]
            points.extend(floor.ladders(layer))
            segments = [(p, p) for p in points]
            segments.append(((0, maze.NORTH), maze.center(maze.ENTRY)))
            if not layer:
                self.assertEqual(home[0], floor.START)
                segments.extend(zip(home, home[1:]))
            for name, left, bottom, right, top in blockers(layer):
                for a, b in segments:
                    x, y = a
                    u, v = b
                    self.assertTrue(x == u or y == v)
                    gap = max(left-max(x, u), min(x, u)-right, bottom-max(y, v), min(y, v)-top)
                    self.assertGreater(gap, CLEARANCE, (layer, name, a, b))

    def test_furnished_annexes_keep_rooms_and_cases_reachable(self):
        for layer in floor.LAYERS:
            with self.subTest(layer=layer):
                reached = annex_walk(layer)
                cases = [(key, x, y) for kind, key, x, y in stack.fixtures(layer)
                         if kind == "case" and y < maze.NORTH]
                self.assertEqual(len(cases), 16 if layer else 0)
                for key, x, y in cases:
                    self.assertTrue(reached(x, y), (key, x, y))
                for i in range(maze.SIZE):
                    for j in range(maze.SIZE):
                        self.assertTrue(reached(*maze.center((i, j))), (i, j))

    def test_outages_spare_entries_and_disable_lit_panels_in_failed_bays(self):
        for layer in floor.LAYERS:
            with self.subTest(layer=layer):
                entries = [floor.START, (0, floor.EDGE), (0, maze.NORTH), maze.center(maze.ENTRY)]
                entries.extend(floor.ladders(layer))
                entries.extend((x, y) for kind, _, x, y in stack.fixtures(layer) if kind == "gate")
                for x, y in entries:
                    self.assertFalse(lights.outage(x, y, layer), (x, y))
                    # The moving light pool samples nine snapped world positions.
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            a, b = (round(x/9)+dx)*9, (round(y/9)+dy)*9
                            self.assertFalse(lights.outage(a, b, layer), (a, b))
                failed = 0
                for x, y, z, _, _, _, key in maze.scenery(layer):
                    if key not in ("ballast", "ballast_dim"):
                        continue
                    dark = lights.outage(x, y, layer)
                    if y >= maze.NORTH - maze.STEP:
                        self.assertFalse(dark, (x, y))
                    if dark:
                        failed += 1
                        state = lights.fixture_state(x, y, z-layer*floor.DEPTH, key)
                        self.assertEqual(state, "Dead", (x, y))
                self.assertGreater(failed, 0)


if __name__ == "__main__":
    unittest.main()

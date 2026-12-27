"""Upper office routes and beacon clearances, without Unreal."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import convergence_sites as sites
import threshold as floor
import threshold_furniture as furniture


def obstacles():
    for x, y, z, w, d, h, _ in floor.walls():
        if z - h / 2 < 2 and z + h / 2 > .2:
            yield x, y, w / 2, d / 2
    for name, x, y, yaw in furniture.offices(0):
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for u, v, w, d, _ in furniture.BLOCKS[name]:
            yield (x + c*u - s*v, y + s*u + c*v,
                   (abs(c*w) + abs(s*d))/2, (abs(s*w) + abs(c*d))/2)


class ConvergenceSitesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boxes = tuple(obstacles())

    def assert_clear(self, a, b):
        # Sample at 10 cm or less, padding the 35 cm pawn by another 5 cm.
        steps = max(1, math.ceil(math.dist(a, b) * 10))
        for i in range(steps + 1):
            x = a[0] + (b[0] - a[0]) * i / steps
            y = a[1] + (b[1] - a[1]) * i / steps
            self.assertIsNone(floor.fall_target(x, y))
            for cx, cy, rx, ry in self.boxes:
                if abs(x - cx) < rx + .40 and abs(y - cy) < ry + .40:
                    self.fail(f"{a} to {b} blocked by {(cx, cy, rx, ry)}")

    def test_spacing_and_sightlines(self):
        self.assertEqual(len(sites.SITES), 3)
        self.assertEqual(len({s.name for s in sites.SITES}), 3)
        self.assertEqual(len({s.cell for s in sites.SITES}), 3)
        self.assertEqual(sites.RETURN, (0., -87.))
        self.assertEqual(sites.RETURN, floor.center(floor.LANDING))
        for site in sites.SITES:
            with self.subTest(site=site.name):
                p = site.x, site.y
                center = floor.center(site.cell)
                self.assertFalse(floor.room(site.cell))
                self.assertNotIn(site.cell, floor.HOME)
                offsets = sorted(abs(a-b) for a, b in zip(center, p))
                self.assertAlmostEqual(offsets[0], 1, delta=.25)
                self.assertLess(offsets[1], floor.STEP / 2)
                self.assertAlmostEqual(math.dist(p, site.approach), 1.6)
                self.assertTrue(any(
                    max(abs(site.x-x)-w/2, abs(site.y-y)-d/2) < 1
                    for x, y, z, w, d, h, key in floor.walls()
                    if key == "wallpaper" and h > 2
                ))
                self.assert_clear(center, site.approach)
                self.assert_clear(site.approach, p)
                self.assert_clear(center, p)
                for neighbor in floor.layout()[site.cell]:
                    u, v = floor.center(neighbor)
                    entrance = ((center[0] + u) / 2, (center[1] + v) / 2)
                    self.assert_clear(entrance, p)

    def test_walk_from_spawn_between_sites_and_back(self):
        graph = floor.layout()
        for site in (*sites.SITES, None):
            goal = site.cell if site else floor.LANDING
            toward = sites._routes(goal)
            for start in (floor.ORIGIN, floor.LANDING, *(s.cell for s in sites.SITES)):
                seen = set()
                cell = start
                while cell != goal:
                    self.assertNotIn(cell, seen)
                    seen.add(cell)
                    nxt = toward[cell]
                    self.assertIn(nxt, graph[cell])
                    self.assertFalse(floor.cuts(nxt))
                    self.assert_clear(floor.center(cell), floor.center(nxt))
                    cell = nxt
                if site and start == floor.ORIGIN:
                    self.assertLessEqual(15, len(seen) * floor.STEP)
                    self.assertLessEqual(len(seen) * floor.STEP, 40)

    def test_landmark_hints_and_arrival(self):
        for site in (*sites.SITES, None):
            for cell in floor.CELLS:
                text = sites.route_hint(*floor.center(cell), site)
                self.assertTrue(0 < len(text) <= 64, (cell, text))
                self.assertNotRegex(text.lower(), r"north|south|east|west|compass")
            if site:
                self.assertIn(site.name, sites.route_hint(*site.approach, site))
                self.assertNotIn(site.name, sites.route_hint(*site.approach, None))
        self.assertIn("station", sites.route_hint(*sites.RETURN, None))
        self.assertIn("desk", sites.route_hint(*floor.START, None))
        self.assertIn("sofa", sites.route_hint(*floor.START, sites.SITES[2]))
        self.assertIn("carpet", sites.route_hint(*floor.center(floor.SHAFTS[0]), None))


if __name__ == "__main__":
    unittest.main()

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from crash_site import SITE as CRASH
from office_traces import TRACES
from outpost_site import SITE, WALLS, DOOR_X
import threshold as floor
import threshold_fluorescence as lights
import threshold_furniture as furniture
import threshold_maze as maze
from threshold_stack import fixtures

if __package__:
    from .test_ingress_sites import SITES, bay, bounds, walk
else:
    from test_ingress_sites import SITES, bay, bounds, walk


class OutpostSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boxes = list(maze.scenery(SITE.layer))

    def test_isolated_bay_without_a_claim(self):
        x, y = SITE.x, SITE.y
        self.assertIn(SITE.layer, (2, 3))
        self.assertEqual(bay(x, y), (9, 1))
        for other in (*SITES, CRASH):
            self.assertGreater(math.hypot(x-other.x, y-other.y), 100, other)
        for trace in TRACES.values():
            self.assertGreater(math.hypot(x-trace.x, y-trace.wall_y), 100)
        for _, key, u, v in fixtures(SITE.layer):
            self.assertGreater(math.hypot(x-u, y-v), 50, key)
        for name, u, v, _ in furniture.offices(SITE.layer):
            self.assertGreater(math.hypot(x-u, y-v), 50, name)

    def test_clear_floor_and_unbroken_back_wall(self):
        x, y = SITE.x, SITE.y
        half, depth = 3.4, 2.5+7+1
        carpet = 0.
        contact = set()
        for box in self.boxes:
            _, _, z, _, _, height, key = box
            left, bottom, right, top = bounds(box)
            if left < x-half and right > x+half:
                if key == "wallpaper" and height >= maze.HEIGHT and abs(bottom-y) < .0001:
                    contact.add(key)
                if key == "skirting" and abs(bottom-y+.015) < .0001 and abs(z+height/2-.108) < .0001:
                    contact.add(key)
                    continue
            overlap = max(0, min(right,x+half)-max(left,x-half)) * max(0, min(top,y)-max(bottom,y-depth))
            if key == "carpet" and abs(z+height/2) < .0001:
                carpet += overlap
            elif z-height/2 < 2.6 and z+height/2 > 0:
                self.assertAlmostEqual(overlap, 0, msg=box)
        self.assertEqual(contact, {"wallpaper", "skirting"})
        self.assertAlmostEqual(carpet, 2*half*depth)
        self.assertTrue(any(key.startswith("ballast") and abs(px-x)+w/2 < 3
                            and y-4.9 < py-d/2 < py+d/2 < y
                            and lights.fixture_state(px,py,z-SITE.layer*floor.DEPTH,key) == "Bright"
                            for px,py,z,w,d,_,key in self.boxes))

    def test_proposed_door_and_returns_allow_walk_in_and_out(self):
        x, y = SITE.x, SITE.y
        # Include both skirting faces in the wall thickness. The trail is flat.
        proposed = [(x, y-1.25, .8, 6., 2.5, 1.6, "furniture")]
        for dx, dy, w, d in WALLS:
            proposed.append((x+dx, y+dy, 1.39, w+.03, d+.03, 2.78, "return"))
        reached = walk(SITE.layer, self.boxes+proposed)
        self.assertFalse(reached(x, y-1))
        for dx, dy in ((0,-9.5), (DOOR_X,-6), (DOOR_X,-5), (0,-3.75), (-2,-3.75), (2,-3.75)):
            self.assertTrue(reached(x+dx,y+dy), (dx, dy))
        # Centre of this bay and its only neighbour to the south.
        for cell in ((9, 1), (9, 2)):
            self.assertTrue(reached(*maze.center(cell)), cell)

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from crash_site import KEY, SITE
from expedition_run import OFFICE_CASES, PART_CASES
from field_attachments import SCOPE
from ingress_sites import FINDS, LOCKERS, SCENES
from office_traces import TRACES
import threshold as floor
import threshold_fluorescence as lights
import threshold_maze as maze
from threshold_stack import fixtures

if __package__:
    from .test_ingress_sites import bay, bounds, walk
else:
    from test_ingress_sites import bay, bounds, walk


class CrashSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boxes = list(maze.scenery(SITE.layer))

    def test_existing_scope_claim_in_original_bay(self):
        self.assertEqual(SITE.layer, 3)
        self.assertIn((SITE.layer, KEY), OFFICE_CASES)
        self.assertEqual(PART_CASES[SITE.layer, KEY], SCOPE)
        self.assertNotIn(KEY, FINDS)
        self.assertEqual(TRACES[KEY].target, (SITE.x, SITE.y-3.8))
        self.assertEqual(sum(kind == "case" and key == KEY
                             for kind, key, *_ in fixtures(SITE.layer)), 1)
        _, layer, i, j = KEY.split("-")
        self.assertEqual(int(layer), SITE.layer)
        self.assertEqual(bay(SITE.x, SITE.y), (3+8*int(i), 3+8*int(j)))
        for other in (*SCENES, *FINDS.values(), *LOCKERS):
            if other.layer == SITE.layer or other in SCENES:
                self.assertGreater(math.hypot(SITE.x-other.x, SITE.y-other.y), 100, other)
        for key, trace in TRACES.items():
            if key == KEY:
                continue
            self.assertGreater(math.hypot(SITE.x-trace.x, SITE.y-trace.wall_y), 100)

    def test_wall_skirting_and_clear_skid_approach(self):
        x, y = SITE.x, SITE.y
        # 1.5 m either side of the car and 2 m beyond both skid ends.
        half, depth = 1.2+1.5, 6+2
        carpet = 0.
        contact = set()
        for box in self.boxes:
            _, _, z, _, _, height, key = box
            l, s, r, n = bounds(box)
            if l < x-half and r > x+half:
                if key == "wallpaper" and height >= maze.HEIGHT and abs(s-y) < .0001:
                    contact.add(key)
                if key == "skirting" and abs(s-y+.015) < .0001 and abs(z+height/2-.108) < .0001:
                    contact.add(key)
                    continue
            overlap = max(0, min(r,x+half)-max(l,x-half)) * max(0, min(n,y)-max(s,y-depth))
            if key == "carpet" and abs(z+height/2) < .0001:
                carpet += overlap
            elif z-height/2 < 2.4 and z+height/2 > 0:
                self.assertAlmostEqual(overlap, 0, msg=box)
        self.assertEqual(contact, {"wallpaper", "skirting"})
        self.assertAlmostEqual(carpet, 2*half*depth)
        self.assertTrue(any(key.startswith("ballast") and math.hypot(px-x,py-y+3.8) < 2
                            and lights.fixture_state(px,py,z-SITE.layer*floor.DEPTH,key) == "Bright"
                            for px,py,z,_,_,_,key in self.boxes))

    def test_rear_and_both_flanks_reachable_with_full_car_blocker(self):
        x, y = SITE.x, SITE.y
        car = (x, y-1.9, .8, 2.4, 3.8, 1.6, "car")
        reached = walk(SITE.layer, [*self.boxes, car])
        self.assertFalse(reached(x, y-2))
        for dx, dy in ((0, -5.5), (0, -6.5), (-2, -2), (2, -2)):
            self.assertTrue(reached(x+dx, y+dy), (dx, dy))

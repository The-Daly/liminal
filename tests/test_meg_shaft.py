"""Local geometry checks for the M.E.G. containment bay, without Unreal."""

from itertools import pairwise
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import meg_shaft as shaft


class ShaftTests(unittest.TestCase):
    def setUp(self):
        self.parts = tuple(shaft.boxes())

    def test_room_and_open_core(self):
        for x, y, z, w, d, h, key in self.parts:
            self.assertGreater(min(w, d, h), 0)
            self.assertTrue(11.9 <= x-w/2 < x+w/2 <= 19)
            self.assertTrue(-12.5 <= y-d/2 < y+d/2 <= -4.85)
            if key == "SetCollision":
                self.assertEqual((z, h), (1.58, .4))
            if z+h/2 > -3.97:
                self.assertTrue(x+w/2 <= 14.1 or x-w/2 >= 16.8
                                or y+d/2 <= -10.1 or y-d/2 >= -8.15, key)

    def test_door_and_perimeter_walk(self):
        # Sweep a square wider than the 35 cm eye sphere along both routes
        # from the west entry to the north ladder stance.
        path = ((11.9, -6.1), (12.95, -6.1), (12.95, -11.3), (15.45, -11.3),
                (17.95, -11.3), (17.95, -6.1), (12.95, -6.1))
        for (a, b), (c, e) in pairwise(path):
            for x, y, z, w, d, h, key in self.parts:
                if z+h/2 <= .02:
                    continue
                space = max(x-w/2-max(a,c), min(a,c)-x-w/2,
                            y-d/2-max(b,e), min(b,e)-y-d/2)
                self.assertGreater(space, .4, (key, x, y, a, b))

    def test_ladder_target_and_guard(self):
        (name, x, y, z, yaw), = shaft.props()
        self.assertEqual((name, z, yaw), ("ServiceLadder", -4., 90.))
        self.assertAlmostEqual(x, 15.45)
        self.assertAlmostEqual(y, -10.27)
        for px, py, pz, w, d, h, key in self.parts:
            if abs(px-x) <= w/2 and py+d/2 >= -11.3 and py-d/2 <= -10.4:
                self.assertLess(pz+h/2, .6, key)
        for px, py in ((13.825, -9), (17.075, -9), (x, -7.875), (x, y),
                       (14.5, -10.375), (16.5, -10.375)):
            self.assertTrue(any(k == "SetCollision" and abs(px-a) <= w/2
                                and abs(py-b) <= d/2 for a,b,_,w,d,_,k in self.parts))

    def test_fixed_worklights_and_warm_depth(self):
        lights = tuple(shaft.lamps())
        self.assertEqual(sum(z > 0 for _, _, z, _, _ in lights), 4)
        self.assertTrue(any(13.8 < x < 17.1 and -10.4 < y < -7.85 and -4 < z < -2
                            and r > g > b and power > 0
                            for x,y,z,(r,g,b),power in lights))

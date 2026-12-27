"""World-space checks of both ramp cheeks, including the rotated end faces."""
import math
from pathlib import Path
import sys
import unittest
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import threshold as floor
import threshold_stack as stack


def corners(piece):
    x, _, z, w, _, h, _, pitch = piece
    angle = math.radians(pitch)
    c, s = math.cos(angle), math.sin(angle)
    for u in (-w/2, w/2):
        for v in (-h/2, h/2):
            yield x+c*u-s*v, z+s*u+c*v


def covers(piece, x, z):
    """Inverse of UE pitch, in the XZ plane of a single wall face."""
    cx, _, cz, w, _, h, _, pitch = piece
    angle = math.radians(pitch)
    c, s = math.cos(angle), math.sin(angle)
    u = (x-cx)*c+(z-cz)*s
    v = (z-cz)*c-(x-cx)*s
    return abs(u) <= w/2+1e-8 and abs(v) <= h/2+1e-8


class RampSeams(unittest.TestCase):
    def setUp(self):
        self.parts = list(stack.ramp_parts())

    def sides(self):
        for layer,y in enumerate(stack.RAMPS):
            for side in (-1,1):
                parts = [p for p in self.parts if p[6] in ("wallpaper","skirting")
                         and 0 < (p[1]-y)*side < 2]
                walls = [p for p in parts if p[6] == "wallpaper"]
                trim = [p for p in parts if p[6] == "skirting"]
                self.assertTrue(walls and trim)
                yield -layer*floor.DEPTH, y, walls, trim

    def test_no_ears_or_intrusion_at_either_landing(self):
        for _, y, walls, trim in self.sides():
            for piece in walls+trim:
                xz = list(corners(piece))
                self.assertGreaterEqual(min(x for x,z in xz), 57-1e-7)
                self.assertLessEqual(max(x for x,z in xz), 65+1e-7)
                inner = abs(piece[1]-y)-piece[4]/2
                self.assertGreaterEqual(inner, 1.4825-1e-7)
                if piece in walls:
                    self.assertAlmostEqual(inner, 1.52)
                else:
                    self.assertLess(inner, 1.52)
                    self.assertGreaterEqual(inner+piece[4], 1.52-1e-7)

    def test_carpet_to_ceiling_coverage(self):
        # The slabs are .18 m thick normal to the grade, not vertically.
        half = .09/math.cos(math.radians(stack.PITCH))
        for base, _, walls, trim in self.sides():
            for i in range(801):
                x = 57+i/100
                grade = base-floor.DEPTH*i/800
                foot, head = grade-.11+half, grade+2.95-half
                with self.subTest(base=base, x=x):
                    self.assertTrue(any(covers(p,x,foot) and covers(p,x,head) for p in walls))
                    self.assertTrue(any(covers(p,x,foot-.004) and covers(p,x,foot+.08)
                                        for p in trim))

    def test_oblique_skirt_cuts_hidden_by_flat_returns(self):
        for _, y, _, trim in self.sides():
            slope, = [p for p in trim if p[7] == stack.PITCH]
            caps = [p for p in trim if not p[7]]
            points = list(corners(slope))
            for end in (points[:2], points[2:]):
                # Both vertices inside a single rectangular return guarantee
                # the entire inclined cut is behind it, including at eye level.
                cap, = [p for p in caps if all(covers(p,*point) for point in end)]
                self.assertLess(abs(cap[1]-y)-cap[4]/2, abs(slope[1]-y)-slope[4]/2-.001)

    def test_walk_grade_ceiling_and_fixture_schedule_unchanged(self):
        self.assertEqual(stack.RAMPS, (-153.,-171.,-189.))
        self.assertTrue(all(len(p)==8 for p in self.parts))
        for layer, y in enumerate(stack.RAMPS):
            mid = -(layer+.5)*floor.DEPTH
            pieces = [p for p in self.parts if abs(p[1]-y)<2 and p[6] not in ("wallpaper","skirting")]
            self.assertEqual(Counter(p[6] for p in pieces), dict(carpet=1, acoustic=1,
                             trim_zero=19, ballast=2, ballast_dim=1))
            for key, dz in (("carpet",-.11),("acoustic",2.95)):
                self.assertIn((61,y,mid+dz,stack.LENGTH+.15,3.4,.18,key,stack.PITCH),pieces)
            face = mid+2.95-.09*stack.LENGTH/8
            for i in (-4.5,.5,4.5):
                key = "ballast_dim" if i==.5 else "ballast"
                self.assertIn((61+i*.5,y,face-i*floor.DEPTH/16-.004,stack.LENGTH/16-.012,
                               1.188,.005,key,stack.PITCH),pieces)


if __name__ == "__main__":
    unittest.main()

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from character_regions import VOLUMES, region_contacts, regions


class PatrolRegionTests(unittest.TestCase):
    def test_reference_geometry_and_point_queries(self):
        expected = set("crown nape ears eyes jaws throat neck shoulder_l shoulder_r "
                       "upper_back lower_back groin buttocks armpit_l armpit_r "
                       "head thorax stomach arm_l arm_r leg_l leg_r".split())
        self.assertEqual(set(VOLUMES), expected)
        for zone, pieces in VOLUMES.items():
            with self.subTest(zone=zone):
                for piece in pieces:
                    self.assertEqual(len(piece.center), 3)
                    self.assertEqual(len(piece.radii), 3)
                    self.assertTrue(all(map(math.isfinite, piece.center + piece.radii)))
                    self.assertGreater(min(piece.radii), 0)
                self.assertTrue(any(region_contacts(p.center, p.center) == [(0, zone)]
                                    for p in pieces))

    def test_patrol_pose_landmarks(self):
        for point, zone in (
            ((-.193, .211, .973), "arm_l"), ((-.053, -.274, .851), "arm_r"),
            ((-.061, .125, .500), "leg_l"), ((.006, -.129, .500), "leg_r"),
            ((.008, -.079, 1.651), "ears"), ((.008, .079, 1.651), "ears"),
            ((.010, 0, 1.760), "crown"), ((0, 0, 1.515), "neck"),
        ):
            with self.subTest(zone=zone):
                self.assertEqual(regions(point, point), [zone])

    def test_order_and_detail_precedence(self):
        for height, labels in ((1.668, ["eyes", "head"]), (1.510, ["throat", "neck"]),
                               (1.289, ["thorax", "upper_back"]),
                               (1.065, ["stomach", "lower_back"])):
            a, b = (-.5, 0, height), (.5, 0, height)
            self.assertEqual(regions(a, b), labels)
            self.assertEqual(regions(b, a), labels[::-1])
            contacts = region_contacts(a, b)
            self.assertEqual([zone for _, zone in contacts], labels)
            self.assertEqual(contacts, sorted(contacts))
            self.assertTrue(all(0 <= t <= 1 for t, _ in contacts))

    def test_closed_segment_fractions(self):
        center = (.010, 0, 1.734)
        top = (.010, 0, 1.773)
        outside = (.010, 0, 1.812)
        self.assertAlmostEqual(region_contacts(outside, center)[0][0], .5)
        self.assertAlmostEqual(region_contacts(outside, top)[0][0], 1)
        self.assertEqual(region_contacts(center, outside), [(0, "crown")])
        self.assertEqual(regions((-.2, 0, top[2]), (.2, 0, top[2])), ["crown"])
        self.assertEqual(regions(outside, (.01, 0, 1.78)), [])
        self.assertEqual(regions(outside, outside), [])

    def test_repeated_pieces_are_merged(self):
        self.assertEqual(regions((0, .2, 1.651), (0, -.2, 1.651)), ["ears", "head"])
        self.assertEqual(regions((0, -.14, .7), (.04, -.15, .18)), ["leg_r"])

    def test_invalid_points(self):
        for point in ((0, 1), (0, 1, 2, 3), (math.nan, 0, 0), (0, math.inf, 0)):
            with self.assertRaises(ValueError):
                region_contacts(point, (0, 0, 0))


if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from character_coverage import VOLUMES, coverage, gear_contacts


class CharacterCoverageTests(unittest.TestCase):
    def test_contact_fractions_and_ties(self):
        start, end = (-.4, 0, 1.25), (.4, 0, 1.25)
        gear = {"extended_front", "front", "soft_front", "back"}
        contacts = gear_contacts(start, end, gear)
        ids = [item for _, item in contacts]
        self.assertEqual(ids, ["front", "extended_front", "soft_front", "back"])
        self.assertEqual(coverage(start, end, gear), ids)
        for (t, _), x in zip(contacts, (-.184, -.184, -.161, .153)):
            self.assertAlmostEqual(start[0] + t * (end[0] - start[0]), x)
        self.assertAlmostEqual(gear_contacts(end, start, gear)[0][0], (.4 - .178) / .8)
        inside = (-.17, 0, 1.25)
        self.assertEqual(gear_contacts(inside, inside, {"front"}), [(0.0, "front")])
        self.assertEqual(gear_contacts(start, (-.184, 0, 1.25), gear),
                         [(1.0, "front"), (1.0, "extended_front")])

    def test_registry_and_art_rings(self):
        self.assertEqual(set(VOLUMES), {
            "front", "extended_front", "back", "side_l", "side_r", "soft_front",
            "soft_back", "soft_l", "soft_r", "neck", "groin", "helmet", "visor",
        })
        for gear, pieces in VOLUMES.items():
            with self.subTest(gear=gear):
                self.assertTrue(pieces)
                for prism in pieces:
                    self.assertLess(prism.lo, prism.hi)
                    outline = prism.outline
                    for i, (a, b) in enumerate(outline):
                        c, d = outline[(i + 1) % len(outline)]
                        for x, y in outline:
                            self.assertGreaterEqual((c - a) * (y - b) - (d - b) * (x - a), -1e-12)
                    for depth, ring in zip((prism.lo, prism.hi), prism.rings()):
                        self.assertEqual(len(ring), len(outline))
                        for vertex in ring:
                            self.assertEqual(vertex[prism.axis], depth)
                            self.assertEqual(coverage(vertex, vertex, {gear}), [gear])

    def test_order_and_independent_removal(self):
        a, b = (-1, 0, 1.25), (1, 0, 1.25)
        order = ["front", "soft_front", "soft_back", "back"]
        gear = set(order)
        self.assertEqual(coverage(a, b, gear), order)
        self.assertEqual(coverage(b, a, gear), order[::-1])
        for item in order:
            self.assertEqual(coverage(a, b, gear - {item}), [g for g in order if g != item])
        self.assertEqual(coverage(a, b, set()), [])
        self.assertEqual(coverage(a, b, {"body"}), [])
        self.assertEqual(gear, set(order))

    def test_front_cuts_and_projection_miss(self):
        gear = {"front", "extended_front", "soft_front"}
        self.assertEqual(coverage((-.4, 0, 1.07), (0, 0, 1.07), gear),
                         ["extended_front", "soft_front"])
        self.assertEqual(coverage((-.4, .11, 1.36), (0, .11, 1.36), gear), ["soft_front"])
        self.assertEqual(coverage((-.4, 0, 1.25), (0, 0, 1.25), gear),
                         ["front", "extended_front", "soft_front"])
        # The segment reaches the outline only after leaving the depth interval.
        self.assertEqual(coverage((-.25, .35, 1.23), (0, 0, 1.23), gear), [])

    def test_wearer_left_is_positive_y_and_sides_are_partial(self):
        gear = {"side_l", "side_r", "soft_l", "soft_r"}
        a, b = (0, 1, 1.2), (0, -1, 1.2)
        self.assertEqual(coverage(a, b, gear), ["side_l", "soft_l", "soft_r", "side_r"])
        self.assertEqual(coverage(b, (0, 0, 1.2), gear), ["side_r", "soft_r"])
        self.assertEqual(coverage((.1, 1, 1.2), (.1, 0, 1.2), gear), ["soft_l"])
        self.assertEqual(coverage((0, 1, 1.36), (0, 0, 1.36), gear), [])

    def test_compound_shells_and_overlaps(self):
        gear = set(VOLUMES)
        self.assertEqual(coverage((-.4, 0, 1.66), (0, 0, 1.66), gear), ["visor"])
        self.assertEqual(coverage((-.065, .2, 1.67), (-.065, -.2, 1.67), {"visor"}), ["visor"])
        self.assertEqual(coverage((-.4, .08, 1.67), (-.11, .08, 1.67), gear), [])
        self.assertEqual(coverage((-.4, 0, 1.70), (.4, 0, 1.70), gear), ["visor", "helmet"])
        self.assertEqual(coverage((0, 0, 2), (0, 0, 1.62), gear), ["helmet"])
        self.assertEqual(coverage((0, .5, 1.47), (0, -.5, 1.47), gear), ["neck"])
        self.assertEqual(coverage((0, 0, 1.47), (0, 0, 1.47), gear), [])
        self.assertEqual(coverage((-.4, 0, 1.02), (0, 0, 1.02), gear),
                         ["groin", "extended_front"])

    def test_closed_finite_segment(self):
        gear = {"front"}
        self.assertEqual(coverage((-.5, 0, 1.2), (-.19, 0, 1.2), gear), [])
        self.assertEqual(coverage((-.5, 0, 1.2), (-.184, 0, 1.2), gear), ["front"])
        self.assertEqual(coverage((-.17, 0, 1.2), (-.17, 0, 1.2), gear), ["front"])
        self.assertEqual(coverage((-.17, -.3, 1.38), (-.17, .3, 1.38), gear), ["front"])
        for bad in ((1, 2), (0, float("nan"), 0), (0, 0, float("inf"))):
            with self.assertRaises(ValueError):
                coverage(bad, (0, 0, 0), gear)


if __name__ == "__main__":
    unittest.main()

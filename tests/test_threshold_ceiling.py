import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from threshold_ceiling import fixtures


def overlaps(a, b, dimensions):
    return all(abs(a[k] - b[k]) < (a[k+3] + b[k+3])/2 - 1e-9
               for k in range(dimensions))


class ThresholdCeilingTests(unittest.TestCase):
    def test_module_contract(self):
        finishes = set()
        for i in range(-10, 11):
            for j in range(24):
                x, y = 6*i, -87 - 6*j
                boxes = list(fixtures(i, j, x, y))
                self.assertEqual(boxes, list(fixtures(i, j, x, y)))
                self.assertLessEqual(len(boxes), 30)
                slabs = [b for b in boxes if b[-1] == "acoustic"]
                self.assertEqual(slabs, [(x, y, 2.78 + .07, 6, 6, .14, "acoustic")])
                for u, v, z, w, d, h, key in boxes:
                    finishes.add(key)
                    self.assertGreater(min(w, d, h), 0)
                    self.assertLessEqual(abs(u-x) + w/2, 3 + 1e-9)
                    self.assertLessEqual(abs(v-y) + d/2, 3 + 1e-9)
                    self.assertGreaterEqual(z - h/2, 2.77)
        self.assertLessEqual(finishes, {"acoustic", "trim_zero", "skirting", "ballast", "ballast_dim"})
        self.assertTrue({"ballast", "ballast_dim"} <= finishes)

    def test_no_intersections_or_stripes_across_diffusers(self):
        boxes = [b for i in (1, 2) for j in (0, 1)
                 for b in fixtures(i, j, 6*i, -87 - 6*j)]
        for a, b in combinations(boxes, 2):
            self.assertFalse(overlaps(a, b, 3), (a, b))
        rails = [b for b in boxes if b[-1] in ("trim_zero", "skirting")]
        lamps = [b for b in boxes if b[-1].startswith("ballast")]
        self.assertEqual(len(lamps), 16)
        self.assertEqual({round(w/d) for _, _, _, w, d, _, _ in lamps}, {1, 2})
        for lamp in lamps:
            for rail in rails:
                self.assertFalse(overlaps(lamp, rail, 2), (lamp, rail))

    def test_grid_pitch_and_shared_seams(self):
        boxes = [b for i in (0, 1) for j in (0, 1)
                 for b in fixtures(i, j, 6*i, 6*j) if b[-1] == "trim_zero"]
        # Sample away from the lamps. A seam must be one tee, not a doubled bar.
        vertical = sorted(x for x, y, _, w, d, _, _ in boxes if w < d and abs(y) < d/2)
        expected = [round(-2.7 + .6*n, 3) for n in range(20)]
        self.assertEqual([round(x, 3) for x in vertical], expected)
        horizontal = [(y, d) for x, y, _, w, d, _, _ in boxes if w > d and x == 0]
        for n in range(-4, 15):
            seam = [(y, d) for y, d in horizontal if abs(y - n*.6) < .01]
            self.assertAlmostEqual(sum(d for _, d in seam), .012)
            self.assertAlmostEqual(min(y - d/2 for y, d in seam), n*.6 - .006)
            self.assertAlmostEqual(max(y + d/2 for y, d in seam), n*.6 + .006)


if __name__ == "__main__":
    unittest.main()

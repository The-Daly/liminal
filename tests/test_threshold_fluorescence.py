import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import threshold
from threshold_ceiling import fixtures
from threshold_fluorescence import bulb, weak_ballast


class ThresholdFluorescenceTests(unittest.TestCase):
    def test_pit_and_every_light_that_can_reach_it_stay_exact(self):
        for i in range(2, 10):
            for j in range(2, 11):
                expected = (285, 355, 420, 460, 335)[(3*i + 7*j) % 5]
                self.assertEqual(bulb(i, j, threshold.patch(i, j)),
                                 (expected, (.94, 1., .71), 45, 640))

    def test_floor_is_static_bounded_and_independent_of_build_order(self):
        state = random.getstate()
        colors = set()
        for i, j in sorted(threshold.CELLS):
            kind = threshold.patch(i, j)
            strength, rgb, source, reach = bulb(i, j, kind)
            self.assertEqual((strength, rgb, source, reach), bulb(i, j, kind))
            self.assertEqual((source, reach), (45, 640))
            low, high = (155, 260) if kind == "basin" else (270, 470)
            self.assertTrue(low <= strength <= high, (i, j, strength))
            r, g, b = rgb
            self.assertTrue(.92 <= r <= .97 and g == 1 and .67 <= b <= .77)
            colors.add(rgb)
        self.assertGreater(len(colors), 50)
        self.assertEqual(random.getstate(), state)

    def test_weak_pairs_only_under_existing_dim_panels(self):
        weak = [(i, j) for i, j in threshold.CELLS if weak_ballast(i, j) != 1.]
        self.assertIn(len(weak), (2, 3))
        for i, j in weak:
            self.assertEqual(threshold.patch(i, j), "long")
            self.assertTrue(.9 <= weak_ballast(i, j) < 1.)
            self.assertIn("ballast_dim", {box[-1] for box in fixtures(i, j, 0, 0)})


if __name__ == "__main__":
    unittest.main()

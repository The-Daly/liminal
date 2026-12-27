import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import threshold
import threshold_atrium
import threshold_maze as maze
from threshold_ceiling import fixtures
from threshold_fluorescence import atrium_lamps, bulb, emitter, fixture_state, weak_ballast


class ThresholdFluorescenceTests(unittest.TestCase):
    def test_gallery_grade_feathers_only_at_dark_top_approach(self):
        from threshold_fluorescence import gallery_exposure
        self.assertEqual(gallery_exposure(-512.35, -309.45, 0), .68)
        self.assertEqual(gallery_exposure(-474, -309, 0), .34)
        self.assertEqual(gallery_exposure(-468, -309, 0), 0.)
        self.assertEqual(gallery_exposure(-512, -309, 1), 0.)
        self.assertEqual(gallery_exposure(-512, -292, 0), 0.)
        self.assertEqual(gallery_exposure(*threshold.START, 0), 0.)

    def test_office_entry_falls_between_dimmer_and_cooler_pools(self):
        def panels(j):
            for x, y, z, w, d, h, key in fixtures(0, j, *threshold.center((0, j))):
                if key.startswith("ballast"):
                    state = fixture_state(x, y, z, key)
                    yield emitter(x, y, z+h/2, w, d, 0., state)

        state = random.getstate()
        near, far = list(panels(5)), list(panels(4))
        self.assertEqual((len(near), len(far)), (4, 4))
        self.assertEqual(near, list(panels(5)))
        self.assertEqual(state, random.getstate())
        self.assertGreater(len({p[4] for p in near}), 1)
        self.assertLess(max(p[4] for p in near), .85*min(p[4] for p in far))
        self.assertLess(max(p[5][2] for p in near), min(p[5][2] for p in far))
        self.assertLess(max(p[6] for p in near), min(p[6] for p in far))
        for *_, power, tint, reach in near + far:
            self.assertTrue(65 < power < 175)
            self.assertTrue(.77 < tint[2] < tint[1] == 1.)
            self.assertTrue(580 < reach <= 640)

    def test_gallery_piers_recover_gradually_without_relighting_outages(self):
        for layer, cell in enumerate(maze._PASSAGES):
            cx, cy = maze.center(cell)
            east = maze._plan(layer, random.Random(maze._SEEDS[layer]))[1][cell]
            z = maze.HEIGHT - layer*threshold.DEPTH
            w, d = (2.32, .48) if east else (.48, 2.32)
            for side in (-4.5, 4.5):
                rows = []
                for i in range(8):
                    u = (i - .5)*maze.STEP/2
                    x, y = (cx+u, cy+side) if east else (cx+side, cy-u)
                    if i < 4:
                        if layer == 0:
                            self.assertEqual(fixture_state(x, y, z-.029, "ballast_dim"), "Dead")
                        continue
                    rows.append(emitter(x, y, z, w, d, 0., "Bright"))
                self.assertLess(rows[1][4], .35*(925-68*layer))
                for first, second in zip(rows, rows[1:]):
                    self.assertTrue(0 < first[4] < second[4])
                    self.assertTrue(750 < first[6] < second[6] <= 960)

    def test_atrium_softens_side_washes_only_at_existing_positions(self):
        lamps = list(threshold_atrium.lamps())
        tuned = list(atrium_lamps(lamps))
        self.assertEqual(len(tuned), len(lamps))
        changed = set()
        for before, after in zip(lamps, tuned):
            self.assertEqual(before[:3]+before[4:], after[:3]+after[4:])
            if before != after:
                self.assertTrue(.5*before[3] < after[3] < .85*before[3])
                changed.add(before[:3])
        self.assertEqual(changed, {(83, -120, 4), (94, -135, 4)})

    def test_pit_and_every_light_that_can_reach_it_stay_exact(self):
        for i in range(2, 10):
            for j in range(2, 11):
                expected = (285, 355, 420, 460, 335)[(3*i + 7*j) % 5]
                self.assertEqual(bulb(i, j, threshold.patch(i, j)),
                                 (expected, (.94, 1., .71), 45, 640))
                for x, y, z, w, d, h, key in fixtures(i, j, *threshold.center((i, j))):
                    if key.startswith("ballast"):
                        light = emitter(x, y, z+h/2, w, d, 0., "Bright")
                        self.assertEqual(light[4:], (expected*.36*(.84 if w < .8 else 1.),
                                                     (.94, 1., .71), 640))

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

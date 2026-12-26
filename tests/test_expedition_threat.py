import math
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from expedition_threat import PARTS, Stalker


class StalkerTests(unittest.TestCase):
    def test_unobserved_patrol_reverses_and_flickers_without_warning(self):
        stalker = Stalker()
        positions, flickers = [], set()
        for _ in range(320):
            self.assertIs(stalker.tick(.125, 120, 0, 0), False)
            self.assertEqual(stalker.warning, "")
            self.assertEqual(stalker.y, 0)
            positions.append(stalker.x)
            flickers.add(stalker.flicker)
        self.assertLess(min(positions), -10)
        self.assertGreater(max(positions), 10)
        self.assertEqual(flickers, {True, False})

    def test_warning_precedes_detection_and_flicker_extends_range(self):
        stalker = Stalker()
        for _ in range(35):
            self.assertFalse(stalker.tick(.125, stalker.x + 15, 0, 100))
            self.assertFalse(stalker.flicker)
            self.assertTrue(stalker.warning)
            self.assertLess(stalker.x, 0)
        before = stalker.x
        self.assertFalse(stalker.tick(.125, before + 15, 0, 100))
        self.assertTrue(stalker.flicker)
        self.assertGreater(stalker.x, before)
        # An acquired target remains visible when the lights settle.
        before = stalker.x
        self.assertFalse(stalker.tick(1.5, before + 15, 0, 100))
        self.assertFalse(stalker.flicker)
        self.assertGreater(stalker.x, before)

    def test_false_sighting_does_not_change_pursuit_or_kill(self):
        steady, low = Stalker(), Stalker()
        for _ in range(36):
            for stalker, sanity in ((steady, 100), (low, 30)):
                self.assertIs(stalker.tick(.125, stalker.x + 22, 0, sanity), False)
            self.assertEqual((steady.x, steady.y), (low.x, low.y))
        self.assertTrue(low.flicker)
        self.assertTrue(low.warning)
        self.assertEqual(steady.warning, "")

    def test_escape_returns_to_patrol_point_then_resumes(self):
        stalker = Stalker()
        self.assertFalse(stalker.tick(1, 6, 8, 100))
        self.assertAlmostEqual(math.hypot(stalker.x, stalker.y), 4.2)
        self.assertGreater(stalker.y, 0)
        self.assertTrue(stalker.warning)
        for _ in range(3):
            self.assertFalse(stalker.tick(1, -22, -8, 100))
        self.assertEqual((stalker.x, stalker.y), (0, 0))
        self.assertFalse(stalker.tick(.1, 100, 100, 100))
        self.assertNotEqual(stalker.x, 0)
        self.assertEqual(stalker.y, 0)

    def test_chase_closes_then_warns_then_strikes_once(self):
        for rate in (10, 30, 60, 120):
            with self.subTest(rate=rate):
                stalker = Stalker()
                strikes = []
                for frame in range(rate * 6):
                    if stalker.tick(1 / rate, 9, 0, 100):
                        self.assertLessEqual(abs(stalker.x - 9), 1.6)
                        strikes.append(frame / rate)
                    elif not strikes:
                        self.assertTrue(stalker.warning)
                self.assertEqual(len(strikes), 1)
                self.assertAlmostEqual(strikes[0], (9 - 1.6) / 4.2 + 1.25,
                                       delta=2 / rate)

    def test_close_spawn_hitch_and_dodge_reset_windup(self):
        stalker = Stalker()
        self.assertIs(stalker.tick(5, 0, 0, 0), False)
        self.assertTrue(stalker.warning)
        self.assertFalse(stalker.tick(1, 0, 0, 0))
        self.assertFalse(stalker.tick(.25, 4, 0, 0))
        self.assertFalse(stalker.tick(.25, stalker.x, stalker.y, 0))
        self.assertFalse(stalker.tick(1, stalker.x, stalker.y, 0))
        self.assertIs(stalker.tick(.25, stalker.x, stalker.y, 0), True)

    def test_chase_is_confined_and_cannot_strike_across_boundary(self):
        for sx in (-1, 1):
            for sy in (-1, 1):
                corner = 24 * sx, 8 * sy
                for outside in ((24.01 * sx, 8 * sy), (24 * sx, 8.01 * sy)):
                    with self.subTest(outside=outside):
                        stalker = Stalker()
                        for _ in range(80):
                            target = sx * min(24, abs(stalker.x) + 8), sy * 8
                            self.assertFalse(stalker.tick(.1, *target, 100))
                            self.assertLessEqual(abs(stalker.x), 24)
                            self.assertLessEqual(abs(stalker.y), 8)
                            if math.dist((stalker.x, stalker.y), corner) <= 1.6:
                                break
                        self.assertLessEqual(math.dist((stalker.x, stalker.y), outside), 1.6)
                        self.assertFalse(stalker.tick(.1, *corner, 100))
                        self.assertFalse(stalker.tick(1, *corner, 100))
                        self.assertFalse(stalker.tick(.5, *outside, 100))
                        self.assertLess(abs(stalker.x), 22)

    def test_box_silhouette_is_grounded_and_connected(self):
        self.assertIsInstance(PARTS, list)
        self.assertTrue(0 < len(PARTS) <= 14)
        for box in PARTS:
            x, y, z, dx, dy, dz, color = box
            self.assertTrue(all(math.isfinite(v) for v in box[:6]))
            self.assertGreater(min(dx, dy, dz), 0)
            self.assertGreaterEqual(z - dz / 2, 0)
            self.assertIn(color, {"ink", "metal", "bone", "glow", "alarm"})
        self.assertAlmostEqual(min(p[2] - p[5] / 2 for p in PARTS), 0)
        remaining = set(PARTS)
        connected = [remaining.pop()]
        while connected:
            a = connected.pop()
            for b in remaining.copy():
                if all(abs(a[i] - b[i]) <= (a[i + 3] + b[i + 3]) / 2 + 1e-9
                       for i in range(3)):
                    remaining.remove(b)
                    connected.append(b)
        self.assertFalse(remaining)


if __name__ == "__main__":
    unittest.main()

"""M.E.G. west interiors: local metre bounds and clear approaches, no Unreal."""
import ast
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import meg_west as west


class WestRooms(unittest.TestCase):
    def test_boxes_keep_both_passages_clear(self):
        tree = ast.parse((ROOT / "scripts/unreal_expedition_build.py").read_text(encoding="utf-8-sig"))
        palette = next(ast.literal_eval(node.value) for node in tree.body
                       if isinstance(node, ast.Assign) and
                       any(getattr(target, "id", "") == "PALETTE" for target in node.targets))
        rooms = ((-12.5, -7.), (-5.55, -2.35), (-2.35, 1.8))
        for x, y, z, w, d, h, key in west.boxes():
            self.assertIn(key, {*palette, "SetCollision"})
            self.assertGreater(min(w, d, h), 0.)
            self.assertGreaterEqual(z-h/2, -1e-6)
            self.assertTrue(-9 <= x-w/2 < x+w/2 <= -4, (key, x, w))
            self.assertTrue(any(lo <= y-d/2 and y+d/2 <= hi for lo, hi in rooms), (key, y, d))

    def test_props_have_matching_eye_blockers(self):
        props = list(west.props())
        self.assertIn(("Locker", -8.45, -.3, 0., 180), props)
        blocks = [b for b in west.boxes() if b[-1] == "SetCollision"]
        for name, x, y, z, yaw in props:
            self.assertTrue((ROOT / "Content/Expedition/Models" / f"SM_LD_{name}.uasset").is_file())
            self.assertEqual(z, 0.)
            self.assertEqual(sum(b[:3] == (x, y, 1.58) and b[5] == .4 for b in blocks), 1)

    def test_counter_access_and_three_clear_sightlines(self):
        boxes = tuple(west.boxes())
        self.assertTrue(any((x, y+d/2, z) == (-4.25, -7., 1.15) and key == "ochre"
                            for x, y, z, _, d, _, key in boxes))
        for x, y, z, w, d, h, key in boxes:
            if z+h/2 < .1 or z-h/2 > 1.95:
                continue
            # 1.2 m clear through the middle, right up to the west fixtures.
            for center, end in ((-3.95, -7.65), (-.3, -8.05)):
                if x+w/2 > end:
                    self.assertGreaterEqual(abs(y-center)-d/2, .60, (x, y, key))
        self.assertEqual(len(west.LANES), 3)
        for lane in west.LANES:
            self.assertTrue(any(x == lane and y < -11.8 and w >= .69 and key == "bone"
                                for x, y, z, w, d, h, key in boxes))
            for x, y, z, w, d, h, key in boxes:
                if -11.85 < y+d/2 and y-d/2 < -7 and abs(x-lane) < w/2+.20:
                    self.assertFalse(z-h/2 < 1.65 and z+h/2 > 1.45, (lane, key, y))
            self.assertTrue(any(x == lane and y < -11 and power > 0
                                for x, y, z, color, power in west.lamps()))


if __name__ == "__main__":
    unittest.main()

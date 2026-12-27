"""Keep the Level 0 traversal and dressing changes reproducible without the editor."""
from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import threshold_furniture as furniture
from threshold_travel import jump_height, JUMP_HEIGHT, JUMP_TIME


class OfficePlayTests(unittest.TestCase):
    def test_jump_clamps_to_ground_and_lands_symmetrically(self):
        for t in (-1, 0, JUMP_TIME, JUMP_TIME + .001):
            self.assertEqual(jump_height(t), 0)
        self.assertEqual(jump_height(JUMP_TIME / 2), JUMP_HEIGHT)
        for frame_rate in (20, 30, 60, 120):
            for frame in range(1, int(JUMP_TIME * frame_rate)):
                t = frame / frame_rate
                self.assertAlmostEqual(jump_height(t), jump_height(JUMP_TIME - t))
                self.assertGreater(jump_height(t), 0)
                self.assertLessEqual(jump_height(t), JUMP_HEIGHT)

    def test_desk_silhouettes_and_tea_setting(self):
        offices = [list(furniture.offices(layer)) for layer in range(4)]
        self.assertNotIn("Chairs", {name for name, *_ in offices[1]})
        assets = Counter(name for floor in offices for name, *_ in floor)
        self.assertEqual(assets["Chairs"], 1)
        desks = ("OfficeDesk", "OfficeSecretary", "OfficeDrafting", "OfficeTyping")
        for index, floor in enumerate(offices):
            placed = [(model, x, y) for model, x, y, _ in floor if model in desks]
            self.assertEqual(placed[0][0], desks[index])
            self.assertGreaterEqual(len({model for model, *_ in placed}), 2)
            for i, (model, x, y) in enumerate(placed):
                for other, a, b in placed[:i]:
                    if model == other:
                        self.assertGreater((x-a)**2 + (y-b)**2, 20**2)

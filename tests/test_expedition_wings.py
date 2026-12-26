import ast
import math
import sys
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from expedition_wings import scenery
from service_halls_plan import WINGS


def _palette():
    # Read only the literal: importing the builder would require the Unreal editor.
    path = SCRIPTS / "unreal_expedition_build.py"
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "PALETTE" for t in node.targets
        ):
            return set(ast.literal_eval(node.value))
    raise AssertionError("Missing expedition build palette")


def _touching(a, b):
    return all(abs(a[i] - b[i]) <= (a[i + 3] + b[i + 3]) / 2 + 1e-9
               for i in range(3))


class ExpeditionWingTests(unittest.TestCase):
    def test_plan_coverage_and_budget(self):
        palette = _palette()
        self.assertTrue(WINGS)
        for name in WINGS:
            with self.subTest(wing=name):
                boxes = scenery(name)
                self.assertIsInstance(boxes, list)
                self.assertGreaterEqual(len(boxes), 70)
                self.assertLessEqual(len(boxes), 200)
                self.assertEqual(len({b[:6] for b in boxes}), len(boxes))
                for box in boxes:
                    self.assertIsInstance(box, tuple)
                    self.assertEqual(len(box), 7)
                    self.assertTrue(all(math.isfinite(v) for v in box[:6]), box)
                    self.assertGreater(min(box[3:6]), 0, box)
                    self.assertIn(box[6], palette)

    def test_whole_boxes_clear_cross_and_fit_room(self):
        for name in WINGS:
            corners = set()
            for box in scenery(name):
                with self.subTest(wing=name, box=box):
                    x, y, z, dx, dy, dz, _ = box
                    for center, span in ((x, dx), (y, dy)):
                        self.assertGreater(abs(center) - span / 2, 3.6)
                        self.assertLessEqual(abs(center) + span / 2, 10)
                    self.assertGreaterEqual(z - dz / 2, 0)
                    self.assertLessEqual(z + dz / 2, 4.4)
                    corners.add((x > 0, y > 0))
            self.assertEqual(len(corners), 4, name)

    def test_suspended_parts_have_a_path_to_the_floor(self):
        for name in WINGS:
            with self.subTest(wing=name):
                boxes = scenery(name)
                grounded = [b for b in boxes if abs(b[2] - b[5] / 2) < 1e-9]
                remaining = set(boxes).difference(grounded)
                while grounded:
                    support = grounded.pop()
                    attached = {b for b in remaining if _touching(support, b)}
                    remaining -= attached
                    grounded.extend(attached)
                self.assertFalse(remaining, remaining)

    def test_distinct_repeatable_landmarks(self):
        layouts = set()
        for name in WINGS:
            boxes = scenery(name)
            layouts.add(tuple(sorted(b[:6] for b in boxes)))
            self.assertEqual(boxes, scenery(name))
            boxes.clear()
            self.assertTrue(scenery(name))
        self.assertEqual(len(layouts), len(WINGS))
        self.assertEqual(scenery("main_service_spine"), [])


if __name__ == "__main__":
    unittest.main()

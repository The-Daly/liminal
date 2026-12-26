import ast
import math
import sys
import unittest
from itertools import product
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from expedition_viewmodel import MUZZLE, PARTS


def _palette():
    # The editor builder imports Unreal, so inspect its literal without executing it.
    path = SCRIPTS / "unreal_expedition_build.py"
    for node in ast.parse(path.read_text(encoding="utf-8-sig")).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "PALETTE" for t in node.targets
        ):
            return set(ast.literal_eval(node.value))
    raise AssertionError("Missing expedition palette")


def _project(x, y, z):
    # Normalized screen coordinates, 90-degree horizontal FOV at 16:9.
    return .5 + y / (2 * x), .5 - (16 / 9) * z / (2 * x)


def _bounds(box):
    return [(c - size / 2, c + size / 2) for c, size in zip(box[:3], box[3:6])]


def _entry(box, direction):
    # Clip a camera ray against each slab to check for hidden sight paint.
    near, far = 0, math.inf
    for (lo, hi), component in zip(_bounds(box), direction):
        a, b = sorted((lo / component, hi / component))
        near, far = max(near, a), min(far, b)
    return near if near <= far else math.inf


class ExpeditionViewmodelTests(unittest.TestCase):
    def test_actor_budget_and_palette(self):
        palette = _palette()
        self.assertIsInstance(PARTS, list)
        self.assertTrue(0 < len(PARTS) <= 38)
        self.assertEqual(len({p[:6] for p in PARTS}), len(PARTS))
        for box in PARTS:
            with self.subTest(box=box):
                self.assertIsInstance(box, tuple)
                self.assertEqual(len(box), 7)
                self.assertTrue(all(math.isfinite(v) for v in box[:6]))
                self.assertGreater(min(box[3:6]), 0)
                self.assertIn(box[6], palette)

    def test_camera_clearance_and_framing(self):
        crosses_bottom = False
        for box in PARTS:
            with self.subTest(box=box):
                bounds = _bounds(box)
                self.assertGreater(bounds[0][0], .1)
                corners = [_project(*point) for point in product(*bounds)]
                self.assertTrue(all(u > .55 and v > .55 for u, v in corners))
                self.assertTrue(any(u < 1 and v < 1 for u, v in corners))
                # The sleeve must continue out of frame rather than float.
                if box[-1] == "blue":
                    crosses_bottom |= any(u < 1 and v >= 1 for u, v in corners)
        self.assertTrue(crosses_bottom)

    def test_front_sight_is_small_and_visible(self):
        emissive = {"amber", "glow", "alarm", "mint"}
        sight, = [box for box in PARTS if box[-1] in emissive]
        self.assertLess(max(sight[3:6]), .01)
        u, v = _project(*sight[:3])
        self.assertTrue(.55 < u < .67 and .55 < v < .65)
        self.assertEqual(min(PARTS, key=lambda box: _entry(box, sight[:3])), sight)

    def test_flash_anchor_is_just_ahead_of_the_nose(self):
        self.assertIsInstance(MUZZLE, tuple)
        x, y, z = MUZZLE
        nose = max(PARTS, key=lambda box: box[0] + box[3] / 2)
        self.assertTrue(0 < x - (nose[0] + nose[3] / 2) < .02)
        self.assertAlmostEqual(y, nose[1])
        self.assertAlmostEqual(z, nose[2])
        u, v = _project(*MUZZLE)
        self.assertTrue(.55 < u < .67 and .55 < v < .70)

    def test_no_detached_parts(self):
        remaining = set(PARTS)
        connected = [remaining.pop()]
        while connected:
            a = connected.pop()
            touching = {b for b in remaining if all(
                abs(a[i] - b[i]) <= (a[i + 3] + b[i + 3]) / 2 + 1e-9
                for i in range(3)
            )}
            remaining -= touching
            connected.extend(touching)
        self.assertFalse(remaining, remaining)


if __name__ == "__main__":
    unittest.main()

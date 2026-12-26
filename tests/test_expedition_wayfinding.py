import ast
import re
import sys
import unittest
from collections import deque
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import expedition_scene as scene
from expedition_wayfinding import signs
from service_halls_plan import CELL, WINGS, build_plan


NORMAL = {0: (1, 0), 90: (0, 1), 180: (-1, 0), -90: (0, -1)}


def flood(cells, starts):
    distances = dict.fromkeys(starts, 0)
    queue = deque(distances)
    while queue:
        x, y = queue.popleft()
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p in cells and p not in distances:
                distances[p] = distances[x, y] + 1
                queue.append(p)
    return distances


class WayfindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plates = signs()
        cls.cells, cls.zones = build_plan()
        cls.sites = {(round(x / CELL), round(y / CELL)) for x, y, *_ in cls.plates}

    def test_build_contract(self):
        # Read the real palette without importing Unreal's editor module.
        source = (ROOT / "scripts/unreal_expedition_build.py").read_text(encoding="utf-8")
        palette = next(ast.literal_eval(node.value) for node in ast.parse(source).body
                       if isinstance(node, ast.Assign) and node.targets[0].id == "PALETTE")
        self.assertEqual(self.plates, signs())
        self.assertLessEqual(len(self.plates), 125)
        self.assertEqual(len(self.sites), len(self.plates))
        self.assertTrue(self.sites <= self.cells)
        for x, y, z, yaw, text, color in self.plates:
            self.assertIn(yaw, NORMAL)
            self.assertIn(color, palette)
            self.assertTrue(1.5 <= z <= 2.1)
            self.assertLessEqual(len(text), 20)
            self.assertNotRegex(text, r"BOOTH|TICKET|HIDDEN")
            self.assertTrue(text.startswith("<") or text.endswith(">"))
            if "STABLE" in text:
                self.assertEqual(color, "mint")

    def test_shell_support_and_clear_view(self):
        walls = {(round(x, 3), round(y, 3), w, d) for x, y, z, w, d, h, c in scene.shell()
                 if h == 4.4 and c in ("bone", "cement")}
        obstacles = [(x, y, w, d) for x, y, z, w, d, h, c in scene.structure()
                     if z - h / 2 <= 2.3 and z + h / 2 >= 1.4 and max(w, d) < CELL]
        for x, y, z, yaw, text, _ in self.plates:
            nx, ny = NORMAL[yaw]
            with self.subTest(point=(x, y), text=text):
                w, d = (.2, 8.2) if nx else (8.2, .2)
                self.assertIn((round(x - nx * .125, 3), round(y - ny * .125, 3), w, d), walls)
                for a, b, width, depth in obstacles:
                    if abs(a - x - nx * 2) < 2 + width / 2:
                        self.assertGreaterEqual(abs(b - y - ny * 2), 2 + depth / 2)

    def test_arrows_shorten_actual_walking_paths(self):
        public = {k: p for k, p in self.zones.items() if k != scene.BOOTH}
        public.update(WINGS)
        routes = {k: flood(self.cells, [p]) for k, p in public.items()}
        seen = set()
        for x, y, _, yaw, text, _ in self.plates:
            i, j = round(x / CELL), round(y / CELL)
            nx, ny = NORMAL[yaw]
            labels = re.split(r" \| |  ", text.strip("< >"))
            for label, direction in ((labels[0], -1), (labels[-1], 1)):
                if (direction == -1 and not text.startswith("<")) or (
                        direction == 1 and not text.endswith(">")):
                    continue
                goal = scene.STABLE if label == "STABLE" else next(
                    key for key in public if label in scene.LABELS[key])
                seen.add(goal)
                route = routes[goal]
                step = (i + direction * ny, j - direction * nx)
                self.assertEqual(route[step], route[i, j] - 1, (text, i, j))
        self.assertEqual(seen, set(public))

    def test_recovery_and_spacing(self):
        gap = flood(self.cells, self.sites)
        self.assertLessEqual(max(gap.values()), 12)
        self.assertIn((0, 1), self.sites)
        stable = [(round(x / CELL), round(y / CELL)) for x, y, _, _, text, _ in self.plates
                  if "STABLE" in text]
        distance = flood(self.cells, stable)
        self.assertLessEqual(distance[self.zones[scene.BOOTH]], 5)
        self.assertLessEqual(max(distance.values()), 20)


if __name__ == "__main__":
    unittest.main()

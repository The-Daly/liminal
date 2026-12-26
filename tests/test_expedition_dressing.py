import json
import math
import sys
import unittest
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from expedition_dressing import scenery


ZONES = {
    "abandoned_theater_corner",
    "utility_room_cluster",
    "fogged_storage_bay",
    "main_service_spine",
    "crawlspace_route",
}
PALETTE = set("ink metal bone amber teal rust olive skin blue white red".split())


def touching(a, b):
    return all(abs(a[i] - b[i]) <= (a[i + 3] + b[i + 3]) / 2 + 1e-9
               for i in range(3))


class ExpeditionDressingTests(unittest.TestCase):
    def test_only_requested_seed_zones(self):
        seed = ROOT / "data/seed/level_layouts.seed.json"
        layouts = json.loads(seed.read_text(encoding="utf-8"))
        level = next(row for row in layouts if row["level_id"] == "level1_service_halls")
        ids = {zone["zone_id"] for zone in level["zones"]}
        self.assertEqual({zone for zone in ids if scenery(zone)}, ZONES)
        for zone in (ids - ZONES) | {"", "theater", "storage", "utility", "unknown"}:
            self.assertEqual(scenery(zone), [], zone)

    def test_box_contract_and_clearance(self):
        for zone in ZONES:
            with self.subTest(zone=zone):
                boxes = scenery(zone)
                self.assertIsInstance(boxes, list)
                self.assertTrue(0 < len(boxes) <= 120)
                corners = set()
                for box in boxes:
                    self.assertIsInstance(box, tuple)
                    x, y, z, dx, dy, dz, color = box
                    self.assertIn(color, PALETTE)
                    self.assertTrue(all(math.isfinite(n) for n in box[:6]))
                    self.assertGreater(min(dx, dy, dz), 0)
                    for center, size in ((abs(x), dx), (abs(y), dy)):
                        self.assertGreaterEqual(center - size / 2, 4, box)
                        self.assertLessEqual(center + size / 2, 10, box)
                    self.assertGreaterEqual(z - dz / 2, 0, box)
                    self.assertLessEqual(z + dz / 2, 4.4, box)
                    corners.add((x > 0, y > 0))
                self.assertEqual(len(corners), 4)

    def test_boxes_meet_without_interpenetration(self):
        for zone in ZONES:
            with self.subTest(zone=zone):
                for a, b in combinations(scenery(zone), 2):
                    separated = any(abs(a[i] - b[i]) >= (a[i + 3] + b[i + 3]) / 2 - 1e-9
                                    for i in range(3))
                    self.assertTrue(separated, (a, b))

    def test_no_floating_details(self):
        for zone in ZONES:
            with self.subTest(zone=zone):
                boxes = scenery(zone)
                supported = [p for p in boxes if p[2] - p[5] / 2 < 1e-9
                             or p[2] + p[5] / 2 > 4.4 - 1e-9]
                remaining = set(boxes) - set(supported)
                while supported:
                    box = supported.pop()
                    attached = {p for p in remaining if touching(p, box)}
                    remaining -= attached
                    supported.extend(attached)
                self.assertFalse(remaining, remaining)

    def test_distinct_geometry_and_fresh_results(self):
        shapes = set()
        for zone in ZONES:
            boxes = scenery(zone)
            shapes.add(tuple(sorted(box[:6] for box in boxes)))
            self.assertEqual(boxes, scenery(zone))
            boxes.clear()
            self.assertTrue(scenery(zone))
        self.assertEqual(len(shapes), len(ZONES))


if __name__ == "__main__":
    unittest.main()

import math
import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_posts import scenery


ZONES = ("hub", "meg_archive_office", "bntg_broken_trader_kiosk", "clippers_route_wall")
PALETTE = set("ink metal bone amber teal rust olive skin blue white red".split())


def _touching(a, b):
    return all(abs(a[i] - b[i]) <= (a[i + 3] + b[i + 3]) / 2 + 1e-9
               for i in range(3))


class ExpeditionPostsTests(unittest.TestCase):
    def test_box_contract_and_budget(self):
        for zone in ZONES:
            with self.subTest(zone=zone):
                boxes = scenery(zone)
                self.assertIsInstance(boxes, list)
                self.assertGreater(len(boxes), 0)
                self.assertLess(len(boxes), 170)
                self.assertEqual(len({box[:6] for box in boxes}), len(boxes))
                for box in boxes:
                    self.assertIsInstance(box, tuple)
                    self.assertEqual(len(box), 7)
                    self.assertTrue(all(math.isfinite(v) for v in box[:6]), box)
                    self.assertGreater(min(box[3:6]), 0, box)
                    self.assertIn(box[6], PALETTE)

    def test_full_extents_and_clear_corridor(self):
        for zone in ZONES:
            xmin, xmax, ymax = (8, 11, 7) if zone == "hub" else (5, 10, 9)
            sides = set()
            for box in scenery(zone):
                with self.subTest(zone=zone, box=box):
                    x, y, z, dx, dy, dz, _ = box
                    self.assertGreaterEqual(x - dx / 2, xmin)
                    self.assertLessEqual(x + dx / 2, xmax)
                    self.assertLessEqual(abs(y) + dy / 2, ymax)
                    self.assertGreaterEqual(z - dz / 2, 0)
                    self.assertLessEqual(z + dz / 2, 4.4)
                    if zone != "hub":
                        self.assertGreater(abs(y) - dy / 2, 1.6)
                    sides.add(y > 0)
            self.assertEqual(sides, {False, True}, zone)

    def test_no_floating_details(self):
        # Trace contact from the floor through shelves, wall panels and props.
        for zone in ZONES:
            with self.subTest(zone=zone):
                boxes = scenery(zone)
                grounded = [b for b in boxes if abs(b[2] - b[5] / 2) < 1e-9]
                remaining = set(boxes).difference(grounded)
                while grounded:
                    support = grounded.pop()
                    attached = {b for b in remaining if _touching(support, b)}
                    grounded.extend(attached)
                    remaining -= attached
                self.assertFalse(remaining, remaining)

    def test_distinct_repeatable_layouts(self):
        layouts = set()
        for zone in ZONES:
            boxes = scenery(zone)
            layouts.add(tuple(sorted(b[:6] for b in boxes)))
            self.assertEqual(boxes, scenery(zone))
            boxes.clear()
            self.assertTrue(scenery(zone))
        self.assertEqual(len(layouts), len(ZONES))
        self.assertEqual(scenery("main_service_spine"), [])


if __name__ == "__main__":
    unittest.main()

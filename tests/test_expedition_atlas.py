import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import expedition_atlas as atlas
from expedition_guide import Guide
from expedition_scene import HUB, floor
from service_halls_plan import CELL, RANGE, WINGS, build_plan


class ExpeditionAtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.svg = atlas.render()
        cls.root = ET.fromstring(cls.svg)
        cls.groups = cls.root.findall("./{*}g[@data-metres]")
        cls.wings = [g for g in cls.groups if g.get("data-kind") == "wing"]

    def test_checked_in_sheet_matches_generator(self):
        self.assertEqual(atlas.OUTPUT.read_text(encoding="utf-8"), self.svg,
                         "Regenerate the sheet with python scripts/expedition_atlas.py")
        nav = self.root.find("./{*}g[@id='navigation']")
        controls = " ".join(t.text for t in nav.findall("{*}text"))
        self.assertIn("N cycles", controls)
        self.assertIn("R guides you to Stable", controls)
        self.assertIn("Optional wing", [t.text for t in self.root.findall("{*}text")])

    def test_floor_matches_every_scene_cell(self):
        # Expand the SVG's horizontal runs back into the centers they cover.
        path = self.root.find("./{*}path[@id='floor']").get("d")
        centers = []
        for run in path.split("Z")[:-1]:
            x, y, width, height, back = map(int, re.findall(r"\d+", run))
            self.assertEqual((height, back, width % height), (atlas.STEP, width, 0))
            centers.extend((left + height // 2, y + height // 2)
                           for left in range(x, x + width, height))
        self.assertCountEqual(centers, map(atlas.page, floor()))
        self.assertLess(atlas.page((0, 1))[1], atlas.page((0, 0))[1])

    def test_markers_and_walks_match_guide(self):
        _, zones = build_plan()
        self.assertCountEqual([g.get("id") for g in self.groups if g not in self.wings],
                              [*zones, "hub", "range"])
        self.assertCountEqual([g.find("{*}text").text for g in self.wings], WINGS.keys())
        guide = Guide()
        for group in self.groups:
            key = group.get("id")
            name, detail = group.findall("{*}text")
            with self.subTest(name=name.text):
                if group in self.wings:
                    center = WINGS[name.text]
                elif key == "range":
                    center = RANGE[0]-2,RANGE[1]
                elif key == "hub":
                    center = tuple(round(axis / CELL) for axis in HUB)
                else:
                    center = zones[key]
                x, y = atlas.page(center)
                self.assertEqual(group.find("{*}g").get("transform"), f"translate({x} {y})")
                meters = int(group.get("data-metres"))
                self.assertTrue(detail.text.startswith(f"{meters:,} m"))
                if key not in ("hub", atlas.GATE):
                    hint = guide.hint(center[0] * CELL, center[1] * CELL, 0, atlas.GATE)
                    self.assertTrue(hint.endswith(f"| {meters} m"), hint)

    def test_route_overlays_match_cell_paths_and_distances(self):
        cells = set(floor())
        for group in self.groups:
            dest = tuple(map(int, group.get("data-cell").split(",")))
            route = atlas.route_path(cells, (0,0), dest)
            coords = [tuple(map(int,p.split())) for p in route[1:].split("L")]
            self.assertEqual(coords[0], atlas.page((0,0)))
            self.assertEqual(coords[-1], atlas.page(dest))
            self.assertEqual((len(coords)-1)*CELL, int(group.get("data-metres")))
            self.assertTrue(set(coords).issubset({atlas.page(p) for p in cells}))
            for (x,y),(u,v) in zip(coords,coords[1:]):
                self.assertEqual(abs(x-u)+abs(y-v),atlas.STEP)
            if group.get("data-kind")=="exit":
                overlay = self.root.find("./{*}path[@id='route-"+group.get("id")+"']")
                self.assertEqual(overlay.get("d"), route)

    def test_wing_labels_have_clear_space(self):
        # Reserve a two-line text box with room for fallback font metrics.
        cells = [atlas.page(p) for p in floor()]
        for group in self.wings:
            label = group.find("{*}text")
            x, y = int(label.get("x")), int(label.get("y"))
            width = len(label.text) * 15
            left = x - {"start": 0, "middle": width / 2, "end": width}[label.get("text-anchor")]
            with self.subTest(name=label.text):
                self.assertTrue(32 < left < left + width < 1768)
                self.assertTrue(158 < y - 24 < y + 32 < 1598)
                self.assertFalse(any(left - 6 < i < left + width + 6 and y - 30 < j < y + 38
                                     for i, j in cells))


if __name__ == "__main__":
    unittest.main()

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import expedition_scene as scene
import service_halls_plan as plan
from expedition_guide import Guide
from field_sites import DENS, marker, ration_sites
from hall_encounters import KINDS


class FieldSitesTests(unittest.TestCase):
    def test_optional_aisles_are_clear_of_the_main_route(self):
        self.assertEqual(tuple(DENS), KINDS)
        base, _ = plan._base_plan()
        floor = scene.floor()
        guide = Guide({key: d.cell for key, d in DENS.items()})
        for key, d in DENS.items():
            with self.subTest(key=key):
                x, y = d.cell
                dx, dy = d.axis
                for step in (-1, 0, 1):
                    self.assertIn((x + step*dx, y + step*dy), floor)
                self.assertGreater(min(math.dist(d.xy, (a*plan.CELL, b*plan.CELL))
                                       for a, b in base), 16)
                self.assertGreater(min(math.dist(d.xy, (p.x, p.y))
                                       for p in scene.stations()), 13)
                self.assertEqual(guide.hint(*d.xy, 0, key), "On site")
                self.assertIn("m", guide.hint(0, 0, 0, key))

    def test_two_search_targets_per_bay_and_unique_markers(self):
        sites = tuple(ration_sites())
        caches = [p for p in scene.stations() if p.action == "loot"]
        self.assertCountEqual((p.key for p in sites), scene.WINGS)
        labels = [marker("Tag", p.key) for p in caches] + [marker("Ration", p.key) for p in sites]
        self.assertEqual(len(set(labels)), len(labels))
        for site in sites:
            cache, = [p for p in caches if p.key == site.key]
            self.assertGreater(math.hypot(site.x-cache.x, site.y-cache.y), 2.9)
            for target in (site, cache):
                distance = lambda p: math.hypot(p.x-target.x, p.y-target.y-1.6)
                self.assertEqual(min((*scene.stations(), *sites), key=distance), target)

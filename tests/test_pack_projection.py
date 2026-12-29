"""Validate fitted thumbnails independent of the editor and viewport DPI."""
from itertools import product
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from armory_models import PARTS, PROFILES
from field_attachments import compatible_parts, slot_for
from pack_projection import BOUNDS, compose


class ThumbnailTests(unittest.TestCase):
    def test_layers_available_for_every_weapon_and_part(self):
        self.assertEqual(set(BOUNDS), set(PROFILES) | set(PARTS))
        for part in PARTS:
            path = ROOT / "Content/Expedition/PackIcons" / ("mounted_"+part+".uasset")
            self.assertTrue(path.is_file(), path)

    def test_each_combination_stays_inside_both_orientations(self):
        for weapon in PROFILES:
            options = {}
            for part in compatible_parts(weapon):
                options.setdefault(slot_for(part), [None]).append(part)
            for kit in product(*options.values()):
                parts = tuple(filter(None, kit))
                layers = list(compose(weapon, parts, 388, 90))
                turned = list(compose(weapon, parts, 90, 388, True))
                self.assertEqual([row[0] for row in layers], [weapon]+["mounted_"+p for p in parts])
                for (key, x, y, scale), rotated in zip(layers, turned, strict=True):
                    self.assertEqual(rotated, (key, -y, x, scale))
                    left, right, bottom, top = BOUNDS[key.removeprefix("mounted_")]
                    w, h = right-left, top-bottom
                    ratio = min(238/w,164/h)*scale
                    self.assertLessEqual(abs(x)+w*ratio/2, 194.001, weapon)
                    self.assertLessEqual(abs(y)+h*ratio/2, 45.001, weapon)

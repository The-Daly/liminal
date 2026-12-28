import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from armory_models import MESHES, PARTS
from armory_catalog import STUDIES
from drop_contact import KEYS, tile


class DropContactTests(unittest.TestCase):
    def test_every_carried_model_has_a_distinct_atlas_cell(self):
        exhibits = [key for key, row in STUDIES.items() if row.family == "Mounted"]
        self.assertCountEqual(KEYS, [*MESHES, *PARTS, *exhibits])
        self.assertEqual(KEYS.index("weapon_survey_rifle"), 68)
        cells = {tile(key) for key in KEYS}
        self.assertEqual(len(cells), len(KEYS))
        for x,y,w,h in cells:
            self.assertTrue(0 <= x < x+w <= 1 and 0 <= y < y+h <= 1)

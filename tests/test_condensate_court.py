import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_scene import shell
from expedition_wings import scenery
from service_halls_plan import CELL, WINGS


def intersects(a, b):
    return all(abs(a[i] - b[i]) < (a[i + 3] + b[i + 3]) / 2 - 1e-8 for i in range(3))


class CondensateCourtTests(unittest.TestCase):
    def test_walkable_aisles(self):
        # All nine cell centers stay connected, including under the pipe runs.
        for offset in (-CELL, 0, CELL):
            for aisle in ((offset, 0, 1.2, 1.2, 3 * CELL, 2.4),
                          (0, offset, 1.2, 3 * CELL, 1.2, 2.4)):
                for part in scenery("Condensate Court"):
                    self.assertFalse(intersects(part, aisle), (part, aisle))

    def test_equipment_clears_structure_and_other_parts(self):
        name = "Condensate Court"
        i, j = WINGS[name]
        boxes = scenery(name)
        for a, b in combinations(boxes, 2):
            self.assertFalse(intersects(a, b), (a, b))
        for x, y, z, dx, dy, dz, color in shell():
            local = (x - i * CELL, y - j * CELL, z, dx, dy, dz, color)
            if abs(local[0]) <= 2 * CELL and abs(local[1]) <= 2 * CELL:
                for part in boxes:
                    self.assertFalse(intersects(part, local), (part, local))


if __name__ == "__main__":
    unittest.main()

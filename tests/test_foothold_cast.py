import json
import math
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from foothold_cast import cast


PALETTE = set("ink metal bone amber teal rust olive skin blue white red".split())
HOMES = {
    "meg": "meg_archive_office",
    "bntg": "bntg_broken_trader_kiosk",
    "clippers": "clippers_route_wall",
}


def touching(a, b):
    return all(abs(a[i] - b[i]) <= (a[i + 3] + b[i + 3]) / 2 + 1e-9
               for i in range(3))


class FootholdCastTests(unittest.TestCase):
    def setUp(self):
        self.rows = cast()

    def test_exact_master_roster_and_dialogue(self):
        seed = ROOT / "data/seed/npc_roster.seed.json"
        roster = json.loads(seed.read_text(encoding="utf-8"))
        self.assertIsInstance(self.rows, list)
        self.assertEqual(len(self.rows), 21)
        self.assertEqual(len({row["id"] for row in self.rows}), 21)
        self.assertEqual(len({row["line"] for row in self.rows}), 21)
        self.assertEqual(
            [(row["id"], row["name"]) for row in self.rows],
            [(npc["npc_roster_id"], npc["display_name"]) for npc in roster],
        )
        for row, npc in zip(self.rows, roster):
            with self.subTest(npc=row["name"]):
                self.assertEqual(set(row), {"id", "name", "zone", "line", "parts"})
                self.assertTrue(row["line"].strip())
                self.assertEqual(row["line"].splitlines(), [row["line"]])
                self.assertIn(row["zone"], {"hub", *HOMES.values()})
                if npc["faction_id"] and row["name"] != "Marrow Vell":
                    self.assertEqual(row["zone"], HOMES[npc["faction_id"]])
        self.assertCountEqual(
            [row["name"] for row in self.rows if row["zone"] == "hub"],
            ["Marrow Vell", "Ozra Candle"],
        )

    def test_box_contract_and_placement_envelope(self):
        for row in self.rows:
            with self.subTest(npc=row["name"]):
                parts = row["parts"]
                self.assertIsInstance(parts, list)
                self.assertTrue(0 < len(parts) <= 24)
                for box in parts:
                    self.assertIsInstance(box, tuple)
                    x, y, z, dx, dy, dz, color = box
                    self.assertIn(color, PALETTE)
                    self.assertTrue(all(math.isfinite(v) for v in box[:6]))
                    self.assertGreater(min(dx, dy, dz), 0)
                    self.assertGreaterEqual(z - dz / 2, -1e-9)
                    self.assertGreaterEqual(x - dx / 2, -.50)
                    self.assertLessEqual(x + dx / 2, .30)
                    self.assertLessEqual(abs(y) + dy / 2, .40)
                height = max(p[2] + p[5] / 2 for p in parts)
                self.assertTrue(1.70 <= height <= 1.90)
                feet = [p for p in parts if abs(p[2] - p[5] / 2) < 1e-9]
                self.assertEqual(len(feet), 2)
                self.assertLess(feet[0][1] * feet[1][1], 0)
                self.assertLess(sum(p[0] for p in feet), 0)
                # Both eyes sit on the -X face of the head.
                head, = [p for p in parts if p[6] == "skin"]
                eyes = [p for p in parts if p[6] == "ink" and p[0] < head[0] - head[3] / 2
                        and abs(p[2] - head[2]) < .04 and touching(p, head)]
                self.assertEqual(len(eyes), 2)

    def test_no_detached_gear(self):
        for row in self.rows:
            with self.subTest(npc=row["name"]):
                parts = row["parts"]
                remaining = set(parts)
                self.assertEqual(len(remaining), len(parts))
                connected = [remaining.pop()]
                while connected:
                    box = connected.pop()
                    neighbors = {p for p in remaining if touching(p, box)}
                    remaining -= neighbors
                    connected.extend(neighbors)
                self.assertFalse(remaining, remaining)

    def test_unique_geometry_and_fresh_emissions(self):
        shapes = {tuple(sorted(p[:6] for p in row["parts"])) for row in self.rows}
        self.assertEqual(len(shapes), len(self.rows))
        self.assertEqual(cast(), self.rows)
        self.rows[0]["parts"].clear()
        self.assertTrue(cast()[0]["parts"])


if __name__ == "__main__":
    unittest.main()

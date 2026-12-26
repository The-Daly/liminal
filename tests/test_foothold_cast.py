import json
import math
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from foothold_cast import cast


HOMES = {
    "meg": "meg_archive_office",
    "bntg": "bntg_broken_trader_kiosk",
    "clippers": "clippers_route_wall",
}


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
                self.assertEqual(set(row), {"id","name","zone","line","model","team","height","width","yaw","patch"})
                self.assertTrue(row["line"].strip())
                self.assertEqual(row["line"].splitlines(), [row["line"]])
                self.assertIn(row["zone"], {"hub", *HOMES.values()})
                if npc["faction_id"] and row["name"] != "Marrow Vell":
                    self.assertEqual(row["zone"], HOMES[npc["faction_id"]])
        self.assertCountEqual(
            [row["name"] for row in self.rows if row["zone"] == "hub"],
            ["Marrow Vell", "Ozra Candle"],
        )

    def test_individual_presentation_and_faction_assignment(self):
        seed = json.loads((ROOT/"data/seed/npc_roster.seed.json").read_text(encoding="utf-8"))
        poses = set()
        for person, row in zip(seed, self.rows):
            self.assertEqual(row["team"], person["faction_id"] or "neutral")
            self.assertIn(row["patch"], ("leather","reflect","khaki"))
            self.assertLessEqual(abs(row["yaw"]), 15)
            self.assertTrue(.95 < row["height"] < 1.05)
            self.assertTrue(.93 < row["width"] < 1.07)
            poses.add((row["model"],row["team"],row["yaw"],row["height"],row["width"]))
        self.assertEqual(len(poses), 21)
        self.assertEqual({p[0] for p in poses}, {"Patrol","Worker","Scout"})
        self.rows[0]["model"] = ""
        self.assertTrue(cast()[0]["model"])


if __name__ == "__main__":
    unittest.main()

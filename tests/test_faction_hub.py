import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from expedition_panel import Terminal
from expedition_run import ExpeditionRun
from faction_hub import (BAYS, DISPATCH, DIVIDER, PIVOT, PROJECT, SOLIDS, STATION_START,
                         at_desk, board, station_name, station_opacity)
from starter_packs import ISSUE
from threshold import EDGE


class FactionHubTests(unittest.TestCase):
    def test_station_to_threshold(self):
        x, y, yaw = STATION_START
        self.assertEqual((x, y, yaw), (0., PIVOT[1], 0.))
        self.assertEqual(station_opacity(y, EDGE), 1.)
        samples = [station_opacity(EDGE+i, EDGE) for i in range(-1, 6)]
        self.assertEqual(samples, [0., 0., .15625, .5, .84375, 1., 1.])

    def test_resident_profiles_have_distinct_imported_models(self):
        self.assertEqual(BAYS.keys(), ISSUE.keys())
        models = {bay.model for bay in BAYS.values()}
        self.assertEqual(len(models), len(ISSUE))
        for name in models | {DIVIDER}:
            asset = ROOT / "Content" / "Expedition" / "Models" / f"SM_LD_{name}.uasset"
            self.assertTrue(asset.is_file(), asset)

    def test_locker_and_board_match_profile_on_reload(self):
        with tempfile.TemporaryDirectory() as folder:
            for team, pack in ISSUE.items():
                slot = Path(folder) / f"{team}.json"
                for _ in range(2):
                    run = ExpeditionRun(slot)
                    self.assertEqual(run.team, team)
                    self.assertIn(pack.faction.upper(), Terminal(run, "locker").display()[0])
                    self.assertIn(pack.faction.upper(), station_name(run.team))
                    self.assertEqual(board(run.team), PROJECT if team == "meg" else DISPATCH)

    def test_no_activation_in_aisle_at_ends_or_behind_backing(self):
        x, y = PIVOT
        self.assertTrue(at_desk(x-1.35, y+1.5))
        for point in ((0, y), (x+1, y), (x-1, y+2.1), (x-1, y-2.1)):
            self.assertFalse(at_desk(*point))

    def test_each_solid_clear_of_aisle_and_both_end_passages(self):
        # Nearest column faces are 3.65 metres to either side of the bay.
        for dx, dy, width, depth, height in SOLIDS:
            self.assertGreater(PIVOT[0]+dx-width/2, 3.)
            self.assertGreater(3.65-abs(dy)-depth/2, 1.5)
            self.assertLessEqual(height, 4.4)

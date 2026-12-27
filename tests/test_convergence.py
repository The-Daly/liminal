"""Cover reward integrity separately from the Unreal contact and camera drills."""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from convergence import Dispatch
from expedition_run import ExpeditionRun, TICKET


class DispatchTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_each_faction_requires_extraction_and_is_paid_once(self):
        for team, reward in (("meg", 180), ("bntg", 220), ("clippers", 160)):
            path = self.root / (team + ".json")
            run = ExpeditionRun(path)
            self.assertEqual(run.team, team)
            self.assertFalse(run.extract_dispatch())
            run.anchor_action()
            if team == "bntg":
                self.assertEqual(run.convergence.stage, "calibrate")
                self.assertFalse(run.extract_dispatch())
                run = ExpeditionRun(path)
                run.anchor_action()
            self.assertEqual(run.convergence.stage, "return")
            self.assertEqual(run._inventory.personal.quantity(TICKET), 0)
            self.assertFalse(run.anchor_action())
            self.assertIn(str(reward), run.extract_dispatch())
            again = ExpeditionRun(path)
            self.assertFalse(again.extract_dispatch())
            self.assertEqual(again._inventory.personal.quantity(TICKET), reward)
            self.assertIn("Tickets", again.status)
            self.assertIn("Deployed", again.deploy())
            self.assertFalse(again.anchor_action())
            again.die()
            self.assertEqual(ExpeditionRun(path).convergence.stage, "paid")

    def test_partial_capacity_or_io_failure_keeps_full_claim_pending(self):
        run = ExpeditionRun(self.root / "meg.json")
        run.anchor_action()
        locker = run._inventory.personal
        locker.add_item(run._registry, TICKET, 4900)
        self.assertIn("full", run.extract_dispatch())
        self.assertEqual(locker.quantity(TICKET), 4900)
        locker.clear()
        with patch.object(run, "_save", side_effect=OSError):
            self.assertIn("unavailable", run.extract_dispatch())
        self.assertEqual(run.convergence.stage, "return")
        self.assertEqual(run._inventory.personal.quantity(TICKET), 0)
        self.assertIn("180", run.extract_dispatch())
        self.assertIs(run._inventory.personal, run._profile.personal)

    def test_death_loses_unextracted_progress(self):
        run = ExpeditionRun(self.root / "clippers.json")
        run.anchor_action()
        self.assertEqual(run.convergence.state, "broken")
        run.office_tick(100000, 1)
        self.assertEqual(run.convergence.state, "active")
        self.assertFalse(run.extract_dispatch())

    def test_midnight_changes_site_not_profile(self):
        today = date(2026, 12, 31)
        old = Dispatch("clippers", today, "paid")
        self.assertEqual(old.refresh(today - timedelta(days=1)), old)
        new = Dispatch.load("clippers", old.record(), today + timedelta(days=1))
        self.assertEqual(new.stage, "assigned")
        self.assertNotEqual(new.site, old.site)
        with self.assertRaises(ValueError):
            Dispatch.load("meg", old.record(), today)
        with self.assertRaises(ValueError):
            Dispatch.load("meg", {**old.record(), "team":"meg", "stage":"calibrate"}, today)

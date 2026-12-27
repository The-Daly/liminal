import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_locker import contents, transfer
from expedition_run import ARMED_CASES, BATTERY, OFFICE_CASES, PART_CASES, SCRAP, TICKET, WATER, ExpeditionRun
from field_attachments import LIGHT, REFLEX, SCOPE
from starter_packs import ISSUE
from threshold_stack import fixtures
from office_traces import TRACES
from threshold_maze import scenery


class ThresholdLootTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"
        self.run = ExpeditionRun(self.path)

    def test_stocked_sites_match_the_depth_budget_and_preserve_travel(self):
        sites = set()
        for depth, expected in enumerate((0, 2, 4, 7)):
            cases = {(depth, key) for kind, key, *_ in fixtures(depth) if kind == "case"}
            sites.update(cases)
            self.assertEqual(len(cases & OFFICE_CASES), expected)
            self.assertEqual(sum(kind == "gate" for kind, *_ in fixtures(depth)), depth)
            for site in cases - OFFICE_CASES:
                self.assertEqual(self.run.search_office(*site), "No supplies here.")
        self.assertEqual(len(sites - OFFICE_CASES), 44)
        self.assertTrue(OFFICE_CASES <= sites)
        self.assertTrue(set(ARMED_CASES).isdisjoint(PART_CASES))
        self.assertEqual(self.run.pack, [])

    def test_traces_still_touch_a_partition_and_face_the_playable_side(self):
        self.assertEqual({site.layer for site in TRACES.values()}, {1, 2, 3})
        for key, site in TRACES.items():
            with self.subTest(key=key):
                self.assertIn((site.layer, key), OFFICE_CASES)
                self.assertIn(("case", key, *site.target), fixtures(site.layer))
                self.assertFalse(site.accessible(site.wall_y + .1))
                self.assertTrue(site.accessible(site.target[1] - 1))
                self.assertTrue(any(mat == "wallpaper" and h > 2.7
                                    and abs(y - depth/2 - site.wall_y) < .001
                                    and abs(x - site.x) + site.width/2 <= width/2
                                    for x, y, _, width, depth, h, mat in scenery(site.layer)))

    def test_parts_are_separate_single_claims_even_after_a_full_pack_or_restart(self):
        self.assertCountEqual(PART_CASES.values(), (LIGHT, REFLEX, SCOPE))
        for site, part in PART_CASES.items():
            run = ExpeditionRun(self.path)
            run._inventory.carried.max_slots = 0
            self.assertIn("full", run.search_office(*site))
            self.assertFalse(run.office_searched(site[1]))
            run = ExpeditionRun(self.path)
            self.assertIn("Looted", run.search_office(*site))
            saved = ExpeditionRun(self.path)
            self.assertEqual(saved._inventory.carried.quantity(part), 1)
            self.assertIn("already", saved.search_office(*site))

    def test_storing_the_last_mounted_part_releases_the_fitting_only_on_success(self):
        run = self.run
        run.in_office = True
        rifle = "weapon_survey_rifle"
        run.search_office(1, "annex-1-3-0")
        run.search_office(2, "annex-2-1-2")
        self.assertIn("mounted", run.set_attachment(rifle, LIGHT, True))
        with patch.object(Path, "replace", side_effect=OSError):
            self.assertIn("cancelled", transfer(run, LIGHT, withdraw=False))
        self.assertEqual(run.fittings, {rifle: (LIGHT,)})
        self.assertIn("Stored", transfer(run, LIGHT, withdraw=False))
        self.assertFalse(run.fittings)
        saved = ExpeditionRun(self.path)
        self.assertFalse(saved.fittings)
        self.assertEqual(saved._inventory.personal.quantity(LIGHT), 1)

    def test_each_starter_can_carry_the_drill_route_and_bank_both_lights(self):
        route = [(1, "annex-1-3-0"), (2, "annex-2-3-1"), (3, "annex-3-2-2"),
                 *PART_CASES, (3, "zero-3-0"), (3, "zero-3-2")]
        for team in ISSUE:
            with self.subTest(team=team):
                path = self.path.with_name(team + ".json")
                run = ExpeditionRun(path)
                run.in_office = True
                for site in route:
                    self.assertIn("Looted", run.search_office(*site))
                self.assertEqual(run._inventory.carried.quantity(TICKET), 45)
                self.assertIn("mounted", run.set_attachment("weapon_survey_rifle", LIGHT, True))
                self.assertIn("Deployed", run.deploy())
                self.assertIn("Bought", run.buy(LIGHT))
                self.assertIn("Extracted", run.extract(False))
                saved = ExpeditionRun(path)
                self.assertEqual(saved._inventory.carried.quantity(TICKET), 5)
                for remaining in (1, 0):
                    self.assertIn("Stored", transfer(saved, LIGHT, withdraw=False))
                    self.assertEqual(saved.fitted_count(LIGHT), remaining)
                self.assertIn("died", saved.office_tick(4000, 3))
                after_loss = ExpeditionRun(path)
                self.assertFalse(after_loss.fittings)
                self.assertEqual(after_loss._inventory.personal.quantity(LIGHT), 2)
                self.assertEqual(after_loss._inventory.carried.quantity(SCOPE), 0)

    def test_increasing_guarantees_and_deposit_before_first_deploy(self):
        expected = (
            {TICKET: 2, WATER: 1},
            {TICKET: 4, WATER: 1, BATTERY: 1},
            {TICKET: 7, WATER: 1, BATTERY: 2, SCRAP: 2},
        )
        for layer, items in enumerate(expected, 1):
            run = ExpeditionRun(self.path)
            self.assertTrue(run.search_office(layer, f" desk-{layer} ").startswith("Looted"))
            run = ExpeditionRun(self.path)
            self.assertEqual({key: n for key, _, n in run.pack}, items)
            self.assertIn("already", run.search_office(1, f"desk-{layer}"))
            self.assertEqual(run.deposit(), "Loot deposited.")
            self.assertEqual(run.deposit(), "Nothing to deposit.")
        run = ExpeditionRun(self.path)
        self.assertEqual(run._profile.run_history, [])
        self.assertEqual({key: n for key, _, n in contents(run)},
                         {TICKET: 13, WATER: 3, BATTERY: 3, SCRAP: 2})
        self.assertIn("already", run.search_office(3, "desk-1"))

    def test_capacity_rejection_does_not_pay_or_burn_cache(self):
        pack = self.run._inventory.carried
        slots, weight = pack.max_slots, pack.max_weight
        saved = self.path.read_bytes()
        for pack.max_slots, pack.max_weight in ((2, weight), (slots, .3)):
            self.assertIn("full", self.run.search_office(3, "cabinet"))
            self.assertEqual(self.run.pack, [])
            self.assertEqual(self.path.read_bytes(), saved)
        pack.max_slots, pack.max_weight = slots, weight
        self.assertTrue(self.run.search_office(3, "cabinet").startswith("Looted"))

    def test_only_successful_deploy_reopens_caches_and_kit_never_persists(self):
        run = self.run
        run.search_office(1, "arrival")
        pack = run._inventory.carried
        pack.max_slots = len(pack.stacks)
        self.assertIn("Deposit", run.deploy())
        self.assertIn("already", run.search_office(3, "arrival"))
        run = ExpeditionRun(self.path)
        self.assertIn("already", run.search_office(1, "arrival"))
        self.assertTrue(run.deploy().startswith("Deployed"))
        self.assertTrue(run.loot("arrival").startswith("Looted"))
        run.tick(60)
        before = run.pack, run.sanity
        self.assertFalse(run.search_office(1, "other").startswith("Looted"))
        self.assertEqual(run.office_tick(9000, 3), "")
        self.assertFalse(run.office_drink().startswith("Drank"))
        self.assertEqual((run.pack, run.sanity), before)
        self.assertEqual(ExpeditionRun(self.path).pack, [])
        run.extract(False)
        run = ExpeditionRun(self.path)
        self.assertTrue(run.search_office(1, "arrival").startswith("Looted"))
        self.assertEqual({key: n for key, _, n in run.pack}, {TICKET: 9, WATER: 3, SCRAP: 1})

    def test_office_water_and_warning_use_existing_sanity(self):
        run = self.run
        run.search_office(1, "desk")
        self.assertIn("full", run.office_drink())
        for layer, remaining in ((1, 94), (2, 86), (3, 74)):
            self.assertEqual(run.office_tick(60, layer), "")
            self.assertEqual(run.sanity, remaining)
        self.assertIn("Low", run.office_tick(220, 3))
        self.assertEqual(run.office_tick(5, 3), "")
        self.assertTrue(run.office_drink().startswith("Drank"))
        self.assertEqual(run.sanity, 54)
        self.assertEqual(run.office_drink(), "No Almond Water.")
        self.assertEqual(ExpeditionRun(self.path).pack, run.pack)

    def test_office_death_keeps_locker_and_claims_without_faking_field_history(self):
        run = self.run
        run.search_office(3, "drawer")
        self.assertTrue(transfer(run, TICKET, 3, withdraw=False).startswith("Stored"))
        self.assertTrue(run.office_tick(500, 3).startswith("You died"))
        for state in (run, ExpeditionRun(self.path)):
            self.assertFalse(state.active)
            self.assertEqual(state.sanity, 100)
            self.assertEqual(state.pack, [])
            self.assertEqual(contents(state), [(TICKET, "Old Movie Ticket", 3)])
            self.assertIn("already", state.search_office(3, "drawer"))
            self.assertEqual(state._profile.run_history, [])

    def test_invalid_inputs_do_not_mutate_inactive_state(self):
        run = self.run
        saved = self.path.read_bytes()
        for layer in (0, 4, True, 1.0, "1", None, []):
            self.assertFalse(run.search_office(layer, "desk").startswith("Looted"))
            self.assertEqual(run.office_tick(120, layer), "")
        for key in ("", "   ", None, 2, []):
            self.assertFalse(run.search_office(2, key).startswith("Looted"))
        for seconds in (0, -1, float("nan"), float("inf"), True, None):
            self.assertEqual(run.office_tick(seconds, 2), "")
        self.assertEqual((run.sanity, run.pack), (100, []))
        self.assertEqual(self.path.read_bytes(), saved)

    def test_failed_save_preserves_retry_and_does_not_reset_claims(self):
        run = self.run
        with patch.object(run, "_save", side_effect=OSError("disk full")):
            self.assertFalse(run.search_office(1, "box").startswith("Looted"))
            self.assertEqual(run.pack, [])
        self.assertTrue(run.search_office(1, "box").startswith("Looted"))
        run.office_tick(60, 1)
        before = run.pack, run.sanity, self.path.read_bytes()
        with patch.object(run, "_save", side_effect=OSError("disk full")):
            self.assertFalse(run.office_drink().startswith("Drank"))
            self.assertFalse(run.office_tick(9000, 2).startswith("You died"))
            self.assertFalse(run.deploy().startswith("Deployed"))
        self.assertFalse(run.active)
        self.assertEqual((run.pack, run.sanity, self.path.read_bytes()), before)
        self.assertIn("already", run.search_office(1, "box"))


if __name__ == "__main__":
    unittest.main()

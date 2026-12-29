"""Reservations against the real pack and the office save transaction."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_run import ExpeditionRun
from field_attachments import (ATTACHMENTS, DRIFT, HUSH, LIGHT, MUZZLES, OPTICS,
                               REFLEX, SCOPE, slot_for)


RIFLE = "weapon_survey_rifle"
PIPE = "weapon_pipe_shotgun"
SHORT = "weapon_sawed_off"
PISTOL = "weapon_service_pistol"
STUDY = "weapon_ld_m4a1"


class FieldAttachmentTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"
        self.run_state = ExpeditionRun(self.path)
        self.run_state.in_office = True

    def give(self, *items):
        for item in items:
            self.run_state._inventory.carried.add_item(self.run_state._registry, item)

    def test_compatibility_requires_carried_weapon_and_part_in_field(self):
        run = self.run_state
        self.assertEqual(OPTICS, {REFLEX: "Reflex", SCOPE: "Scope"})
        self.assertEqual(MUZZLES, {"attachment_hush": "Hush", "attachment_drift": "Drift"})
        self.assertEqual([slot_for(p) for p in ATTACHMENTS],
                         ["optic", "optic", "light", "muzzle", "muzzle"])
        self.assertIsNone(slot_for("unknown"))
        self.give(RIFLE)
        run._inventory.personal.add_item(run._registry, LIGHT)
        self.assertFalse(run.can_fit(RIFLE, LIGHT))
        run.set_attachment(RIFLE, LIGHT, True)
        self.give(*ATTACHMENTS)
        self.assertFalse(run.can_fit(PIPE, REFLEX))
        self.give(PIPE, SHORT, PISTOL)
        for weapon, allowed in ((RIFLE, (REFLEX, SCOPE, LIGHT, HUSH, DRIFT)), (PIPE, (REFLEX, LIGHT)),
                                (SHORT, (LIGHT,)), (PISTOL, ()), ("unknown", ())):
            self.assertEqual(tuple(p for p in ATTACHMENTS if run.can_fit(weapon, p)), allowed)
        run.set_attachment(PIPE, SCOPE, True)
        run.set_attachment(RIFLE, LIGHT, "false")
        run.in_office = False
        self.assertFalse(run.can_fit(RIFLE, LIGHT))
        run.set_attachment(RIFLE, LIGHT, True)
        self.assertEqual(run.fittings, {})

    def test_station_bench_saves_owned_parts_without_enabling_field_controls(self):
        run = self.run_state
        run.in_office = False
        self.give(STUDY, STUDY, REFLEX, SCOPE)
        second = STUDY+"#1"
        self.assertFalse(run.can_fit(second, REFLEX))
        self.assertIn("mounted", run.fit_at_bench(second, REFLEX, True))
        self.assertIn("another weapon", run.fit_at_bench(STUDY, REFLEX, True))
        self.assertIn("not in pack", run.fit_at_bench(PIPE, LIGHT, True))
        with patch.object(run, "_save", side_effect=OSError):
            self.assertIn("Could not save", run.fit_at_bench(second, SCOPE, True))
        self.assertEqual(run.fittings, {second: (REFLEX,)})
        self.assertEqual(ExpeditionRun(self.path).fittings, run.fittings)
        self.assertIn("removed", run.fit_at_bench(second, REFLEX, False))
        self.assertEqual(ExpeditionRun(self.path).fittings, {})

    def test_bad_save_reconciles_slots_and_copies_without_mutating_pack(self):
        run = self.run_state
        self.give(RIFLE, PIPE, REFLEX, SCOPE, LIGHT)
        before = run.pack
        for raw in (None, False, LIGHT, [LIGHT], {RIFLE: LIGHT}, {PIPE: {LIGHT: True}}):
            self.assertEqual(run.valid_fittings(raw), {})
        raw = {
            SHORT: [LIGHT], "unknown": [REFLEX], PISTOL: [SCOPE],
            RIFLE: [None, [], {}, "junk", LIGHT, LIGHT, SCOPE, REFLEX],
            PIPE: [SCOPE, REFLEX, LIGHT, REFLEX],
        }
        clean = run.valid_fittings(raw)
        self.assertEqual(clean, {RIFLE: (SCOPE, LIGHT), PIPE: (REFLEX,)})
        self.assertEqual(run.valid_fittings(clean), clean)
        self.assertEqual(run.pack, before)
        self.assertEqual(run.fittings, {})
        run._inventory.carried.remove_item(SCOPE)
        run._inventory.carried.remove_item(PIPE)
        self.assertEqual(run.valid_fittings(raw), {RIFLE: (REFLEX, LIGHT)})

    def test_fitted_part_cannot_be_reserved_by_another_copy_or_model(self):
        run = self.run_state
        self.give(RIFLE, RIFLE, PIPE, LIGHT)
        run.set_attachment(RIFLE, LIGHT, True)
        run.set_attachment(RIFLE, LIGHT, True)
        self.assertTrue(run.can_fit(RIFLE, LIGHT))
        self.assertFalse(run.can_fit(RIFLE+"#1", LIGHT))
        self.assertFalse(run.can_fit(PIPE, LIGHT))
        run.set_attachment(PIPE, LIGHT, True)
        self.assertEqual(run.fittings, {RIFLE: (LIGHT,)})
        self.give(LIGHT)
        self.assertTrue(run.can_fit(PIPE, LIGHT))
        run.set_attachment(PIPE, LIGHT, True)
        self.assertEqual(run.fitted_count(LIGHT), 2)
        run.set_attachment(RIFLE, LIGHT, False)
        self.assertEqual(run.fittings, {PIPE: (LIGHT,)})
        self.assertEqual(run.fitted_count(LIGHT), 1)
        self.assertEqual(run._inventory.carried.quantity(LIGHT), 2)

    def test_office_optic_swap_releases_only_old_sight_and_survives_reload(self):
        run = self.run_state
        self.give(RIFLE, PIPE, *ATTACHMENTS)
        before = run.pack
        run.set_attachment(RIFLE, LIGHT, True)
        run.set_attachment(RIFLE, REFLEX, True)
        self.assertFalse(run.can_fit(PIPE, REFLEX))
        run.set_attachment(RIFLE, SCOPE, True)
        self.assertTrue(run.can_fit(PIPE, REFLEX))
        run.set_attachment(PIPE, REFLEX, True)
        run.set_attachment(RIFLE, REFLEX, True)
        expected = {RIFLE: (SCOPE, LIGHT), PIPE: (REFLEX,)}
        self.assertEqual(run.fittings, expected)
        loaded = ExpeditionRun(self.path)
        self.assertEqual(loaded.fittings, expected)
        self.assertEqual(loaded.pack, before)

    def test_muzzle_swap_releases_one_real_copy_and_preserves_other_slots(self):
        run = self.run_state
        self.give(RIFLE, STUDY, *ATTACHMENTS)
        before = run.pack
        for part in (HUSH, REFLEX, LIGHT):
            self.assertIn("mounted", run.set_attachment(RIFLE, part, True))
        self.assertFalse(run.can_fit(STUDY, HUSH))
        self.assertFalse(run.can_drop(HUSH, 1))
        self.assertIn("Remove", run.discard(HUSH))
        self.assertIn("mounted", run.set_attachment(RIFLE, DRIFT, True))
        self.assertTrue(run.can_drop(HUSH, 1))
        self.assertIn("Dropped", run.drop(HUSH, 1, 1., 1., 0.))
        self.assertFalse(run.can_fit(STUDY, HUSH))
        self.assertIn("Picked up", run.pickup(run.drops[-1].id))
        self.assertIn("mounted", run.set_attachment(STUDY, HUSH, True))
        self.assertIn("already fitted", run.set_attachment(STUDY, DRIFT, True))
        self.assertIn("mounted", run.set_attachment(RIFLE, SCOPE, True))
        expected = {RIFLE: (SCOPE, LIGHT, DRIFT), STUDY: (HUSH,)}
        self.assertEqual(run.fittings, expected)
        loaded = ExpeditionRun(self.path)
        self.assertEqual(loaded.fittings, expected)
        self.assertEqual(loaded.pack, before)

    def test_malformed_save_uses_first_available_muzzle_per_model(self):
        run = self.run_state
        self.give(RIFLE, STUDY, PIPE, HUSH, DRIFT, LIGHT, REFLEX)
        raw = {PIPE: [DRIFT], RIFLE: [[], HUSH, HUSH, DRIFT, LIGHT, REFLEX],
               STUDY: [HUSH, DRIFT]}
        clean = {RIFLE: (REFLEX, LIGHT, HUSH), STUDY: (DRIFT,)}
        self.assertEqual(run.valid_fittings(raw), clean)
        self.assertEqual(run.valid_fittings(clean), clean)
        run._inventory.carried.remove_item(HUSH)
        self.assertEqual(run.valid_fittings(raw), {RIFLE: (REFLEX, LIGHT, DRIFT)})

    def test_failed_save_keeps_all_previous_slots(self):
        run = self.run_state
        self.give(RIFLE, *ATTACHMENTS)
        run.set_attachment(RIFLE, REFLEX, True)
        run.set_attachment(RIFLE, LIGHT, True)
        run.set_attachment(RIFLE, HUSH, True)
        before = run.fittings
        with patch.object(run, "_save", side_effect=OSError("full")):
            for part, enabled in ((SCOPE, True), (LIGHT, False), (DRIFT, True), (HUSH, False)):
                self.assertIn("Could not save", run.set_attachment(RIFLE, part, enabled))
                self.assertIs(run.fittings, before)
                self.assertEqual(run.fittings, {RIFLE: (REFLEX, LIGHT, HUSH)})

    def test_active_changes_never_commit_or_consume_items(self):
        run = self.run_state
        run.deploy()
        self.give(PIPE, REFLEX, LIGHT)
        before = run.pack
        with patch.object(run, "_commit") as commit:
            run.set_attachment(PIPE, REFLEX, True)
            run.set_attachment(PIPE, LIGHT, True)
            run.set_attachment(PIPE, REFLEX, False)
            commit.assert_not_called()
        self.assertEqual(run.fittings, {PIPE: (LIGHT,)})
        self.assertEqual(run.pack, before)


if __name__ == "__main__":
    unittest.main()

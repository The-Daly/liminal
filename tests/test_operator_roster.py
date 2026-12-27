"""Named identities share the fitting transaction, not faction equipment."""
import json
import sys
import unittest
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_run import ExpeditionRun
from operator_appearance import Look, STYLES
from operator_roster import ROSTER, by_key


class OperatorRosterTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"

    def test_fixed_cast_and_renderer_contract(self):
        self.assertIsInstance(ROSTER, tuple)
        self.assertEqual(len(ROSTER), 25)
        self.assertEqual([(p.key, p.role) for p in ROSTER[:3]],
                         [("calder", "Patrol"), ("okoro", "Worker"), ("sorel", "Scout")])
        self.assertEqual(len({p.name.split()[-1] for p in ROSTER}), 25)
        self.assertEqual(len({p.look for p in ROSTER}), 25)
        self.assertEqual(len({tuple(sorted(p.morphs.items())) for p in ROSTER}), 25)
        roles = ("Patrol", "Worker", "Scout")
        for role in roles:
            self.assertEqual({p.look.style for p in ROSTER if p.role == role}, set(STYLES))
        for person in ROSTER:
            with self.subTest(key=person.key):
                self.assertIs(by_key(person.key), person)
                self.assertIn(person.role, roles)
                self.assertEqual(Look.load(asdict(person.look)), person.look)
                self.assertIn(STYLES.index(person.look.style) + 1, (1, 2, 3))
                self.assertEqual(set(person.morphs),
                                 {"jaw_width", "cheek_width", "chin_length", "nose_shape"})
                self.assertTrue(all(0 <= v <= 1 for v in person.morphs.values()))
                self.assertIsInstance(person.tone, tuple)
                self.assertEqual(len(person.tone), 3)
                self.assertTrue(all(.8 <= v <= 1.2 for v in person.tone))

    def test_all_presets_round_trip_without_kit_or_faction_changes(self):
        for team in ("meg", "bntg", "clippers"):
            path = self.path.with_name(team + ".json")
            run = ExpeditionRun(path)
            self.assertIsNone(run.persona)
            issued = (run.team, run._inventory.backpack, run.pack, run._kit)
            for person in ROSTER:
                with self.subTest(team=team, key=person.key):
                    self.assertTrue(run.select_operator(person.key))
                    self.assertEqual((run.persona, run.look), (person.key, person.look))
                    self.assertEqual((run.team, run._inventory.backpack, run.pack, run._kit), issued)
                    saved = json.loads(path.read_text(encoding="utf-8"))
                    self.assertEqual(saved["persona"], person.key)
                    self.assertEqual(saved["appearance"], asdict(person.look))
            loaded = ExpeditionRun(path)
            self.assertEqual((loaded.persona, loaded.look), (run.persona, run.look))
            self.assertEqual((loaded.team, loaded._inventory.backpack, loaded.pack, loaded._kit), issued)

    def test_invalid_selection_and_legacy_or_unknown_save_preserve_custom_look(self):
        run = ExpeditionRun(self.path)
        self.assertTrue(run.fit("hair", 1))
        before = self.path.read_bytes()
        legacy = json.loads(before)
        legacy.pop("persona", None)
        with patch.object(Path, "read_text", return_value=json.dumps(legacy)):
            loaded = ExpeditionRun(self.path)
        self.assertEqual((loaded.persona, loaded.look), (None, run.look))
        for key in (None, 0, True, "", "missing", [], {}):
            with self.subTest(key=key):
                self.assertIsNone(by_key(key))
                self.assertFalse(run.select_operator(key))
                self.assertEqual(self.path.read_bytes(), before)
                with patch.object(Path, "read_text", return_value=json.dumps(dict(legacy, persona=key))):
                    loaded = ExpeditionRun(self.path)
                self.assertEqual((loaded.persona, loaded.look), (None, run.look))

    def test_failed_selection_and_manual_edit_rollback_together(self):
        run = ExpeditionRun(self.path)
        first, second = ROSTER[:2]
        self.assertTrue(run.select_operator(first.key))
        before = self.path.read_bytes()
        with patch.object(run, "_save", side_effect=OSError("disk full")):
            self.assertFalse(run.select_operator(second.key))
            self.assertEqual((run.persona, run.look), (first.key, first.look))
            self.assertFalse(run.fit("eyes", 1))
        self.assertEqual((run.persona, run.look), (first.key, first.look))
        self.assertEqual(self.path.read_bytes(), before)

    def test_only_changed_manual_fit_clears_selection(self):
        run = ExpeditionRun(self.path)
        person = next(p for p in ROSTER if p.look.height == 75)
        self.assertTrue(run.select_operator(person.key))
        self.assertTrue(run.fit("height", 1))
        self.assertEqual(run.persona, person.key)
        self.assertTrue(run.fit("style", 1))
        self.assertIsNone(run.persona)
        loaded = ExpeditionRun(self.path)
        self.assertEqual((loaded.persona, loaded.look), (None, person.look.changed("style", 1)))

    def test_deployment_locks_changes_and_death_keeps_identity(self):
        run = ExpeditionRun(self.path)
        run.in_office = True
        self.assertTrue(run.select_operator("sorel"))
        run.deploy()
        self.assertTrue(run.active)
        self.assertFalse(run.select_operator("okoro"))
        self.assertFalse(run.fit("mark", 1))
        self.assertEqual(ExpeditionRun(self.path).persona, "sorel")
        run.die()
        loaded = ExpeditionRun(self.path)
        self.assertEqual((loaded.persona, loaded.look), ("sorel", by_key("sorel").look))


if __name__ == "__main__":
    unittest.main()

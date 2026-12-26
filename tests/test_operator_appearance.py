import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from expedition_run import ExpeditionRun
from operator_appearance import Look, OPTIONS


class AppearanceTests(unittest.TestCase):
    def test_defaults_and_bounds(self):
        self.assertEqual(Look.load({"height":True,"hair":[],"mark":"?"}), Look())
        self.assertEqual(Look.load(None),Look())
        self.assertEqual(Look().changed("height",200).height,75)
        self.assertEqual(Look().changed("height",-200).height,65)
        for key, choices in OPTIONS.items():
            if key != "height":
                self.assertEqual(Look().changed(key,len(choices)),Look())

    def test_character_persistence_is_not_a_kit_swap(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"operator.json"
            run = ExpeditionRun(path)
            before = run.team,run.pack,run._inventory.backpack
            for key in OPTIONS:
                self.assertTrue(run.fit(key,1))
            self.assertNotEqual(run.look,Look())
            self.assertEqual(ExpeditionRun(path).look,run.look)
            saved = run.look
            with patch.object(run,"_save",side_effect=OSError):
                self.assertFalse(run.fit("eyes",1))
            self.assertEqual(run.look,saved)
            self.assertEqual(before,(run.team,run.pack,run._inventory.backpack))
            run.deploy()
            self.assertFalse(run.fit("eyes",1))
            run.die()
            self.assertEqual(ExpeditionRun(path).look,saved)

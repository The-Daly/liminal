import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_panel import Terminal
from expedition_run import BATTERY, SCRAP, TICKET, ExpeditionRun


class PanelTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.run = ExpeditionRun(Path(folder.name) / "meg.json")
        self.run.deploy()
        self.run.loot("arrival")

    def test_pack_only_inspects(self):
        panel = Terminal(self.run,"pack")
        before = self.run.pack
        for _ in range(len(before)):
            self.assertIn("Inspect",panel.actions)
            self.assertIn(panel.rows()[panel.index].name,panel.display()[3])
            for key in ("F","E","K"):
                panel.handle({key})
        self.assertEqual(self.run.pack,before)
        self.assertEqual(panel.index,0)

    def test_sale_and_quantity(self):
        panel = Terminal(self.run,"trade")
        self.assertIn("Need",panel.handle({"E"}))
        panel.handle({"F"})
        self.assertEqual(panel.rows()[0].key,SCRAP)
        self.assertIn("Sold",panel.handle({"E"}))
        self.assertEqual(panel.rows(),[])
        self.assertIn("No scrap",panel.display()[3][0])
        panel.handle({"F"})
        panel.handle({"K"})
        self.assertEqual(panel.rows()[panel.index].key,BATTERY)
        panel.handle({"Right"})
        self.assertIn("16 T",panel.display()[3][-1])
        self.assertIn("Need",panel.handle({"E"}))
        self.assertIn("Bought",panel.handle({"E"}))
        self.assertEqual(self.run._inventory.carried.quantity(TICKET),0)

    def test_grid_tracks_individual_stacks_and_ignores_cancelled_moves(self):
        panel = Terminal(self.run, "pack")
        before = self.run.pack
        first = panel.layout.cells[0]
        self.assertIn("MILITARY RUCKSACK", panel.display()[0])
        panel.handle({"E"})
        panel.handle({"Down"})
        panel.handle({"Down"})
        panel.handle({"Q"})
        self.assertEqual(panel.layout.cells[0], first)
        panel.handle({"Up"})
        panel.handle({"Up"})
        panel.handle({"E"})
        panel.handle({"Down"})
        panel.handle({"Down"})
        panel.handle({"E"})
        reopened = Terminal(self.run, "pack", panel.layout)
        self.assertEqual(reopened.layout.cells[8], first)
        self.assertIsNone(reopened.layout.cells[0])
        self.assertEqual(reopened.display()[3][0], first.name)
        self.assertEqual(self.run.pack, before)

    def test_locker_clamps_selection_and_restores_quantity(self):
        self.run.extract(False)
        panel = Terminal(self.run,"locker")
        self.assertFalse(panel.rows())
        panel.handle({"F"})
        row = next(i for i,r in enumerate(panel.rows()) if r.key == TICKET)
        for _ in range(row):
            panel.handle({"K"})
        for _ in range(20):
            panel.handle({"Right"})
        self.assertEqual(panel.quantity,5)
        panel.handle({"Left"})
        self.assertIn("Stored",panel.handle({"E"}))
        self.assertEqual(panel.quantity,1)
        panel.handle({"F"})
        self.assertEqual(panel.rows()[0].quantity,4)
        self.assertIn("Withdrew",panel.handle({"E"}))
        self.assertEqual(panel.rows()[0].quantity,3)

    def test_seeded_container_tables_not_tool_gated_crate(self):
        with patch("expedition_run.roll_loot",return_value=SCRAP) as roll:
            for site,table in (("utility_room_cluster","loot_level1_locker_security"),
                               ("fogged_storage_bay","loot_level1_cabinet_survival"),
                               ("bntg_broken_trader_kiosk","loot_level1_basic")):
                self.run.loot(site)
                roll.assert_called_with(self.run._registry,table)
                self.run.loot(site)
            self.assertEqual(roll.call_count,3)

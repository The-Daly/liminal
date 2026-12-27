"""Coverage for the boundaries between UI placement, shelter and actual loot."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from expedition_panel import Terminal
from expedition_run import AMMO, AMMO_BOXES, ExpeditionRun, TICKET, WATER
from field_exit import shelter, exit_notice
from inventory_model import InventoryError
from pack_pointer import PackPointer


class FieldKitTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "meg.json"
        self.run = ExpeditionRun(self.path)

    def add(self, key, count=1):
        self.run._inventory.carried.add_item(self.run._registry, key, count)

    def test_shelter_requires_station_or_room_and_no_active_run(self):
        def location(x=0, y=-72, active=False, layer=0, room=False):
            return shelter(x, y, active=active, layer=layer, private_room=room)
        self.assertEqual(location(), "Field station")
        self.assertEqual(location(-16, room=True), "Private quarters")
        for outside in (location(14), location(y=-87), location(y=-58), location(active=True),
                        location(layer=1), location(active=True, room=True)):
            self.assertFalse(outside)
        self.assertIn("death", exit_notice("", True))
        self.assertNotIn("death", exit_notice(location(), False))

    def test_abandonment_cannot_bank_loot_or_pay_unfinished_dispatch(self):
        self.add(TICKET, 10)
        self.run.deposit()
        self.run.anchor_action()
        self.run.deploy()
        self.run.loot("arrival")
        self.assertTrue(self.run.leave_field(sheltered=True))  # Gate is never a safe raid exit.
        loaded = ExpeditionRun(self.path)
        self.assertFalse(loaded.pack)
        self.assertTrue(loaded._profile.run_history[-1].died)
        self.assertEqual(loaded.convergence.stage, "assigned")
        self.assertEqual(loaded._inventory.personal.quantity(TICKET), 10)

    def test_unsheltered_office_and_safe_logout(self):
        self.add(WATER)
        self.assertTrue(self.run.leave_field(sheltered=True))
        self.assertEqual(ExpeditionRun(self.path).pack, self.run.pack)
        self.assertTrue(self.run.leave_field(sheltered=False))
        self.assertFalse(ExpeditionRun(self.path).pack)

    def test_write_failure_cancels_both_death_and_unpack(self):
        box = "ammo_box_9mm_small"
        self.add(box)
        before = self.run.pack
        with patch.object(self.run, "_save", side_effect=OSError("full")):
            self.assertFalse(self.run.leave_field(sheltered=False))
            self.assertIn("retained", self.run.unpack_ammo(box))
        self.assertEqual(before, self.run.pack)
        self.run.deploy()
        raid = self.run.pack
        with patch.object(self.run, "_save", side_effect=OSError("full")):
            self.assertFalse(self.run.leave_field(sheltered=False))
        self.assertTrue(self.run.active)
        self.assertEqual(raid, self.run.pack)

    def test_sealed_boxes_and_loose_rounds_do_not_duplicate(self):
        self.run.deploy()
        self.add(TICKET, 100)
        for key in AMMO_BOXES:
            self.assertIn("Bought", self.run.buy(key))
        self.assertEqual(self.run._inventory.carried.quantity(AMMO), 0)
        for key in AMMO_BOXES:
            self.assertIn("Unpacked", self.run.unpack_ammo(key))
            self.assertIn("No sealed", self.run.unpack_ammo(key))
        self.assertEqual(self.run._inventory.carried.quantity(AMMO), 36)
        self.run.extract(False)
        self.assertEqual(ExpeditionRun(self.path)._inventory.carried.quantity(AMMO), 36)

    def test_geometry_limit_and_older_save_recovery(self):
        gun = "weapon_survey_rifle"
        for _ in range(5):  # Two mounted, three across the pack.
            self.add(gun)
        with self.assertRaises(InventoryError):
            self.add(gun)
        self.assertEqual(self.run._inventory.carried.quantity(gun), 5)
        self.run.leave_field(sheltered=True)
        data = json.loads(self.path.read_text())
        data["returned_loot"].append({"item_id": gun, "quantity": 1})
        self.path.write_text(json.dumps(data))
        migrated = ExpeditionRun(self.path)
        self.assertEqual(len(migrated.recovery), 1)
        migrated.discard(gun)
        reloaded = ExpeditionRun(self.path)
        self.assertFalse(reloaded.recovery)
        self.assertEqual(reloaded._inventory.carried.quantity(gun), 5)

    def test_drag_pointer_release_context_and_reopen(self):
        self.add(AMMO, 13)
        self.add(WATER)
        panel = Terminal(self.run, "pack")
        pointer, hud = PackPointer(), Mock()
        def move(cell, down=False, click=False):
            hud.pack_hit.return_value = cell
            keys, _ = pointer.update(panel, hud, {"LeftMouseButton"} if click else set(),
                                     {"LeftMouseButton"} if down else set())
            panel.handle(keys)

        move(0, True, True)
        move(55, True)
        move(55)
        self.assertEqual(panel.layout.cells[55].quantity, 13)
        move(1, True, True)
        move(49)
        self.assertIsNotNone(panel.layout.held)
        self.assertEqual(panel.layout.cells[1].key, WATER)
        panel.handle({"Q"})
        move(1, True, True)
        move(None)
        self.assertIsNone(panel.layout.held)
        panel.handle({"RightMouseButton"})
        hud.pack_action_hit.return_value = 0
        move(None, True, True)
        self.assertFalse(panel.context_actions)
        self.run.save_pack_positions(panel.layout.snapshot())
        loaded = ExpeditionRun(self.path)
        panel = Terminal(loaded, "pack")
        self.assertTrue(panel.layout.restore(loaded.pack_positions))
        self.assertEqual(panel.layout.cells[55].key, AMMO)
        self.assertEqual(panel.layout.origin(9), 1)
        self.assertEqual(self.run.pack, loaded.pack)

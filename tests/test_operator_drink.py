"""Portrait gestures use the same single transaction as the context menu."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from expedition_panel import Terminal
from expedition_run import EMPTY_BOTTLE, ExpeditionRun, WATER, SCRAP
from pack_pointer import PackPointer


LEFT = "LeftMouseButton"
RIGHT = "RightMouseButton"


class OperatorDrinkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "meg.json"
        self.run = ExpeditionRun(self.path)
        self.run.in_office = True
        self.run._sanity.current = 50.
        self.pack.add_item(self.run._registry, WATER, 2)
        self.pack.add_item(self.run._registry, SCRAP)
        self.run._save()
        self.panel = Terminal(self.run, "pack")
        self.pointer = PackPointer()
        self.hud = Mock()

    @property
    def pack(self):
        return self.run._inventory.carried

    def point(self, target, pressed=(), held=()):
        self.hud.pack_hit.return_value = target if isinstance(target, int) else None
        self.hud.pack_gear_hit.return_value = target if isinstance(target, str) else None
        commands, _ = self.pointer.update(self.panel, self.hud, set(pressed), set(held))
        return self.panel.handle(commands) if commands else ""

    def grab(self, key=WATER):
        source = next(i for i, row in enumerate(self.panel.layout.cells) if row and row.key == key)
        self.point(source, {LEFT}, {LEFT})
        self.assertEqual(self.panel.layout.held, source)

    def test_drag_release_once_and_refresh_live_pack_including_bottle(self):
        with patch.object(self.run, "office_drink", wraps=self.run.office_drink) as drink:
            self.grab()
            self.assertIn("operator", self.panel.display()[4])
            self.point("Operator", held={LEFT})
            drink.assert_not_called()
            self.point("Operator")
            self.point("Operator")
            self.point("Operator", {LEFT}, {LEFT})
            self.point("Operator")
            self.grab(EMPTY_BOTTLE)
            self.point("Operator")
            drink.assert_called_once_with()
        self.assertIsNone(self.panel.layout.held)
        self.assertFalse(self.panel.context_actions)
        self.assertEqual(self.pack.quantity(WATER), 1)
        self.assertEqual(self.pack.quantity(EMPTY_BOTTLE), 1)
        self.assertGreater(self.run.sanity, 50)
        self.assertEqual(ExpeditionRun(self.path).pack, self.run.pack)
        self.assertCountEqual([r for r in self.panel.layout.cells if r], self.panel.rows())

    def test_deployed_click_after_keyboard_grab_and_context_are_single_drinks(self):
        self.run.deploy()
        self.run._sanity.current = 5.
        self.panel = Terminal(self.run, "pack")
        with patch.object(self.run, "drink", wraps=self.run.drink) as drink:
            self.panel.handle({"E"})
            self.point("Operator", {LEFT}, {LEFT})
            self.point("Operator")
            drink.assert_called_once_with()
            self.panel.handle({"Enter"})
            self.assertEqual(self.panel.context_actions.count("Drink"), 1)
            self.panel.context_index = self.panel.context_actions.index("Drink")
            self.panel.handle({"E"})
            self.assertEqual(drink.call_count, 2)
        self.assertFalse(self.panel.context_actions)
        self.assertEqual(self.pack.quantity(WATER), 0)
        self.assertEqual(self.pack.quantity(EMPTY_BOTTLE), 2)
        self.assertCountEqual([r for r in self.panel.layout.cells if r], self.panel.rows())

    def test_nonwater_right_cancel_stale_and_empty_hand_do_not_drink(self):
        with patch.object(self.run, "office_drink") as drink:
            self.point("Operator", {LEFT}, {LEFT})
            self.grab(SCRAP)
            self.point("Operator")
            self.grab()
            self.point("Operator", {RIGHT}, {RIGHT})
            self.point("Operator")
            self.grab()
            self.point("Operator", {"Q"})
            self.grab()
            self.pack.remove_item(WATER)
            self.point("Operator")
            self.grab()
            self.pack.remove_item(WATER)
            self.point("Operator")
            drink.assert_not_called()
        self.assertEqual(self.pack.quantity(SCRAP), 1)
        self.assertIsNone(self.panel.layout.held)

    def test_refusal_does_not_drop_or_move_water(self):
        before = self.run.pack
        self.grab()
        self.pack.max_slots = len(self.pack.stacks)
        self.assertIn("Bottle unchanged", self.point("Operator"))
        self.assertEqual(self.run.sanity, 50)
        self.assertEqual(self.run.pack, before)
        self.assertFalse(self.run.drops)
        self.assertIsNone(self.panel.layout.held)
        self.assertCountEqual([r for r in self.panel.layout.cells if r], self.panel.rows())

    def test_fit_scaled_portrait_excludes_both_weapon_mounts(self):
        u = Mock()
        with patch.dict(sys.modules, unreal=u), patch.object(
                sys, "path", [str(ROOT / "Content/Python"), *sys.path]):
            from ld_expedition_hud import FieldHUD
        hud = FieldHUD.__new__(FieldHUD)
        hud.pc = Mock()
        hud.pack_open = True
        for width, height, dpi in ((888, 500, .75), (1280, 720, .667), (1920, 1080, 1.)):
            hud.pc.get_viewport_size.return_value = (width, height)
            u.WidgetLayoutLibrary.get_viewport_scale.return_value = dpi
            hud._fit = hud.pack_fit()
            scale = dpi * hud._fit
            for x, y, expected in ((-511, -134, "Operator"), (-670, 0, "Sling"),
                                   (-350, 0, "Back"), (-511, 73, None)):
                hud.pc.get_mouse_position.return_value = (width/2+x*scale, height/2+y*scale)
                self.assertEqual(hud.pack_gear_hit(), expected)
        hud.pack_open = False
        self.assertIsNone(hud.pack_gear_hit())

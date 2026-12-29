"""Exercise field selections through the same pack commands as the player."""
import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from expedition_firearm import Firearm, PISTOL, RELOAD_SECONDS
from expedition_panel import Terminal
from expedition_run import AMMO, ExpeditionRun


RIFLE = "weapon_survey_rifle"
PIPE = "weapon_pipe_shotgun"
SHORT = "weapon_sawed_off"
ROUNDS = "ammo_rifle_crude"
SHELLS = "ammo_shell_crude"
REFLEX = "attachment_reflex"
SCOPE = "attachment_scope"
LIGHT = "attachment_light"


class PackGunTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.session = ExpeditionRun(Path(folder.name) / "meg.json")
        self.session.deploy()
        self.gun = Firearm(self.session)
        self.panel = Terminal(self.session, "pack", field_gun=self.gun)
        self.grid = self.panel.layout

    def give(self, key, count=1):
        self.session._inventory.carried.add_item(self.session._registry, key, count)
        self.panel.display()

    def open_menu(self, key, offset=0):
        index = next(i for i, row in enumerate(self.grid.cells) if row and row.key == key)
        self.grid.select(index + offset)
        self.panel.handle({"RightMouseButton"})
        self.assertEqual(self.panel.context_actions[0], "Inspect")
        return self.panel.context_actions

    def choose(self, key, action, offset=0):
        actions = self.open_menu(key, offset)
        self.assertIn(action, actions)
        self.panel.context_index = actions.index(action)
        result = self.panel.handle({"Enter"})
        self.assertFalse(self.panel.context_actions)
        return result

    def test_move_hints_match_item_footprint_and_quick_slot_rules(self):
        self.give(RIFLE)
        self.give(AMMO)
        for key, rotate, pin in ((RIFLE, True, False), (AMMO, False, True)):
            with self.subTest(key=key):
                self.grid.select(next(i for i, row in enumerate(self.grid.cells) if row and row.key == key))
                self.assertIn("Tab  Close", self.panel.display()[-1])
                self.panel.handle({"E"})
                prompt = self.panel.display()[-1]
                self.assertEqual("Rotate" in prompt, rotate)
                self.assertEqual("Pin supply" in prompt, pin)
                self.assertIn("Cancel", prompt)
                self.panel.handle({"Q"})

    def test_stowing_pistol_returns_it_to_grid_without_an_equipment_alias(self):
        self.give(PISTOL)
        self.choose(PISTOL, "Stow in pack")
        self.assertEqual(self.panel.equipment["Sidearm"], "Empty")
        self.assertIsNone(self.grid.cells[self.grid.mounts["Sidearm"]])
        self.choose(PISTOL, "Move to Sidearm")
        self.assertNotEqual(self.panel.equipment["Sidearm"], "Empty")
        self.assertFalse(any(row and row.key == PISTOL for row in self.grid.cells[:self.grid.SLOTS]))

    def test_pistol_indexes_switch_back_and_model_specific_inspection(self):
        self.give(PISTOL)
        self.give(AMMO, 10)
        self.give(RIFLE)
        self.give(ROUNDS, 15)
        for part in (REFLEX, SCOPE, LIGHT):
            self.give(part)
        before = self.session.pack, self.grid.snapshot()["stacks"]
        self.assertEqual(self.open_menu(PISTOL)[1], "Load magazine")
        self.panel.handle({"Down"})
        self.panel.handle({"E"})
        self.gun.tick(RELOAD_SECONDS)
        self.assertEqual(self.open_menu(PISTOL)[1], "Unload magazine")
        self.panel.handle({"Q"})
        self.choose(RIFLE, "Equip")
        self.assertEqual(self.panel.magazine(), (0, 12, 15, False))
        self.choose(RIFLE, "Cycle optic")
        self.choose(RIFLE, "Cycle optic")
        self.choose(RIFLE, "Mount light")
        self.choose(RIFLE, "Load magazine")
        self.gun.tick(RELOAD_SECONDS)
        notice = self.choose(RIFLE, "Inspect")
        for text in ("EQUIPPED", "12/12", "3 RESERVE", "Scope", "Light: fitted"):
            self.assertIn(text, notice)
            self.assertIn(text, self.panel.display()[3][3])
        self.panel.handle({"Gear:Sidearm", "RightMouseButton"})
        self.assertEqual(self.panel.context_actions, ("Inspect", "Equip", "Stow in pack", "Discard one"))
        self.panel.handle({"Down"})
        self.panel.handle({"E"})
        self.assertEqual(self.panel.equipped_id, PISTOL)
        self.assertEqual(self.panel.magazine(), (0, 8, 10, False))
        self.choose(RIFLE, "Equip")
        self.assertEqual(self.panel.magazine(), (0, 12, 15, False))
        self.assertEqual((self.gun.optic, self.gun.light), ("Scope", True))
        self.assertEqual((self.session.pack, self.grid.snapshot()["stacks"]), before)

    def test_shotguns_without_a_pistol_and_compatible_fittings_only(self):
        for key in (PIPE, SHORT, REFLEX, LIGHT):
            self.give(key)
        self.give(SHELLS, 4)
        self.assertIsNone(self.panel.magazine())
        for key, capacity in ((PIPE, 1), (SHORT, 2)):
            self.choose(key, "Equip")
            actions = self.open_menu(key)
            self.assertNotIn("Equip", actions)
            self.assertEqual("Cycle optic" in actions, key == PIPE)
            self.panel.handle({"Q"})
            if key == PIPE:
                self.choose(key, "Cycle optic")
                self.assertEqual(self.gun.optic, "Reflex")
            self.choose(key, "Mount light")
            self.assertTrue(self.gun.light)
            self.choose(key, "Remove light")
            self.assertFalse(self.gun.light)
            self.choose(key, "Load magazine")
            self.gun.tick(RELOAD_SECONDS)
            if key == SHORT:
                self.assertEqual(self.panel.magazine(), (1, 2, 3, True))
                self.gun.tick(RELOAD_SECONDS)
            self.assertEqual(self.panel.magazine(), (capacity, capacity, 4-capacity, False))
            self.choose(key, "Unload magazine")
            self.assertEqual(self.panel.magazine(), (0, capacity, 4, False))

    def test_mount_swap_stow_covered_cell_and_blocked_move_keep_live_magazine(self):
        for key in (RIFLE, PIPE, SHORT):
            self.give(key)
        self.give(ROUNDS, 13)
        before = self.session.pack
        self.choose(RIFLE, "Equip")
        self.choose(RIFLE, "Load magazine")
        self.gun.tick(RELOAD_SECONDS)
        self.choose(RIFLE, "Move to Back")
        self.assertEqual(self.grid.cells[self.grid.mounts["Back"]].key, RIFLE)
        self.assertIn("No space", self.choose(SHORT, "Move to Back", offset=2))
        self.assertIsNone(self.grid.held)
        self.choose(RIFLE, "Stow in pack")
        self.assertLess(self.grid.cursor, self.grid.SLOTS)
        self.choose(RIFLE, "Move to Back", offset=15)
        self.assertEqual(self.grid.cells[self.grid.mounts["Back"]].key, RIFLE)
        self.assertEqual(self.panel.magazine(), (12, 12, 1, False))
        self.assertEqual(self.session.pack, before)
        self.assertCountEqual([row for row in self.grid.cells if row], self.panel.rows())

    def test_no_stale_or_offline_weapon_actions(self):
        self.give(PIPE)
        self.give(RIFLE)
        self.give(LIGHT)
        self.choose(PIPE, "Equip")
        self.panel.context_index = self.open_menu(PIPE).index("Mount light")
        self.gun.equip(RIFLE)
        self.panel.handle({"Enter"})
        self.assertFalse(self.gun.light)
        self.session.extract(False)
        self.assertIsNone(self.panel.magazine())
        for key in (PIPE, RIFLE):
            actions = self.open_menu(key)
            self.assertFalse({"Equip", "Cycle optic", "Mount light"}.intersection(actions))
            self.panel.handle({"Q"})

    def test_office_uses_carried_parts_and_safe_hub_disables_controls(self):
        self.session.extract(False)
        self.session.in_office = True
        self.give(RIFLE)
        self.give(ROUNDS, 4)
        self.choose(RIFLE, "Equip")
        self.assertFalse({"Cycle optic", "Mount light"}.intersection(self.open_menu(RIFLE)))
        self.panel.handle({"Q"})
        self.give(SCOPE)
        self.give(LIGHT)
        before = self.session.pack, self.grid.snapshot()["stacks"]
        self.choose(RIFLE, "Cycle optic")
        self.assertEqual(self.gun.optic, "Scope")
        self.choose(LIGHT, "Mount")
        self.choose(RIFLE, "Load magazine")
        self.gun.tick(RELOAD_SECONDS)
        self.assertEqual(self.panel.magazine(), (4, 12, 0, False))
        self.choose(RIFLE, "Unload magazine")
        self.choose(SCOPE, "Remove")
        self.choose(LIGHT, "Remove")
        self.assertEqual((self.gun.optic, self.gun.light), ("None", False))
        self.assertEqual((self.session.pack, self.grid.snapshot()["stacks"]), before)
        self.session.in_office = False
        self.assertIsNone(self.panel.magazine())
        self.assertNotIn("Mount", self.open_menu(SCOPE))
        self.panel.handle({"Q"})
        self.assertNotIn("Equip", self.open_menu(RIFLE))

    def test_reserved_parts_are_shared_per_model_not_across_models(self):
        for key in (RIFLE, RIFLE, PIPE, REFLEX, SCOPE):
            self.give(key)
        self.choose(RIFLE, "Equip")
        self.choose(REFLEX, "Mount")
        self.assertEqual(self.session.fitted_count(REFLEX), 1)
        self.assertEqual(self.open_menu(REFLEX), ("Inspect", "Remove"))
        self.panel.handle({"Q"})
        self.choose(PIPE, "Equip")
        self.assertNotIn("Cycle optic", self.open_menu(PIPE))
        self.panel.handle({"Q"})
        self.assertEqual(self.open_menu(REFLEX), ("Inspect",))
        info = self.panel.display()[3][3]
        for text in ("Survey Rifle", "1 fitted", "0 free"):
            self.assertIn(text, info)
        self.panel.handle({"Q"})
        self.assertNotIn("Mount", self.open_menu(SCOPE))
        self.panel.handle({"Q"})
        self.give(REFLEX)
        self.choose(REFLEX, "Mount")
        self.assertEqual(self.session.fitted_count(REFLEX), 2)
        self.choose(REFLEX, "Remove")
        self.panel.context_index = self.open_menu(REFLEX).index("Discard one")
        self.panel.handle({"Enter"})
        self.panel.handle({"Down"})
        self.panel.handle({"Enter"})
        self.assertEqual(self.session._inventory.carried.quantity(REFLEX), 1)
        self.choose(RIFLE, "Equip")
        self.assertEqual(self.gun.optic, "Reflex")
        self.choose(SCOPE, "Mount")
        self.assertEqual(self.gun.optic, "Scope")
        self.assertEqual(self.session.fitted_count(REFLEX), 0)

    def test_pending_attachment_actions_recheck_target_and_last_copy(self):
        for key in (RIFLE, PIPE, LIGHT):
            self.give(key)
        self.choose(RIFLE, "Equip")
        self.panel.context_index = self.open_menu(LIGHT).index("Mount")
        self.gun.equip(PIPE)
        self.panel.handle({"Enter"})
        self.assertFalse(self.gun.light)
        self.panel.context_index = self.open_menu(LIGHT).index("Discard one")
        self.panel.handle({"Enter"})
        self.gun.toggle_light()
        self.panel.handle({"Down"})
        with patch.object(self.session, "discard") as discard:
            self.panel.handle({"Enter"})
            discard.assert_not_called()
        self.assertTrue(self.gun.light)
        self.assertEqual(self.session._inventory.carried.quantity(LIGHT), 1)

    def test_practice_loan_cannot_fit_carried_parts(self):
        for key in (RIFLE, PISTOL, LIGHT):
            self.give(key)
        self.panel.field_gun = Firearm(self.session, practice=True)
        self.assertIsNone(self.panel.magazine())
        self.assertNotIn("Equip", self.open_menu(RIFLE))
        self.panel.handle({"Q"})
        self.assertNotIn("Mount", self.open_menu(LIGHT))

    def test_stowed_mounts_clear_for_action_menu(self):
        self.give(RIFLE)
        self.give(REFLEX)
        self.session.set_attachment(RIFLE, REFLEX, True)
        index = next(i for i, row in enumerate(self.grid.cells) if row and row.key == RIFLE)
        spec = importlib.util.spec_from_file_location("ld_pack_view", ROOT / "Content/Python/ld_pack_view.py")
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, unreal=MagicMock()):
            spec.loader.exec_module(module)
        view = module.PackViewMixin()
        view.line = MagicMock(side_effect=range(2000))
        view.widgets = MagicMock()
        view.pc = MagicMock()
        view._image = MagicMock(side_effect=lambda *args: MagicMock())
        view.picture = MagicMock()
        view.set = MagicMock()
        view.make_pack(self.grid)
        view._inspection(self.panel, index)
        _, icon, label, title = view.mount_tiles[0]
        view.picture.assert_any_call(icon, REFLEX)
        view.set.assert_any_call(label, "OPTIC    /    0 FREE")
        view.set.assert_any_call(title, "Reflex Sight")
        self.open_menu(RIFLE)
        view.picture.reset_mock()
        view.set.reset_mock()
        view._inspection(self.panel, index)
        for tile, icon, label, title in view.mount_tiles:
            view.picture.assert_any_call(icon, None)
            for target in (tile, label, title):
                view.set.assert_any_call(target, "")

    def test_full_menu_hit_targets_and_ammo_art_fallback_without_editor(self):
        self.give(RIFLE)
        self.give(ROUNDS, 15)
        self.give(REFLEX)
        self.give(LIGHT)
        self.choose(RIFLE, "Equip")
        self.choose(RIFLE, "Load magazine")
        self.gun.tick(RELOAD_SECONDS)
        self.assertEqual(self.gun.fire(), "")
        actions = self.open_menu(RIFLE)
        self.assertEqual(len(actions), 8)
        spec = importlib.util.spec_from_file_location("ld_pack_view", ROOT / "Content/Python/ld_pack_view.py")
        module = importlib.util.module_from_spec(spec)
        ue = MagicMock()
        with patch.dict(sys.modules, unreal=ue):
            spec.loader.exec_module(module)
        view = module.PackViewMixin()
        view.line = MagicMock(side_effect=range(2000))
        view._image = view._shade = MagicMock()
        view.set = MagicMock()
        view.widgets = MagicMock()
        view.pc = MagicMock()
        view.make_pack(self.grid)
        view._inspection(self.panel, self.grid.cursor)
        self.assertLessEqual(view.MENU_Y + len(actions)*view.MENU_STEP, 314)
        view.pack_open = True
        for width, height, dpi in ((700, 330, .45), (1280, 720, .67), (2560, 1080, 1.)):
            view.pc.get_viewport_size.return_value = width, height
            ue.WidgetLayoutLibrary.get_viewport_scale.return_value = dpi
            view._fit_panel(view.pack_fit())
            scale = dpi * view._fit
            self.assertLess(1716*scale, width)
            self.assertLess(920*scale, height)
            for i in range(len(actions)):
                x, y = view.MENU_X + 10, view.MENU_Y + i*view.MENU_STEP + 5
                view.pc.get_mouse_position.return_value = width/2+x*scale, height/2+y*scale
                self.assertEqual(view.pack_action_hit(), i)
        image = MagicMock()
        registry = ue.AssetRegistryHelpers.get_asset_registry()
        registry.get_assets_by_package_name.return_value = []
        view.picture(image, ROUNDS)
        image.set_visibility.assert_called_with(ue.SlateVisibility.COLLAPSED)
        image.set_brush_from_texture.assert_not_called()
        view.icons.clear()
        registry.get_assets_by_package_name.return_value = ["loose rounds"]
        view.picture(image, ROUNDS)
        ue.load_asset.assert_called_with("/Game/Expedition/PackIcons/" + ROUNDS)
        image.set_brush_from_texture.assert_called_once_with(ue.load_asset.return_value, False)
        for key in (AMMO, SHELLS, REFLEX, LIGHT, SCOPE):
            view.picture(image, key)
            ue.load_asset.assert_called_with("/Game/Expedition/PackIcons/" + key)

        self.panel.handle({"Q"})
        self.assertIn("Scope: not owned", self.panel.weapon_stock())
        self.open_menu(REFLEX)
        view._inspection(self.panel, self.grid.cursor)
        view.set.assert_any_call(view.item_type, "Fits Survey Rifle")
        view.set.assert_any_call(view.item_value, "1 owned / 0 fitted / 1 free")
        self.panel.context_index = self.panel.context_actions.index("Mount")
        self.panel.handle({"Enter"})
        view._inspection(self.panel, self.grid.cursor)
        view.set.assert_any_call(view.item_type, "Fitted: Survey Rifle")
        view.set.assert_any_call(view.item_value, "1 owned / 1 fitted / 0 free")

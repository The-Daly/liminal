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

    def test_pistol_indexes_switch_back_and_model_specific_inspection(self):
        self.give(PISTOL)
        self.give(AMMO, 10)
        self.give(RIFLE)
        self.give(ROUNDS, 15)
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
        self.assertEqual(self.panel.context_actions, ("Inspect", "Equip", "Discard one"))
        self.panel.handle({"Down"})
        self.panel.handle({"E"})
        self.assertEqual(self.panel.equipped_id, PISTOL)
        self.assertEqual(self.panel.magazine(), (0, 8, 10, False))
        self.choose(RIFLE, "Equip")
        self.assertEqual(self.panel.magazine(), (0, 12, 15, False))
        self.assertEqual((self.gun.optic, self.gun.light), ("Scope", True))
        self.assertEqual((self.session.pack, self.grid.snapshot()["stacks"]), before)

    def test_shotguns_without_a_pistol_and_compatible_fittings_only(self):
        for key in (PIPE, SHORT):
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

    def test_full_menu_hit_targets_and_ammo_art_fallback_without_editor(self):
        self.give(RIFLE)
        self.give(ROUNDS, 15)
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
        view._image = view.line = view.set = view._shade = MagicMock()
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
        ue.load_asset.assert_called_with("/Game/Expedition/PackIcons/" + AMMO)
        image.set_brush_from_texture.assert_called_once_with(ue.load_asset.return_value, False)

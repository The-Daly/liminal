"""Exercise the PIE UI lifecycle without loading an editor or graphics driver."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from expedition_panel import Row, Terminal
from expedition_run import EMPTY_BOTTLE, WATER, ExpeditionRun
from pack_layout import PackLayout


def load(name, ue):
    spec = spec_from_file_location(name, ROOT / "Content/Python" / (name + ".py"))
    module = module_from_spec(spec)
    with patch.dict(sys.modules, unreal=ue), patch.object(
            sys, "path", [str(ROOT / "Content/Python"), *sys.path]):
        spec.loader.exec_module(module)
    return module


class FieldUIResources(unittest.TestCase):
    def setUp(self):
        self.ue = MagicMock()
        self.ue.new_object.side_effect = lambda *a, **kw: MagicMock()
        self.ue.WidgetLayoutLibrary.get_viewport_scale.return_value = 1.
        self.hud = hud = load("ld_pack_view", self.ue).PackViewMixin()
        hud.pc = MagicMock()
        hud.pc.get_viewport_size.return_value = 880, 475
        hud.viewport = MagicMock()
        hud.line = MagicMock(side_effect=range(2000))
        hud.set = MagicMock()
        hud.widgets = MagicMock()
        hud.widgets.__getitem__.return_value = (MagicMock(), MagicMock())
        hud.highlight = True
        hud.operator_portrait = None

    def test_pack_grows_only_for_drawn_stacks_and_reuses_after_close(self):
        with TemporaryDirectory() as folder:
            run = ExpeditionRun(Path(folder) / "meg.json")
            run.deploy()
            panel = Terminal(run, "pack")
            hud = self.hud
            hud.make_pack(panel.layout)
            self.assertEqual(len(hud._sprites), 0)
            self.ue.load_asset.assert_not_called()
            hud.draw_pack(panel)
            needed = sum(bool(item) for item in panel.layout.cells[:panel.layout.SLOTS])
            self.assertGreater(needed, 0)
            self.assertEqual(len(hud._sprites), needed)
            self.assertEqual(hud._fit, .5)
            images = tuple(hud._bound_icons)
            self.assertTrue(images)
            first = hud._sprites[0][0]
            hud.draw_pack(panel)
            first.set_brush_from_texture.assert_called_once()
            hud.hide_pack()
            self.assertFalse(hud.icons)
            self.assertFalse(hud._bound_icons)
            for image in images:
                image.set_brush.assert_called_once()
            hud.draw_pack(panel)
            self.assertIs(first, hud._sprites[0][0])
            self.assertEqual(first.set_brush_from_texture.call_count, 2)
            self.assertEqual(len(hud._sprites), needed)
            surfaces = [call.args[0] for call in self.ue.load_asset.call_args_list
                        if call.args[0].startswith("/Game/Expedition/PackIcons/Kit")]
            expected = ("Record", "Stub", "Tray", "Sleeve", "Pocket", "Lining")
            self.assertCountEqual(surfaces, ["/Game/Expedition/PackIcons/Kit" + name
                                             for name in expected])

    def test_full_pack_can_preview_a_mount_and_then_retire_it(self):
        hud = self.hud
        grid = PackLayout(12, mounts=True)
        grid.sync([Row("item_battery_pack", "Battery", 1)] * grid.SLOTS +
                  [Row("weapon_survey_rifle", "Rifle", 1)])
        hud.make_pack(grid)
        hud._armed_anchor = None
        hud._sprite = MagicMock()
        origins = tuple(grid.origin(i) for i in range(len(grid.cells)))
        grid.select(grid.mounts["Sling"])
        grid.handle({"E"})
        grid.select(0)
        hud._grid(grid, origins, grid.held)
        self.assertEqual(len(hud._sprites), 105)
        self.assertTrue(hud._sprite.call_args.args[-1])
        grid.handle({"Q"})
        hud._grid(grid, origins, 0)
        self.assertEqual(hud._drawn_sprites, 104)
        hud._sprites[-1][0].set_visibility.assert_called_with(self.ue.SlateVisibility.COLLAPSED)

    def test_shared_water_art_changes_tint_and_unbinds_when_hidden(self):
        hud = self.hud
        hud.make_pack(PackLayout())
        image = hud.inspected
        for key in (WATER, WATER, EMPTY_BOTTLE, EMPTY_BOTTLE, WATER):
            hud.picture(image, key)
        self.ue.load_asset.assert_called_once_with("/Game/Expedition/PackIcons/" + WATER)
        self.assertEqual(image.set_color_and_opacity.call_count, 3)
        hud.picture(image, None)
        image.set_brush.assert_called_once()
        self.assertNotIn(image, hud._bound_icons)

    def test_roster_rebinds_once_per_open_with_initials_fallback(self):
        roster = load("ld_roster_panel", self.ue)
        panel = roster.RosterPanel(self.hud)
        missing = roster.ROSTER[0].key
        self.ue.load_asset.side_effect = lambda path: None if path.endswith(missing) else path
        self.ue.load_asset.assert_not_called()
        panel.show(0, None, True)
        cards = tuple(panel.cards)
        self.assertEqual(len(cards), len(roster.ROSTER))
        cards[0].set_visibility.assert_called_with(self.ue.SlateVisibility.COLLAPSED)
        panel.show(1, None, False)
        self.assertEqual(self.ue.load_asset.call_count, len(roster.ROSTER))
        panel.hide()
        for image in cards:
            image.set_brush.assert_called_once()
        panel.show(2, None, True)
        self.assertEqual(tuple(panel.cards), cards)
        self.assertEqual(cards[1].set_brush_from_texture.call_count, 2)
        cards[0].set_visibility.assert_called_with(self.ue.SlateVisibility.COLLAPSED)

    def test_capture_reuses_actor_but_releases_target_and_brush(self):
        portrait = load("ld_kit_portrait", self.ue).KitPortrait()
        session = MagicMock(hud=self.hud)
        session.operator.squad_key = None
        session.run.look.scale = 1.
        self.hud.make_pack(PackLayout())
        lib = self.ue.RenderingLibrary
        lib.create_render_target2d.side_effect = [object(), object(), None]
        portrait.show(session)
        portrait.show(session)
        lib.create_render_target2d.assert_called_once_with(
            session.world, 448, 640, self.ue.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        actor = portrait.actor
        target = self.hud.operator_portrait
        self.hud._portrait_source = target
        self.hud._pack_state = (target,)
        portrait.hide(session)
        portrait.hide(session)
        lib.release_render_target2d.assert_called_once_with(target)
        self.assertIsNone(self.hud.operator_portrait)
        self.assertIsNone(self.hud._portrait_source)
        self.assertIsNone(self.hud._pack_state)
        self.hud.portrait_image.set_brush.assert_called_once()
        portrait.show(session)
        self.assertIs(portrait.actor, actor)
        self.assertIsNot(self.hud.operator_portrait, target)
        portrait.hide(session)
        portrait.show(session)
        self.assertFalse(portrait.open)
        self.assertTrue(portrait.failed)
        self.assertIsNone(self.hud.operator_portrait)
        self.assertEqual(lib.release_render_target2d.call_count, 2)


if __name__ == "__main__":
    unittest.main()

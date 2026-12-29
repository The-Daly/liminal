"""Projection and camera guards without loading the editor."""
from pathlib import Path
import runpy
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ingress_sites import FINDS
from loot_arrangements import FIND_CUES, arrangement


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.u = Mock()
        self.u.Vector2D = lambda x, y: (x, y)
        with patch.dict(sys.modules, unreal=self.u):
            folder = ROOT / "Content/Python"
            self.prompt_type = runpy.run_path(str(folder / "ld_context_prompt.py"))["ContextPrompt"]
            self.traces = runpy.run_path(str(folder / "ld_office_traces.py"))["OfficeTraces"]

    def test_both_corners_rotate_pins_inside_every_mesh_envelope(self):
        for slot in range(2):
            meshes = [arrangement(slot, i)[0] for i in range(15)]
            self.assertCountEqual(meshes, FIND_CUES)
            for mesh in meshes:
                x, y, z = FIND_CUES[mesh]
                self.assertTrue(abs(x) < .36 and -.51 < y < 0 and 0 < z < .8)
        self.assertEqual(FIND_CUES[arrangement(0, 0)[0]], (.06, -.314, .046))
        self.assertEqual(FIND_CUES[arrangement(1, 0)[0]], (0., -.399, .266))
        self.assertGreater(FIND_CUES[arrangement(0, 3)[0]][2], .6)

    def test_lean_uses_live_camera_and_rejects_wall_returns_and_spent_claims(self):
        traces = self.traces.__new__(self.traces)
        s = Mock()
        ray = self.u.SystemLibrary.line_trace_single
        for key, site in FINDS.items():
            s.layer = site.layer
            s.run.office_searched.return_value = False
            traces._pins = {key: object()}
            view = s.combat.camera.get_camera_location
            ray.return_value = None
            for lean in (-24, 0, 24):
                eye = SimpleNamespace(x=site.x*100+lean, y=site.y*100-168)
                view.return_value = eye
                self.assertIs(traces.find_anchor(s, key), traces._pins[key])
                self.assertEqual(ray.call_args.args[1:3], (eye, traces._pins[key]))
            ray.return_value = object()
            self.assertIsNone(traces.find_anchor(s, key))
            ray.return_value = None
            ray.reset_mock()
            for dx, dy in ((0, 25), (site.side*90, -100), (0, -1500)):
                view.return_value = SimpleNamespace(x=site.x*100+dx, y=site.y*100+dy)
                self.assertIsNone(traces.find_anchor(s, key))
            ray.assert_not_called()
            view.return_value = eye
            s.run.office_searched.return_value = True
            self.assertIsNone(traces.find_anchor(s, key))

    def make_prompt(self):
        hud = Mock(widgets=[])

        def line(*args):
            hud.widgets.append((Mock(), Mock()))
            return len(hud.widgets)-1

        hud.line.side_effect = line
        hud.set.side_effect = lambda index, value: setattr(hud.widgets[index][1].get_text, "return_value", value)
        return self.prompt_type(hud)

    def test_reproject_same_action_even_at_screen_edge_and_hide_on_failure(self):
        prompt = self.make_prompt()
        pc = prompt.hud.pc
        pin = prompt.hud.widgets[prompt.pin[0]][0]
        for width, height, dpi in ((1280, 720, 2/3), (1920, 1080, 1.)):
            pc.get_viewport_size.return_value = (width, height)
            self.u.WidgetLayoutLibrary.get_viewport_scale.return_value = dpi
            for x, y in ((width/2, height/2), (width-40, 35), (width-50, height/2)):
                pc.project_world_location_to_screen.return_value = SimpleNamespace(x=x, y=y)
                prompt.show("F) Search", "Archive carton", anchor="lip")
                pin.set_render_translation.assert_called_with(((x-width/2)/dpi, (y-height/2)/dpi))
            for point in (None, SimpleNamespace(x=-1, y=10), SimpleNamespace(x=width, y=10)):
                pc.project_world_location_to_screen.return_value = point
                prompt.show("F) Search", "Archive carton", anchor="lip")
                self.assertEqual(prompt._last, ("", ""))
                pin.set_visibility.assert_called_with(self.u.SlateVisibility.COLLAPSED)

    def test_same_rifle_prompt_changes_only_its_fitted_rows(self):
        prompt = self.make_prompt()
        kit = (("optic", "Survey Scope"), ("light", "Field Light"), ("muzzle", "Hush Suppressor"))
        for parts in (kit, kit[:1], (), kit[1:]):
            prompt.show("F) Take", "Survey Rifle", raised=True, fitted=parts)
            for i, (slot, part) in enumerate(prompt.mount_rows):
                for index in (slot, part):
                    visibility = self.u.SlateVisibility
                    prompt.hud.widgets[index][0].set_visibility.assert_called_with(
                        visibility.HIT_TEST_INVISIBLE if i < len(parts) else visibility.COLLAPSED)
                if i < len(parts):
                    self.assertEqual(prompt.hud.widgets[slot][1].get_text(), parts[i][0].upper())
                    self.assertEqual(prompt.hud.widgets[part][1].get_text().strip(), parts[i][1])
        prompt.show()
        self.assertEqual(prompt.fitted, ())

    def test_world_cap_and_remapped_ladder_progress(self):
        prompt = self.make_prompt()
        cap = prompt.hud.widgets[prompt.mark][1]
        prompt.show("E) Search", "Lifted carpet seam")
        self.assertEqual(cap.get_text(), "F")
        prompt.bindings = {"F": "M4", "E": "M5"}
        prompt.show("F) Hold to climb", "Service ladder")
        self.assertEqual(cap.get_text(), "M4")
        prompt.show("F) Climbing", "Service ladder", progress=.45)
        self.assertEqual(cap.get_text(), "M4")
        prompt.hud.widgets[prompt.track][0].set_render_scale.assert_called_with((.45, 1.))
        prompt.show()
        prompt.hud.widgets[prompt.track][0].set_visibility.assert_called_with(self.u.SlateVisibility.COLLAPSED)

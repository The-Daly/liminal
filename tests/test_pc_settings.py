import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
import pc_settings as p


class PreferencesTests(unittest.TestCase):
    def test_decimal_steps_clamp_and_do_not_drift(self):
        values = p.defaults()
        for _ in range(237):
            p.adjust(values, p.SENSITIVITY, 1, True)
        self.assertEqual(values[p.SENSITIVITY], "1.237")
        p.adjust(values, p.SENSITIVITY, -1)
        self.assertEqual(values[p.SENSITIVITY], "1.227")
        values[p.SENSITIVITY] = "5.000"
        p.adjust(values, p.SENSITIVITY, 1)
        self.assertEqual(values[p.SENSITIVITY], "5.000")

    def test_invalid_data_does_not_replace_a_good_file(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"settings.json"
            p.save(path, p.defaults())
            for key, bad in ((p.SAFE, 1), ("Shadows", "Low; quit"), (p.MS, "true"),
                             (p.SENSITIVITY, "NaN"), (p.SENSITIVITY, "0.0001"),
                             (p.SENSITIVITY, "2.0001"), (p.SENSITIVITY, 6)):
                with self.assertRaises(ValueError):
                    p.save(path, {**p.defaults(), key: bad})
            self.assertEqual(p.load(path), p.defaults())

    def test_quality_rows_and_safe_area(self):
        for name in p.GRAPHICS:
            values = p.defaults()
            for level in p.QUALITY:
                p.adjust(values, name, 1)
                self.assertEqual(values, {**p.defaults(), name: level})
        self.assertEqual(p.safe_inset(0, 0, 0), 0)
        self.assertEqual(p.safe_inset(3440, 1440, 1), 440)
        self.assertGreater(p.safe_inset(1920, 1080, 1), 0)
        self.assertLessEqual(p.safe_inset(1280, 720, 1), 32)

    def test_benchmark_counts_whole_frames_and_distinguishes_lows(self):
        bench = p.Benchmark()
        for dt in (0, -1, float("inf"), float("nan")):
            bench.sample(dt)
        for dt in [.2] + [.1]*9 + [.0595]*990:
            bench.sample(dt)
        self.assertEqual(bench.result["frames"], 1000)
        self.assertAlmostEqual(bench.result["average"], 1000/60.005)
        self.assertAlmostEqual(bench.result["low_1"], 10/1.1)
        self.assertAlmostEqual(bench.result["low_01"], 5.)
        bench.sample(.1)
        self.assertEqual(bench.result["frames"], 1000)
        self.assertFalse(bench.frames)


class SessionTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.s = Mock()
        self.s.run._path = Path(directory.name)/"smoke.json"
        self.s.pc.get_viewport_size.return_value = (3440, 1440)
        self.s.pc.get_deprecated_input_yaw_scale.return_value = 2.
        self.s.pc.get_deprecated_input_pitch_scale.return_value = -1.5
        self.s.hud.widgets = []

        def line(*args):
            self.s.hud.widgets.append((Mock(), Mock()))
            return len(self.s.hud.widgets)-1

        self.s.hud.line.side_effect = line
        for name in ("header", "inventory", "guide", "health", "info", "weapon"):
            setattr(self.s.hud, name, line())
        self.u = Mock()
        self.u.WidgetLayoutLibrary.get_viewport_scale.return_value = 1.
        self.u.Vector2D.side_effect = lambda x,y: (x,y)
        self.values = dict.fromkeys(p.GRAPHICS.values(), 3)
        self.u.SystemLibrary.get_console_variable_int_value.side_effect = self.values.__getitem__

        def execute(world, text):
            op, name, *args = text.split()
            self.assertIn(name, self.values)
            self.assertEqual(args[-2:], self.settings._tag.split())
            self.assertEqual(args[-2], "-setby=Preview")
            self.assertIn(op, ("SetCVar", "UnsetCVar"))
            self.values[name] = int(args[0]) if op == "SetCVar" else 3

        self.u.SystemLibrary.execute_console_command.side_effect = execute
        with patch.dict(sys.modules, unreal=self.u):
            self.cls = runpy.run_path(str(ROOT/"Content/Python/ld_settings.py"))["Settings"]
        self.settings = self.cls(self.s)

    def press(self, key, *modifiers):
        self.assertTrue(self.settings.tick(.016, {key}, {key, *modifiers}))

    def test_weapon_moves_with_left_hud_and_returns_on_ultrawide(self):
        self.settings._counter = self.s.hud.line()
        for enabled, inset in ((True, 440), (False, 0)):
            self.settings._inset(enabled)
            for index in (self.s.hud.info, self.s.hud.weapon):
                self.s.hud.widgets[index][0].set_render_translation.assert_called_with((inset, 0))
            self.s.hud.widgets[self.settings._counter][0].set_render_translation.assert_called_with((-inset, 0))

    def test_dismiss_and_restore(self):
        self.assertFalse(self.settings.tick(.05, {"Q"}, {"Q"}))
        self.press("F10")
        self.press("Right")
        self.press("Q")
        self.assertEqual(self.settings.pending, p.defaults())
        self.assertFalse(self.settings.path.exists())
        self.s.pc.set_deprecated_input_yaw_scale.assert_not_called()
        self.press("F10")
        self.press("Right", "LeftShift")
        self.press("Down")
        self.press("Right")
        self.settings.index = p.ROWS.index("Shadows")
        self.press("Right")
        self.u.SystemLibrary.execute_console_command.assert_not_called()
        self.press("Enter")
        self.assertFalse(self.settings.is_open)
        self.assertEqual(self.values["sg.ShadowQuality"], 0)
        self.s.pc.set_deprecated_input_yaw_scale.assert_called_with(2.002)
        self.s.hud.widgets[0][0].set_render_translation.assert_called_with((440., 0))
        self.assertEqual(self.settings.path.parent, self.s.run._path.parent)
        self.assertFalse(self.s.run._path.exists())
        saved = json.loads(self.settings.path.read_text(encoding="utf-8"))
        self.assertEqual(saved["preferences"][p.SENSITIVITY], "1.001")
        self.settings.close()
        self.assertEqual(set(self.values.values()), {3})
        self.s.pc.set_deprecated_input_pitch_scale.assert_called_with(-1.5)
        self.s.hud.widgets[0][0].set_render_translation.assert_called_with((0., 0))
        self.u.SystemLibrary.execute_console_command.reset_mock()
        reopened = self.cls(self.s)
        self.assertEqual(reopened.pending[p.SENSITIVITY], "1.001")
        self.u.SystemLibrary.execute_console_command.assert_not_called()

    def test_io_failure_rolls_back_and_keeps_dialog_open(self):
        self.press("F10")
        self.settings.pending["Effects"] = "Low"
        with patch.object(p, "save", side_effect=OSError("read only")):
            self.press("Enter")
        self.assertEqual(set(self.values.values()), {3})
        self.assertTrue(self.settings.is_open)
        self.settings.close()
        self.s.pc.set_ignore_move_input.assert_called_with(False)
        self.s.pc.set_ignore_look_input.assert_called_with(False)

    def test_benchmark_does_not_save_or_consume_gameplay(self):
        self.press("F10")
        self.press("Up")
        self.press("Enter")
        for _ in range(3600):
            self.assertFalse(self.settings.tick(1/60, set(), set()))
        self.assertAlmostEqual(self.settings.benchmark.result["average"], 60.)
        self.s.notify.assert_called_once()
        self.assertFalse(self.settings.path.exists())

    def test_metrics_are_opt_in_and_separate(self):
        self.settings.tick(.5, set(), set())
        self.assertIsNone(self.settings._counter)
        self.press("F10")
        self.settings.pending[p.MS] = True
        self.press("Enter")
        for _ in range(25):
            self.settings.tick(.02, set(), set())
        self.s.hud.set.assert_called_with(self.settings._counter, "20.00 ms")
        self.press("F10")
        self.settings.pending[p.FPS] = True
        self.press("Enter")
        for _ in range(25):
            self.settings.tick(.02, set(), set())
        self.s.hud.set.assert_called_with(self.settings._counter, "50.0 FPS    20.00 ms")

    def test_close_after_pie_removes_only_owned_preview_once(self):
        self.press("F10")
        self.settings.pending["Textures"] = "Medium"
        self.press("Enter")
        self.u.SystemLibrary.is_valid.return_value = False
        self.settings.close()
        self.settings.close()
        execute = self.u.SystemLibrary.execute_console_command
        self.assertEqual(execute.call_count, 2)
        execute.assert_called_with(self.u.get_editor_subsystem.return_value.get_editor_world.return_value,
                                   "UnsetCVar sg.TextureQuality "+self.settings._tag)
        self.assertEqual(set(self.values.values()), {3})


if __name__ == "__main__":
    unittest.main()

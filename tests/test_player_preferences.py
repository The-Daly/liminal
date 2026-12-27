import importlib.util
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from player_preferences import Settings, color_grade, health_text, horizontal_fov, load, save


class PreferenceTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "player_preferences.json"

    def test_invalid_data_and_isolation(self):
        self.assertEqual(load(self.path), Settings())
        self.path.write_text("{", encoding="utf-8")
        self.assertEqual(load(self.path), Settings())
        self.path.write_text('{"fov":76,"highlight":1,"grade":"Cool","volume":-1,"health":"bad"}')
        self.assertEqual(load(self.path), Settings(grade="Cool"))
        save(self.path, Settings(fov=70, highlight=False))
        self.assertEqual(load(self.path), Settings(fov=70, highlight=False))
        self.assertEqual(load(self.path.parent/"other"/self.path.name), Settings())

    def test_failed_replace_preserves_saved_values(self):
        save(self.path, Settings(volume=25))
        with patch.object(Path, "replace", side_effect=OSError), self.assertRaises(OSError):
            save(self.path, Settings())
        self.assertEqual(load(self.path).volume, 25)

    def test_projection_and_limits(self):
        for vertical in (50, 59, 75):
            for aspect in (4/3, 16/9, 21/9, 32/9):
                angle = horizontal_fov(vertical, aspect)
                recovered = 2*math.atan(math.tan(math.radians(angle/2))/aspect)
                self.assertAlmostEqual(math.degrees(recovered), vertical)
                aimed = horizontal_fov(vertical, aspect, 1)
                scoped = horizontal_fov(vertical, aspect, 1, 2.3)
                self.assertLess(aimed, angle)
                self.assertEqual(horizontal_fov(vertical, aspect, 0, 2.3), angle)
                self.assertAlmostEqual(math.tan(math.radians(aimed/2)),
                                       2.3 * math.tan(math.radians(scoped/2)))
        self.assertEqual(Settings(fov=75).step("fov", 1).fov, 75)
        self.assertEqual(Settings(fov=50).step("fov", -1).fov, 50)

    def test_health_and_grading(self):
        full = {"head": 10, "arm": 20}
        hurt = dict(full, arm=19)
        self.assertEqual(health_text("Auto", "HP", full, full), "")
        self.assertEqual(health_text("Auto", "HP", hurt, full), "HP")
        self.assertEqual(health_text("Hidden", "HP", hurt, full), "")
        self.assertEqual(health_text("Always", "HP", full, full), "HP")
        self.assertEqual(color_grade(Settings(grade="Monochrome"))[0], 0.)
        self.assertEqual(color_grade(Settings(postfx=False, brightness=70)), color_grade(Settings()))
        sat, gain = color_grade(Settings(grade="Cool", saturation=85))
        self.assertEqual(sat, .85)
        self.assertLess(gain[0], gain[2])

    def test_session_preview_cancel_apply_and_close(self):
        spec = importlib.util.spec_from_file_location("field_test", ROOT/"Content/Python/ld_accessibility.py")
        module = importlib.util.module_from_spec(spec)
        ue, session = MagicMock(), MagicMock()
        with patch.dict(sys.modules, unreal=ue):
            spec.loader.exec_module(module)
        session.run._path = self.path.parent/"meg.json"
        session.settings.is_open = session.operator.active = session.inspect.active = False
        session.ramp = session.transit = session.terminal = None
        session.return_at = session.combat.aim = 0
        session.combat.weapon.aim_zoom = 1.
        session.pc.get_viewport_size.return_value = 1920, 1080
        camera = session.combat.camera
        camera.get_editor_property.side_effect = {"default_fov":90., "default_aspect_ratio":1.33}.__getitem__
        prefs = module.Preferences(session)
        def press(key):
            return prefs.tick(.016, {key}, {key})
        self.assertFalse(press("F10"))
        self.assertTrue(press("F9"))
        self.assertTrue(press("Right"))
        self.assertEqual(prefs.current.fov, 60)
        press("Q")
        self.assertFalse(self.path.exists())
        self.assertEqual(prefs.current.fov, 59)
        press("F9")
        press("Left")
        press("Enter")
        self.assertEqual(load(self.path).fov, 58)
        self.assertFalse(prefs.is_open)
        session.combat.aim = 1.
        prefs.tick(.016, set(), set())
        camera.set_editor_properties.assert_called_with(dict(
            default_fov=horizontal_fov(58,16/9,1.), default_aspect_ratio=16/9))
        prefs.close()
        camera.set_editor_properties.assert_called_with(dict(default_fov=90., default_aspect_ratio=1.33))
        session.pc.set_ignore_look_input.assert_called_with(False)


if __name__ == "__main__":
    unittest.main()

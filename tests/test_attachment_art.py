"""Attachment portrait checks. No editor, map, or game asset writes."""
import runpy
import struct
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, mock_open, patch


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "Saved" / "AttachmentIcons"
KEYS = ("attachment_reflex", "attachment_scope", "attachment_light")
PORTRAITS = KEYS + ("attachment_hush", "attachment_drift")
MARKER = "LD: ATTACHMENT ICONS READY"
HEADER = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sIIBB", 13, b"IHDR", 256, 180, 8, 6)


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.api = SimpleNamespace(ASSETS=Mock(), TOOLS=Mock(), SAVED=ROOT / "Saved",
                                   ROOT="/Game/Expedition")
        self.u = Mock(Texture2D=Mock, AssetImportTask=Mock)
        self.u.SystemLibrary.get_command_line.return_value = "-ExecutePythonScript=icons.py"
        with patch.dict(sys.modules, unreal=self.u, unreal_expedition_media=self.api):
            script = runpy.run_path(str(ROOT / "scripts" / "unreal_attachment_icons.py"))
        self.prepare = script["prepare"]

    def test_exact_destinations_and_repeated_import(self):
        expected = ["/Game/Expedition/PackIcons/" + key for key in KEYS]
        with patch.object(Path, "open", mock_open(read_data=HEADER)):
            for _ in range(2):
                self.assertEqual(self.prepare(), expected)
        tasks = self.api.TOOLS.import_asset_tasks.call_args_list
        self.assertEqual(len(tasks), 6)
        for call, key in zip(tasks, KEYS*2):
            task, = call.args[0]
            args, = task.set_editor_properties.call_args.args
            self.assertEqual(Path(args["filename"]), SOURCES / (key+".png"))
            self.assertEqual(args["destination_path"], "/Game/Expedition/PackIcons")
            self.assertEqual(args["destination_name"], key)
            self.assertTrue(args["replace_existing"] and args["automated"])
        self.assertEqual(self.api.ASSETS.save_loaded_asset.call_count, 6)
        self.api.ASSETS.load_asset.return_value.set_editor_properties.assert_called_with(
            dict(srgb=True, never_stream=True,
                 compression_settings=self.u.TextureCompressionSettings.TC_EDITOR_ICON))
        self.u.log.assert_called_with(MARKER)

    def test_non_rgba_last_source_prevents_all_imports(self):
        with patch.object(Path, "open", mock_open()) as opened:
            opened.return_value.read.side_effect = [HEADER, HEADER, HEADER[:-1]+b"\x02"]
            with self.assertRaises(ValueError):
                self.prepare()
        self.api.TOOLS.import_asset_tasks.assert_not_called()
        self.u.log.assert_not_called()

    def test_no_success_marker_on_failed_save_or_commandlet(self):
        self.api.ASSETS.save_loaded_asset.side_effect = [True, True, False]
        with patch.object(Path, "open", mock_open(read_data=HEADER)):
            with self.assertRaises(RuntimeError):
                self.prepare()
        self.assertNotIn((MARKER,), [c.args for c in self.u.log.call_args_list])
        self.u.SystemLibrary.get_command_line.return_value = "-run=PythonScript"
        with self.assertRaisesRegex(RuntimeError, "ExecutePythonScript"):
            self.prepare()
        self.assertEqual(self.api.TOOLS.import_asset_tasks.call_count, 3)


@unittest.skipUnless(SOURCES.is_dir(), "Render model_attachment_icons.py and model_muzzle_art.py")
class PortraitTests(unittest.TestCase):
    def test_portraits_are_distinct_rgba(self):
        images = [(SOURCES / (k+".png")).read_bytes() for k in PORTRAITS]
        self.assertEqual(len(set(images)), len(PORTRAITS))
        for data in images:
            self.assertTrue(data.startswith(HEADER))
            self.assertTrue(data.endswith(b"IEND\xaeB\x60\x82"))

    def test_alpha_and_uncropped_silhouettes(self):
        tools = ROOT / "Saved" / "ModelTools"
        if sys.version_info[:2] != (3, 13) or not (tools / "bpy").is_dir():
            self.skipTest("Project bpy requires Python 3.13 and Saved/ModelTools")
        with patch.object(sys, "path", [str(tools), *sys.path]):
            import bpy
        for key in PORTRAITS:
            with self.subTest(key=key):
                image = bpy.data.images.load(str(SOURCES / (key+".png")), check_existing=False)
                try:
                    self.assertEqual(tuple(image.size), (256,180))
                    alpha = image.pixels[:][3::4]
                    self.assertGreater(sum(a > .95 for a in alpha), 5000)
                    self.assertTrue(all(a == 0 for i,a in enumerate(alpha)
                                        if i%256 in (0,255) or i//256 in (0,179)))
                finally:
                    bpy.data.images.remove(image)


if __name__ == "__main__":
    unittest.main()

"""Gallery links must point to captures from the selected Unreal run."""
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from armory_gallery import captures


class GalleryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"+struct.pack(">II", 1280, 720)
        (self.folder / "aug_a3.png").write_bytes(self.header)

    def test_reload_uses_label_and_floor_uses_asset_key(self):
        (self.folder / "RELOAD_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3")
        self.assertEqual(shot["reload"], "RELOAD_AUG%20A3.png")
        self.assertEqual(shot["file"], "aug_a3.png")

    def test_floor_only_and_invalid_reload(self):
        shot, = captures(self.folder, selection="aug_a3")
        self.assertNotIn("reload", shot)
        (self.folder / "RELOAD_AUG A3.png").write_bytes(self.header[:-8]+struct.pack(">II", 640, 480))
        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            captures(self.folder, selection="aug_a3")

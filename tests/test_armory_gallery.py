"""Gallery links must point to captures from the selected Unreal run."""
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from armory_gallery import captures
from armory_models import PARTS


class GalleryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"+struct.pack(">II", 1280, 720)
        (self.folder / "aug_a3.png").write_bytes(self.header)

    def test_each_loose_attachment_requires_its_own_fitted_capture(self):
        for key in PARTS:
            (self.folder / (key+".png")).write_bytes(self.header)
            fitted = self.folder / ("fitted_"+key+".png")
            fitted.write_bytes(self.header)
            (self.folder / ("aimed_"+key+".png")).write_bytes(self.header)
        shots = captures(self.folder, parts=True)
        self.assertEqual(shots[0]["host"], "M4A1")
        self.assertEqual(captures(self.folder, parts=True, selection="ak12")[0]["host"], "AK12")
        with self.assertRaises(ValueError):
            captures(self.folder, parts=True, selection="akm")
        self.assertEqual(len(shots),len(PARTS))
        for shot in shots:
            self.assertEqual(shot["fitted"], "fitted_"+shot["file"])
            self.assertEqual(shot["aimed"], "aimed_"+shot["file"])
        fitted.unlink()
        with self.assertRaises(FileNotFoundError):
            captures(self.folder, parts=True)

    def test_inspection_requires_a_matching_frame_per_portable_weapon(self):
        bench = self.folder / "Inspection run"
        bench.mkdir()
        frame = bench / "BENCH_AUG A3.png"
        with self.assertRaises(FileNotFoundError):
            captures(self.folder, selection="aug_a3", bench=bench)
        frame.write_bytes(self.header[:-1] + b"0")
        with self.assertRaises(ValueError):
            captures(self.folder, selection="aug_a3", bench=bench)
        frame.write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3", bench=bench)
        self.assertEqual(shot["views"]["Bench"], "Inspection%20run/BENCH_AUG%20A3.png")

    def test_reload_uses_label_and_floor_uses_asset_key(self):
        (self.folder / "RELOAD_AUG A3.png").write_bytes(self.header)
        (self.folder / "SECOND_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3")
        self.assertEqual(shot["reload"], "RELOAD_AUG%20A3.png")
        self.assertEqual(shot["second"], "SECOND_AUG%20A3.png")
        self.assertEqual(shot["file"], "aug_a3.png")

    def test_mounted_views_do_not_grant_portable_status(self):
        training = self.folder / "Range proof"
        training.mkdir()
        (self.folder / "nsv.png").write_bytes(self.header)
        for prefix in ("MOUNT", "RELOAD", "INSERT"):
            (training / f"{prefix}_nsv.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="nsv", training=training)
        self.assertFalse(shot["portable"])
        self.assertEqual(shot["views"]["Insert"], "Range%20proof/INSERT_nsv.png")
        self.assertNotIn("reload", shot)

    def test_strict_action_coverage_and_dimensions(self):
        for prefix in ("ADS","FIRE","RELOAD"):
            with self.assertRaises(FileNotFoundError):
                captures(self.folder, selection="aug_a3", require_views=True)
            (self.folder / f"{prefix}_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3", require_views=True)
        self.assertEqual(shot["views"], {"Aim":"ADS_AUG%20A3.png","Fire":"FIRE_AUG%20A3.png"})
        (self.folder / "FIRE_AUG A3.png").write_bytes(self.header[:-1])
        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            captures(self.folder, selection="aug_a3")

    def test_fitted_sights_are_optional_and_do_not_replace_aim(self):
        for name in ("rpdn", "SCOPE_RPDN", "FIRE_RPDN", "RELOAD_RPDN", "m249", "REFLEX_M249"):
            (self.folder / (name+".png")).write_bytes(self.header)
        with self.assertRaisesRegex(FileNotFoundError, "ADS_RPDN"):
            captures(self.folder, selection="rpdn", require_views=True)
        (self.folder / "ADS_RPDN.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="rpdn", require_views=True)
        self.assertEqual(shot["views"]["Scope"], "SCOPE_RPDN.png")
        self.assertNotIn("Reflex", shot["views"])
        shot, = captures(self.folder, selection="m249")
        self.assertEqual(shot["views"], {"Reflex":"REFLEX_M249.png"})

    def test_comparison_requires_matching_action_and_escapes_spaces_once(self):
        prior = self.folder / "old views"
        prior.mkdir()
        for folder in (prior, self.folder):
            for name in ("aug_a3", "ADS_AUG A3", "RELOAD_AUG A3"):
                (folder / (name+".png")).write_bytes(self.header)
        (self.folder / "FIRE_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, prior, selection="aug_a3")
        self.assertEqual(shot["beforeViews"], {
            "Aim": "old%20views/ADS_AUG%20A3.png",
            "Reload": "old%20views/RELOAD_AUG%20A3.png"})

    def test_floor_only_and_invalid_reload(self):
        shot, = captures(self.folder, selection="aug_a3")
        self.assertNotIn("reload", shot)
        (self.folder / "RELOAD_AUG A3.png").write_bytes(self.header[:-8]+struct.pack(">II", 640, 480))
        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            captures(self.folder, selection="aug_a3")

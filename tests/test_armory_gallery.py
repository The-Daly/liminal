"""Gallery links must point to captures from the selected Unreal run."""
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from armory_gallery import captures, verify_firing_views, verify_floor_views, verify_grip_views, verify_optic_views, verify_rack_views
from armory_gallery import attachment_page
from armory_models import PARTS


class GalleryTests(unittest.TestCase):
    def test_rack_check_ignores_changes_outside_focused_row(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Optional Pillow checks require ModelTools")
        shots = [dict(file=name, views={"Wall rack":name}) for name in ("one.png","two.png")]
        frame = Image.new("L", (640,360), 40)
        frame.save(self.folder / "one.png")
        with self.assertRaisesRegex(ValueError, "blank rack"):
            verify_rack_views(self.folder, shots[:1])
        frame.paste(150, (200,140,410,170))
        frame.save(self.folder / "one.png")
        frame.paste(220, (0,260,640,360))
        frame.save(self.folder / "two.png")
        with self.assertRaisesRegex(ValueError, "repeated rack"):
            verify_rack_views(self.folder, shots)
        frame.paste(220, (250,170,310,210))
        frame.save(self.folder / "two.png")
        verify_rack_views(self.folder, shots)

    def test_rack_uses_model_id_not_family_and_checks_latest_frame(self):
        wall = self.folder / "upper rack"
        wall.mkdir()
        (wall / "RACK_STUDY.png").write_bytes(self.header)
        options = dict(selection="aug_a3", racks=[self.folder, wall])
        with self.assertRaisesRegex(FileNotFoundError, "RACK_aug_a3"):
            captures(self.folder, **options)
        (self.folder / "RACK_aug_a3.png").write_bytes(self.header)
        frame = wall / "RACK_aug_a3.png"
        frame.write_bytes(self.header[:-1])
        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            captures(self.folder, **options)
        frame.write_bytes(self.header)
        shot, = captures(self.folder, **options)
        self.assertEqual(shot["views"]["Wall rack"], "upper%20rack/RACK_aug_a3.png")

    def test_detail_must_belong_to_the_selected_inspection(self):
        (self.folder / "BENCH_AUG A3.png").write_bytes(self.header)
        (self.folder / "DETAIL_OPTIC_AUG A3.png").write_bytes(self.header)
        with self.assertRaisesRegex(FileNotFoundError, "DETAIL_AUG"):
            captures(self.folder, selection="aug_a3", require_detail=True)
        (self.folder / "DETAIL_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3", require_detail=True)
        self.assertEqual(shot["views"]["3x detail"], "DETAIL_AUG%20A3.png")

    def test_grip_check_ignores_hud_only_changes(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Optional Pillow checks require ModelTools")
        shot = dict(name="sample", views={"Ready":"ready.png"}, reload="load.png")
        frame = Image.new("L", (640,360), 40)
        frame.save(self.folder / "ready.png")
        frame.paste(200, (0,320,200,350))
        frame.save(self.folder / "load.png")
        with self.assertRaisesRegex(ValueError, "repeated Ready"):
            verify_grip_views(self.folder, [shot])
        frame.paste(130, (300,240,460,285))
        frame.save(self.folder / "load.png")
        verify_grip_views(self.folder, [shot])

    def test_updated_floor_pair_keeps_id_but_never_reuses_old_angle(self):
        recent = self.folder / "new floor"
        recent.mkdir()
        (self.folder / "REST_aug_a3.png").write_bytes(self.header)
        (recent / "aug_a3.png").write_bytes(self.header)
        options = dict(selection="aug_a3", floor_updates=[recent], require_angles=True)
        with self.assertRaisesRegex(FileNotFoundError, "REST_aug_a3"):
            captures(self.folder, **options)
        (recent / "REST_aug_a3.png").write_bytes(self.header)
        shot, = captures(self.folder, **options)
        self.assertEqual(shot["file"], "aug_a3.png")
        self.assertEqual(shot["floor"], "new%20floor/aug_a3.png")
        self.assertEqual(shot["views"]["Floor angle"], "new%20floor/REST_aug_a3.png")

    def test_grip_review_rejects_missing_recovery_and_reload_stages(self):
        (self.folder / "m700.png").write_bytes(self.header)
        for stage in ("READY", "ADS", "FIRE", "RELOAD", "REACH", "ACTION", "RELEASE"):
            (self.folder / f"{stage}_M700.png").write_bytes(self.header)
        for stage in ("RETURN", "POUCH", "SECOND"):
            with self.assertRaisesRegex(FileNotFoundError, stage + "_M700"):
                captures(self.folder, selection="m700", require_grips=True)
            (self.folder / f"{stage}_M700.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="m700", require_grips=True)
        self.assertIn("Back on grip", shot["views"])

    def test_firing_uses_restored_optic_not_bare_aim(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Optional Pillow checks require ModelTools")
        for prefix, value in (("ADS", 60), ("PRESHOT", 130), ("FIRE", 130)):
            Image.new("L", (1280,720), value).save(self.folder / (prefix+"_AUG A3.png"))
        shots = captures(self.folder, selection="aug_a3")
        verify_firing_views(self.folder, shots)
        Image.new("L", (1280,720), 60).save(self.folder / "FIRE_AUG A3.png")
        with self.assertRaisesRegex(ValueError, "Before shot"):
            verify_firing_views(self.folder, shots)

    def test_sight_picture_requires_clear_center_and_correct_reticle(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Optional Pillow checks require ModelTools")
        shots = [dict(name="test", views={"Reflex":"red.png", "Scope":"glass.png"})]
        frame = Image.new("RGB", (1280,720), "tan")
        frame.save(self.folder / "red.png")
        frame.save(self.folder / "glass.png")
        with self.assertRaisesRegex(ValueError, "center dot"):
            verify_optic_views(self.folder, shots)
        frame.putpixel((640,359), (255,30,12))
        frame.save(self.folder / "red.png")
        with self.assertRaisesRegex(ValueError, "horizontal reticle"):
            verify_optic_views(self.folder, shots)
        frame.putpixel((640,359), (255,240,184))
        for x in (605,675):
            frame.putpixel((x,360), (0,0,0))
        frame.save(self.folder / "glass.png")
        verify_optic_views(self.folder, shots)
        frame.paste("black", (624,350,636,370))
        frame.save(self.folder / "glass.png")
        with self.assertRaisesRegex(ValueError, "blocked sightline"):
            verify_optic_views(self.folder, shots)

    def test_floor_check_rejects_empty_and_repeated_frames(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Optional Pillow checks require ModelTools")
        shots = [dict(name=name, file=name+".png") for name in ("first", "second")]
        frame = Image.new("L", (160,90), 150)
        frame.save(self.folder / "first.png")
        with self.assertRaisesRegex(ValueError, "low contrast"):
            verify_floor_views(self.folder, shots[:1])
        frame.paste(30, (20,30,140,60))
        for shot in shots:
            frame.save(self.folder / shot["file"])
        with self.assertRaisesRegex(ValueError, "duplicate floor"):
            verify_floor_views(self.folder, shots)
        frame.paste(70, (45,20,65,70))
        frame.save(self.folder / "second.png")
        verify_floor_views(self.folder, shots)
        shots[0]["views"] = {"Floor angle": "second.png"}
        with self.assertRaisesRegex(ValueError, "duplicate floor capture of first angle"):
            verify_floor_views(self.folder, shots)

    def test_floor_angle_is_optional_unless_required_and_uses_asset_id(self):
        self.assertNotIn("views", captures(self.folder, selection="aug_a3")[0])
        with self.assertRaisesRegex(FileNotFoundError, "REST_aug_a3"):
            captures(self.folder, selection="aug_a3", require_angles=True)
        frame = self.folder / "REST_aug_a3.png"
        frame.write_bytes(self.header[:-1])
        with self.assertRaisesRegex(ValueError, "Floor angle"):
            captures(self.folder, selection="aug_a3")
        frame.write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3", require_angles=True)
        self.assertEqual(shot["views"], {"Floor angle": frame.name})

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"+struct.pack(">II", 1280, 720)
        (self.folder / "aug_a3.png").write_bytes(self.header)

    def test_bolt_cycle_and_return_are_separate_views(self):
        for name in ("m700", "REACH_M700", "ACTION_M700", "RELEASE_M700", "RETURN_M700", "POUCH_M700"):
            (self.folder / (name+".png")).write_bytes(self.header)
        shot, = captures(self.folder, selection="m700")
        self.assertEqual(list(shot["views"].items()), [
            ("Reach", "REACH_M700.png"), ("Cycle", "ACTION_M700.png"),
            ("Release", "RELEASE_M700.png"), ("Back on grip", "RETURN_M700.png"),
            ("Between rounds", "POUCH_M700.png")])

    def test_companion_uses_recorded_host_and_requires_each_aimed_view(self):
        source = self.folder / "parts run"
        source.mkdir()
        for key in PARTS:
            for prefix in ("", "fitted_", "aimed_"):
                (source / f"{prefix}{key}.png").write_bytes(self.header)
        with self.assertRaises(FileNotFoundError):
            attachment_page(self.folder, source)
        host = source / "attachment-host.txt"
        host.write_text("ak12")
        for shot in attachment_page(self.folder, source):
            self.assertEqual(shot["host"], "AK12")
            for view, prefix in (("floor", ""), ("fitted", "fitted_"), ("aimed", "aimed_")):
                self.assertEqual(shot[view], "parts%20run/" + prefix + shot["file"])
        (source / f"aimed_{key}.png").unlink()
        with self.assertRaisesRegex(ValueError, "Missing aimed"):
            attachment_page(self.folder, source)
        host.write_text("")
        with self.assertRaisesRegex(ValueError, "invalid attachment host"):
            attachment_page(self.folder, source)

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
        self.assertNotIn("Reverse", shot["views"])
        for prefix in ("REVERSE", "LIGHT_DETAIL", "CLEAN", "TILTED", "DETAIL_OPTIC", "CHOICE_MUZZLE",
                       "INSTALLED_OPTIC", "INSTALLED_MUZZLE"):
            (bench / f"{prefix}_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3", bench=bench)
        self.assertEqual(shot["views"]["Reverse"], "Inspection%20run/REVERSE_AUG%20A3.png")
        self.assertEqual(shot["views"]["Light detail"], "Inspection%20run/LIGHT_DETAIL_AUG%20A3.png")
        self.assertEqual(shot["views"]["Fitted"], "Inspection%20run/CLEAN_AUG%20A3.png")
        self.assertEqual(shot["views"]["Angled"], "Inspection%20run/TILTED_AUG%20A3.png")
        self.assertIn("Optic detail", shot["views"])
        self.assertIn("Installed optic", shot["views"])
        self.assertIn("Installed muzzle", shot["views"])
        self.assertIn("Muzzles", shot["views"])

    def test_updated_inspection_never_borrows_old_angles(self):
        recent = self.folder / "revision"
        recent.mkdir()
        for name in ("BENCH_AUG A3", "REVERSE_AUG A3", "LIGHT_DETAIL_AUG A3"):
            (self.folder / f"{name}.png").write_bytes(self.header)
        (recent / "BENCH_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3", bench=self.folder, bench_updates=[recent])
        self.assertEqual(shot["views"], {"Bench":"revision/BENCH_AUG%20A3.png"})

    def test_combat_update_owns_entire_sequence_without_filling_missing_frames(self):
        recent = self.folder / "new grip"
        recent.mkdir()
        for prefix in ("ADS", "FIRE", "RELOAD", "SECOND", "REACH"):
            (self.folder / f"{prefix}_AUG A3.png").write_bytes(self.header)
        for prefix in ("ADS", "RELOAD"):
            (recent / f"{prefix}_AUG A3.png").write_bytes(self.header)
        options = dict(selection="aug_a3", combat_updates=[self.folder, recent])
        with self.assertRaisesRegex(FileNotFoundError, "FIRE_AUG"):
            captures(self.folder, require_views=True, **options)
        shot, = captures(self.folder, **options)
        self.assertEqual(shot["views"], {"Aim": "new%20grip/ADS_AUG%20A3.png"})
        self.assertEqual(shot["reload"], "new%20grip/RELOAD_AUG%20A3.png")
        self.assertNotIn("second", shot)

    def test_m4_hip_frames_are_complete_and_not_shared_with_other_weapons(self):
        for name in ("m4a1", "HIP_READY", "HIP_FLASH", "HIP_RISE", "HIP_WISP", "HIP_RECOVERY"):
            (self.folder / f"{name}.png").write_bytes(self.header)
        with self.assertRaisesRegex(FileNotFoundError, "HIP_CLEAR"):
            captures(self.folder, selection="m4a1")
        (self.folder / "HIP_CLEAR.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="m4a1")
        self.assertEqual(shot["views"]["Hip wisp"], "HIP_WISP.png")
        other, = captures(self.folder, selection="aug_a3")
        self.assertNotIn("views", other)

    def test_follow_through_required_only_for_shot_sequences(self):
        for prefix in ("ADS", "FIRE"):
            (self.folder / f"{prefix}_AUG A3.png").write_bytes(self.header)
        with self.assertRaisesRegex(FileNotFoundError, "FOLLOW_AUG A3"):
            captures(self.folder, selection="aug_a3", require_smoke=True)
        (self.folder / "FOLLOW_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3", require_smoke=True)
        self.assertEqual(shot["views"]["Smoke"], "FOLLOW_AUG%20A3.png")

    def test_reload_uses_label_and_floor_uses_asset_key(self):
        (self.folder / "RELOAD_AUG A3.png").write_bytes(self.header)
        (self.folder / "SECOND_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, selection="aug_a3")
        self.assertEqual(shot["reload"], "RELOAD_AUG%20A3.png")
        self.assertEqual(shot["second"], "SECOND_AUG%20A3.png")
        self.assertEqual(shot["file"], "aug_a3.png")

    def test_retired_mounts_are_excluded_even_with_old_images(self):
        for key in ("m60d", "m242", "nsv", "m240", "m2hb", "kpvt", "pkmt"):
            (self.folder / f"{key}.png").write_bytes(self.header)
            self.assertEqual(captures(self.folder, selection=key), [])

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

    def test_split_baseline_uses_matching_inspection_not_old_floor_session(self):
        prior = self.folder / "old"
        bench = self.folder / "old bench"
        prior.mkdir()
        bench.mkdir()
        for name in ("aug_a3", "BENCH_AUG A3", "REST_aug_a3"):
            for root in (self.folder, prior):
                (root / (name+".png")).write_bytes(self.header)
        options = dict(selection="aug_a3", bench=self.folder, baseline_bench=bench)
        with self.assertRaises(FileNotFoundError):
            captures(self.folder, prior, **options)
        (bench / "BENCH_AUG A3.png").write_bytes(self.header)
        shot, = captures(self.folder, prior, **options)
        self.assertEqual(shot["beforeViews"], {
            "Floor angle": "old/REST_aug_a3.png",
            "Bench": "old%20bench/BENCH_AUG%20A3.png"})

    def test_floor_only_and_invalid_reload(self):
        shot, = captures(self.folder, selection="aug_a3")
        self.assertNotIn("reload", shot)
        (self.folder / "RELOAD_AUG A3.png").write_bytes(self.header[:-8]+struct.pack(">II", 640, 480))
        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            captures(self.folder, selection="aug_a3")

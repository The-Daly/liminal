"""Camera-local poses and isolated PIE component contract. No Unreal process."""
import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from armory_catalog import COMPACT_GRIPS, GRIP_X
from field_attachments import DRIFT, HUSH, MUZZLES, OPTICS, compatible_parts
from long_gun_view import (OPTIC_CENTER, PROFILES, loading, mounted, muzzle_offset,
                           optic_offset, pose, scope_projection)


RIFLE = "weapon_survey_rifle"
PIPE = "weapon_pipe_shotgun"
SHORT = "weapon_sawed_off"
STUDY = "weapon_ld_m4a1"


class Vector(NamedTuple):
    x: float
    y: float
    z: float

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scale):
        return Vector(self.x * scale, self.y * scale, self.z * scale)


class PoseTests(unittest.TestCase):
    def test_sv98_saddle_clears_camera_when_shouldered(self):
        profile = PROFILES["weapon_ld_sv98"]
        # Blender saddle starts at -444 mm, spans 167 mm, pivot is +69 mm.
        lip = (-444 + 167 - 69) / 10
        offset, _ = pose(profile, "None", 1., 0., 0.)
        self.assertLess(offset[0] + lip, 10.)
        ready, _ = pose(profile, "None", 0., 0., 0.)
        self.assertEqual(ready, pose(profile, "Scope", 0., 0., 0.)[0])

    def test_glove_wraps_grip_instead_of_scaling_with_stock_length(self):
        # Middle finger's inner pad from model_glove.build,
        # scaled around the same palm used by the field component.
        contacts = {key: (center, -10.2) for key, center in GRIP_X.items()}
        contacts.update(COMPACT_GRIPS)
        for key, (center, height) in contacts.items():
            x, y, z = PROFILES["weapon_ld_"+key].grip
            pad = x + .83 * (41.7 - 1.45 - 36.7)
            self.assertAlmostEqual(pad, center + 2.1, delta=.25, msg=key)
            self.assertEqual(y, 0.)
            self.assertAlmostEqual(z, height, delta=.1, msg=key)

    def test_scope_projection_keeps_reticle_centered_and_restores_full_length(self):
        for item, profile in PROFILES.items():
            if "Scope" not in [OPTICS.get(part) for part in compatible_parts(item)]:
                continue
            with self.subTest(item=item):
                for aim, lower in ((0., 0.), (.8, 0.), (1., 1.)):
                    self.assertEqual(scope_projection(profile, aim, lower), (optic_offset(profile), 1.))
                offset, _ = pose(profile, "Scope", 1., 0., 0.)
                seat, scale = scope_projection(profile, 1., 0.)
                self.assertAlmostEqual(offset[0] + seat[0] - 17.4 * scale, 17.5)
                self.assertAlmostEqual(offset[2] + seat[2] + OPTIC_CENTER, 0.)
                self.assertAlmostEqual(offset[1] + seat[1], 0.)
                self.assertGreater(scale, 0.)

    def test_end_faces_are_local_and_only_named_cosmetics_are_visible(self):
        for item, profile in PROFILES.items():
            with self.subTest(item=item):
                end = muzzle_offset(profile)
                self.assertTrue(all(isinstance(value, float) for value in end))
                self.assertEqual(end, (profile.muzzle_x, 0., .2 if item == "weapon_ld_tkpd" else 0.))
                bare = mounted(profile, "None", False)
                self.assertEqual(mounted(profile, "None", False, "unknown"), bare)
                for part in set(compatible_parts(item)) & MUZZLES.keys():
                    mesh = MUZZLES[part]
                    self.assertEqual(mounted(profile, "None", False, mesh), bare | {mesh})

    def test_study_plinths_touch_the_local_surface_and_keep_ads_centred(self):
        # Surface heights from the FBXs. The M4A1's distant crest is not its seat.
        for suffix, surface in (("m4a1", 3.3), ("sa58", 2.3), ("aug_a3", 7.18),
                                ("m249", 7.33), ("pkm", 6.2), ("m60", 6.54),
                                ("rpk16", 6.46), ("rpdn", 6.26)):
            profile = PROFILES["weapon_ld_"+suffix]
            x, y, z = optic_offset(profile)
            self.assertEqual(y, 0.)
            self.assertLessEqual(z+3.25, surface)
            self.assertGreater(z+3.25, surface-.3)
            if suffix == "m249":
                self.assertTrue(-18 < x-5 < -4)
        for item, profile in PROFILES.items():
            for part in set(compatible_parts(item)) & OPTICS.keys():
                _, _, rise = (scope_projection(profile, 1., 0.)[0] if OPTICS[part] == "Scope"
                              else optic_offset(profile))
                offset, angles = pose(profile, OPTICS[part], 1., 0., 0.)
                self.assertAlmostEqual(offset[2]+rise+OPTIC_CENTER, 0., msg=item)
                self.assertGreater(rise+OPTIC_CENTER, profile.crest, item)
                self.assertEqual(angles, (0., 0., 0.))

    def test_sa58_rear_ring_below_projected_lens(self):
        profile = PROFILES["weapon_ld_sa58"]
        (x, _, z), _ = pose(profile, "Scope", 1., 0., 0.)
        self.assertLess((z + 6.38) / (x - 18.2), -1.83 / 17.5)

    def test_support_iron_view_sits_inside_the_guard(self):
        for key in ("m249","m60","pkm","uk59l","rpk74","rpk16","rpd","rpdn"):
            profile = PROFILES["weapon_ld_"+key]
            offset, _ = pose(profile, "None", 1., 0., 0.)
            self.assertAlmostEqual(profile.crest+offset[2], .67, delta=.03, msg=key)

    def test_hollow_optics_share_exact_camera_axis(self):
        for item, optic in ((RIFLE, "Reflex"), (RIFLE, "Scope"), (PIPE, "Reflex")):
            with self.subTest(item=item, optic=optic):
                profile = PROFILES[item]
                offset, angles = pose(profile, optic, 1., 0., 0.)
                self.assertEqual(offset, (38., 0., -7.6))
                self.assertEqual(angles, (0., 0., 0.))
                self.assertLess(profile.crest, 5.5)

    def test_bare_sights_and_motion(self):
        for item, top in ((RIFLE, 4.75), (PIPE, 3.4), (SHORT, 3.4)):
            p = PROFILES[item]
            hip, _ = pose(p, "None", 0., 0., 0.)
            aim, angles = pose(p, "None", 1., 0., 0.)
            self.assertEqual(aim, (38., 0., -(top + .55)))
            self.assertGreater(hip[1], aim[1])
            self.assertLess(hip[2], aim[2])
            kick, fired = pose(p, "None", 1., .17, 0.)
            self.assertLess(kick[0], aim[0])
            self.assertGreater(fired[0], angles[0])
            reload_position, tilted = pose(p, "None", 0., 0., 1.)
            self.assertGreater(reload_position[2], hip[2])
            self.assertGreater(reload_position[0], hip[0])
            self.assertGreater(tilted[2], 30)
            self.assertEqual(loading(p, 0.), (0., p.support))
            drop, support = loading(p, 1.)
            self.assertEqual(drop, 6 if item == RIFLE else 0)
            self.assertLess(support[2], p.support[2])


class ComponentTests(unittest.TestCase):
    def setUp(self):
        self.u = MagicMock()
        self.u.load_asset.side_effect = lambda path: path
        actor = MagicMock()
        actor.call_method.side_effect = lambda method, args: MagicMock()
        self.u.get_default_object.return_value.call_method.return_value = actor
        spec = importlib.util.spec_from_file_location(
            "ld_long_gun_view", ROOT / "Content/Python/ld_long_gun_view.py")
        adapter = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, unreal=self.u):
            spec.loader.exec_module(adapter)
        self.session = SimpleNamespace(world=object(), pawn=MagicMock(),
                                       run=SimpleNamespace(active=True, in_office=False, fittings={}))
        self.view = adapter.LongGunView(self.session)
        self.camera = MagicMock()

    def show(self, item, optic="None", light=False):
        choices = ("None", *(OPTICS[p] for p in compatible_parts(item) if p in OPTICS))
        gun = SimpleNamespace(item_id=item, fit_key=item, optic=optic, optics=choices, light=light)
        return self.view.show(gun, self.camera, 1., 0., 0.)

    def test_angled_handle_returns_from_reload_and_releases_on_switch(self):
        self.u.Rotator.side_effect = lambda **angles: SimpleNamespace(**angles)
        item = "weapon_ld_aug_a3"
        self.assertEqual(PROFILES[item].support, (12.2, -.35, -8.8))
        self.show(item)
        wrist = self.view.parts["Support"].set_relative_rotation
        ready = SimpleNamespace(pitch=23., yaw=8., roll=-3.)
        self.assertEqual(wrist.call_args.args[0], ready)
        gun = SimpleNamespace(item_id=item, fit_key=item, optic="None",
                              optics=("None",), light=False, hand_progress=.48)
        self.view.show(gun, self.camera, 0., 0., 1.)
        self.assertEqual(wrist.call_args.args[0], SimpleNamespace(pitch=38., yaw=-26., roll=6.))
        self.show(item)
        self.assertEqual(wrist.call_args.args[0], ready)
        self.show(STUDY)
        self.assertEqual(wrist.call_args.args[0], SimpleNamespace(pitch=22., yaw=12., roll=-22.))

    def test_support_wrist_tracks_insert_and_resets_on_interrupted_reload(self):
        self.u.Rotator.side_effect = lambda **angles: SimpleNamespace(**angles)
        self.u.MathLibrary.compose_rotators.side_effect = lambda base, turn: (base, turn)
        for key, pitch in (("ak74", 17.), ("rpd", -13.)):
            item = "weapon_ld_" + key
            gun = SimpleNamespace(item_id=item, fit_key=item, optic="None",
                                  optics=("None",), light=False, hand_progress=.48)
            self.view.show(gun, self.camera, 0., 0., 1.)
            wrist = self.view.parts["Support"].set_relative_rotation
            base, turn = wrist.call_args.args[0]
            self.assertEqual(base.pitch, 34. if key == "rpd" else 4.)
            self.assertAlmostEqual(turn.pitch, pitch)
            self.show(STUDY)
            self.assertEqual(wrist.call_args.args[0], SimpleNamespace(pitch=22., yaw=12., roll=-22.))

    def test_cosmetics_reseat_on_model_change_and_hide_on_removal(self):
        self.u.Vector = Vector
        self.u.MathLibrary.transform_location.side_effect = lambda _, point: point
        self.u.MathLibrary.get_forward_vector.return_value = Vector(1., 0., 0.)
        self.session.run.fittings = {RIFLE: (HUSH,), STUDY: (HUSH,)}
        self.view._part("Hush")
        bounds = self.view.parts["Hush"].static_mesh.get_bounds.return_value
        bounds.origin.x, bounds.box_extent.x = 5., 7.
        self.view._part("Drift")
        bounds = self.view.parts["Drift"].static_mesh.get_bounds.return_value
        bounds.origin.x, bounds.box_extent.x = 1., 2.
        muzzle, _ = self.show(RIFLE, "Reflex")
        self.assertAlmostEqual(muzzle.x, 38.+44.66+12.)
        part = self.view.parts["Hush"]
        part.set_static_mesh.assert_called_once_with("/Game/Expedition/Models/SM_LD_Hush")
        part.set_relative_location.assert_called_once_with(Vector(44.66, 0., 0.), False, True)
        self.show(RIFLE, "Reflex")
        self.assertEqual(part.set_relative_location.call_count, 1)
        self.show(STUDY, "Reflex", True)
        self.assertIs(self.view.parts["Hush"], part)
        part.set_relative_location.assert_called_with(Vector(42.8, 0., 0.), False, True)
        self.view.parts["Reflex"].set_relative_location.assert_called_with(
            Vector(*optic_offset(PROFILES[STUDY])), False, True)
        self.session.run.fittings[STUDY] = (DRIFT,)
        self.show(STUDY, "Reflex", True)
        part.set_visibility.assert_called_with(False)
        drift = self.view.parts["Drift"]
        drift.set_static_mesh.assert_called_once_with("/Game/Expedition/Models/SM_LD_Drift")
        drift.set_relative_location.assert_called_once_with(Vector(42.8, 0., 0.), False, True)
        self.assertEqual(self.view.active, {"Study_m4a1", "Study_m4a1_Mag", "Glove", "Support",
                                            "Drift", "Reflex", "FieldLight"})
        self.session.run.fittings.clear()
        self.show(STUDY)
        drift.set_visibility.assert_called_with(False)
        self.assertFalse(self.view.active & set(MUZZLES.values()))
        for component in (part, drift):
            component.set_only_owner_see.assert_called_once_with(True)
            component.set_collision_enabled.assert_called_once_with(self.u.CollisionEnabled.NO_COLLISION)

    def test_invalid_or_incompatible_end_does_not_load_a_component(self):
        self.session.run.fittings = {SHORT: (HUSH,), RIFLE: ("unknown",)}
        for item in (SHORT, RIFLE):
            self.show(item)
            self.assertFalse(self.view.parts.keys() & MUZZLES.values())

    def test_field_assets_never_share_preview_components(self):
        hands = {"Glove", "Support"}
        self.show(RIFLE, "Scope", True)
        self.assertEqual(self.view.active, hands | {"DisplayCarbine", "SurveyMagazine", "Scope", "FieldLight"})
        self.show(PIPE, "Reflex")
        self.assertEqual(self.view.active, hands | {"PipeShotgun", "PipeShotgunForearm", "Reflex"})
        for key in ("Scope", "Reflex"):
            self.view.parts[key].set_static_mesh.assert_called_once_with(
                "/Game/Expedition/Models/SM_LD_Field" + key)
        self.show(SHORT, "Scope", True)
        self.assertEqual(self.view.active, hands | {"SawedOff", "SawedOffForearm", "FieldLight"})
        self.assertEqual(len(self.view.parts), 11)
        for name, part in self.view.parts.items():
            part.set_collision_enabled.assert_called_once_with(self.u.CollisionEnabled.NO_COLLISION)
            part.set_cast_shadow.assert_called_once_with(False)
            part.set_only_owner_see.assert_called_once_with(True)
            part.set_visibility.assert_called_with(name in self.view.active)
        self.assertIsNot(self.view.parts["Glove"], self.view.parts["Support"])
        self.assertEqual(self.u.load_asset.call_count, 11)
        self.view.hide()
        self.view.hide()
        self.assertFalse(self.view.active)
        for part in self.view.parts.values():
            part.set_visibility.assert_called_with(False)
        self.show(RIFLE, "Reflex")
        self.assertEqual(self.u.load_asset.call_count, 11)
        self.view.actor.set_actor_hidden_in_game.assert_called_with(False)
        self.session.run.active = False
        self.show(PIPE)
        self.assertFalse(self.view.active)
        self.view.actor.set_actor_hidden_in_game.assert_called_with(True)
        self.session.run.in_office = True
        self.show(PIPE)
        self.assertIn("PipeShotgun", self.view.active)
        self.view.actor.set_actor_hidden_in_game.assert_called_with(False)

    def test_world_flash_with_camera_facing_positive_y(self):
        def transform(frame, point):
            if not hasattr(frame, "location"):  # Palm registration, not the camera.
                return point
            self.assertEqual(frame.rotation, 90)
            return frame.location + Vector(-point.y, point.x, point.z)

        self.u.Transform = SimpleNamespace
        self.u.Vector = Vector
        self.camera.get_camera_location.return_value = Vector(123, -417, 158)
        self.camera.get_camera_rotation.return_value = 90
        math = self.u.MathLibrary
        math.transform_location.side_effect = transform
        math.get_forward_vector.return_value = Vector(0, 1, 0)
        for item, optic, y, z in ((RIFLE, "Scope", -334.34, 150.4),
                                  (PIPE, "Reflex", -325.1, 150.4),
                                  (SHORT, "None", -346.3, 154.05)):
            muzzle, direction = self.show(item, optic)
            for actual, expected in zip(muzzle, (123, y, z)):
                self.assertAlmostEqual(actual, expected)
            self.assertIs(direction, math.compose_rotators.return_value)
            math.get_forward_vector.assert_called_with(direction)


if __name__ == "__main__":
    unittest.main()

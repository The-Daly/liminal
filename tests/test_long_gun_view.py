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

from long_gun_view import PROFILES, loading, pose


RIFLE = "weapon_survey_rifle"
PIPE = "weapon_pipe_shotgun"
SHORT = "weapon_sawed_off"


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
            lowered, tilted = pose(p, "None", 0., 0., 1.)
            self.assertLess(lowered[2], hip[2])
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
                                       run=SimpleNamespace(active=True, in_office=False))
        self.view = adapter.LongGunView(self.session)
        self.camera = MagicMock()

    def show(self, item, optic="None", light=False):
        choices = {RIFLE: ("None", "Reflex", "Scope"), PIPE: ("None", "Reflex"), SHORT: ("None",)}
        gun = SimpleNamespace(item_id=item, optic=optic, optics=choices[item], light=light)
        return self.view.show(gun, self.camera, 1., 0., 0.)

    def test_field_assets_never_share_preview_components(self):
        hands = {"Glove", "Support"}
        self.show(RIFLE, "Scope", True)
        self.assertEqual(self.view.active, hands | {"DisplayCarbine", "SurveyMagazine", "Scope", "FieldLight"})
        self.show(PIPE, "Reflex")
        self.assertEqual(self.view.active, hands | {"PipeShotgun", "Reflex"})
        for key in ("Scope", "Reflex"):
            self.view.parts[key].set_static_mesh.assert_called_once_with(
                "/Game/Expedition/Models/SM_LD_Field" + key)
        self.show(SHORT, "Scope", True)
        self.assertEqual(self.view.active, hands | {"SawedOff", "FieldLight"})
        self.assertEqual(len(self.view.parts), 9)
        for name, part in self.view.parts.items():
            part.set_collision_enabled.assert_called_once_with(self.u.CollisionEnabled.NO_COLLISION)
            part.set_cast_shadow.assert_called_once_with(False)
            part.set_only_owner_see.assert_called_once_with(True)
            part.set_visibility.assert_called_with(name in self.view.active)
        self.assertIsNot(self.view.parts["Glove"], self.view.parts["Support"])
        self.assertEqual(self.u.load_asset.call_count, 9)
        self.view.hide()
        self.view.hide()
        self.assertFalse(self.view.active)
        for part in self.view.parts.values():
            part.set_visibility.assert_called_with(False)
        self.show(RIFLE, "Reflex")
        self.assertEqual(self.u.load_asset.call_count, 9)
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

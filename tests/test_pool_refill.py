import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from expedition_run import EMPTY_BOTTLE, WATER, ExpeditionRun


def vector(x, y, z):
    return SimpleNamespace(x=x, y=y, z=z)


class PoolRefillTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "bntg.json"
        self.live = SimpleNamespace(save_path=self.path, session=None, KEYS={"F": "F"})
        self.u = u = Mock()
        u.Vector = vector
        self.world = world = u.get_editor_subsystem.return_value.get_game_world.return_value
        world.get_name.return_value = "UEDPIE_0_L37_Sublimity"
        u.GameplayStatics.is_game_paused.return_value = False
        self.pc = u.GameplayStatics.get_player_controller.return_value
        self.pawn = self.pc.get_controlled_pawn.return_value
        self.pawn.get_component_by_class.return_value.get_scaled_capsule_half_height.return_value = 88
        self.pawn.get_actor_location.return_value = vector(600, 1650, 60.15)
        self.sheet = Mock()
        self.sheet.get_component_by_class.return_value = None
        u.GameplayStatics.get_all_actors_with_tag.return_value = [self.sheet]
        self.sheet.get_actor_transform.return_value = (-800, 2175, -6, 80, 14.5, 1.)

        def inverse(transform, p):
            x, y, z, sx, sy, sz = transform
            return vector((p.x-x)/sx, (p.y-y)/sy, (p.z-z)/sz)

        u.MathLibrary.inverse_transform_location.side_effect = inverse
        self.spec = importlib.util.spec_from_file_location(
            "ld_pool_refill", ROOT / "Content/Python/ld_pool_refill.py")
        self.pool = importlib.util.module_from_spec(self.spec)
        self.load()

    def load(self):
        with patch.dict(sys.modules, unreal=self.u, ld_expedition=self.live):
            self.spec.loader.exec_module(self.pool)
            self.pool.register()

    def seed(self):
        run = ExpeditionRun(self.path)
        run._inventory.carried.add_item(run._registry, EMPTY_BOTTLE, 2)
        run._save()

    def input(self, down):
        self.pc.is_input_key_down.return_value = down
        self.pc.was_input_key_just_pressed.return_value = down
        self.pool.tick(.016)

    def lantern_court(self):
        # basins.centre(0, 0), BEDS[0]=330, WATER=354; a 2200x2200x1 grid.
        self.pawn.get_actor_location.return_value = vector(4900, 5400, 420.15)
        batch = Mock()
        self.sheet.get_component_by_class.return_value = batch
        batch.get_instances_overlapping_sphere.return_value = [17]
        batch.get_instance_transform.return_value = (4900, 5400, 354, 22, 22, .01)
        return batch

    def test_logged_shallows_pose_is_above_the_surface_not_a_refill(self):
        self.seed()
        before = self.path.read_bytes()
        self.pawn.get_actor_location.return_value = vector(600, 1650, 84.150002)
        self.input(True)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse(self.pool.in_water(self.world, self.pawn))
        self.pawn.get_actor_location.return_value = vector(600, 1650, 60.15)
        self.assertAlmostEqual(self.pool.water_depth(self.world, self.pawn), 21.85)

    def test_dry_to_wet_requires_new_press_and_reloads_current_pack(self):
        self.seed()
        before = self.path.read_bytes()
        self.pawn.get_actor_location.return_value = vector(600, 1160, 90)
        self.input(True)
        self.lantern_court()
        self.input(True)
        # PIE console release can still report a stale just-pressed event.
        self.pc.is_input_key_down.return_value = False
        self.pool.tick(.016)
        self.assertEqual(before, self.path.read_bytes())
        self.input(False)
        self.input(True)
        self.load()
        self.input(True)
        self.u.register_slate_post_tick_callback.assert_called_once()
        changed = ExpeditionRun(self.path)
        self.assertEqual(changed._inventory.carried.quantity(EMPTY_BOTTLE), 1)
        changed.cycle = 37
        changed._save()
        for _ in range(2):
            self.input(False)
            self.input(True)
        restored = ExpeditionRun(self.path)
        self.assertEqual((restored.team, restored.cycle), ("bntg", 37))
        self.assertEqual(restored._inventory.carried.quantity(EMPTY_BOTTLE), 0)
        self.assertEqual(restored._inventory.carried.quantity(WATER), 2)
        self.pc.was_input_key_just_pressed.assert_called_with("F")

    def test_missing_corrupt_active_or_in_use_profile_is_never_written(self):
        self.input(True)
        self.assertFalse(self.path.exists())
        for data in (b"{}", b"broken", b'{"active": true, "player_state_id": "player_state_v0_bntg"}'):
            self.path.write_bytes(data)
            self.input(False)
            self.input(True)
            self.assertEqual(self.path.read_bytes(), data)
        self.path.unlink()
        self.seed()
        before = self.path.read_bytes()
        self.live.session = object()
        self.input(False)
        self.input(True)
        self.assertEqual(self.path.read_bytes(), before)

    def test_other_maps_pause_and_absent_sheets_cannot_refill(self):
        self.seed()
        before = self.path.read_bytes()
        for name in ("LD_ServiceHalls_Expedition", "UEDPIE_0_L37_Sublimity_Copy"):
            self.world.get_name.return_value = name
            self.input(True)
        self.world.get_name.return_value = "L37_Sublimity"
        self.u.GameplayStatics.is_game_paused.return_value = True
        self.input(True)
        self.pc.was_input_key_just_pressed.assert_not_called()
        self.u.GameplayStatics.is_game_paused.return_value = False
        self.u.GameplayStatics.get_all_actors_with_tag.return_value = []
        self.input(True)
        self.assertEqual(self.path.read_bytes(), before)

    def test_district_uses_instance_and_exact_slope_intersection(self):
        batch = self.lantern_court()
        self.assertAlmostEqual(self.pool.water_depth(self.world, self.pawn), 21.85)
        batch.get_instances_overlapping_sphere.assert_called_once_with(
            self.pawn.get_actor_location.return_value, 88, True)
        batch.get_instance_transform.assert_called_once_with(17, True)
        self.pawn.get_actor_location.return_value = vector(4900, 5400, 443)
        self.assertFalse(self.pool.in_water(self.world, self.pawn))
        crosses = self.pool._submerged_fraction
        self.assertAlmostEqual(crosses(vector(51, 5, -10), vector(31, 5, 90)), .1)
        self.assertFalse(crosses(vector(49, 5, -10), vector(69, 5, 90)))
        self.assertFalse(crosses(vector(0, 0, 0), vector(0, 0, 176)))
        self.assertFalse(crosses(vector(0, 0, -200), vector(0, 0, -24)))


if __name__ == "__main__":
    unittest.main()

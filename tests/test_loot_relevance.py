"""Exercise the PIE prop lifetimes with stand-ins for the Unreal API only."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from expedition_drops import DropMixin, WorldDrop
from expedition_run import WATER
from ingress_sites import LOCKERS, SCENES
from locker_phases import phase
from outpost_site import LOOSE, SITE


def drop(key, x, layer=0):
    return WorldDrop(key, WATER, 1, x, 0., -5.*layer, layer)


class LootRelevanceTests(unittest.TestCase):
    def setUp(self):
        with patch.dict(sys.modules, unreal=MagicMock()), patch.object(
                sys, "path", [str(ROOT / "Content/Python"), *sys.path]):
            import ld_ground_loot as ground
            import ld_office_traces as traces
        self.ground = ground
        self.sight = self.enterContext(patch.object(ground, "Sight"))
        self.spawn = self.enterContext(patch.object(traces, "_spawn", side_effect=lambda *_: MagicMock()))
        self.point = self.enterContext(patch.object(ground, "_point"))
        self.s = s = MagicMock(layer=0, terminal=None, transit=None)
        s.inspect.active = False
        s.run.active, s.run.cycle, s.run.drops = False, 0, ()
        s.run.loose_items = {key: WATER for key in LOOSE}
        s.run.loose_fittings.side_effect = lambda key: DropMixin.loose_fittings(s.run, key)
        self.claims = set()
        s.run.loose_claimed.side_effect = self.claims.__contains__
        s.pc.get_control_rotation.return_value = SimpleNamespace(yaw=0., pitch=-30.)
        s.pawn.get_actor_location.return_value = SimpleNamespace(x=0., y=0.)
        s.traces = traces.OfficeTraces(s)
        s.traces.arrange(s, 0)

    def test_landing_loads_current_pairs_and_retires_outpost_including_collision(self):
        s = self.s
        loot = self.ground.GroundLoot(s)
        self.assertFalse(s.traces.landmarks or s.traces.lockers or loot.actors)
        self.point.assert_not_called()
        s.layer = SITE.layer
        loot.sync()
        self.assertEqual(set(loot.actors), set(LOOSE))
        self.assertEqual(set(s.traces.landmarks), {p.name for p in SCENES if p.layer == s.layer})
        self.assertEqual(set(s.traces.lockers), {i for i,p in enumerate(LOCKERS) if p.layer == s.layer})
        old = [*loot._outpost, *loot.actors.values()]
        for pair in (*s.traces.landmarks.values(), *s.traces.lockers.values()):
            old.extend(pair)
        count = self.spawn.call_count
        loot.sync()
        self.assertEqual(self.spawn.call_count, count)
        s.layer = 0
        loot.sync()
        for actor in old:
            actor.destroy_actor.assert_called_once_with()
        self.assertFalse(loot.actors or loot._outpost)
        self.claims.add("water")
        s.layer = SITE.layer
        loot.sync()
        self.assertEqual(set(loot.actors), set(LOOSE) - self.claims)

    def test_direct_locker_access_before_travel_and_after_cycle_change(self):
        s = self.s
        loot = self.ground.GroundLoot(s)
        s.traces.arrange(s, 5)
        actor, block = s.traces.lockers[0]
        mesh = actor.get_component_by_class.return_value.set_static_mesh
        mesh.assert_called_once()
        self.ground.u.load_asset.assert_any_call("/Game/Expedition/Models/SM_LD_" + phase(0, 5))
        s.layer = LOCKERS[0].layer
        loot.sync()
        self.assertIs(s.traces.lockers[0][0], actor)
        s.traces.arrange(s, 6)
        self.assertEqual(mesh.call_count, 2)
        block.set_actor_enable_collision.assert_called_with(True)

    def test_saved_stacks_follow_teleports_without_a_count_cap_or_idle_churn(self):
        s = self.s
        far = tuple(drop(str(i), 300+i*.5) for i in range(100))
        s.run.drops = (drop("local", 0), drop("below", 0, 1), *far)
        loot = self.ground.GroundLoot(s)
        self.assertEqual(set(loot.actors), {"local"})
        first = loot.actors["local"]
        loot.sync(SimpleNamespace(x=32500, y=0))
        first.destroy_actor.assert_called_once_with()
        self.assertEqual(set(loot.actors), {row.id for row in far})
        count = self.spawn.call_count
        loot.sync(SimpleNamespace(x=32600, y=0))
        self.assertEqual(self.spawn.call_count, count)
        loot.sync()
        self.assertEqual(set(loot.actors), {"local"})
        self.assertEqual(len(s.run.drops), 102)
        s.run.drops = ()
        loot.sync()
        self.assertFalse(loot.actors)

    def test_only_focused_assembly_requests_detail_and_modal_pause_releases_it(self):
        self.s.run.drops = (drop("a", 0), drop("b", 1))
        loot = self.ground.GroundLoot(self.s)
        loot.clear = Mock(return_value=True)
        pieces = {key: (Mock(), Mock()) for key in loot.actors}
        silent = self.ground.u.PropertyAccessChangeNotifyMode.NEVER
        for key, actor in loot.actors.items():
            loot.contacts[key] = (Mock(),)
            actor.get_components_by_class.return_value = pieces[key]
        with patch.object(self.ground, "monotonic", return_value=1.) as clock:
            loot.focus(0, 0)
            loot.focus(0, 0)
            for mesh in pieces["a"]:
                mesh.set_editor_property.assert_called_once_with("force_mip_streaming", True, notify_mode=silent)
            loot.focus(1, 0)
            for mesh in pieces["a"]:
                mesh.set_editor_property.assert_called_with("force_mip_streaming", False, notify_mode=silent)
            for mesh in pieces["b"]:
                mesh.set_editor_property.assert_called_once_with("force_mip_streaming", True, notify_mode=silent)
            clock.return_value = 2.
            loot.sync()
            for mesh in pieces["b"]:
                mesh.set_editor_property.assert_called_with("force_mip_streaming", False, notify_mode=silent)
            self.assertIsNone(loot._detail_key)

    def test_empty_floor_skips_camera_and_occluded_best_does_not_mask_next_pickup(self):
        s = self.s
        loot = self.ground.GroundLoot(s)
        self.assertIsNone(loot.focus(0, 0))
        self.sight.assert_not_called()
        s.pc.get_control_rotation.assert_not_called()
        s.pawn.get_actor_location.assert_not_called()
        s.run.drops = (drop("blocked", .5), drop("visible", 1.), drop("worse", 1.5))
        loot.sync()
        loot.clear = Mock(side_effect=[False, True])
        row = loot.focus(0, 0)
        self.assertEqual(row.id, "visible")
        self.assertEqual(loot.clear.call_count, 2)
        s.run.pickup.return_value = "Not enough pack space or weight capacity."
        loot.interact(row, {"F"})
        self.assertIn(row.id, loot.actors)
        s.run.drops = tuple(r for r in s.run.drops if r != row)
        loot.sync()
        self.assertNotIn(row.id, loot.actors)


if __name__ == "__main__":
    unittest.main()

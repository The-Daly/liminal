"""Exercise the local PIE adapter against the real Party and counted UE calls."""
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from party_model import Party, TEAMS


class Vector:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z

    def __add__(self, other):
        return Vector(self.x+other.x, self.y+other.y, self.z+other.z)

    def __sub__(self, other):
        return self + other * -1

    def __mul__(self, scale):
        return Vector(self.x*scale, self.y*scale, self.z*scale)


class PartyRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.u = u = Mock()
        u.Vector, u.Rotator = Vector, SimpleNamespace
        u.MathLibrary.get_forward_vector.return_value = Vector(1,0,0)
        u.MathLibrary.get_right_vector.return_value = Vector(0,1,0)
        u.MathLibrary.get_up_vector.return_value = Vector(0,0,1)
        u.SystemLibrary.line_trace_single.return_value = None
        combat = SimpleNamespace(hittable=lambda actor: actor.set_actor_enable_collision(True))
        with patch.dict(sys.modules, unreal=u, ld_expedition_combat=combat):
            cls = runpy.run_path(str(ROOT / "Content/Python/ld_party.py"))["FieldParty"]

        self.s = session = Mock()
        session.run.active, session.run.team = True, "meg"
        session.pc.get_control_rotation.return_value = SimpleNamespace(yaw=0)
        session.combat.sound.clips = {"shot": object(), "hit": object()}
        session.actors = {}
        for tag in ("SearchHit", "Sidearm", "Pry", *("Party_"+team for team in TEAMS)):
            for i in range(5):
                actor = session.actors[f"LD_{tag}_{i}"] = Mock()
                actor.was_recently_rendered.return_value = False
                actor.get_actor_scale3d.return_value = Vector(1,1,1)
                mesh = actor.get_component_by_class.return_value
                mesh.get_socket_location.return_value = Vector(0,0,112)
        self.field = cls(session)

    def test_empty_roll_keeps_all_rigs_parked_without_audio_or_repeated_writes(self):
        field = self.field
        field.start(seed=0)
        self.assertFalse(field.party.members)
        field.tick(.1, 0, 0, True)
        field.stop()
        for actor in self.s.actors.values():
            actor.set_actor_hidden_in_game.assert_called_once_with(True)
            actor.set_actor_enable_collision.assert_called_once_with(False)
        for team in TEAMS:
            for body in field.bodies[team]:
                mesh = body.get_component_by_class.return_value
                mesh.set_component_tick_enabled.assert_called_once_with(False)
        self.u.SoundAttenuation.assert_not_called()
        self.u.load_asset.assert_not_called()

    def test_far_visual_work_drops_without_decimating_simulation_or_proxies(self):
        field = self.field
        force = ("clippers", 5)
        field.start(force, seed=4)
        reference = Party(4, force=force)
        for _ in range(60):
            field.tick(1/60, 0., 0., True)
            reference.tick(1/60, 0., 0., "meg", True, set())
            self.assertEqual(field.party.members, reference.members)
            for i,m in enumerate(reference.members):
                pos, rot, *_ = field.cores[i].set_actor_location_and_rotation.call_args.args
                self.assertEqual((pos.x,pos.y,pos.z,rot.yaw), (100*m.x,100*m.y,85,m.yaw))
        for i,mesh in enumerate(field._meshes):
            # Includes the immediate placement at deployment.
            self.assertEqual(field.cores[i].set_actor_location_and_rotation.call_count, 61)
            self.assertEqual(mesh.get_socket_location.call_count, 11)
        self.u.SystemLibrary.line_trace_single.assert_not_called()
        self.u.load_asset.assert_not_called()

    def test_rendered_gear_body_and_approach_wake_on_the_same_frame(self):
        field = self.field
        field.start(("clippers",1), seed=4)
        member, = field.party.members
        mesh, = field._meshes
        for obj in (field.gear[member.weapon][0], field.bodies["clippers"][0]):
            mesh.get_socket_location.reset_mock()
            field.tick(.01, 0, 0, False)
            mesh.get_socket_location.assert_not_called()
            obj.was_recently_rendered.return_value = True
            field.tick(.01, 0, 0, False)
            mesh.get_socket_location.assert_called_once_with("hand_r")
            obj.was_recently_rendered.return_value = False
        field.tick(.01, member.x+125, member.y, False)
        self.assertEqual(mesh.get_socket_location.call_count, 2)
        field.tick(.01, member.x+3, member.y, False)
        self.assertIn("Pistol contact", field.warning)
        self.s.run.encounter_strike.assert_not_called()
        for _ in range(14):
            field.tick(.1, member.x+3, member.y, False)
        self.s.run.encounter_strike.assert_called_once()

    def test_fall_finishes_search_survives_and_reused_rig_restarts(self):
        field = self.field
        field.start(("clippers",1), seed=4)
        member, = field.party.members
        mesh, = field._meshes
        field._speak(0, "heard")
        field._speak(0, "heard")
        self.u.load_asset.assert_called_once()
        self.assertEqual(field.shot(field.cores[0]), "Surveyor down")
        field.cores[0].set_actor_enable_collision.assert_called_with(False)
        for _ in range(20):
            field.tick(.04, 0, 0, False)
        self.assertEqual(member.fall, 1.)
        self.assertEqual(field.nearby(member.x, member.y), 0)
        mesh.set_component_tick_enabled.assert_called_with(False)
        rot = field.bodies["clippers"][0].set_actor_location_and_rotation.call_args.args[1]
        self.assertEqual(rot.pitch, 89.)
        field.stop()
        self.assertFalse(field._voices)
        self.assertIsNone(field._attenuation)
        self.s.run.team = "clippers"
        field.start(("clippers",1), seed=4)
        mesh.set_component_tick_enabled.assert_called_with(True)
        self.assertEqual(mesh.play.call_count, 2)
        self.assertEqual(field.shot(field.cores[0]), "Friendly patrol protected")
        field.cores[0].set_actor_enable_collision.assert_called_with(True)


if __name__ == "__main__":
    unittest.main()

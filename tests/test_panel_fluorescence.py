import math
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from threshold_fluorescence import BANKS, emitter, fault_bank, fault_gain, fault_phases


class PermanentPanelTests(unittest.TestCase):
    def test_bank_a_offset_and_power_follow_the_real_lens(self):
        for w, d in ((1.188, .588), (.48, 2.32), (2.32, .48)):
            panel = (4.1, -105.8, 2.78, w, d, 0.)
            bright = emitter(*panel, "Bright")
            half = emitter(*panel, "Half")
            fault = emitter(*panel, "Flicker")
            self.assertIsNone(emitter(*panel, "Dead"))
            self.assertEqual(bright[:2], panel[:2])
            self.assertAlmostEqual(bright[2], 2.753)
            self.assertEqual(bright[3], -90)
            self.assertAlmostEqual(half[1], panel[1] - .137*d/.588)
            self.assertAlmostEqual(half[4], bright[4]/2)
            self.assertAlmostEqual(half[4], fault[4]*fault_gain(0.))
            self.assertEqual(fault_gain(1.), 1.)

    def test_ramp_normal_tracks_pitch_instead_of_world_z(self):
        pitch = -math.degrees(math.atan2(5, 8))
        x, y, z, angle, power, _, reach = emitter(61, -153, .52, .58, 1.188, pitch, "Bright")
        self.assertEqual(angle, pitch-90)
        self.assertAlmostEqual(x-61, .027*math.cos(math.radians(angle)))
        self.assertAlmostEqual(z-.52, .027*math.sin(math.radians(angle)))
        self.assertEqual(y, -153)
        self.assertGreater(power, 0)
        self.assertGreater(reach, 300)

    def test_material_phase_and_both_dropouts(self):
        phases = list(fault_phases(12345, 4))
        self.assertEqual([round(p*8388608/6.4) for p in phases],
                         [3993057, 5551319, 4843131, 8040893])
        for phase in phases:
            for t in (1.6, 1.6-.69):
                self.assertEqual(fault_bank(t+6.4-phase, phase), 0.)
            self.assertEqual(fault_bank(1.25+6.4-phase, phase), 1.)
            edge = math.asin(.982+.5/94)*6.4/math.tau
            self.assertAlmostEqual(fault_bank(edge+6.4-phase, phase), .5)

    def test_runtime_uses_world_clock_and_only_writes_changed_intensity(self):
        clock = Mock()
        unreal = SimpleNamespace(GameplayStatics=clock, find_object=Mock(return_value=None),
                                 RectLightComponent=object,
                                 InstancedStaticMeshComponent=object)
        with patch.dict(sys.modules, unreal=unreal):
            driver = runpy.run_path(str(ROOT / "Content/Python/ld_troffers.py"))["Troffers"]
        owner, light = Mock(), Mock()
        mesh = owner.get_component_by_class.return_value
        mesh.get_instance_count.return_value = 1
        mesh.get_editor_property.return_value = 12345
        lens = light.get_component_by_class.return_value
        lens.get_editor_property.return_value = 128.
        world = object()
        driver = driver(SimpleNamespace(world=world, actors={
            "LD_Troffer_Flicker": owner, "LD_Bank_Flicker_0": light,
            "LD_Bank_Bright_0": None, "LD_Bank_Half_0": None,
        }))
        phase = next(fault_phases(12345, 1))
        clock.get_time_seconds.return_value = 8.-phase
        driver.tick()
        driver.tick()
        lens.set_intensity.assert_called_once_with(68.)
        clock.get_time_seconds.assert_called_with(world)
        clock.get_time_seconds.return_value += .4
        driver.tick()
        lens.set_intensity.assert_called_with(128.)
        self.assertEqual(lens.set_intensity.call_count, 2)
        light.set_actor_location.assert_not_called()
        clock.get_all_actors_of_class.assert_not_called()

    def test_standalone_states_share_material_clock_and_never_move(self):
        # Exercise the real BP template defaults without creating any assets.
        u = Mock()
        u.Vector.side_effect = lambda x,y,z: SimpleNamespace(x=x, y=y, z=z)
        lighting = SimpleNamespace(FOLDER="/Game/Expedition/Lighting")
        with patch.dict(sys.modules, unreal=u, unreal_threshold_troffers=lighting):
            configure = runpy.run_path(str(ROOT / "scripts/unreal_fixture_blueprints.py"))["_configure"]
            driver = runpy.run_path(str(ROOT / "Content/Python/ld_troffers.py"))["Troffers"]
        self.assertEqual(BANKS, {"Bright": ("On", "On"), "Half": ("On", "Off"),
                                 "Dead": ("Off", "Off"), "Flicker": ("On", "Fault")})
        lights = {}
        for state in (*BANKS, "Flicker2"):
            actor, comp = Mock(), Mock()
            power, offset = configure(Mock(), comp, Mock(), state.rstrip("2"))
            self.assertAlmostEqual(offset.z, -2.7)
            self.assertAlmostEqual(offset.y, -13.7 if state == "Half" else 0)
            comp.reset_mock()
            comp.get_editor_property.return_value = power
            comp.get_world_location.return_value = offset
            actor.get_component_by_class.return_value = comp
            lights[state] = actor, comp, power
        self.assertGreater(lights["Bright"][2], 0)
        self.assertAlmostEqual(lights["Half"][2], lights["Bright"][2]/2)
        self.assertEqual(lights["Dead"][2], 0)

        world = object()
        clock = u.GameplayStatics
        clock.get_all_actors_of_class.return_value = [lights[k][0] for k in ("Flicker","Flicker2")]
        runtime = driver(SimpleNamespace(world=world, actors={}))
        for t in (0., .91, .91, 1.25, 1.6, 2.):
            clock.get_time_seconds.return_value = t
            runtime.tick()
        u.find_object.assert_called_once_with(
            None, lighting.FOLDER+"/BP_Troffer_Flicker.BP_Troffer_Flicker_C")
        clock.get_all_actors_of_class.assert_called_once_with(world, u.find_object.return_value)
        self.assertEqual([row["phase"] for row in runtime.active()], [0., 0.])
        for state, (actor, comp, power) in lights.items():
            self.assertFalse(actor.method_calls[1:] if state.startswith("Flicker") else actor.method_calls)
            self.assertTrue(all(call[0] in ("get_editor_property","get_world_location","set_intensity")
                                for call in comp.method_calls))
            if state.startswith("Flicker"):
                values = [call.args[0] for call in comp.set_intensity.call_args_list]
                self.assertEqual(values, [power*68/128, power]*2)
            else:
                comp.set_intensity.assert_not_called()


if __name__ == "__main__":
    unittest.main()

"""Compare the PIE phase index to evaluating every fault on every frame."""
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import threshold_fluorescence as tubes


class Lamp:
    def __init__(self, power):
        self.power = self.value = power
        self.writes = 0

    def get_component_by_class(self, cls):
        return self

    def get_editor_property(self, key):
        assert key == "intensity"
        return self.value

    def set_intensity(self, value):
        self.value = value
        self.writes += 1


class TrofferTickTests(unittest.TestCase):
    def rig(self, count, standalone=0):
        self.samples = 0
        self.now = 0.
        self.lamps = [Lamp(128.+i) for i in range(count+standalone)]
        self.phases = list(tubes.fault_phases(12345, count)) + [0.]*standalone
        actors = {f"LD_Bank_Flicker_{i}": self.lamps[i] for i in range(count)}
        mesh = SimpleNamespace(get_instance_count=lambda: count,
                               get_editor_property=lambda key: 12345)
        actors["LD_Troffer_Flicker"] = SimpleNamespace(get_component_by_class=lambda cls: mesh)
        for state in ("Bright", "Half", "Dead"):
            actors[f"LD_Bank_{state}_0"] = object()  # Must never be queried.
        clock = SimpleNamespace(get_time_seconds=lambda world: self.now,
                                get_all_actors_of_class=lambda world, cls: self.lamps[count:])
        ue = SimpleNamespace(GameplayStatics=clock, find_object=lambda *args: standalone,
                             RectLightComponent=Lamp, InstancedStaticMeshComponent=object)
        evaluate = tubes.fault_bank

        def counted(now, phase):
            self.samples += 1
            return evaluate(now, phase)

        with patch.dict(sys.modules, unreal=ue), patch.object(tubes, "fault_bank", counted):
            driver = runpy.run_path(str(ROOT / "Content/Python/ld_troffers.py"))["Troffers"]
        self.session = SimpleNamespace(world=object(), actors=actors)
        self.driver = driver(self.session)

    def compare(self, now):
        self.now = now
        before = [(lamp.value, lamp.writes) for lamp in self.lamps]
        self.driver.tick()
        for lamp, phase, (old, writes) in zip(self.lamps, self.phases, before):
            expected = lamp.power * tubes.fault_gain(tubes.fault_bank(now, phase))
            self.assertEqual(lamp.value, expected, (now, phase))
            self.assertEqual(lamp.writes, writes + (old != expected), (now, phase))

    def test_full_material_cycle_then_hitches_rewinds_and_wraps(self):
        self.rig(192, standalone=3)
        for frame in range(390):
            self.compare(frame/60)
        for now in (6.7, 6.945, 7.2, 7.22, 7.31, 7.31, 7000.1, 7000.12, 1.6, 0., .91):
            self.compare(now)

    def test_sparse_evaluations_and_paused_world(self):
        self.rig(4096)
        self.compare(1.58)
        self.samples = 0
        self.compare(1.58 + 1/60)
        self.assertLess(self.samples, len(self.lamps)/10)
        self.samples = 0
        self.compare(self.now)
        self.assertEqual(self.samples, 0)

    def test_shared_standalone_phase_evaluated_once_per_fade(self):
        self.rig(0, standalone=32)
        self.compare(.76)
        self.assertEqual(self.samples, 1)
        self.compare(.78)
        self.assertEqual(self.samples, 2)

    def test_bad_instance_numbers_cannot_silently_shift_phases(self):
        self.rig(3)
        actors = self.session.actors
        missing = actors.pop("LD_Bank_Flicker_1")
        with self.assertRaisesRegex(RuntimeError, "ISM indices"):
            type(self.driver)(self.session)
        actors["LD_Bank_Flicker_3"] = missing
        with self.assertRaisesRegex(RuntimeError, "ISM index 1"):
            type(self.driver)(self.session)


if __name__ == "__main__":
    unittest.main()

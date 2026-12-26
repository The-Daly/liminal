import math
import subprocess
import sys
import tempfile
import unittest
import wave
from array import array
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "expedition_sfx.py"
RATE = 44100
# Integration contract: duration in seconds, sample peak in dBFS.
CUES = {
    "hum": (8.00, -17), "step": (0.42, -12), "shot": (1.65, -5),
    "dry": (0.18, -14), "reload": (1.18, -10), "hit": (1.10, -9),
    "flicker": (1.50, -13), "bang": (2.40, -9), "cry": (2.80, -11),
}


def rms(samples):
    return math.sqrt(sum(x * x for x in samples) / len(samples))


class ExpeditionSoundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.output = Path(directory.name) / "Level Sounds"
        cls.render(cls.output)
        cls.audio = {}
        for name in CUES:
            with wave.open(str(cls.output / f"{name}.wav"), "rb") as wav:
                cls.audio[name] = array("h", wav.readframes(wav.getnframes()))

    @staticmethod
    def render(path):
        subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)],
                       check=True, stdout=subprocess.PIPE, cwd=ROOT)

    def test_cli_writes_only_expected_mono_pcm16_files(self):
        self.assertEqual({p.name for p in self.output.iterdir()}, {f"{n}.wav" for n in CUES})
        for name, (seconds, _) in CUES.items():
            with self.subTest(cue=name), wave.open(str(self.output / f"{name}.wav"), "rb") as wav:
                self.assertEqual(wav.getparams()[:5], (1, 2, RATE, round(seconds * RATE), "NONE"))
                self.assertEqual(len(self.audio[name]), wav.getnframes())

    def test_repeatable_across_processes(self):
        second = self.output.parent / "second"
        self.render(second)
        for path in self.output.iterdir():
            self.assertTrue(path.read_bytes() == (second / path.name).read_bytes(), path.name)

    def test_headroom_levels_and_dc(self):
        for name, samples in self.audio.items():
            with self.subTest(cue=name):
                peak = max(map(abs, samples))
                self.assertLess(peak, 32767)
                self.assertGreater(rms(samples), 200)
                self.assertLess(abs(sum(samples) / len(samples)), 2)
                self.assertAlmostEqual(20 * math.log10(peak / 32768), CUES[name][1], delta=0.02)

    def test_hum_has_no_seam_spike_or_fade_and_a_ballast_component(self):
        hum = self.audio["hum"]
        level = rms(hum)
        self.assertLess(abs(hum[0] - hum[-1]), 0.05 * level)
        for edge in (hum[:RATE // 20], hum[-RATE // 20:]):
            self.assertTrue(0.7 * level < rms(edge) < 1.3 * level)
        phase = math.tau * 120 / RATE
        a = sum(x * math.cos(phase * i) for i, x in enumerate(hum))
        b = sum(x * math.sin(phase * i) for i, x in enumerate(hum))
        amplitude = 2 * math.hypot(a, b) / len(hum)
        self.assertTrue(0.4 * level < amplitude < level)

    def test_one_shots_settle_and_room_tails_are_audible(self):
        for name, samples in self.audio.items():
            if name == "hum":
                continue
            with self.subTest(cue=name):
                self.assertEqual((samples[0], samples[-1]), (0, 0))
                self.assertLess(rms(samples[-RATE // 100:]), 0.1 * rms(samples))
        for name in ("shot", "bang", "cry"):
            samples = self.audio[name]
            self.assertGreater(rms(samples[RATE // 3:RATE // 2]), 100)


if __name__ == "__main__":
    unittest.main()

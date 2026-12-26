"""Synthesize original Service Halls effects: py -3 scripts/expedition_sfx.py Saved/LevelSounds"""

import argparse
import math
import random
import wave
from array import array
from math import cos, exp, sin, tau
from pathlib import Path


RATE = 44100


def _band(rng, count, low, high):
    """Unit-RMS turbulent noise between two one-pole filter corners in Hz."""
    fast = 1 - exp(-tau * high / RATE)
    slow = 1 - exp(-tau * low / RATE)
    a = b = 0.0
    samples = []
    for _ in range(count):
        white = rng.random() * 2 - 1
        a += fast * (white - a)
        b += slow * (white - b)
        samples.append(a - b)
    scale = math.sqrt(count / sum(x * x for x in samples))
    return [x * scale for x in samples]


class _Sound:
    def __init__(self, seconds, seed):
        self.samples = [0.0] * round(RATE * seconds)
        self.rng = random.Random(seed)

    def burst(self, at, gain, low, high, decay, attack=0.001):
        """Filtered friction, air or impact. All times are in seconds."""
        start = round(at * RATE)
        n = min(len(self.samples) - start, round((attack + 7 * decay) * RATE))
        for i, noise in enumerate(_band(self.rng, n, low, high)):
            t = i / RATE
            env = t / attack if t < attack else exp((attack - t) / decay)
            self.samples[start + i] += gain * env * noise

    def mode(self, at, gain, hz, decay, bend=0):
        """Damped material resonance, optionally settling after the strike."""
        start = round(at * RATE)
        n = min(len(self.samples) - start, round(8 * decay * RATE))
        for i in range(n):
            t = i / RATE
            cycles = hz * t + bend * 0.014 * (1 - exp(-t / 0.014))
            self.samples[start + i] += gain * exp(-t / decay) * sin(tau * cycles)

    def latch(self, at, gain, hz):
        self.burst(at, gain, 950, 7900, 0.004, 0.0004)
        self.mode(at, gain, hz, 0.009, 150)
        self.mode(at + 0.002, 0.48 * gain, hz * 2.71, 0.016)
        self.burst(at + 0.007, 0.31 * gain, 245, 1800, 0.009)

    def room(self, wet, rt60, delay=0.012):
        """Early concrete reflections and four differently sized, lossy returns."""
        dry = self.samples.copy()
        for shift, level in ((0, 0.48), (0.019, -0.32), (0.061, 0.28), (0.125, 0.19)):
            offset = round((delay + shift) * RATE)
            for i in range(offset, len(dry)):
                self.samples[i] += wet * level * dry[i - offset]
        for length in (1301, 1613, 2081, 2539):
            feedback = 0.001 ** (length / (RATE * rt60))
            line = [0.0] * length
            damped = 0.0
            start = round(delay * RATE)
            for i in range(len(dry) - start):
                slot = i % length
                damped += 0.48 * (line[slot] - damped)
                line[slot] = dry[i] + feedback * damped
                self.samples[i + start] += wet * 0.22 * damped


def _hum(s):
    # Crossfade *past* the end into the head. The splice plays consecutive
    # noise samples, while all oscillator rates complete whole cycles in 8 s.
    n = len(s.samples)
    overlap = RATE // 2
    for low, high, gain in ((35, 205, 0.29), (210, 1280, 0.18), (3200, 9500, 0.046)):
        air = _band(s.rng, n + overlap, low, high)
        for i in range(overlap):
            angle = tau * i / (4 * overlap)
            air[i] = air[n + i] * cos(angle) + air[i] * sin(angle)
        for i in range(n):
            s.samples[i] += gain * air[i]
    for i in range(n):
        t = tau * i / RATE
        fan = 1 + 0.09 * sin(0.125 * t) + 0.05 * sin(0.375 * t)
        mains = 120 * t + 0.065 * sin(0.625 * t)
        buzz = (0.36 * sin(mains) + 0.13 * sin(2 * mains + 0.8)
                + 0.056 * sin(5 * mains) + 0.035 * sin(9 * mains + 2))
        s.samples[i] = (s.samples[i] * fan + buzz * (1 + 0.13 * sin(0.875 * t))
                        + 0.16 * sin(60 * t) + 0.085 * sin(119.625 * t))


def _step(s):
    # Heel, then weight rolls onto the toe and drags grit across the floor.
    s.mode(0, 0.86, 78, 0.039, 94)
    s.burst(0, 0.41, 60, 430, 0.028, 0.004)
    s.burst(0.006, 0.14, 800, 4100, 0.026)
    s.mode(0.071, 0.31, 112, 0.028, 48)
    s.burst(0.059, 0.23, 160, 1350, 0.049, 0.025)
    s.burst(0.087, 0.11, 1200, 5300, 0.043, 0.041)
    for _ in range(18):
        s.burst(s.rng.uniform(0.08, 0.21), s.rng.uniform(0.02, 0.08), 930, 4800, 0.003)
    s.room(0.19, 0.32)


def _shot(s):
    s.burst(0, 1.25, 880, 11200, 0.007, 0.0003)
    s.burst(0.001, 0.92, 65, 1850, 0.025)
    s.mode(0.001, 1.3, 83, 0.032, 244)
    s.burst(0.009, 0.34, 33, 380, 0.078)
    s.latch(0.052, 0.16, 1200)
    s.samples = [math.tanh(1.55 * x) for x in s.samples]
    s.room(0.87, 1.34, 0.017)


def _dry(s):
    s.latch(0, 0.62, 1720)
    s.latch(0.029, 0.22, 902)
    s.mode(0, 0.22, 330, 0.011)


def _reload(s):
    s.latch(0, 0.49, 1660)
    s.burst(0.027, 0.105, 390, 3800, 0.054, 0.046)
    s.latch(0.145, 0.34, 714)
    s.burst(0.243, 0.075, 160, 1700, 0.092, 0.097)
    s.burst(0.503, 0.16, 480, 4900, 0.029, 0.085)
    s.mode(0.604, 0.76, 217, 0.035, 98)
    s.latch(0.605, 0.69, 838)
    s.latch(0.81, 0.37, 1190)
    s.burst(0.811, 0.14, 520, 6700, 0.04, 0.038)
    s.latch(0.931, 0.72, 664)
    s.latch(0.953, 0.33, 1920)
    s.room(0.21, 0.36)


def _hit(s):
    s.burst(0, 0.64, 930, 9800, 0.007)
    # Inharmonic plate modes and a much looser bracket.
    for hz, gain, decay in ((416, 0.34, 0.10), (1093, 0.44, 0.168),
                            (1121, 0.16, 0.108), (2318, 0.27, 0.13),
                            (3547, 0.18, 0.072), (5120, 0.11, 0.044)):
        s.mode(0.001, gain, hz, decay)
    s.latch(0.046, 0.15, 587)
    s.room(0.46, 0.85)


def _flicker(s):
    for start, duration in ((0, 0.054), (0.097, 0.18), (0.35, 0.025),
                            (0.589, 0.32), (0.976, 0.058), (1.21, 0.089)):
        s.latch(start, 0.32, 802)
        s.mode(start, 0.38, 120, duration * 0.52)
        # Intermittent conduction near the mains half-cycles.
        for half_cycle in range(round(duration * 120)):
            if s.rng.random() < 0.21:
                continue
            at = start + half_cycle / 120 + s.rng.uniform(0, 0.002)
            s.burst(at, s.rng.uniform(0.09, 0.39), 1800, 10500, 0.0028, 0.00025)
    s.room(0.29, 0.38)


def _bang(s):
    # A distant buckling panel, followed by one weaker rebound and loose bolts.
    for at, gain in ((0, 1), (0.382, 0.37)):
        s.burst(at, 0.55 * gain, 49, 490, 0.076, 0.009)
        s.burst(at + 0.007, 0.15 * gain, 390, 1700, 0.042)
        for hz, amp, decay in ((49, 0.57, 0.21), (93, 0.73, 0.17),
                               (212, 0.32, 0.34), (377, 0.16, 0.17), (659, 0.12, 0.13)):
            s.mode(at, amp * gain, hz, decay, hz * 0.25)
    for at in (0.255, 0.516, 0.553, 0.642, 0.839):
        s.burst(at, 0.05, 650, 2100, 0.02)
    s.room(1.04, 1.92, 0.041)


def _cry(s):
    # Two unstable, detuned folds tear apart under air pressure then collapse.
    n = round(1.47 * RATE)
    breath = _band(s.rng, n, 540, 2880)
    jitter = _band(s.rng, n, 7, 42)
    phase = split = 0.0
    for i in range(n):
        t = i / RATE
        pressure = (1 - exp(-t / 0.092)) * (1 - (i / n) ** 3) ** 2
        rasp = 0.78 + 0.14 * sin(147 * t + 5 * sin(13 * t)) + 0.08 * jitter[i]
        hz = 320 + 815 * (1 - exp(-t / 0.174)) - 418 * t
        hz += 32 * sin(45 * t + 3 * sin(16 * t)) + 27 * jitter[i]
        phase += tau * hz / RATE
        split += tau * hz * (1.032 + 0.43 * pressure) / RATE
        throat = sin(phase + 0.87 * sin(split)) + 0.52 * sin(split) + 0.26 * sin(2.13 * phase)
        s.samples[i] = pressure * (rasp * throat + 0.33 * breath[i])
    s.room(1.16, 1.74, 0.054)


# File stem, duration (s), peak (dBFS), independent random stream, synthesis.
_CUES = (
    ("hum", 8.00, -17, 101, _hum),
    ("step", 0.42, -12, 103, _step),
    ("shot", 1.65, -5, 107, _shot),
    ("dry", 0.18, -14, 109, _dry),
    ("reload", 1.18, -10, 113, _reload),
    ("hit", 1.10, -9, 127, _hit),
    ("flicker", 1.50, -13, 131, _flicker),
    ("bang", 2.40, -9, 137, _bang),
    ("cry", 2.80, -11, 139, _cry),
)


def _pcm(samples, peak_db, loop):
    if loop:
        dc = sum(samples) / len(samples)
        samples = [x - dc for x in samples]
        # Rotate the intact loop to start near silence without fading the bed.
        cut = min(range(len(samples)), key=lambda i: abs(samples[i - 1]) + abs(samples[i]))
        samples = samples[cut:] + samples[:cut]
    else:
        # A 14 Hz DC blocker lets the quiet tails decay back to zero.
        dc = 0.0
        rate = 1 - exp(-tau * 14 / RATE)
        for i, x in enumerate(samples):
            dc += rate * (x - dc)
            samples[i] -= dc
        attack, release = round(0.00025 * RATE), round(0.026 * RATE)
        for i in range(attack):
            samples[i] *= 0.5 - 0.5 * cos(math.pi * i / attack)
        for i in range(release):
            samples[-1 - i] *= 0.5 - 0.5 * cos(math.pi * i / release)
    scale = 32767 * 10 ** (peak_db / 20) / max(map(abs, samples))
    return array("h", (round(x * scale) for x in samples))


def render(output_dir: Path) -> None:
    """Write the nine mono WAVs and report measured PCM levels."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, seconds, peak_db, seed, build in _CUES:
        sound = _Sound(seconds, seed)
        build(sound)
        pcm = _pcm(sound.samples, peak_db, name == "hum")
        rms = math.sqrt(sum(x * x for x in pcm) / len(pcm))
        peak = max(map(abs, pcm))
        path = output_dir / f"{name}.wav"
        with wave.open(str(path), "wb") as wav:
            wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            wav.writeframes(pcm.tobytes())
        print(f"{path.name:12} {seconds:.2f} s  peak {20 * math.log10(peak / 32768):5.1f}"
              f"  RMS {20 * math.log10(rms / 32768):5.1f} dBFS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    render(parser.parse_args().output_dir)

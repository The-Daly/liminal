"""Render the Level 0 fluorescent loop: py -3 scripts/threshold_hum.py"""
from array import array
from math import cos, log10, sin, sqrt, tau
from pathlib import Path
from random import Random
import sys
import wave


OUTPUT = Path(__file__).resolve().parents[1] / "Saved/LevelSounds/threshold_hum.wav"
RATE = 44100
SECONDS = 12
FRAMES = RATE * SECONDS
TARGET_RMS = 1139.6683116284516  # Measured 16-bit RMS of LevelSounds/hum.wav.


def _rms(samples):
    return sqrt(sum(x*x for x in samples) / len(samples))


def _resonance(rng, hz, q):
    """Band-pass a ring of noise, warming the filter with its own preceding tail."""
    w = tau * hz / RATE
    alpha = sin(w) / (2*q)
    b = alpha / (1 + alpha)
    a1, a2 = 2*cos(w) / (1 + alpha), (alpha - 1) / (1 + alpha)
    noise = array("d", (rng.uniform(-1, 1) for _ in range(FRAMES)))
    band = array("d", [0.]) * FRAMES
    y1 = y2 = 0.
    for i in range(-RATE // 2, FRAMES):
        y = b*(noise[i] - noise[i-2]) + a1*y1 + a2*y2
        y2, y1 = y1, y
        band[i] = y
    level = _rms(band)
    return array("d", (x/level for x in band))


def _room():
    rng = Random(70419)
    plenum = _resonance(rng, 96, .88)
    draft = _resonance(rng, 378, .68)
    cover = _resonance(rng, 845, 5.4)
    discharge = _resonance(rng, 3260, 1.15)
    dry = array("d")
    for i in range(FRAMES):
        t = tau * i / FRAMES
        # Shared electrical phase. Every modulation completes whole cycles.
        line = 60*SECONDS*t + .085*sin(3*t) + .021*sin(13*t+.7)
        force = 2*line
        load = .96 + .052*sin(2*t+.8) + .031*sin(5*t) + .017*sin(9*t+1)
        core = .105*sin(line+.2) + .425*sin(force) + .129*sin(2*force+.91)
        # A loose diffuser responds to pressure peaks, not isolated strikes.
        rattle = (.053*sin(3*force-.4) + .046*sin(5*force+.2)
                  + .026*sin(8*force+1.3) + .016*sin(11*force-.1))
        strain = .84 + .19*sin(4*t+1) + .12*sin(7*t-.3)
        arc = (.57+.43*cos(force-.8))**3
        tube = strain*(rattle + .058*cover[i]) + (.016+.043*arc)*discharge[i]
        air = .245*plenum[i]*(1+.088*sin(t)) + .12*draft[i]*(1+.061*cos(3*t))
        dry.append(load*core + tube + air)

    # Short, scattered wall returns. Negative indices wrap into the previous loop.
    return [x + .19*dry[i-347] - .13*dry[i-824] + .09*dry[i-1651]
            for i, x in enumerate(dry)]


def render():
    bed = _room()
    mean = sum(bed) / FRAMES
    centered = [x-mean for x in bed]
    gain = TARGET_RMS / _rms(centered)
    pcm = array("h", (round(x*gain) for x in centered))
    # Rotate rather than fade: the wrap remains two consecutive, near-zero samples.
    cut = min(range(FRAMES), key=lambda i: abs(pcm[i-1]) + abs(pcm[i]))
    pcm = pcm[cut:] + pcm[:cut]
    rms = _rms(pcm)
    if abs(rms - TARGET_RMS) > .01 or abs(pcm[-1] - pcm[0]) > 8:
        raise ValueError("Threshold hum level or seam outside tolerance")
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(OUTPUT), "wb") as out:
        out.setparams((1, 2, RATE, FRAMES, "NONE", "not compressed"))
        out.writeframes(pcm.tobytes())
    print(f"{OUTPUT}: {SECONDS}s, mono PCM16, {RATE} Hz, {20*log10(rms/32768):.5f} dBFS RMS")


if __name__ == "__main__":
    render()

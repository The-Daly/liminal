"""Original 25 cm creature materials. Run: py -3.13 scripts/entity_maps.py

RGB PNGs: sRGB diffuse, linear DirectX normal, linear AO/roughness/relief.
Only local NumPy and Pillow are needed; no source artwork or model I/O.
"""

from math import cos, sin, tau
from pathlib import Path
from random import Random
import sys

SAVED = Path(__file__).resolve().parents[1] / "Saved"
sys.path[:0] = [str(SAVED / "ModelTools"), str(SAVED / "ThresholdDeps")]

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


OUT = SAVED / "LevelSurfaces"
N = 2048
U = np.arange(N, dtype=np.float32)[None, :]


def unit(field):
    return (field - field.mean()) / max(field.std(), 1e-6)


def noise(rng, nx, ny=None):
    """Bicubic value field with a periodic two-sample interpolation margin."""
    ny = ny or nx
    values = rng.standard_normal((ny, nx), dtype=np.float32)
    if nx == ny == N:
        return values
    padded = Image.fromarray(np.pad(values, 2, mode="wrap"))
    return unit(np.asarray(padded.resize((N, N), Image.Resampling.BICUBIC,
                                         (2, 2, nx + 2, ny + 2))))


def warp(field, displacement):
    """Bend the grain across U without interrupting the flow along V."""
    x = U + displacement
    left = np.floor(x).astype(np.int32)
    fraction = x - left.astype(np.float32)
    a = np.take_along_axis(field, left % N, axis=1)
    b = np.take_along_axis(field, (left + 1) % N, axis=1)
    return a + (b - a) * fraction


def soft(field, radius):
    pad = int(radius * 4) + 2
    periodic = Image.fromarray(np.pad(field, pad, mode="wrap"))
    blurred = periodic.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(blurred, dtype=np.float32)[pad:-pad, pad:-pad] / 255


def stroke(draw, points, value, width):
    # Draw each intersecting translation, including across a corner.
    xs, ys = zip(*points)
    for dx in (-N, 0, N):
        if max(xs) + dx < -width or min(xs) + dx >= N + width:
            continue
        for dy in (-N, 0, N):
            if max(ys) + dy < -width or min(ys) + dy >= N + width:
                continue
            draw.line([(x + dx, y + dy) for x, y in points], value, width)


def vessels(rng):
    canvas = Image.new("L", (N, N))
    draw = ImageDraw.Draw(canvas)

    def grow(x, y, angle, length, depth):
        for i in range(length):
            angle += rng.gauss(0, .21)
            span = rng.uniform(4, 11)
            a, b = x + span*cos(angle), y + span*sin(angle)
            taper = 1 - i / length
            stroke(draw, [(x, y), (a, b)], int((85 + depth*48)*(.45 + .55*taper)),
                   1 + round(depth * taper))
            if depth and i % 10 == 5 and rng.random() < .82:
                grow(a, b, angle + rng.choice((-1, 1))*rng.uniform(.5, 1.25),
                     int(length*rng.uniform(.26, .54)), depth-1)
            x, y = a, b

    for _ in range(23):
        grow(rng.randrange(N), rng.randrange(N), rng.random()*tau, rng.randrange(42, 94), 3)
    raw = np.asarray(canvas)
    return soft(raw, 1.1) + 1.4*soft(raw, 4.5)


def flyaways(rng, count, length, curl):
    canvas = Image.new("L", (N, N))
    draw = ImageDraw.Draw(canvas)
    for _ in range(count):
        x, y = rng.randrange(N), rng.randrange(N)
        angle = rng.gauss(tau/4, .82)
        turn = rng.gauss(0, curl)
        points = [(x, y)]
        for _ in range(rng.randint(3, length)):
            angle += turn + rng.gauss(0, .13)
            x, y = x + 3*cos(angle), y + 3*sin(angle)
            points.append((x, y))
        stroke(draw, points, rng.randrange(72, 256), rng.choice((1, 1, 1, 2)))
    return soft(np.asarray(canvas), .54)


def hide(rng, pen):
    mottling = noise(rng, 14) * .65 + noise(rng, 43) * .4 + noise(rng, 153) * .25
    bruise = np.clip(noise(rng, 10)*.55 + mottling*.32 - .55, 0, 1)
    vein = vessels(pen) * np.clip(.8 + .24*noise(rng, 23), .25, 1)
    bend = noise(rng, 6, 9)*20 + noise(rng, 25, 31)*3
    grain = warp(noise(rng, 540, 105), bend)
    fold = warp(noise(rng, 83, 36), bend + noise(rng, 145)*.68)
    creases = np.exp(-42*fold**2) * np.clip(.36 + noise(rng, 34)*.34, 0, 1)
    speck = noise(rng, N)
    pores = np.clip((noise(rng, 846) + .2*speck - 1.42)*.82, 0, 1)
    tissue = noise(rng, 330)
    shade = (8*mottling + 3.3*grain + 3*tissue + 2.1*speck
             - 18*pores - 13*creases)
    rgb = np.stack((shade - 23*vein - 8*bruise,
                    shade - 13*vein - 24*bruise,
                    shade - 8*vein - 10*bruise), axis=-1)
    height = (.06*mottling + .033*grain + .035*tissue + .013*speck
              - .27*pores - .19*creases + .095*vein)
    rough = .59 + .039*tissue + .023*grain - .035*mottling + .072*pores + .05*creases
    return rgb, (165, 154, 143), height, rough


def strand(rng, pen):
    # Long locks share a broad bend, but shorter fibers shear past each other.
    sweep = noise(rng, 4, 8)*46 + noise(rng, 12, 21)*9
    twist = noise(rng, 38, 53)*2.1 + noise(rng, 144)*.35
    locks = warp(noise(rng, 87, 17), sweep)
    nap = warp(noise(rng, 380, 62), sweep + twist)
    fine = warp(noise(rng, 1510, 97), sweep + twist*1.2)
    cross = warp(noise(rng, 1280, 128), sweep*.55 - twist*1.4)
    mats = np.clip(.4 + .32*noise(rng, 31), .05, .95)
    hair = fine*(1 - mats*.6) + cross*mats
    tangle = flyaways(pen, 9800, 46, .088) * (.55 + mats)
    lint = flyaways(pen, 2900, 8, .31)
    fuzz = noise(rng, N)
    wear = noise(rng, 18) + .48*noise(rng, 79)
    shade = (9*locks + 8*nap + 13*hair + 3.8*fuzz + 6*wear
             + 31*tangle + 73*lint)
    rgb = np.stack((shade + 3*wear + 14*lint, shade, shade - 2*wear - 12*lint), axis=-1)
    height = .085*locks + .067*nap + .093*hair + .019*fuzz + .2*tangle + .16*lint
    rough = .65 + .085*mats - .034*locks - .024*hair + .028*fuzz + .047*lint
    return rgb, (94, 95, 97), height, rough


def maps(rgb, target, height, rough):
    for i, base in enumerate(target):
        rgb[:, :, i] += base - rgb[:, :, i].mean()
    yield "diff", rgb
    # Negative central gradients, with +V down in the DirectX convention.
    dx = np.roll(height, 1, 1) - np.roll(height, -1, 1)
    dy = np.roll(height, 1, 0) - np.roll(height, -1, 0)
    inv = 1 / np.sqrt(1 + dx*dx + dy*dy)
    yield "nor_dx", 127.5 * (1 + np.stack((dx*inv, dy*inv, inv), axis=-1))
    cavity = np.zeros_like(height)
    for step in (1, 3, 8):
        neighbors = sum(np.roll(height, s, axis) for axis in (0, 1) for s in (-step, step))
        cavity += np.maximum(0, neighbors*.25 - height)
    ao = np.clip(1 - .38*cavity, .52, 1)
    relief = .5 + .46*np.tanh(unit(height)*.37)
    # Round inward at the 8-bit ceiling: 217/255 would exceed 0.85.
    yield "mask", 255*np.stack((ao, np.clip(rough, .4, 216/255), relief), axis=-1)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for build, seed in ((hide, 1893), (strand, 6307)):
        fields = build(np.random.default_rng(seed), Random(seed))
        for kind, values in maps(*fields):
            path = OUT / f"ld_{build.__name__}_{kind}_2k.png"
            pixels = np.clip(np.rint(values), 0, 255).astype(np.uint8)
            Image.fromarray(pixels).save(path, compress_level=4)
            print(path.name, f"{path.stat().st_size / 2**20:.2f} MiB", flush=True)


if __name__ == "__main__":
    main()

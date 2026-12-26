"""Original tileable Level 0 materials. Run: py -3.13 scripts/threshold_surfaces.py

Requires only Pillow (optionally installed with pip --target Saved/ThresholdDeps).
Use the printed world repeats in cm, sRGB diffuse, linear roughness and DX normals.
"""

from math import sqrt
from pathlib import Path
from random import Random
import sys

SAVED = Path(__file__).resolve().parents[1] / "Saved"
OUT = SAVED / "LevelSurfaces"
sys.path.insert(0, str(SAVED / "ThresholdDeps"))
from PIL import Image, ImageChops as chops, ImageDraw


SIZE = 1024
DIM = (SIZE, SIZE)


def noise(rng, width, height=None):
    """Periodic value noise. Bicubic taps need two extra samples at each edge."""
    height = height or width
    raw = Image.frombytes("L", (width, height), rng.randbytes(width * height))
    if raw.size == DIM:
        return raw
    pad = Image.new("L", (width + 4, height + 4))
    for x in (-width, 0, width):
        for y in (-height, 0, height):
            pad.paste(raw, (2 + x, 2 + y))
    return pad.resize(DIM, Image.Resampling.BICUBIC, (2, 2, width + 2, height + 2))


def mix(base, *layers):
    """Add signed noise around 128 or unsigned masks around zero."""
    result = Image.new("L", DIM, base)
    for field, gain, *origin in layers:
        zero = origin[0] if origin else 128
        delta = field.point(lambda p: 128 + gain * (p - zero))
        result = chops.add(result, delta, offset=-128)
    return result


def tint(color, shade, *masks):
    return Image.merge("RGB", [
        mix(value, (shade, 1), *((mask, -loss[i] / 255, 0) for mask, loss in masks))
        for i, value in enumerate(color)
    ])


def damp(rng, vertical=False):
    # A ragged drying front and a narrow, darker deposit at its perimeter.
    field = mix(128, (noise(rng, 7 if vertical else 5, 4), .55),
                (noise(rng, 21, 10 if vertical else 20), .24),
                (noise(rng, 57), .12), (noise(rng, 181), .055))
    return field.point(lambda p: min(205, max(0, (p - 147) * 3))
                       + max(0, 65 - 7 * abs(p - 164)))


def leaf_print():
    # Supersample a hand-drawn print repeat. Alternating columns are half-dropped.
    scale = 4
    repeat = Image.new("L", (128 * scale, 32 * scale))
    pen = ImageDraw.Draw(repeat)
    for cx, phase in ((32, 0), (96, 16)):
        pen.line(((cx * scale, 0), (cx * scale, repeat.height)), 74, 4)
        for cy in (phase - 32, phase, phase + 32):
            for sign in (-1, 1):
                def path(points):
                    return [((cx + sign * x) * scale, (cy + y) * scale) for x, y in points]

                pen.polygon(path([(0, 1), (6, 3), (15, 9), (26, 21), (17, 19),
                                  (10, 15), (3, 9)]), 214)
                pen.line(path([(0, 4), (10, 11), (22, 19)]), 71, 4)
                pen.polygon(path([(2, 14), (10, 19), (17, 27), (9, 24), (2, 19)]), 162)
                pen.line(path([(7, 4), (15, 7), (23, 14)]), 115, 3)
    cell = repeat.resize((128, 32), Image.Resampling.BOX)
    result = Image.new("L", DIM)
    for y in range(0, SIZE, 32):
        for x in range(0, SIZE, 128):
            result.paste(cell, (x, y))
    return result


def wallpaper(rng):
    grain, fibers = noise(rng, SIZE), noise(rng, 530, 90)
    age, runs = noise(rng, 24), noise(rng, 108, 5)
    stain = damp(rng, vertical=True)
    ink = chops.multiply(leaf_print(), mix(215, (grain, .19), (age, .26), (runs, .11)))
    shade = mix(128, (noise(rng, 6), .082), (age, .054), (runs, .038),
                (fibers, .048), (grain, .055), (noise(rng, 156), .044))
    color = tint((217, 192, 91), shade, (ink, (47, 43, 25)), (stain, (32, 41, 23)))
    rough = mix(191, (age, .09), (fibers, .08), (grain, .09),
                (ink, -.055, 0), (stain, -.088, 0))
    relief = mix(128, (grain, .048), (fibers, .06), (age, .12), (ink, .045, 0))
    return color, rough, relief


def carpet(rng):
    fleck, nap = noise(rng, SIZE), noise(rng, 810, 460)
    tufts, wear = noise(rng, 346, 267), noise(rng, 19)
    # Crushed tufts change direction and lose relief in the damp patches.
    stain = damp(rng)
    pile = Image.composite(nap, noise(rng, 440, 800), wear)
    shade = mix(128, (noise(rng, 6), .068), (wear, .062), (noise(rng, 86), .075),
                (tufts, .106), (pile, .19), (fleck, .18))
    color = tint((165, 132, 79), shade, (stain, (50, 43, 30)))
    rough = mix(221, (wear, .067), (tufts, .08), (fleck, .105), (stain, -.24, 0))
    relief = mix(128, (tufts, .19), (pile, .21), (fleck, .096))
    flat = relief.point(lambda p: 128 + .42 * (p - 128))
    return color, rough, Image.composite(flat, relief, stain)


def ceiling(rng):
    # Mineral-fiber pinholes and clusters of broken fissures, not panel joints.
    pits = Image.new("L", DIM)
    for _ in range(15500):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        strength = rng.randrange(62, 248)
        for j in range(rng.choice((1, 1, 1, 2, 3, 6))):
            if j:
                x += rng.choice((-1, 0, 1))
                y += rng.choice((0, 1, 1))
            pits.putpixel((x % SIZE, y % SIZE), strength)
    grain, pulp, stain = noise(rng, SIZE), noise(rng, 354), damp(rng)
    shade = mix(128, (grain, .073), (pulp, .065), (noise(rng, 65), .04),
                (noise(rng, 9), .039))
    color = tint((222, 218, 199), shade, (pits, (99, 97, 91)), (stain, (16, 24, 33)))
    rough = mix(213, (pulp, .09), (grain, .066), (pits, .12, 0), (stain, -.05, 0))
    relief = mix(128, (pulp, .093), (grain, .052), (pits, -.17, 0))
    return color, rough, relief


def normal_dx(height):
    # Negative central gradients; texture V increases down in DirectX.
    def slope(x, y):
        delta = chops.subtract(chops.offset(height, x, y), chops.offset(height, -x, -y),
                               offset=128)
        return delta.point(lambda p: max(64, min(191, p)))

    red, green = slope(1, 0), slope(0, 1)
    square = [round((v - 128) ** 2 / 64) for v in range(256)]
    radius = chops.add(red.point(square), green.point(square))
    blue = radius.point(lambda p: 128 + sqrt(max(0, 127 ** 2 - p * 64)))
    return Image.merge("RGB", (red, green, blue))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, build, cm, seed in (
        ("ld_wallpaper", wallpaper, 244, 6301),
        ("ld_carpet", carpet, 300, 6302),
        ("ld_tile", ceiling, 122, 6303),
    ):
        color, rough, height = build(Random(seed))
        for kind, image in (("diff", color), ("rough", rough), ("nor_dx", normal_dx(height))):
            path = OUT / f"{name}_{kind}_1k.jpg"
            image.save(path, quality=96 if kind == "nor_dx" else 93, subsampling=0)
            with Image.open(path) as check:
                check.load()
                if check.size != DIM or check.mode != image.mode:
                    raise ValueError(f"Invalid texture: {path}")
            print(f"{path.name}: {cm} cm repeat, {path.stat().st_size // 1024} KiB")


if __name__ == "__main__":
    main()

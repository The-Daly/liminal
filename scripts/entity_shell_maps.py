"""Original 25 cm entity surfaces. Run py -3.13 scripts/entity_shell_maps.py.

Diffuse is sRGB. Import the other maps as linear data: DirectX tangent
normals and a mask containing micro AO, roughness and relative height.
"""

from pathlib import Path
import sys

SAVED = Path(__file__).resolve().parents[1] / "Saved"
sys.path[:0] = [str(SAVED / name) for name in ("ModelTools", "ThresholdDeps")]

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


OUT = SAVED / "LevelSurfaces"
SIZE = 2048
TILE_MM = 250
Y, X = np.ogrid[:SIZE, :SIZE]
Y, X = Y.astype("f"), X.astype("f")


def noise(rng, nx, ny=None):
    """Bicubic value noise with periodic taps, in approximately unit deviation."""
    ny = ny or nx
    grid = rng.standard_normal((ny, nx), dtype=np.float32)
    if nx == ny == SIZE:
        return grid
    padded = Image.fromarray(np.pad(grid, 2, mode="wrap"))
    tile = padded.resize((SIZE, SIZE), Image.Resampling.BICUBIC, (2, 2, nx+2, ny+2))
    return np.asarray(tile) * 1.21


def smooth(a, b, field):
    t = np.clip((field-a) / (b-a), 0, 1)
    return t*t*(3-2*t)


def warp(field, dx, dy):
    """Bilinear advection on a torus, including across both tile seams."""
    u, v = X + dx, Y + dy
    x, y = np.floor(u), np.floor(v)
    u -= x
    v -= y
    i, j = x.astype(np.int32) % SIZE, y.astype(np.int32) % SIZE
    right, down = (i+1) % SIZE, (j+1) % SIZE
    return ((field[j, i]*(1-u) + field[j, right]*u)*(1-v)
            + (field[down, i]*(1-u) + field[down, right]*u)*v)


def scratches(rng):
    # Shallow curved tool-like scuffs, often trailing a pair of finer marks.
    side = SIZE * 2
    ink = Image.new("L", (side, side))
    pen = ImageDraw.Draw(ink)
    t = np.linspace(0, 1, 18)
    for _ in range(460):
        center = rng.uniform(0, side, 2)
        angle = rng.uniform(0, 2*np.pi)
        axis = np.array([np.cos(angle), np.sin(angle)])
        across = np.array([-axis[1], axis[0]])
        length = rng.uniform(6, 36)**1.6
        bend = rng.normal(0, .035)*length
        for strand in range(rng.choice([1, 1, 1, 2, 3])):
            offset = strand*rng.uniform(4, 13) + bend*4*t*(1-t) + rng.normal(0, .5, len(t))
            path = (center + np.outer(t*length*rng.uniform(.6, 1), axis)
                    + np.outer(offset, across))
            strength = rng.integers(90, 245)
            width = rng.uniform(1.2, 4.5)/(1+strand*.4)
            for a, b, fade in zip(path, path[1:], np.sin(np.pi*(t+.03))):
                shift = np.floor(a/side)*side
                p, q = a-shift, b-shift
                for x in (0, side if p[0] < 40 else -side) if min(p[0], side-p[0]) < 40 else (0,):
                    for y in (0, side if p[1] < 40 else -side) if min(p[1], side-p[1]) < 40 else (0,):
                        pen.line((*(p+(x,y)), *(q+(x,y))), int(strength*fade), max(1, round(width*fade)))
    return np.asarray(ink.resize((SIZE, SIZE), Image.Resampling.BOX), dtype="f") / 255


def shell(rng):
    rind = noise(rng, 8) + .55*noise(rng, 24) + .25*noise(rng, 72)
    grain = noise(rng, 510, 790)
    grit = noise(rng, SIZE)
    # Integer cycles across V keep the growth ridges continuous. A second
    # much finer lip follows each ridge but erodes independently.
    phase = (119*Y/SIZE + 2.1*noise(rng, 5, 4) + .68*noise(rng, 13, 11)
             + .19*noise(rng, 31, 45) + .052*noise(rng, 121, 137) + .014*grain)
    band = (.5 + .5*np.cos(2*np.pi*phase))**4
    lip = (.5 + .5*np.cos(2*np.pi*(phase+.22)))**10
    strata = (band - .38*lip)*smooth(-2.3, 1, .55*rind + noise(rng, 36, 81))
    wear = noise(rng, 65) + .62*noise(rng, 218) + .37*grain + .14*grit
    chips = smooth(2.15, 3.05, wear)
    rim = 4*chips*(1-chips)
    pores = smooth(1.88, 2.92, grain + .32*grit)
    cuts = scratches(rng)
    oil = smooth(.08, 1.45, noise(rng, 7, 11) + .24*rind + .14*noise(rng, 47))
    oil *= (1-chips)*(1-cuts)
    hue = 2.4*noise(rng, 5) + 1.3*rind + .17*noise(rng, 91)
    red = 5 + 3*rind + oil*(15*np.sin(hue)-11)
    blue = -6 - 2*rind + oil*(13*np.cos(hue)+14)
    dye = (6*rind + 3.1*grain + 2.5*grit + 8*strata + 15*rim
           - 20*chips + 35*cuts - 13*pores - 4*oil)
    height = (.49 + .067*rind + .013*grit + .026*grain + .18*strata
              - .29*chips + .048*rim - .13*pores - .22*cuts)
    rough = .49 + .046*rind + .035*grain + .03*grit + .26*chips + .29*cuts - .23*oil
    return albedo(90, dye, red, blue), height, np.clip(rough, .17, .94)


def shroud(rng):
    # Coherent folds carry several scales of fine vertical filaments. The
    # narrow bright edges are contours of the vapor, not baked light.
    dx = 92*noise(rng, 5, 4) + 26*noise(rng, 13, 9) + 7*noise(rng, 42, 23)
    dy = 66*noise(rng, 5, 7) + 14*noise(rng, 17, 19)
    billow = noise(rng, 6, 4) + .55*noise(rng, 17, 9) + .23*noise(rng, 45, 25)
    flow = np.zeros((SIZE, SIZE), dtype="f")
    for scale, amplitude in enumerate((1, .68, .46, .31, .20, .13, .08)):
        flow += amplitude*noise(rng, 18 << scale, 4 << scale)
    flow = warp(flow, dx, dy)
    veil = warp(billow, dx*.53, dy*.48)
    strands = warp(noise(rng, 320, 22) + .55*noise(rng, 940, 88), dx, dy)
    gossamer = np.exp(-3.7*np.abs(flow + .45*veil)) * smooth(-1.6, 1.3, veil)
    haze = smooth(-.9, 2.4, flow + veil)
    dust = noise(rng, SIZE)
    pits = smooth(1.83, 2.85, noise(rng, 785) + .36*dust)
    specks = smooth(2.1, 3.4, dust + .38*strands)
    dye = (5*veil + 4.3*flow + 9*haze + 17*gossamer + 2*strands
           + 1.55*dust + 17*specks - 16*pits)
    red = -3 + 2.6*veil - 3*haze
    blue = 4 + 4*haze - 1.8*flow
    height = (.48 + .056*veil + .06*flow + .072*gossamer + .023*strands
              + .012*dust - .21*pits + .044*specks)
    rough = .929 - .062*haze - .045*gossamer + .016*strands + .021*dust + .055*pits
    return albedo(55, dye, red, blue), height, np.clip(rough, .76, 1)


def albedo(target, variation, red, blue):
    value = target + variation - variation.mean()
    green = -(.2126*red + .0722*blue)/.7152
    return np.stack([value+red, value+green, value+blue], axis=-1)


def relief_maps(height, roughness, depth_mm):
    height = np.clip(height, 0, 1)
    # DirectX: +V points down. Convert both slopes to physical rise/run.
    def slope(axis):
        return (np.roll(height, 1, axis) - np.roll(height, -1, axis)) * (depth_mm*SIZE/(2*TILE_MM))

    x, y = slope(1), slope(0)
    z = 1/np.sqrt(1 + x*x + y*y)
    normal = (np.stack([x*z, y*z, z], axis=-1) + 1)*127.5
    pad = 32
    tile = Image.fromarray(np.pad(np.rint(height*255).astype("uint8"), pad, mode="wrap"))
    ao = np.ones_like(height)
    for radius, weight in ((1.6, 1.15), (8, .58)):
        mean = np.asarray(tile.filter(ImageFilter.GaussianBlur(radius)), dtype="f")
        ao -= weight*np.maximum(mean[pad:-pad, pad:-pad]/255-height, 0)
    return normal, np.stack([np.maximum(.35, ao), roughness, height], axis=-1)*255


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for family, build, seed, depth in (("shell", shell, 98213, .88), ("shroud", shroud, 71842, .46)):
        diffuse, height, roughness = build(np.random.default_rng(seed))
        normal, mask = relief_maps(height, roughness, depth)
        for slot, pixels in (("diff", diffuse), ("nor_dx", normal), ("mask", mask)):
            path = OUT / f"ld_{family}_{slot}_2k.png"
            rgb = np.clip(np.rint(pixels), 0, 255).astype("uint8")
            Image.fromarray(rgb).save(path, compress_level=3)
            print(path.name, "mean RGB", rgb.mean((0, 1)).round(2), flush=True)


if __name__ == "__main__":
    main()

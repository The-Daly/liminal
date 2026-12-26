"""Original loop-pile carpet. Run py -3.13 scripts/threshold_weave.py with Pillow.

Repeat the first three maps at 48 cm, the independent wear map at 640 cm.
Only diffuse is sRGB. Use DirectX normals without a green flip.
"""

from random import Random

if __package__:
    from .threshold_surfaces import DIM, OUT, SIZE, mix, noise, normal_dx
else:
    from threshold_surfaces import DIM, OUT, SIZE, mix, noise, normal_dx

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat


MICRO_CM = 48
WEAR_CM = 640


def padded(field):
    """Wrap an eight-pixel border for Lanczos and Gaussian filter taps."""
    side = field.width
    result = Image.new("L", (side + 16, side + 16))
    for dx in (-side, 0, side):
        for dy in (-side, 0, side):
            result.paste(field, (8 + dx, 8 + dy))
    return result


def loops(rng):
    """Draw overlapping bent yarns at double resolution, wrapping edge tufts."""
    scale = 2
    side = SIZE * scale
    dye = Image.new("L", (side, side), 128)
    relief = Image.new("L", dye.size, 48)
    ink, loft = ImageDraw.Draw(dye), ImageDraw.Draw(relief)
    # Slight stagger along the backing. Six threads follow a tuft's crown;
    # only the relief sees their position within the bundle.
    for row in range(160):
        for col in range(128):
            x = (col * 16 + (row % 2) * 6 + rng.randint(-3, 3)) % side
            y = (round(row * side / 160) + rng.randint(-3, 3)) % side
            lean = rng.randint(-2, 4)
            rise = rng.randint(2, 6)
            value = rng.randint(118, 138)
            lift = rng.randint(-19, 19)
            xs = [x, (x + side if x < 16 else x - side)] if min(x, side-x) < 16 else [x]
            ys = [y, (y + side if y < 16 else y - side)] if min(y, side-y) < 16 else [y]
            for j, crest in enumerate((82, 130, 177, 164, 114, 79)):
                offset = 3*j - 8
                shade = value + rng.randint(-10, 10)
                top = crest + lift + rng.randint(-8, 8)
                bent = offset + lean + rng.randint(-1, 1)
                for cx in xs:
                    for cy in ys:
                        path = [(cx+offset, cy+9), (cx+bent, cy+3),
                                (cx+bent+1, cy-rise), (cx+offset+1, cy-8)]
                        ink.line(path, shade, width=4)
                        loft.line(path, top, width=4)
    bounds = (8, 8, side + 8, side + 8)
    return tuple(padded(field).resize(DIM, Image.Resampling.LANCZOS, bounds)
                 for field in (dye, relief))


def pile(rng):
    dye, crest = loops(rng)
    fibers = noise(rng, 850, 370)
    lint = noise(rng, SIZE)
    # Small dye variations only. No height, AO or macro brightness in base color.
    yarn = mix(128, (dye, .89), (fibers, .085), (lint, .065))
    gold = noise(rng, 227, 172)
    diffuse = Image.merge("RGB", (
        mix(165, (yarn, 1), (gold, .025)),
        mix(140, (yarn, .95), (gold, .012)),
        mix(80, (yarn, .83), (gold, -.042)),
    ))
    height = mix(128, (crest, .92), (fibers, .17), (lint, .095))
    local = padded(height).filter(ImageFilter.GaussianBlur(2)).crop((8, 8, SIZE+8, SIZE+8))
    recess = ImageChops.subtract(local, height)
    ao = recess.point(lambda p: max(180, 253 - .75*p))
    rough = mix(233, (fibers, .092), (lint, .068), (crest, -.035))
    rough = rough.point(lambda p: max(204, p))
    normal = normal_dx(height.point(lambda p: 128 + .54*(p-128)))
    return diffuse, normal, Image.merge("RGB", (ao, rough, height))


def wear(rng):
    # Long offset passes with broken edges, over broader areas of crushed pile.
    tracks = mix(119, (noise(rng, 11, 3), .67), (noise(rng, 43, 5), .22),
                 (noise(rng, 17, 15), .24), (noise(rng, 123, 21), .08))
    traffic = tracks.point(lambda p: max(0, min(255, (p-98)*1.93)))
    spill = mix(128, (noise(rng, 9, 11), .48), (noise(rng, 24, 29), .23),
                (noise(rng, 63), .095), (noise(rng, 189), .045))
    # A soft stain body and an irregular drying edge, not baked illumination.
    stain = spill.point(lambda p: min(200, max(0, (p-177)*5))
                        + max(0, 50 - abs(p-195)*5))
    flat = ImageChops.add(traffic, stain.point(lambda p: .36*p))
    brightness = mix(252, (noise(rng, 6), .038), (noise(rng, 91), .021),
                     (traffic, -.069, 0), (stain, -.32, 0))
    brush = mix(128, (noise(rng, 21, 4), .61), (noise(rng, 85, 8), .19),
                (noise(rng, 8, 7), .21), (noise(rng, 267, 36), .06))
    return Image.merge("RGB", (brightness.point(lambda p: max(184, p)), flat,
                               brush.point(lambda p: max(26, min(229, p)))))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    diffuse, normal, mask = pile(Random(8317))
    for key, image in (("diff", diffuse), ("nor_dx", normal), ("mask", mask),
                       ("wear", wear(Random(4021)))):
        path = OUT / f"ld_weave_{key}_1k.png"
        image.save(path)
        with Image.open(path) as saved:
            if saved.size != DIM or saved.mode != "RGB" or saved.tobytes() != image.tobytes():
                raise ValueError(f"Invalid texture: {path}")
            mean = tuple(round(v, 2) for v in ImageStat.Stat(saved).mean)
            cm = WEAR_CM if key == "wear" else MICRO_CM
            print(f"{path.name}: {cm} cm, mean {mean}, range {saved.getextrema()}")


if __name__ == "__main__":
    main()

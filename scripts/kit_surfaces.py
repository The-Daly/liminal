"""Rebuild monochrome Slate brush masks with stock Python, then import via -LDKitSkin."""
from math import exp, sin
from pathlib import Path
from random import Random
from struct import pack
from zlib import compress, crc32


def pocket(x, y, w, h, edge, noise):
    # Twill, rolled seam and alternating light/dark stitches.
    value = 187 + 13*sin((x+y)*1.7) + 9*sin((x-y)*1.3) + noise
    value -= 75*exp(-edge/10)
    if edge < 3:
        return 100 if edge == 1 else 36
    along = y if edge == min(x, w-1-x) else x
    if 7 <= edge <= 10 and along % 14 < 9:
        return 244+noise if edge < 10 else 57
    return value


def lining(x, y, w, h, edge, noise):
    # Ripstop squares and chalk corner ticks, kept below the contrast of item art.
    weave = 9*sin((x+y)*1.5) + 7*sin((x-y)*1.5)
    rib = 17 if x % 16 < 2 or y % 16 < 2 else 0
    if edge in (1, 2) and min(x, w-1-x) + min(y, h-1-y) < 11:
        return 240
    return 163 + weave + rib + noise - 50*exp(-edge/6)


def tray(x, y, w, h, edge, noise):
    radius = ((x-w*.5)/w)**2 + ((y-h*.48)/h)**2
    value = 148 + 104*exp(-8*radius) - 78*exp(-edge/7) + noise
    # Short registration marks frame each item without crossing the artwork.
    if edge in (5, 6) and min(x,w-1-x) + min(y,h-1-y) < 26:
        return 255
    return value


def stock(x, y, w, h, edge, noise):
    value = 234 + noise*.65 + 4*sin(x*.11+y*.05)
    if edge < 2:
        return 154+noise
    if w < 500 and x > w-14 and y % 10 < 6:
        return 60
    return value


def chunk(tag, data):
    return pack(">I", len(data)) + tag + data + pack(">I", crc32(tag+data))


def bake(brush, w, h):
    rng = Random(104)
    lines = bytearray()
    for y in range(h):
        lines.append(0)
        for x in range(w):
            value = brush(x, y, w, h, min(x, y, w-1-x, h-1-y), rng.gauss(0, 13))
            lines.extend([max(0, min(255, round(value)))]*3)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", compress(lines)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1]/"Saved"/"KitSkin"
    folder.mkdir(exist_ok=True, parents=True)
    for name, brush, w, h in (("Sleeve", pocket, 192, 416), ("Pocket", pocket, 192, 152),
                              ("Tray", tray, 384, 224), ("Stub", stock, 256, 64),
                              ("Lining", lining, 80, 80), ("Record", stock, 896, 64)):
        (folder / f"Kit{name}.png").write_bytes(bake(brush, w, h))

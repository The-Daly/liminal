"""Generate original, seamless skin microdetail with Python 3.13, no assets required.

Run: py -3.13 scripts/crew_skin.py
Start at UV0 * 8 on crew faces (~14 cm per tile). Use wrap addressing,
Normalmap compression (DirectX, no green flip) and linear grayscale roughness.
"""

from array import array
from math import cos, exp, sin, sqrt, tau
from pathlib import Path
from random import Random
from struct import pack
import zlib


OUT = Path(__file__).resolve().parents[1] / "Saved" / "Models"
SIZE = 4096
SEED = 73481
ROUGH_BASE = 148  # 0.58 linear


def stamp(length, width, angle, bend, pore=False):
    """Cache a tapered curved groove, soft grain bump or shallow, rimmed pore."""
    c, s = cos(angle), sin(angle)
    radius = int(length + width + abs(bend)) + 1
    points = []
    for y in range(-radius, radius + 1):
        for x in range(-radius, radius + 1):
            u = (x * c + y * s) / length
            v = (y * c - x * s - bend * u * u) / width
            d = u * u + v * v
            if d < 1:
                weight = (1 - d) ** 3
                if pore:
                    weight *= (1 - 4.5 * d) * exp(-2 * d)
                points.append((x, y, weight))
    return points


def scatter(field, size, rng, count, lengths, widths, depth, *, pore=False, bend=0):
    # Reuse kernels, not complete patches. Two gently meandering grain directions
    # keep the fine furrows from reading as parallel scratches.
    bank = []
    for i in range(16):
        bank.append([
            stamp(rng.uniform(*lengths), rng.uniform(*widths), i * tau / 32,
                  rng.uniform(-bend, bend), pore)
            for _ in range(6)
        ])
    mask = size - 1
    flow = [sin(tau * i * 3 / size) + 0.5 * sin(tau * i * 7 / size)
            for i in range(size)]
    for _ in range(count):
        x, y = rng.randrange(size), rng.randrange(size)
        if pore:
            direction = rng.randrange(16)
        else:
            bias = 1 if rng.random() < 0.61 else 7
            direction = round(bias + flow[x] + flow[y] + rng.uniform(-3, 3)) % 16
        amplitude = rng.uniform(*depth)
        for dx, dy, weight in rng.choice(bank[direction]):
            index = ((y + dy) & mask) * size + ((x + dx) & mask)
            field[index] += amplitude * weight


def relief(rng):
    height = array("f", [0]) * (SIZE * SIZE)
    scatter(height, SIZE, rng, 340000, (3, 6), (2, 3.5), (-0.07, 0.08))
    scatter(height, SIZE, rng, 32000, (9, 29), (1.7, 3.2), (-0.115, -0.035), bend=4)
    scatter(height, SIZE, rng, 70000, (4, 7), (3.5, 5.5), (-0.23, -0.08), pore=True)
    return height


def rough_field(rng):
    # Low-frequency oil patches affect sheen without embossing the surface.
    side = SIZE // 8
    sheen = array("f", [0]) * (side * side)
    scatter(sheen, side, rng, 1300, (11, 32), (8, 22), (-10, 9))
    scatter(sheen, side, rng, 11000, (3, 9), (3, 7), (-5, 5))
    return sheen


def encode(height, sheen):
    """Central differences on the torus; +V points down the PNG in UE."""
    normal = bytearray()
    rough = bytearray()
    side = SIZE // 8
    mask = SIZE - 1
    for y in range(SIZE):
        row = y * SIZE
        prev, nxt = ((y - 1) & mask) * SIZE, ((y + 1) & mask) * SIZE
        a, b = (y // 8) * side, ((y // 8 + 1) % side) * side
        t = (y % 8) / 8
        line = [ROUGH_BASE + sheen[a + i] * (1 - t) + sheen[b + i] * t
                for i in range(side)]
        line.append(line[0])
        normal.append(0)  # PNG filter None
        rough.append(0)
        for x in range(SIZE):
            dx = (height[row + ((x - 1) & mask)] - height[row + ((x + 1) & mask)]) * 0.5
            dy = (height[prev + x] - height[nxt + x]) * 0.5
            scale = 127.5 / sqrt(1 + dx * dx + dy * dy)
            normal.append(round(127.5 + dx * scale))
            normal.append(round(127.5 + dy * scale))
            normal.append(round(127.5 + scale))
            i = x // 8
            value = line[i] + (line[i + 1] - line[i]) * ((x % 8) / 8)
            rough.append(round(max(110, min(185, value - 58 * height[row + x]))))
    return normal, rough


def write_png(path, color_type, rows):
    def chunk(tag, data):
        crc = zlib.crc32(data, zlib.crc32(tag))
        return pack(">I", len(data)) + tag + data + pack(">I", crc)

    header = pack(">IIBBBBB", SIZE, SIZE, 8, color_type, 0, 0, 0)
    with path.open("wb") as stream:
        stream.write(b"\x89PNG\r\n\x1a\n")
        stream.write(chunk(b"IHDR", header))
        stream.write(chunk(b"IDAT", zlib.compress(rows, 5)))
        stream.write(chunk(b"IEND", b""))
    print(f"{path.name}: {path.stat().st_size / 2**20:.2f} MiB")


def main():
    rng = Random(SEED)
    normal, rough = encode(relief(rng), rough_field(rng))
    OUT.mkdir(parents=True, exist_ok=True)
    write_png(OUT / "T_LD_Pores_N.png", 2, normal)
    write_png(OUT / "T_LD_Pores_R.png", 0, rough)


if __name__ == "__main__":
    main()

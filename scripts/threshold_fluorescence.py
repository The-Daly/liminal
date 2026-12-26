"""Fixed Level 0 top-floor lighting. One light represents a bay of four panels."""

from random import Random


BANKS = {"Bright": ("On","On"), "Flicker": ("On","Fault"),
         "Half": ("On","Off"), "Dead": ("Off","Off")}


def fixture_state(x, y, z, key):
    # One inspection bay west of spawn. Other failing fixtures
    # are sparse and reproducible regardless of the map generator's RNG order.
    if 2.7 < z < 2.8 and x in (-7.5,-4.5) and y in (-121.5,-124.5):
        if y == -121.5:
            return "Bright" if x == -7.5 else "Flicker"
        return "Half" if x == -7.5 else "Dead"
    if key == "ballast":
        return "Bright"
    roll = Random(f"tube:{x:.2f}:{y:.2f}:{z:.2f}").random()
    return "Flicker" if roll<.14 else "Dead" if roll<.42 else "Half"


STRENGTHS = (285, 355, 420, 460, 335)
PIT_RGB = (.94, 1., .71)
SOURCE_CM = 45
REACH_CM = 640
AREA_GAIN = {"tangle": .97, "long": 1.015, "basin": .55}

# Each of these traverse cells already has a dim panel in threshold_ceiling.
WEAK_PAIRS = {(-5, 12): .94, (-4, 13): .92, (-2, 13): .96}


def weak_ballast(i: int, j: int) -> float:
    """Static output fraction, not a time signal. Already applied by bulb()."""
    return WEAK_PAIRS.get((i, j), 1.)


def bulb(i: int, j: int, kind: str) -> tuple[float, tuple[float, float, float], int, int]:
    """Return intensity, linear RGB, source radius and attenuation radius in cm."""
    base = STRENGTHS[(3 * i + 7 * j) % 5]
    # The pit spans columns 3..8 and rows 3..9. Preserve its spill too: with
    # 6 m spacing, the next ring of centers is 9 m from the nearest room edge.
    if 2 <= i <= 9 and 2 <= j <= 10:
        return base, PIT_RGB, SOURCE_CM, REACH_CM

    # Nearby replacements share a tint. A little individual loss breaks up
    # the five-step diagonal without changing the ceiling grid or its reach.
    batch = Random(f"office:{i // 3}:{j}").uniform(-1., 1.)
    wear = Random(f"pair:{i}:{j}").random()
    output = (.78 * base + .22 * 371) * AREA_GAIN.get(kind, 1.)
    output *= (1.03 - .06 * wear) * weak_ballast(i, j)
    rgb = (.947 + .017 * batch, 1., .729 - .032 * batch - .018 * wear)
    return round(output, 2), tuple(round(c, 4) for c in rgb), SOURCE_CM, REACH_CM

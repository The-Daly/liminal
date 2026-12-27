"""Level 0 troffer states, permanent diffuser lights and the east-wall grade."""

from functools import cache
from math import cos, radians, sin, tau
from random import Random


BANKS = {"Bright": ("On","On"), "Flicker": ("On","Fault"),
         "Half": ("On","Off"), "Dead": ("Off","Off")}

# Top annex entry only: fixture state and full two-bank output in candelas.
_HALL_PANEL = (-4.5, -232.5)
_COURT_PANEL = (4.5, -241.5)
_COURT = {
    _HALL_PANEL: ("Half", 1580.), (-4.5, -241.5): ("Dead", 0.),
    _COURT_PANEL: ("Bright", 1510.), (4.5, -232.5): ("Dead", 0.),
}
_TUBE_RGB = (.946, 1., .86)


def outage(x, y, layer):
    # Each failed branch spans several adjacent bays. Never darken an entry.
    return (y < -261 and any(abs(x-a) < 24 and abs(y-b) < 32 for a,b in (
        (-18, -301), (-153 - 18*layer, -462), (-405, -657 + 18*layer),
        (-504, -333), (-90 - 36*layer, -720))))


def fixture_state(x, y, z, key):
    if y < -261 and outage(x, y, round((2.75-z)/5)):
        return "Dead"
    if 2.7 < z < 2.8 and (x, y) in _COURT:
        return _COURT[x, y][0]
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


# UE 5.7 FRandomStream::GetFraction, in insertion order within the Flicker ISM.
# This is the same phase source as MaterialExpressionPerInstanceRandom.
def fault_phases(seed, count):
    for _ in range(count):
        seed = (196314165*seed + 907633515) & 0xffffffff
        yield (seed >> 9) * (6.4 / 8388608.)


def fault_bank(seconds, phase):
    """Fraction of bank B lit by M_Troffer_Fault; bank A stays on."""
    angle = (seconds + phase) * (tau / 6.4)
    peak = max(sin(angle), sin(angle + .69 * (tau / 6.4)))
    return 1. - min(1., max(0., (peak - .982) * 94.))


def fault_gain(bank_b):
    # The material emits 68 for On and 60 for Fault at full output.
    return (68. + 60.*bank_b) / 128.


@cache
def _gallery_frame(layer):
    """Use the same seeded passage axis as the annex, once per floor."""
    import threshold_maze as maze

    cell = maze._PASSAGES[layer]
    _, halls, _ = maze._plan(layer, Random(maze._SEEDS[layer]))
    return *maze.center(cell), halls[cell]


def gallery_exposure(x, y, layer):
    """Stop the dark foreground lifting the far passage into a white portal."""
    if layer != 0 or y > -285 or x > -440:
        return 0.
    cx, cy, _ = _gallery_frame(0)
    # Two unlit bays, feathered into the brighter crossing and side aisles.
    distance = max(0., cx-9-x, x-cx-24, abs(y-cy)-4)
    return .68 * max(0., 1.-distance/12)


def _gallery_output(x, y, layer):
    from threshold_maze import STEP

    cx, cy, east = _gallery_frame(layer)
    along, across = (x-cx, y-cy) if east else (cy-y, x-cx)
    if abs(across) >= STEP/2 or not 1.5*STEP <= along < 3.5*STEP:
        return None
    # Leave the two recessed bays to their real outages. Break up the first
    # bright opening across the offset piers, then recover over the next bay.
    row = int((along-1.5*STEP) / (STEP/2))
    gain, reach = ((.23, 795), (.32, 830), (.49, 860), (.72, 900))[row]
    power = (925.-68*layer) * gain * (.90 if across > 0 else 1.)
    return power, (.932, 1., .895), reach


def _office_output(x, y, layer, power, tint, reach):
    # Long replacement runs share a cast; individual tubes lose a little
    # output. Sample at the fixed panel, never the offset of a live bank.
    run = .62*sin(.21*x + .28*y + 2.2*layer) + .38*cos(.37*x - .13*y - layer)
    wear = Random(f"wear:{layer}:{x:.2f}:{y:.2f}").random()
    gain = .99 + .16*run - .11*wear
    rgb = (tint[0] - .018 - .012*run, 1., .5*tint[2] + .51 + .068*run - .024*wear)
    return power*gain, rgb, round(reach*(.96 + .04*run))


def emitter(x, y, z, w, d, pitch, state):
    """From a real troffer pivot to (metres XYZ, UE pitch, cd, RGB, reach cm).

    Mesh X follows the tubes. At pitch -90 a RectLight's width follows Y,
    height follows X. Pass the physical dimensions, before FBX normalization.
    """
    if state == "Dead":
        return None
    import threshold as floor
    from threshold_maze import NORTH

    # The lens crown is 26 mm below the flange. Offset along the pitched
    # local normal, not world Z; the active half is the bank at local -Y.
    angle = radians(pitch)
    position = (x + .027*sin(angle),
                y - (.137*d/.588 if state == "Half" else 0.),
                z - .027*cos(angle))
    layer = max(0, round((floor.HEIGHT-z)/floor.DEPTH))
    if pitch:
        power, tint, reach = 220., PIT_RGB, 430
    elif layer == 0 and (x, y) in _COURT:
        power, tint, reach = _COURT[x, y][1], _TUBE_RGB, 1030
    elif y < NORTH:
        power, tint, reach = _gallery_output(x, y, layer) or _office_output(
            x, y, layer, 925.-68*layer, (.95, 1., .77), 960)
    elif x > 57:
        # Sparse link fixtures above the atrium approach and ramp landings.
        power, tint, reach = 275., PIT_RGB, 620
    elif layer:
        power, tint, reach = _office_output(x, y, layer, 460.-32*layer, (.95, 1., .72), 750)
    else:
        # Reuse the original bay's wear and colour, never its light position.
        i = round(x / floor.STEP)
        j = int((floor.EDGE-y) // floor.STEP)
        bay, tint, _, reach = bulb(i, j, floor.patch(i, j))
        power = bay * .36 * (.84 if w < .8 else 1.)
        if not (2 <= i <= 9 and 2 <= j <= 10):
            power, tint, reach = _office_output(x, y, layer, power, tint, reach)

    fraction = {"Bright": 1., "Half": .5, "Flicker": 128./136.}[state]
    return *position, pitch-90., power*fraction, tint, reach


def atrium_lamps(lamps):
    """Rebalance only the two close side-wall washes, not the three curtains."""
    gains = {(83, -120, 4): .58, (94, -135, 4): .79}
    for x, y, z, power, tint, reach in lamps:
        yield x, y, z, power*gains.get((x, y, z), 1.), tint, reach


def house_lighting(spawn):
    """Only the bounded grade remains. All court illumination is fixture driven."""
    import unreal as u

    # Size the editor's box brush in world cm. A bounded grade fades out
    # before the next floor; never allow a missing brush to grade the map.
    grade = spawn(u.PostProcessVolume, "Threshold / court adaptation", 1., -237., 1.45)
    grade.set_editor_properties(dict(unbound=False, priority=3., blend_radius=260.))
    _, half = grade.get_actor_bounds(False)
    if min(half.x, half.y, half.z) <= 0:
        grade.set_editor_property("blend_weight", 0.)
        u.log_warning("Court volume has no brush; local grade disabled")
        return
    grade.set_actor_scale3d(u.Vector(750/half.x, 680/half.y, 105/half.z))
    settings = grade.get_editor_property("settings")
    for name, value in {
        "auto_exposure_min_brightness": 3.25,
        "auto_exposure_bias": -.85,
        "bloom_intensity": .42,
        "color_saturation": u.Vector4(1., 1., 1., .72),
    }.items():
        settings.set_editor_property("override_"+name, True)
        settings.set_editor_property(name, value)
    grade.set_editor_property("settings", settings)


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
    # Short returns catch spill from both bays. Compress only the bright end;
    # don't lift the dim traverse, change panel emission or darken the route.
    if kind in ("suites", "tangle") and output > 365:
        output = 365 + .58*(output-365)
    rgb = (.947 + .017 * batch, 1., .729 - .032 * batch - .018 * wear)
    return round(output, 2), tuple(round(c, 4) for c in rgb), SOURCE_CM, REACH_CM

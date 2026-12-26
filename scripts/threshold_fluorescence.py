"""Level 0 fixed four-panel bays, moving annex fill and the house approach."""

from random import Random


BANKS = {"Bright": ("On","On"), "Flicker": ("On","Fault"),
         "Half": ("On","Off"), "Dead": ("Off","Off")}


def outage(x, y, layer):
    # Each failed branch spans several adjacent bays. Never darken an entry.
    return (y < -261 and any(abs(x-a) < 24 and abs(y-b) < 32 for a,b in (
        (-18, -301), (-153 - 18*layer, -462), (-405, -657 + 18*layer),
        (-504, -333), (-90 - 36*layer, -720))))


def fixture_state(x, y, z, key):
    if y < -261 and outage(x, y, round((2.75-z)/5)):
        return "Dead"
    # At the gable the last live bank is across the room, over the desk.
    if 2.7 < z < 2.8 and abs(x) == 4.5 and y in (-232.5, -241.5):
        return "Half" if x < 0 and y == -232.5 else "Dead"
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


# Keys are the original 9 m pool samples, not camera coordinates. The dim
# raking fill on the facade must not jump when a different actor leases a cell.
_HOUSE_FILL = {
    (0, -234): 210., (9, -234): 142.,
    (0, -243): 135., (9, -243): 106.,
}


def pool_light(lx, ly, layer):
    """Map a snapped pool sample to world x/y/z (metres), power and linear RGB."""
    from threshold import DEPTH, HEIGHT
    from threshold_maze import EAST, NORTH, SOUTH, WEST

    base = -layer * DEPTH
    if ly >= NORTH:
        # Don't double the last row of fixed lights on the entry floor.
        if layer == 0 and ly == -225:
            return lx, ly, base+HEIGHT+.12, 0., (.95, 1., .72)
        return lx, ly, base+2.39, 820-65*layer, (.95, 1., .68)

    # The annex starts at y=-228. Its lenses sit 4.5 m inside each 18 m
    # partition. The old 9 m lattice put alternate sources *inside* walls.
    x, y = lx-4.5, ly+1.5
    z = base+HEIGHT+.14
    if not (WEST < x < EAST and SOUTH < y < NORTH):
        return x, y, z, 0., (.95, 1., .72)
    if layer == 0 and (lx, ly) in _HOUSE_FILL:
        return x, y, z, _HOUSE_FILL[lx, ly], (.39, .71, 1.)
    if outage(x, y, layer):
        return x, y, z, 3., (.64, .85, 1.)
    return x, y, z, 725-58*layer, (.95, 1., .77)


def house_lighting(spawn):
    """Editor hook. Independent carpet, porch and entry washes for the court."""
    import unreal as u

    def wash(name, xyz, pitch, yaw, rgb, power, reach, inner, outer):
        spot = spawn(u.SpotLight, "Threshold / "+name, *xyz)
        lens = spot.get_component_by_class(u.SpotLightComponent)
        lens.set_mobility(u.ComponentMobility.MOVABLE)
        spot.set_actor_rotation(u.Rotator(pitch=pitch, yaw=yaw), False)
        lens.set_cast_shadows(False)
        lens.set_light_color(u.LinearColor(*rgb, 1.))
        lens.set_editor_properties(dict(intensity=power, attenuation_radius=reach,
                                        inner_cone_angle=inner, outer_cone_angle=outer,
                                        source_radius=38., specular_scale=0.,
                                        max_draw_distance=2700.))

    # Lead the wash past the player's feet toward the first step. The carpet
    # already supplies yellow, so bias the broad penumbra towards daylight.
    wash("last pool", (2.55, -237.2, 2.66), -72, 0,
         (.62, .84, 1.), 810., 510., 20., 52.)
    # Rake across the posts from inside the court, below the eave.
    wash("porch bounce", (1.76, -238.32, 2.16), -13, 17,
         (.36, .65, 1.), 1260., 720., 28., 57.)
    # The near face of the partition at x=1.25 needs light from the hall.
    wash("entry bounce", (-1.64, -236.65, 2.28), -15, -7,
         (.63, .82, 1.), 440., 510., 25., 59.)

    # Size the editor's box brush in world cm. A bounded grade fades out
    # before the next floor; never allow a missing brush to grade the map.
    grade = spawn(u.PostProcessVolume, "Threshold / house adaptation", 1., -237., 1.45)
    grade.set_editor_properties(dict(unbound=False, priority=3., blend_radius=260.))
    _, half = grade.get_actor_bounds(False)
    if min(half.x, half.y, half.z) <= 0:
        grade.set_editor_property("blend_weight", 0.)
        u.log_warning("House volume has no brush; local grade disabled")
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

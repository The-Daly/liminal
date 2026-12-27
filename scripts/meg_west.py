"""M.E.G. field station west rooms. Local metres, north is -Y, floor Z=0."""
from math import sqrt


LANES = (-8.02, -6.45, -4.88)
BUTTON = (-4.25, -7., 1.15)
LOCKER = (-8.45, -.3)

# Floor-pivot props only. Dimensions are the rotated XY bounds, rounded out.
# The model actors have no collision; even a low trunk must stop the eye pawn.
_FURNITURE = (
    ("Storage4", -8.29, -3.95, 0, .96, 1.91),
    ("Locker", -7.19, -5.055, -90, .80, .64),
    ("Locker", -6.36, -5.055, -90, .80, .64),
    ("Storage1", -5.10, -5.01, 90, 1.04, .56),
    ("SupplyBox", -7.13, -2.84, 90, .65, .50),
    ("Storage2", -5.95, -2.91, -90, 1.30, .67),
    ("Crate", -4.71, -2.91, 90, .82, .84),
    ("Locker", LOCKER[0], -1.14, 180, .64, .80),
    ("Locker", *LOCKER, 180, .64, .80),
    ("Locker", LOCKER[0], .54, 180, .64, .80),
    ("Locker", -7.47, -1.845, -90, .80, .64),
    ("Locker", -6.64, -1.845, -90, .80, .64),
    ("Locker", -5.81, -1.845, -90, .80, .64),
    ("Crate", -7.57, 1.155, 90, .82, .84),
    ("Storage2", -6.393, 1.225, -90, 1.30, .67),
    ("Storage1", -5.113, 1.26, -90, 1.04, .56),
)


def props():
    for name, x, y, yaw, _, _ in _FURNITURE:
        yield name, x, y, 0., yaw


def _block(x, y, w, d):
    return x, y, 1.58, w, d, .4, "SetCollision"


def _target(x):
    # A short overhead runner, two spring clips and a hanging practice card.
    yield x, -10.28, 2.57, .094, 4.02, .095, "metal"
    yield x, -10.28, 2.52, .036, 3.99, .014, "ink"
    yield x, -11.91, 2.48, .163, .26, .086, "ink"
    yield x, -11.93, 2.33, .035, .047, .237, "metal"
    yield x, -11.93, 2.204, .765, .055, .047, "metal"
    for side in (-1, 1):
        yield x+side*.242, -11.924, 2.149, .057, .056, .089, "ochre"
    yield x, -11.924, 1.609, .70, .019, 1.06, "bone"
    # Ink silhouette in horizontal bands, with nested paper scoring rings.
    for z, w, h in ((2.026, .164, .054), (1.95, .215, .098),
                    (1.879, .166, .044), (1.835, .128, .044),
                    (1.782, .388, .062), (1.714, .491, .074),
                    (1.47, .542, .414), (1.216, .471, .094)):
        yield x, -11.912, z, w, .006, h, "ink"
    # One strip per chord rather than an extra mesh or a lit decal.
    for i, (r, key) in enumerate(((.189, "bone"), (.173, "ink"), (.116, "bone"),
                                  (.102, "ink"), (.045, "ochre"))):
        rows = 11 if i < 4 else 5
        for j in range(rows):
            dz = r*((2*j+1)/rows-1)
            yield x, -11.908+i*.0025, 1.487+dz, 2*sqrt(r*r-dz*dz), .003, 2*r/rows, key


def _range():
    # Ribbed catch wall and transverse support for the three target carriers.
    yield -6.45, -12.284, 1.358, 4.863, .159, 2.716, "ink"
    yield -6.45, -8.541, 2.643, 4.829, .122, .117, "metal"
    yield -6.45, -12.13, .248, 4.802, .196, .496, "metal"
    yield -6.45, -12.016, .49, 4.809, .059, .064, "ochre"
    for x in LANES:
        for i in range(-3, 4):
            yield x+i*.202, -12.183, 1.552, .184, .085, 2.093, "metal"
        yield from _target(x)
        yield x, -11.625, 2.596, .407, .308, .135, "ink"
        yield x, -11.598, 2.514, .281, .21, .043, "metal"
        yield x, -11.592, 2.488, .218, .165, .017, "amber"
        # A clipped score slip on a narrow rest, clear of the sight line.
        u = x-.535
        yield u, -7.78, .963, .432, .536, .081, "metal"
        yield u, -7.78, 1.007, .405, .522, .016, "hotel_wood"
        yield u, -7.735, 1.018, .185, .245, .009, "bone"
        yield u, -7.832, 1.024, .083, .032, .01, "ink"
        yield u, -7.78, .49, .113, .214, .98, "metal"
        yield _block(u, -7.78, .432, .536)
        yield x, -7.253, .004, 1.322, .078, .008, "ochre"
        for side in (-1, 1):
            yield x+side*.697, -10.39, .004, .041, 3.166, .008, "ochre"
        for i in range(3):
            yield x, -9.25-i*.93, .004, .156, .026, .008, "bone"

    for i in range(4):
        x = LANES[0]-.785+1.57*i
        yield x, -10.443, .084, .09, 3.545, .168, "metal"
        yield x, -7.996, 1.043, .096, 1.415, 2.086, "metal"
        yield x, -7.992, 2.09, .128, 1.442, .06, "ink"
        for side in (-1, 1):
            yield x+.049*side, -7.986, 1.43, .011, 1.19, 1.066, "roof"
            yield x+.05*side, -7.986, .814, .014, 1.292, .074, "ochre"
        for y in (-8.602, -7.342):
            yield x, y, 1.325, .119, .123, 2.65, "ink"
            yield x, y, .093, .16, .164, .186, "metal"
            yield x, y+.064, 1.454, .066, .009, .12, "bone"
            yield x, y+.07, 1.454, .022, .006, .064, "ink"
    # The console is on the south end of the right-hand divider. The small
    # face key sits on the requested focus point; its pedestal is behind it.
    x, y, z = BUTTON
    yield x, y-.237, .533, .214, .187, 1.066, "metal"
    yield x, y-.211, z, .329, .347, .419, "ink"
    yield x, y-.041, z, .277, .037, .349, "blue"
    yield x, y-.022, z, .19, .026, .133, "metal"
    yield x, y-.0105, z, .144, .021, .088, "ochre"
    yield x, y-.02, z+.112, .179, .009, .032, "glow"
    yield _block(x, y-.205, .329, .375)


def _mesh_bay(x, y, width, base, top):
    # Woven wire: warp and weft on slightly different planes, captured in
    # folded channel. Stop each frame short of the east entrance.
    mid = (base+top)/2
    height = top-base
    for side in (-1, 1):
        yield x+side*width/2, y, mid, .053, .072, height+.034, "metal"
    for z in (base, top):
        yield x, y, z, width, .064, .048, "ink"
    columns, rows = round(width/.119), round(height/.126)
    for i in range(1, columns):
        yield x+width*(i/columns-.5), y-.005, mid, .012, .012, height, "ink"
    for j in range(1, rows):
        yield x, y+.005, base+height*j/rows, width, .012, .012, "metal"


def _armory():
    # Vault to the west. Mesh above the locker bank and behind the southern
    # cases makes an inner cage without putting a gate in the access aisle.
    yield from _mesh_bay(-6.77, -5.426, 1.792, 1.93, 2.627)
    yield from _mesh_bay(-6.721, -2.477, 1.877, .458, 2.625)
    yield from _mesh_bay(-4.931, -2.477, 1.578, .898, 2.625)
    for x in (-7.66, -5.778, -4.13):
        yield x, -2.49, .472, .073, .08, .944, "metal"
        yield x, -2.493, .222, .084, .09, .107, "ochre"
    yield -6.77, -5.116, 1.916, 1.832, .697, .07, "metal"
    yield -6.77, -4.766, 1.92, 1.74, .019, .032, "ochre"
    # Recessed issue rack: dark perforated back, two retained silhouettes,
    # amber inventory clips and a strip lamp under the top flange.
    x = -4.952
    yield x, -5.364, 1.467, 1.61, .121, 2.047, "ink"
    for j in range(17):
        yield x+.089*(j-8), -5.305, 1.504, .061, .024, 1.872, "metal"
    for side in (-1, 1):
        yield x+.79*side, -5.232, 1.252, .07, .35, 2.504, "olive"
    for z in (.702, 2.438):
        yield x, -5.175, z, 1.564, .493, .079, "olive"
    yield x, -4.999, 2.386, 1.129, .067, .029, "glow"
    for i, z in enumerate((1.178, 1.786)):
        for u in (-.456, .338):
            yield x+u, -5.192, z-.035, .058, .232, .20, "concrete"
            yield x+u, -5.068, z-.068, .068, .048, .119, "ochre"
        yield x-.442, -5.133, z, .332, .088, .128, "hotel_wood_dark"
        yield x-.594, -5.132, z-.022, .048, .108, .193, "ink"
        yield x-.077, -5.127, z+.011, .416, .106, .14, "ink"
        yield x-.189, -5.126, z-.087, .075, .078, .132, "metal"
        yield x+.221, -5.126, z+.029, .595, .068, .068, "ink"
        yield x+.238, -5.134, z+.013, .291, .096, .105, "olive"
        yield x+.526, -5.131, z+.044, .192-i*.082, .052, .046, "ink"
        yield x-.017, -5.065, z+.022, .089, .021, .037, "bone"


def _storage():
    # Twin locker banks turn the corner. File tabs sit on the shared lintel,
    # not on the operable door faces or the approach to the centre locker.
    yield -8.45, -.3, 1.925, .667, 2.535, .091, "metal"
    yield -6.64, -1.845, 1.925, 2.501, .666, .091, "blue"
    for i in (-1, 0, 1):
        yield -8.115, -.3+i*.84, 1.925, .012, .234, .048, "ochre" if not i else "bone"
        yield -6.64+i*.83, -1.51, 1.925, .204, .015, .041, "bone"

    # Open shelf unit: low cases, mixed document boxes, binders and canvas
    # bundles. Keep the high shelf visible from the arrival aisle.
    x = -4.724
    for dx in (-.566, .566):
        for y in (-2.136, -1.441):
            yield x+dx, y, 1.054, .054, .054, 2.108, "metal"
            yield x+dx, y, .064, .081, .081, .128, "ink"
    for z in (.125, .624, 1.112, 1.588, 2.058):
        yield x, -1.787, z, 1.147, .701, .045, "concrete"
        yield x, -1.437, z, 1.078, .029, .064, "blue"
    for i, (base, count) in enumerate(((.146, 2), (.645, 3), (1.133, 2))):
        for j in range(count):
            u = x+(j-(count-1)/2)*1.07/count
            width = 1.07/count-.031
            h = .302+.027*((i+2*j) % 4)
            yield u, -1.799, base+h/2, width, .56, h, ("olive", "bone", "roof")[i]
            yield u, -1.799, base+h-.013, width+.014, .58, .046, "metal"
            yield u, -1.515, base+h*.555, .148, .016, .071, "white"
            yield u-.019, -1.504, base+h*.56, .076, .009, .013, "ink"
    for i in range(7):
        u = x-.452+i*.088
        h = .306+.019*(i % 3)
        yield u, -1.676, 1.609+h/2, .081, .351, h, ("blue", "olive", "metal")[i % 3]
        yield u, -1.496, 1.824, .054, .013, .092, "bone"
    for i in range(3):
        yield x+.333, -1.781, 1.654+i*.094, .352-i*.013, .423-i*.011, .096, "olive" if i != 1 else "roof"
        yield x+.333, -1.78, 1.655+i*.094, .039, .438, .092, "ink"
    yield _block(x, -1.788, 1.189, .763)
    yield -6.258, .628, .004, 3.575, .065, .008, "ochre"
    for u in (-8.008, -4.508):
        yield u, 1.076, .004, .074, .819, .008, "ochre"


def boxes():
    """Local (x, y, z, width, depth, height, palette key), in metres."""
    yield from _range()
    yield from _armory()
    yield from _storage()
    for _, x, y, _, w, d in _FURNITURE:
        yield _block(x, y, w, d)


def lamps():
    """Local point emitters. The station shell owns the entry lighting."""
    for x in LANES:
        yield x, -11.383, 2.276, (1., .748, .428), 108.
    yield -6.47, -7.93, 2.524, (.93, .91, .769), 275.
    yield -6.92, -3.847, 2.518, (.786, .881, 1.), 365.
    yield -4.98, -4.71, 2.24, (1., .814, .59), 118.
    yield -6.852, -.177, 2.561, (1., .842, .628), 406.

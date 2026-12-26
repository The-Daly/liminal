"""Covered Service Halls heads. Local meters, upright, looking along -X."""

from math import cos, sin, sqrt, tau


def _head(m, cloth):
    # The throat sits behind the chin; the nape rises into the occiput.
    m.loft([
        (.009, 0, 1.468, .071, .068),
        (.011, 0, 1.497, .063, .059),
        (.014, 0, 1.521, .056, .053),
        (.014, 0, 1.554, .055, .053),
        (.019, 0, 1.599, .063, .061),
        (.017, 0, 1.628, .069, .065),
    ], "glove")
    m.loft([
        (-.056, 0, 1.544, .022, .028),
        (-.039, 0, 1.553, .050, .043),
        (-.019, 0, 1.573, .073, .059),
        (-.008, 0, 1.598, .083, .068),
        (.002, 0, 1.622, .093, .075),
        (.006, 0, 1.646, .099, .079),
        (.008, 0, 1.672, .099, .080),
        (.008, 0, 1.702, .097, .079),
        (.010, 0, 1.732, .088, .074),
        (.011, 0, 1.751, .072, .062),
        (.011, 0, 1.767, .044, .039),
        (.011, 0, 1.773, .014, .012),
    ], cloth, n=32)
    for side in (-1, 1):
        m.tube([(-.044, side*.029, 1.496), (-.028, side*.049, 1.521),
                (.005, side*.052, 1.554), (.027, side*.057, 1.592)],
               .004, cloth, n=8)


def _shield(m, scout=False):
    # XZ sections from temple to temple bend around the cheekbones. The
    # center lifts clear of the nose; the lateral wings turn back into the seal.
    half = [
        # y, rear of lens, center height, vertical radius
        (0, -.104, 1.674, .024),
        (.013, -.104, 1.670, .029),
        (.031, -.100, 1.667, .032),
        (.047, -.092, 1.668, .031),
        (.061, -.080, 1.670, .029),
        (.073, -.063, 1.671, .025),
        (.081, -.045, 1.672, .019),
        (.083, -.036, 1.672, .010),
    ]
    height = .76 if scout else 1
    for material, forward, border, depth, width in (
        ("black", -.016, .005, .022, 1.02),
        ("rubber", 0, .006, .015, 1.03),
        ("gunmetal", .009, .003, .010, 1.01),
        ("glass", .014, 0, .008, 1),
    ):
        rings = [(x - forward, y * width, z, depth, r * height + border)
                 for y, x, z, r in half]
        left = [(x, -y, z, rx, rz) for x, y, z, rx, rz in reversed(rings[1:])]
        m.loft(left + rings, material, axis="y", n=20)
    for side in (-1, 1):
        m.tube([(x-.013, side*y, z + height*r + .001) for y, x, z, r in half],
               .0016, "trim" if scout else "steel", n=6)
        m.box((-.039, side*.083, 1.673), (.037, .010, .026), "rubber",
              rot=(0, 0, side*12))
        m.rod((-.043, side*.085, 1.674), (-.043, side*.090, 1.674),
              .004, "steel", n=10)


def _cartridge(m, side, large):
    # Stations along the oblique bayonet mount. 'across' and 'up' span
    # the perforated face, perpendicular to its axis.
    radius = .037 if large else .030
    depth = .065 if large else .051

    def point(d, across=0, up=0):
        return (-.070 - .8*d + .6*across, side*(.042 + .6*d + .8*across), 1.589 + up)

    m.rod(point(0), point(.024), .021, "rubber", r2=.026, n=20)
    m.rod(point(.014), point(.024), .027, "gunmetal", n=20)
    m.rod(point(.022), point(.029), .026, "steel", r2=radius, n=20)
    m.rod(point(.028), point(depth), radius, "gunmetal" if large else "canvas", n=24)
    for d, color in ((.030, "rubber"), (depth-.013, "trim"), (depth-.005, "rubber")):
        m.rod(point(d), point(d+.003), radius+.0015, color, n=24)
    m.rod(point(depth-.001), point(depth+.002), radius*.90, "steel", n=24)
    m.rod(point(depth+.001), point(depth+.003), radius*.81, "black", n=24)
    for index in range(-4, 5):
        h = index * radius * .166
        span = sqrt((radius*.84)**2 - h*h)
        m.rod(point(depth+.003, -span, h), point(depth+.003, span, h),
              .00125, "gunmetal", n=6)
    m.rod(point(depth+.003, 0, -radius*.84), point(depth+.003, 0, radius*.84),
          .0016, "gunmetal", n=8)
    m.rod(point(depth+.002), point(depth+.005), .005, "steel", n=10)


def _respirator(m, worker=False):
    # Molded oronasal cup with a deep chin shelf and a raised nose saddle.
    m.loft([
        (-.072, 0, 1.546, .024, .027),
        (-.073, 0, 1.553, .038, .043),
        (-.078, 0, 1.571, .044, .057),
        (-.079, 0, 1.596, .047, .065),
        (-.081, 0, 1.615, .044, .063),
        (-.089, 0, 1.630, .035, .045),
        (-.096, 0, 1.646, .023, .024),
        (-.099, 0, 1.666, .014, .011),
    ], "rubber")
    m.loft([
        (-.098, 0, 1.557, .016, .025),
        (-.104, 0, 1.572, .026, .039),
        (-.106, 0, 1.595, .028, .044),
        (-.108, 0, 1.613, .023, .035),
        (-.109, 0, 1.633, .017, .017),
        (-.106, 0, 1.651, .011, .008),
    ], "glove" if worker else "gunmetal", n=20)
    for side in (-1, 1):
        m.tube([(-.117, side*.007, 1.648), (-.119, side*.021, 1.627),
                (-.102, side*.049, 1.617), (-.083, side*.063, 1.606),
                (-.069, side*.061, 1.581), (-.087, side*.042, 1.555)],
               .003, "glove" if worker else "black", n=8)
        m.tube([(-.081, side*.058, 1.595), (-.035, side*.071, 1.607),
                (.012, side*.078, 1.637), (.043, side*.072, 1.686)],
               .006, "rubber", n=8)
        m.box((-.030, side*.073, 1.610), (.024, .009, .017), "gunmetal",
              bevel=.002, rot=(0, -28, side*8))
        if worker or side == -1:
            _cartridge(m, side, large=not worker)
        else:
            m.rod((-.075, .045, 1.587), (-.093, .066, 1.587), .023, "gunmetal")
            m.rod((-.092, .065, 1.587), (-.097, .071, 1.587), .018, "black")
            m.rod((-.096, .070, 1.587), (-.099, .074, 1.587), .012, "steel")

    for front, back, radius, color in (
        (-.138, -.116, .026, "rubber"), (-.142, -.136, .024, "steel"),
        (-.145, -.141, .021, "gunmetal"), (-.146, -.144, .017, "black"),
    ):
        m.rod((front, 0, 1.589), (back, 0, 1.589), radius, color, n=24)
    for i in range(-2, 3):
        z = 1.589 + i*.006
        span = sqrt(.018**2 - (i*.006)**2)
        m.rod((-.146, -span, z), (-.146, span, z), .0016, "gunmetal", n=8)


def _patrol(m):
    _head(m, "black")
    _shield(m)
    _respirator(m)

    # Low nape guard rises into a swept brow, leaving the cheek ports clear.
    m.loft([
        (.053, 0, 1.636, .049, .069),
        (.046, 0, 1.649, .067, .083),
        (.036, 0, 1.678, .080, .095),
        (.008, 0, 1.695, .110, .103),
        (-.002, 0, 1.706, .121, .105),
        (.001, 0, 1.729, .116, .102),
        (.005, 0, 1.757, .106, .095),
        (.008, 0, 1.779, .088, .081),
        (.009, 0, 1.794, .066, .062),
        (.010, 0, 1.803, .036, .036),
        (.011, 0, 1.806, .011, .013),
    ], "fabric", n=36)
    m.loft([
        (-.009, 0, 1.696, .117, .100),
        (-.009, 0, 1.700, .121, .106),
        (-.008, 0, 1.707, .120, .107),
        (-.006, 0, 1.710, .117, .105),
    ], "rubber", n=36)
    m.loft([
        (-.002, 0, 1.717, .121, .106),
        (-.001, 0, 1.727, .119, .105),
        (0, 0, 1.731, .117, .103),
    ], "trim", n=32)
    # Reinforced front shoe, inset socket and keeper.
    m.box((-.118, 0, 1.734), (.013, .059, .046), "gunmetal",
          bevel=.005, rot=(0, 16, 0))
    m.box((-.125, 0, 1.735), (.008, .033, .025), "black", rot=(0, 16, 0))
    m.box((-.130, 0, 1.731), (.009, .023, .008), "steel", bevel=.001)
    for side in (-1, 1):
        m.rod((-.124, side*.022, 1.742), (-.120, side*.022, 1.742),
              .003, "steel", n=8)
        m.tube([(-.098, side*.044, 1.749), (-.076, side*.045, 1.772),
                (-.040, side*.044, 1.790), (.011, side*.039, 1.801),
                (.059, side*.039, 1.791), (.092, side*.038, 1.772)],
               .0028, "fabric", n=8)
        m.ell((.008, side*.080, 1.653), (.046, .015, .052), "glove", n=16)
        m.box((.006, side*.096, 1.685), (.106, .018, .035), "gunmetal",
              bevel=.007, rot=(0, 10, 0))
        m.box((.008, side*.105, 1.686), (.074, .005, .014), "black",
              bevel=.002, rot=(0, 10, 0))
        for i in range(-2, 3):
            m.box((.009 + .010*i, side*.108, 1.686 - .0018*i),
                  (.004, .004, .016), "gunmetal", rot=(0, 10, 0))
        for x in (-.034, .047):
            z = 1.686 - (x-.006)*.176
            m.rod((x, side*.103, z), (x, side*.107, z), .004, "steel", n=10)
        m.box((.008, side*.099, 1.744), (.045, .005, .020), "patch",
              rot=(-side*14, 0, 0))
        m.box((.008, side*.102, 1.744), (.024, .003, .004), "reflect",
              rot=(-side*14, 0, 0))
    m.box((.112, 0, 1.686), (.021, .083, .039), "glove", bevel=.009)
    m.box((.122, 0, 1.687), (.005, .053, .012), "reflect")


def _goggles(m):
    # Each gasket wraps round the nose bridge independently.
    shape = [
        (.004, -.109, 1.675, .011),
        (.010, -.109, 1.672, .021),
        (.023, -.106, 1.668, .026),
        (.041, -.099, 1.668, .027),
        (.058, -.089, 1.671, .025),
        (.071, -.075, 1.674, .020),
        (.078, -.064, 1.674, .010),
    ]
    for side in (-1, 1):
        for color, depth, offset, pad, width in (
            ("black", .025, .005, .010, 1.12),
            ("rubber", .018, -.010, .006, 1.08),
            ("trim", .012, -.019, .003, 1.04),
            ("glass", .010, -.024, 0, 1),
        ):
            rings = [(x + offset, side*(.04 + (y-.04)*width), z, depth, rz+pad)
                     for y, x, z, rz in shape]
            m.loft(rings if side > 0 else rings[::-1], color, axis="y", n=20)
        m.box((-.060, side*.082, 1.672), (.032, .013, .029), "gunmetal",
              rot=(0, 0, side*27))
        m.rod((-.061, side*.084, 1.672), (-.061, side*.090, 1.672),
              .004, "brass", n=10)
    m.ell((-.125, 0, 1.677), (.009, .014, .010), "rubber", n=12)


def _worker(m):
    _head(m, "glove")
    # Sealed cowl: flare at the collar, gathered under the jaw, generous
    # folds behind the skull. The face seal and belt sit outside the cowl.
    m.loft([
        (.010, 0, 1.479, .091, .097),
        (.013, 0, 1.498, .090, .091),
        (.014, 0, 1.514, .077, .081),
        (.012, 0, 1.533, .088, .080),
        (.015, 0, 1.548, .084, .076),
        (.012, 0, 1.567, .104, .087),
        (.010, 0, 1.598, .112, .095),
        (.011, 0, 1.633, .112, .098),
        (.010, 0, 1.675, .114, .096),
        (.006, 0, 1.709, .116, .095),
        (.011, 0, 1.747, .104, .089),
        (.014, 0, 1.770, .083, .075),
        (.017, 0, 1.785, .055, .050),
        (.016, 0, 1.792, .016, .016),
    ], "fabric", n=32)
    m.loft([
        (.012, 0, 1.498, .092, .094),
        (.013, 0, 1.505, .087, .090),
        (.014, 0, 1.511, .083, .086),
    ], "trim")
    m.loft([
        (.010, 0, 1.654, .116, .099),
        (.010, 0, 1.658, .119, .101),
        (.010, 0, 1.681, .118, .100),
        (.010, 0, 1.684, .116, .098),
    ], "rubber", n=32)
    for side in (-1, 1):
        m.tube([(-.108, side*.018, 1.705), (-.094, side*.051, 1.701),
                (-.066, side*.076, 1.689), (-.060, side*.080, 1.648),
                (-.071, side*.073, 1.609), (-.063, side*.062, 1.564),
                (-.060, side*.045, 1.540), (-.061, side*.042, 1.504)],
               .006, "glove")
        m.tube([(-.106, side*.030, 1.710), (-.087, side*.034, 1.747),
                (-.059, side*.034, 1.771), (-.019, side*.032, 1.785),
                (.018, side*.027, 1.790), (.063, side*.024, 1.783),
                (.096, side*.025, 1.767), (.113, side*.030, 1.738),
                (.120, side*.030, 1.696)], .0035, "trim", n=8)
        m.box((.004, side*.100, 1.669), (.040, .008, .031), "gunmetal")
        m.box((.004, side*.105, 1.669), (.024, .004, .018), "patch")
        m.box((.005, side*.094, 1.627), (.045, .005, .011), "reflect")
    m.box((.124, 0, 1.667), (.012, .047, .033), "rubber")
    m.box((.130, 0, 1.667), (.004, .028, .014), "amber")
    _goggles(m)
    _respirator(m, worker=True)


def _cap(m):
    m.loft([
        (.003, 0, 1.693, .099, .084),
        (.002, 0, 1.705, .104, .086),
        (.002, 0, 1.731, .103, .084),
        (.006, 0, 1.755, .094, .080),
        (.009, 0, 1.769, .078, .068),
        (.011, 0, 1.779, .054, .049),
        (.011, 0, 1.785, .022, .020),
    ], "fabric", n=32)
    m.loft([(.003, 0, 1.692, .102, .085),
            (.002, 0, 1.701, .106, .088),
            (.002, 0, 1.705, .105, .087)], "trim", n=32)
    # A cambered bill: broad in the middle and turned down at the wings.
    bill = [
        # lateral station, leading edge, trailing edge, height
        (0, -.169, -.074, 1.710),
        (.026, -.166, -.066, 1.709),
        (.051, -.155, -.053, 1.705),
        (.066, -.138, -.042, 1.699),
        (.076, -.103, -.034, 1.693),
        (.080, -.073, -.039, 1.691),
    ]
    for color, offset, thickness in (("rubber", -.002, .003), ("fabric", .001, .004)):
        rings = [((a+b)/2, y, z+offset, (b-a)/2, thickness) for y, a, b, z in bill]
        left = [(x, -y, z, rx, rz) for x, y, z, rx, rz in reversed(rings[1:])]
        m.loft(left + rings, color, axis="y", n=16)
    for side in (-1, 1):
        m.tube([(x+.004, side*y, z+.002) for y, x, _, z in bill], .0011, "trim", n=6)
        m.tube([(-.072, side*.060, 1.702), (-.070, side*.059, 1.731),
                (-.064, side*.054, 1.753), (-.047, side*.046, 1.770),
                (-.024, side*.036, 1.780), (.011, 0, 1.785)], .0015, "trim", n=6)
        for x in (-.032, .040):
            m.rod((x, side*.072, 1.738), (x, side*.080, 1.739), .003, "black", n=10)
    m.box((-.100, 0, 1.737), (.009, .063, .032), "patch", rot=(0, 12, 0))
    for y in (-.008, 0, .008):
        m.box((-.105, y, 1.737), (.002, .004, .017), "trim", rot=(0, 12, 0))
    m.box((.104, 0, 1.706), (.008, .042, .013), "leather")


def _headset(m):
    # Padded spring band splits into two thin wire yokes per cup.
    arc = [(.014, .097*cos(tau*i/40), 1.691+.106*sin(tau*i/40)) for i in range(21)]
    m.tube(arc, .009, "rubber", n=12)
    for x in (.004, .024):
        m.tube([(x, y, z) for _, y, z in arc], .0035, "gunmetal", n=8)
    for side in (-1, 1):
        m.ell((.014, side*.097, 1.697), (.019, .011, .016), "gunmetal", n=12)
        m.ell((.010, side*.080, 1.649), (.041, .019, .052), "black",
              rot=(0, 9, 0), n=20)
        m.ell((.010, side*.094, 1.649), (.037, .020, .046), "glove",
              rot=(0, 9, 0), n=20)
        m.ell((.010, side*.106, 1.649), (.029, .012, .036), "fabric",
              rot=(0, 9, 0), n=16)
        for sign in (-1, 1):
            x = .011 + sign*.032
            m.tube([(.014 + sign*.011, side*.100, 1.700),
                    (.014 + sign*.022, side*.104, 1.687),
                    (x, side*.106, 1.666), (x, side*.105, 1.651)], .002, "steel", n=8)
            m.rod((x, side*.095, 1.651), (x, side*.109, 1.651), .006, "gunmetal", n=12)
            m.rod((x, side*.108, 1.651), (x, side*.110, 1.651), .003, "steel", n=8)
        m.rod((.010, side*.114, 1.653), (.010, side*.120, 1.653), .015, "gunmetal")
        m.rod((.010, side*.119, 1.653), (.010, side*.122, 1.653), .011, "rubber")
        for i in range(-1, 2):
            m.box((.010, side*.122, 1.653 + .005*i), (.013, .002, .0018), "black")
    # Single-sided push-to-talk boom and its foam windscreen.
    m.rod((-.009, -.097, 1.628), (-.009, -.114, 1.628), .009, "gunmetal")
    m.tube([(-.009, -.112, 1.628), (-.031, -.113, 1.617),
            (-.068, -.102, 1.602), (-.101, -.082, 1.596),
            (-.125, -.052, 1.595), (-.131, -.027, 1.596)], .0035, "rubber")
    m.ell((-.132, -.024, 1.596), (.011, .020, .012), "black", rot=(0, 0, 12), n=16)
    m.tube([(.024, .099, 1.621), (.037, .095, 1.596),
            (.054, .072, 1.563), (.049, .061, 1.518), (.058, .047, 1.482)],
           .003, "rubber", n=8)


def _scout(m):
    _head(m, "glove")
    # The knit stretches over the bridge and recedes under the lower lip.
    m.loft([
        (-.059, 0, 1.549, .025, .029),
        (-.058, 0, 1.565, .037, .047),
        (-.058, 0, 1.593, .043, .056),
        (-.060, 0, 1.608, .044, .055),
        (-.078, 0, 1.624, .036, .038),
        (-.085, 0, 1.632, .032, .027),
        (-.090, 0, 1.656, .015, .015),
    ], "glove")
    for side in (-1, 1):
        m.tube([(-.107, 0, 1.650), (-.101, side*.023, 1.635),
                (-.087, side*.043, 1.625), (-.062, side*.058, 1.620),
                (-.036, side*.070, 1.615), (-.011, side*.073, 1.607)],
               .002, "black", n=8)
        m.tube([(-.091, side*.013, 1.568), (-.070, side*.044, 1.578),
                (-.043, side*.058, 1.587), (-.021, side*.064, 1.590)],
               .003, "glove", n=8)
    m.tube([(-.116, 0, 1.634), (-.114, 0, 1.624), (-.104, 0, 1.608),
            (-.101, 0, 1.593), (-.095, 0, 1.565), (-.084, 0, 1.550)],
           .0016, "black", n=8)
    _shield(m, scout=True)
    _cap(m)
    _headset(m)


def build(m, variant):
    """Append a patrol (0), sealed worker (1), or scout (2) head to m."""
    if variant not in (0, 1, 2):
        raise ValueError(f"Unknown head variant: {variant}")
    (_patrol, _worker, _scout)[variant](m)

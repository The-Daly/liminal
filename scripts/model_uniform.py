"""Standing Service Halls uniforms. Local meters, -X forward, +Z up."""

from math import cos, radians, sin


# Per side (-Y, +Y): ankle X, stance half-width, toe-out, knee X,
# elbow XYZ, wrist XYZ and hand inclination from hanging vertically.
_POSES = (
    (  # Patrol: planted, one hand just ahead of the belt line.
        (.052, .155, 13, .006, (.032, .258, 1.106), (-.053, .274, .851), 12),
        (-.061, .148, 8, -.061, (.018, .263, 1.108), (-.193, .211, .973), 51),
    ),
    (  # Worker: weight over the near leg, easy bend in both elbows.
        (-.038, .103, 9, -.046, (.028, .254, 1.110), (-.089, .252, .874), 20),
        (.102, .168, 18, .021, (.080, .249, 1.120), (.021, .274, .859), 5),
    ),
    (  # Scout: split stance, leading forearm lifted.
        (-.124, .142, 5, -.098, (.008, .264, 1.119), (-.232, .187, 1.066), 78),
        (.110, .124, 12, .016, (.079, .260, 1.116), (-.009, .264, .866), 16),
    ),
)


def _coat(m, variant):
    hem = (.849, .827, .878)[variant]
    # Full cut over the seat, drawn-in middle, then a shallow shoulder slope.
    # Shift the ring centers at the waist to break up horizontal creases.
    shell = [
        (.010, 0, hem, .154, .203),
        (.010, 0, hem + .016, .160, .209),
        (.008, 0, .918, .154, .204),
        (.004, .002, .956, .153, .197),
        (.006, .003, .988, .144, .188),
        (.001, .005, 1.010, .146, .187),
        (.003, -.001, 1.026, .140, .182),
        (.004, -.004, 1.047, .135, .175),
        (.003, -.002, 1.068, .135, .175),
        (.006, .001, 1.087, .141, .180),
        (.001, .003, 1.103, .144, .181),
        (.001, .002, 1.119, .139, .179),
        (.004, 0, 1.154, .139, .184),
        (.003, 0, 1.218, .142, .196),
        (0, 0, 1.278, .145, .205),
        (.002, 0, 1.329, .144, .207),
        (.004, 0, 1.367, .138, .216),
        (.005, 0, 1.398, .123, .224),
        (.005, 0, 1.417, .110, .208),
        (.004, 0, 1.434, .100, .168),
        (.002, 0, 1.449, .089, .115),
        (0, 0, 1.457, .081, .085),
    ]
    m.loft(shell, "fabric", n=28)
    m.loft([(.010, 0, hem - .002, .154, .203),
            (.010, 0, hem + .005, .160, .208),
            (.010, 0, hem + .014, .161, .210)], "trim", n=28)

    # Standing collar. The final black inset is the mating surface for the neck.
    m.loft([(0, 0, 1.420, .096, .122), (0, 0, 1.447, .101, .115),
            (0, 0, 1.467, .099, .109), (0, 0, 1.481, .095, .104),
            (0, 0, 1.487, .093, .101)], "trim")
    m.loft([(0, 0, 1.486, .093, .101), (0, 0, 1.490, .089, .097)], "black")

    # A concealed center zip under a lapped flap, cut to the same profile.
    placket = [(x - rx, 0, z, .007, .017) for x, _, z, rx, _ in shell
               if z <= 1.417]
    placket += [(-.100, 0, 1.445, .006, .016), (-.096, 0, 1.476, .006, .015)]
    m.loft(placket, "fabric", n=10)
    m.tube([(x - .004, -.014, z) for x, _, z, *_ in placket], .0025, "trim", n=6)
    for index in (1, 5, 9, 13, 16):
        x, _, z, *_ = placket[index]
        m.rod((x - .006, .003, z), (x - .009, .003, z), .0055, "rubber", n=8)
    m.box((-.108, -.006, 1.456), (.010, .012, .019), "gunmetal")
    m.tube([(-.112, -.006, 1.455), (-.119, -.003, 1.441),
            (-.124, .005, 1.421)], .003, "black", n=6)

    for s in (-1, 1):
        # Raglan join from the neck down around the armpit.
        m.tube([(-.058, s*.092, 1.444), (-.076, s*.133, 1.415),
                (-.086, s*.158, 1.370), (-.082, s*.167, 1.322),
                (-.061, s*.181, 1.269)], .0035, "trim", n=7)
        m.tube([(.060, s*.090, 1.444), (.087, s*.125, 1.412),
                (.097, s*.151, 1.365), (.084, s*.171, 1.321),
                (.065, s*.182, 1.265)], .003, "trim", n=6)
        pocket = [(-.124, s*.081, 1.014), (-.120, s*.104, .982),
                  (-.110, s*.133, .947), (-.095, s*.156, .912),
                  (-.081, s*.173, .887)]
        m.tube(pocket, .010, "fabric", n=9)
        m.tube([(x - .006, y + s*.006, z) for x, y, z in pocket],
               .004, "black", n=6)
        m.box((-.132, s*.090, 1.003), (.009, .013, .026), "trim",
              rot=(s*29, 0, -s*24))
        # Short ridges follow the pull from the pocket and waist drawcord.
        for x, y, z, length, tilt, yaw in (
            (-.133, .072, .938, .058, -13, -19),
            (-.130, .062, .980, .054, 17, -18),
            (-.122, .062, 1.063, .057, 12, -21),
            (-.119, .080, 1.122, .073, -18, -26),
            (.137, .058, 1.036, .078, -12, 18),
            (.130, .077, 1.093, .066, 19, 25),
            (.123, .094, .966, .070, 22, 26),
        ):
            m.ell((x, s*y, z + s*.009), (.011, length, .012), "fabric",
                  rot=(s*tilt + 5, 0, s*yaw), n=10)


def _boot(m, s, ax, ay, toe):
    # Offset each cross section along the turned foot, keeping the ankle fixed.
    yaw = -s * toe
    c, t = cos(radians(yaw)), sin(radians(yaw))

    def at(x, y, z):
        return ax + x*c - y*t, s*ay + x*t + y*c, z

    for x, width in ((-.174, .081), (-.143, .106), (-.111, .115),
                     (-.079, .113), (-.047, .098), (.018, .092), (.049, .082)):
        m.box(at(x, 0, .010), (.024, width, .020), "sole", rot=(0, 0, yaw))

    # Build along X so the forefoot can flare, narrow at the arch, then
    # widen again under the heel. The toe rolls upward clear of the floor.
    for material, profile in (
        ("sole", [(-.211, .047, .021, .010), (-.195, .039, .051, .021),
                  (-.158, .033, .067, .024), (-.105, .033, .072, .024),
                  (-.061, .033, .066, .023), (-.016, .041, .059, .020),
                  (.012, .033, .061, .024), (.052, .033, .060, .024),
                  (.073, .034, .047, .021), (.079, .038, .025, .016)]),
        ("leather", [(-.208, .061, .022, .012), (-.192, .067, .046, .029),
                     (-.159, .070, .062, .039), (-.118, .074, .068, .045),
                     (-.082, .082, .066, .053), (-.043, .095, .062, .069),
                     (-.007, .100, .060, .071), (.047, .090, .058, .061),
                     (.069, .080, .045, .053), (.076, .074, .031, .042)]),
        ("rubber", [(-.214, .056, .021, .012), (-.205, .063, .044, .024),
                    (-.184, .068, .056, .035), (-.154, .070, .066, .042),
                    (-.140, .070, .067, .044)]),
    ):
        m.loft([(*at(x, 0, z), ry, rz) for x, z, ry, rz in profile],
               material, axis="x", n=14)

    m.loft([(*at(.005, 0, .066), .069, .058), (*at(.003, 0, .121), .073, .061),
            (*at(0, 0, .160), .066, .059), (*at(0, 0, .210), .069, .063)],
           "leather", n=16)
    m.loft([(*at(0, 0, .177), .069, .062), (*at(0, 0, .190), .076, .067),
            (*at(0, 0, .208), .074, .067)], "rubber", n=16)
    m.ell(at(-.068, 0, .142), (.026, .041, .067), "rubber",
          rot=(0, 34, yaw), n=12)
    for side in (-1, 1):
        m.tube([at(x, side*y, z) for x, y, z in
                [(-.139, .062, .072), (-.090, .064, .065), (-.047, .057, .071),
                 (.005, .060, .084), (.051, .055, .115)]], .004, "rubber", n=6)
        lace = []
        for i, (x, z) in enumerate(((-.119, .114), (-.099, .126), (-.083, .141),
                                    (-.072, .159), (-.070, .178))):
            y = side * (-1 if i % 2 else 1) * .027
            lace.append(at(x, y, z))
            m.rod(at(x + .008, y, z - .009), at(x, y, z), .005, "gunmetal", n=7)
        m.tube(lace, .003, "black", n=6)
    m.tube([at(.065, -.012, .164), at(.078, -.012, .217),
            at(.078, .012, .217), at(.065, .012, .164)], .006, "canvas", n=7)


def _leg(m, variant, s, pose, foot=None):
    ax, ay, toe, kx = pose[:4]
    _boot(foot if foot is not None else m, s, ax, ay, toe)
    ky = .094 + (ay - .094) * .57
    cloth = ("canvas", "khaki", "canvas")[variant]

    def center(z):
        if z < .50:
            f = (.50 - z) / .32
            return kx + (ax - kx)*f, s*(ky + (ay - ky)*f)
        f = (z - .50) / .40
        return kx + (.009 - kx)*f, s*(ky + (.092 - ky)*f)

    # Blousing at the boot, calf belly, bent knee, quadriceps and seat.
    cut = [
        (.185, .000, .074, .066), (.202, .000, .078, .069),
        (.219, -.003, .086, .073), (.240, .004, .078, .070),
        (.262, .006, .082, .072), (.287, .010, .078, .072),
        (.334, .016, .081, .073), (.392, .012, .083, .075),
        (.423, .004, .078, .071), (.446, .000, .082, .076),
        (.468, -.006, .079, .073), (.492, -.008, .087, .075),
        (.516, -.008, .088, .076), (.542, -.003, .085, .074),
        (.560, .002, .089, .079), (.582, .004, .085, .077),
        (.613, .004, .091, .082), (.689, .000, .101, .089),
        (.766, .000, .110, .093), (.823, .009, .118, .098),
        (.880, .013, .120, .100), (.934, .015, .113, .092),
    ]
    m.loft([(center(z)[0] + dx, center(z)[1], z, rx, ry)
            for z, dx, rx, ry in cut], cloth, n=18)
    m.tube([(center(z)[0] + dx, center(z)[1] + s*ry, z)
            for z, dx, _, ry in cut[:17]], .0028, "leather", n=6)
    for z, dx, angle in ((.223, -.066, 14), (.246, -.067, -19),
                         (.447, -.071, 22), (.564, -.078, -16), (.602, -.077, -22)):
        x, y = center(z)
        m.ell((x + dx, y + .012*s, z), (.014, .055, .014), cloth,
              rot=(s*angle, 0, -s*10), n=10)

    # Shaped reinforcement with a flexible interruption below the kneecap.
    knee = "rubber" if variant == 0 else "leather"
    m.loft([(center(z)[0] - dx, center(z)[1], z, depth, width)
            for z, dx, depth, width in (
                (.437, .061, .016, .044), (.460, .065, .027, .061),
                (.481, .066, .030, .066), (.489, .067, .027, .066),
                (.510, .071, .034, .068), (.536, .067, .031, .065),
                (.565, .061, .024, .055), (.573, .060, .020, .041))],
           knee, n=14)
    if variant == 0:
        m.ell((kx - .094, s*ky, .510), (.016, .049, .048), "patch", n=12)
    if variant == 1:
        for z, color in ((.310, "trim"), (.329, "reflect")):
            m.loft([(center(h)[0] + .014, center(h)[1], h, .083, .075)
                    for h in (z, z + .016)], color, n=16)

    # A bellows pocket and overhanging flap follow the outer thigh.
    def pocket(z, offset, width, depth):
        x, y = center(z)
        return x - .010, y + s*offset, z, width, depth

    m.loft([pocket(.610, .078, .054, .014), pocket(.623, .085, .070, .024),
            pocket(.659, .086, .073, .030), pocket(.722, .089, .073, .026),
            pocket(.767, .090, .071, .022)], cloth, n=14)
    m.loft([pocket(.722, .102, .061, .019), pocket(.730, .102, .077, .022),
            pocket(.771, .091, .077, .022), pocket(.782, .087, .064, .017)],
           "patch", n=14)
    x, y = center(.725)
    m.box((x - .010, y + s*.121, .722), (.023, .008, .043), "leather",
          rot=(s*8, 0, 0))
    m.rod((x - .010, y + s*.121, .728), (x - .010, y + s*.128, .728),
          .006, "gunmetal", n=8)


def _glove(m, s, wrist, angle):
    wx, wy, wz = wrist
    c, t = cos(radians(angle)), sin(radians(angle))

    # The index edge rotates upward as the hand lifts. Positive depth is
    # on the back of the hand; fingertips flex inward toward the palm.
    def at(length, edge=0, depth=0):
        return wx - t*length - c*edge, wy + s*depth, wz - c*length + t*edge

    m.rod(at(-.038), at(.025), .040, "glove", r2=.036, n=14)
    m.ell(at(.053), (.050, .029, .071), "glove", rot=(0, angle, 0), n=16)
    m.ell(at(.050, .002, .021), (.039, .012, .046), "leather",
          rot=(0, angle, 0), n=12)
    m.ell(at(.055, .031, -.014), (.026, .023, .043), "glove",
          rot=(0, angle + 16, 0), n=12)
    m.tube([at(.043, .033, -.013), at(.071, .053, -.022),
            at(.095, .057, -.033), at(.108, .048, -.039)], .014, "glove", n=10)
    m.ell(at(.108, .048, -.039), (.013, .014, .014), "glove", n=8)

    for i, (edge, base, length) in enumerate((
        (.033, .096, .078), (.011, .099, .084),
        (-.011, .096, .077), (-.032, .087, .063),
    )):
        bend = .019 + .005*i + .006*t
        r = .010 if i == 3 else .0115
        m.ell(at(base - .010, edge, .019), (.010, .010, .016), "rubber",
              rot=(0, angle, 0), n=8)
        # Sections run from fingertip back to palm, increasing in X or Z.
        rings = []
        for f, curl, radius in ((1, 1, .48), (.94, .85, .86), (.75, .52, .93),
                                (.50, .16, 1), (.32, .04, .95), (-.19, 0, 1.09)):
            pos = at(base + f*length, edge*(1 - .09*f), .002 - bend*curl)
            rings.append((*pos, r*radius, r*radius))
        m.loft(rings, "glove", axis="x" if angle > 45 else "z", n=9)


def _sleeve(m, variant, s, pose, hand=None):
    (ex, ey, ez), (wx, wy, wz), angle = pose[4:]
    # Horizontal sections round over the deltoid and narrow at the elbow.
    upper = [
        (ex, ey, ez - .054, .047, .040),
        (ex, ey, ez - .031, .067, .063),
        (ex, ey, ez, .073, .067),
        (ex - .004, ey, ez + .025, .077, .068),
        (ex - .007, ey - .003, ez + .046, .070, .064),
        (ex - .009, ey - .004, ez + .063, .076, .069),
        (ex*.65, .244, 1.221, .077, .070),
        (ex*.43, .235, 1.277, .085, .076),
        (ex*.24, .224, 1.325, .088, .081),
        (.006, .214, 1.370, .091, .079),
        (.002, .205, 1.397, .084, .072),
        (.001, .192, 1.420, .065, .058),
        (.002, .172, 1.432, .047, .041),
        (.002, .154, 1.439, .022, .025),
    ]
    m.loft([(x, s*y, z, rx, ry) for x, y, z, rx, ry in upper], "fabric", n=18)
    m.ell((ex + .048, s*ey, ez + .015), (.036, .063, .086), "trim",
          rot=(0, -12, 0), n=14)
    for height, tilt in ((.020, 26), (.059, -18), (.095, 21)):
        m.ell((ex*.81 - .065, s*(ey + .009), ez + height), (.015, .050, .014),
              "fabric", rot=(s*tilt, -8, -s*18), n=10)

    # Bound sleeve badge, reflective inset and top seam rather than a
    # free-floating flat decal on the curved arm.
    m.loft([(x, s*(y + ry - .009), z, rx*.66, .016)
            for x, y, z, rx, ry in upper[6:10]], "trim", n=12)
    m.ell((ex*.38, s*.315, 1.298), (.043, .010, .054), "patch",
          rot=(s*9, -9, 0), n=14)
    for i in range((2, 1, 3)[variant]):
        m.box((ex*.38, s*(.324 - i*.002), 1.304 + i*.010), (.051, .004, .006),
              "reflect" if i == 0 else "trim", rot=(s*8, 0, 0))
    if variant == 1:
        m.loft([(ex*.67, s*.244, 1.214, .079, .072),
                (ex*.57, s*.241, 1.241, .083, .075)], "reflect", n=18)

    dx, dy, dz = ex - wx, ey - wy, ez - wz
    length = (dx*dx + dy*dy + dz*dz)**.5

    def along(f):
        return wx + f*dx, s*(wy + f*dy), wz + f*dz

    # Cut across the dominant axis of the forearm. Extend the section in
    # the plane of flexion so bent arms retain the same cloth thickness.
    axis = "x" if dx > dz else "z"
    stretch = length / max(dx, dz)
    profile = [
        (.055, .048), (.10, .052), (.16, .058), (.19, .055),
        (.24, .064), (.31, .060), (.40, .064), (.60, .071),
        (.72, .073), (.78, .070), (.84, .075), (.91, .068),
        (.99, .065), (1.08, .054),
    ]
    rings = []
    for f, radius in profile:
        radii = (radius*.96, radius*stretch) if axis == "x" else (radius*stretch, radius*.96)
        rings.append((*along(f), *radii))
    m.loft(rings, "fabric", axis=axis, n=16)
    seam = []
    for f, r in profile[2:-1]:
        x, y, z = along(f)
        seam.append((x, y + s*r*.955, z))
    m.tube(seam, .0026, "trim", n=6)
    m.rod(along(-.008), along(.155), .048, "trim", r2=.058, n=18)
    m.rod(along(.023), along(.098), .052, "rubber", r2=.056, n=18)
    x, y, z = along(.075)
    m.box((x, y + s*.054, z), (.052, .009, .020), "leather",
          rot=(0, angle, 0))
    _glove(hand if hand is not None else m, s, (wx, s*wy, wz), angle)


def build(m, variant, *, layers=None):
    """Add the collar-down uniform: 0 patrol, 1 worker, 2 scout."""
    if variant not in (0, 1, 2):
        raise ValueError("Expected uniform variant 0, 1 or 2")
    torso = layers["Torso"] if layers else m
    legs = layers["Legs"] if layers else m
    _coat(torso, variant)
    m.loft([(.006, 0, .786, .080, .109), (.019, 0, .817, .108, .158),
            (.018, 0, .866, .121, .183), (.010, 0, .900, .126, .181)],
           "khaki" if variant == 1 else "canvas", n=20)
    for side, pose in zip((-1, 1), _POSES[variant]):
        _leg(legs, variant, side, pose, layers["Footwear"] if layers else None)
        _sleeve(layers.get("Sleeves", torso) if layers else torso, variant, side, pose,
                layers["Hands"] if layers else None)

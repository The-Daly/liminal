"""Standing Service Halls uniforms. Local meters, -X forward, +Z up."""

from math import ceil, cos, dist, exp, radians, sin, tau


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


def _cloth(m, rings, color, side, variant, folds, frame=None, n=28):
    """Sweep a cut with shallow longitudinal flutes and localized compression.

    Folds are (station, azimuth from the front, bias, relief) in metres/degrees.
    Upright cuts use Z; sleeves use distance along the forearm from the cuff.
    """
    u, v = frame or ((1, 0, 0), (0, 1, 0))
    rows = [rings[0]]
    for a, b in zip(rings, rings[1:]):
        steps = max(1, ceil(dist(a[:3], b[:3]) / .009))
        for i in range(1, steps + 1):
            rows.append(tuple(x + (y-x)*i/steps for x, y in zip(a, b)))

    points, faces = [], []
    phase = side*.72 + variant*.94
    for i, row in enumerate(rows):
        h = dist(row[:3], rows[0][:3]) if frame else row[2]
        fade = min(1, i/3, (len(rows)-1-i)/3)
        for j in range(n):
            a = tau*j/n
            # Mirror the cut, but vary the gathering on opposite limbs.
            theta = side*(a - tau/2)
            dr = .0016*sin(5*theta + h*9 + phase) + .0011*sin(8*theta - 13*h)
            for station, angle, bias, depth in folds:
                if abs(h-station) > abs(bias)+.052:
                    continue
                arc = theta - radians(angle)
                d = h - station - bias*sin(arc) - .004*sin(phase+2*arc)
                # A long shoulder rolling into a shorter shadowed valley.
                dr += depth * ((1+cos(arc))*.5)**3 * (
                    exp(-(d/.013)**2) - .63*exp(-((d-.015)/.009)**2))
            du, dv = (row[3]+dr*fade)*cos(a), (row[4]+dr*fade)*sin(a)
            points.append(tuple(row[k]+u[k]*du+v[k]*dv for k in range(3)))
            if i:
                p, q = (i-1)*n+j, (i-1)*n+(j+1)%n
                faces.append((p, q, q+n, p+n))
    faces.extend((tuple(reversed(range(n))), tuple(range(len(points)-n, len(points)))))
    if hasattr(m, "_surface"):
        m._surface(color, points, faces)
    else:
        # The source-only model probe implements just the primitive API.
        m.loft(rings, color, n=n)
    return points[n//4 if side > 0 else 3*n//4::n]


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
    shell = [(x, y, z, rx, ry*(1-.065*exp(-((z-1.064)/.135)**2)))
             for x, y, z, rx, ry in shell]
    _cloth(m, shell, "fabric", 1, variant, (
        (.928, 34, -.041, .006), (.956, -39, .049, .006),
        (.997, 22, .047, .005), (1.040, -27, -.035, .006),
        (1.085, 45, -.043, .005), (1.115, -37, .029, .005),
        (1.022, 150, -.052, .006), (1.088, 212, .052, .006),
        (1.239, 66, -.064, .005), (1.268, -62, .071, .005),
        (1.339, 138, -.048, .004), (1.354, -129, .056, .004),
    ), n=40)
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
        (.185, .000, .066, .058), (.202, .000, .067, .060),
        (.219, -.003, .072, .063), (.240, .002, .063, .055),
        (.262, .006, .061, .054), (.287, .010, .062, .055),
        (.334, .017, .068, .059), (.372, .017, .071, .062),
        (.405, .012, .068, .060), (.434, .006, .064, .056),
        (.462, .001, .062, .055), (.492, -.004, .068, .059),
        (.516, -.006, .070, .060), (.542, -.004, .068, .059),
        (.560, -.002, .070, .062), (.582, .000, .072, .064),
        (.613, -.002, .078, .068), (.689, -.006, .088, .075),
        (.766, -.005, .095, .080), (.823, .005, .102, .086),
        (.880, .013, .110, .091), (.934, .015, .109, .089),
    ]
    rings = [(center(z)[0]+dx, center(z)[1], z, rx, ry) for z, dx, rx, ry in cut]
    seam = _cloth(m, rings, cloth, s, variant, (
        (.222, 28, .023, .008), (.240, 196, -.021, .007),
        (.251, -20, -.028, .006), (.280, 115, .035, .005),
        (.303, 16, .043, .004), (.399, 51, -.046, .004),
        (.438, 6, .024, .006), (.455, 180, -.020, .007),
        (.486, 150, .027, .006), (.519, 212, -.029, .007),
        (.554, 108, .035, .005), (.574, -35, .026, .007),
        (.601, 16, -.032, .006), (.666, -29, .057, .004),
        (.753, 171, -.047, .005), (.798, -44, -.054, .006),
    ))
    m.tube([p for p in seam if .207 < p[2] < .617], .002, "leather", n=6)

    # Shaped reinforcement with a flexible interruption below the kneecap.
    knee = "rubber" if variant == 0 else "leather"
    m.loft([(center(z)[0] - dx, center(z)[1], z, depth, width)
            for z, dx, depth, width in (
                (.437, .050, .013, .032), (.460, .056, .019, .047),
                (.481, .059, .020, .051), (.489, .060, .018, .051),
                (.510, .063, .023, .054), (.536, .061, .021, .052),
                (.565, .058, .017, .046), (.573, .055, .014, .034))],
           knee, n=20)
    if variant == 0:
        m.ell((kx - .080, s*ky, .510), (.009, .037, .036), "patch", n=16)
    if variant == 1:
        for z, color in ((.310, "trim"), (.329, "reflect")):
            m.loft([(center(h)[0] + .016, center(h)[1], h, .070, .062)
                    for h in (z, z + .016)], color, n=24)

    # A bellows pocket and overhanging flap follow the outer thigh.
    def pocket(z, offset, width, depth):
        x, y = center(z)
        return x - .010, y + s*offset, z, width, depth

    m.loft([pocket(.610, .060, .044, .010), pocket(.623, .064, .059, .017),
            pocket(.659, .068, .062, .018), pocket(.722, .072, .063, .017),
            pocket(.767, .073, .059, .013)], cloth, n=18)
    m.loft([pocket(.722, .082, .051, .010), pocket(.730, .080, .064, .013),
            pocket(.771, .076, .064, .012), pocket(.782, .073, .053, .009)],
           "patch", n=18)
    x, y = center(.725)
    m.box((x - .010, y + s*.091, .722), (.018, .006, .038), "leather",
          bevel=.002, rot=(s*5, 0, 0))
    m.rod((x - .010, y + s*.091, .728), (x - .010, y + s*.096, .728),
          .005, "gunmetal", n=8)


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
        (ex, ey, ez - .047, .030, .028),
        (ex, ey, ez - .031, .048, .043),
        (ex, ey, ez, .056, .048),
        (ex - .004, ey, ez + .025, .055, .047),
        (ex - .007, ey - .003, ez + .046, .052, .045),
        (ex - .009, ey - .004, ez + .063, .055, .047),
        (ex*.65, .244, 1.221, .062, .052),
        (ex*.43, .235, 1.277, .065, .054),
        (ex*.24, .224, 1.325, .071, .059),
        (.006, .210, 1.370, .076, .065),
        (.002, .200, 1.397, .070, .059),
        (.001, .186, 1.420, .054, .048),
        (.002, .172, 1.432, .039, .035),
        (.002, .154, 1.439, .022, .025),
    ]
    _cloth(m, [(x, s*y, z, rx, ry) for x, y, z, rx, ry in upper], "fabric", s,
           variant, ((ez+.012, 64, .018, .006), (ez+.032, -20, -.022, .007),
                     (ez+.061, 19, .028, .007), (ez+.079, 168, -.023, .005),
                     (ez+.103, -15, -.039, .005), (1.275, 175, .045, .004),
                     (1.323, 2, -.042, .004), (1.358, -49, -.046, .005)))
    m.ell((ex + .041, s*ey, ez + .015), (.021, .043, .067), "trim",
          rot=(0, -12, 0), n=18)

    # Bound sleeve badge, reflective inset and top seam rather than a
    # free-floating flat decal on the curved arm.
    m.loft([(x, s*(y + ry - .007), z, rx*.64, .012)
            for x, y, z, rx, ry in upper[6:10]], "trim", n=16)
    m.ell((ex*.38, s*.293, 1.298), (.034, .007, .045), "patch",
          rot=(s*8, -9, 0), n=16)
    for i in range((2, 1, 3)[variant]):
        m.box((ex*.38, s*(.299 - i*.002), 1.304 + i*.009), (.039, .003, .005),
              "reflect" if i == 0 else "trim", rot=(s*8, 0, 0))
    if variant == 1:
        m.loft([(ex*.67, s*.244, 1.214, .064, .055),
                (ex*.57, s*.241, 1.241, .066, .056)], "reflect", n=24)

    dx, dy, dz = ex - wx, ey - wy, ez - wz
    length = (dx*dx + dy*dy + dz*dz)**.5

    def along(f):
        return wx + f*dx, s*(wy + f*dy), wz + f*dz

    # True cross-sections perpendicular to each bent forearm keep the cuff
    # concentric with the glove even on the scout's nearly horizontal arm.
    span = (dx*dx + dz*dz)**.5
    frame = ((dz/span, 0, -dx/span),
             (-s*dy*dx/(span*length), span/length, -s*dy*dz/(span*length)))
    profile = [
        (.055, .040, .037), (.11, .043, .039), (.16, .045, .041),
        (.22, .047, .042), (.30, .045, .040), (.43, .048, .042),
        (.56, .052, .046), (.68, .055, .049), (.78, .056, .050),
        (.87, .052, .048), (.96, .050, .046), (1.03, .048, .043),
        (1.10, .038, .035),
    ]
    rings = [(*along(f), rx, ry) for f, rx, ry in profile]
    seam = _cloth(m, rings, "fabric", s, variant, (
        (.035, 12, -.021, .006), (.047, 191, .024, .006),
        (.067, 70, .031, .005), (.104, -12, -.036, .004),
        (.144, 168, -.046, .004), (length*.70, 34, .027, .005),
        (length*.82, -10, -.021, .006), (length*.88, 114, -.020, .004),
    ), frame=frame)
    m.tube(seam[3:-3], .0019, "trim", n=6)
    m.rod(along(-.008), along(.155), .041, "trim", r2=.047, n=22)
    m.rod(along(.023), along(.098), .044, "rubber", r2=.046, n=22)
    x, y, z = along(.075)
    m.box((x, y + s*.044, z), (.040, .007, .017), "leather",
          bevel=.002, rot=(0, angle, 0))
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

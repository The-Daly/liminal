"""Right station glove, field watch and jacket in camera-local metres."""

from math import cos, dist, pi, radians, sin


def build(m, *, support=False, closed=False):
    curled = support or closed
    # On an X loft, zero degrees faces the camera side of the hand (-Y).
    def surface(ring, angle, lift=0):
        x, y, z, ry, rz = ring
        a = radians(angle)
        return x, y - (ry + lift) * cos(a), z + (rz + lift) * sin(a)

    def seam(rings, angles, radius, color, stitch=False):
        path = [surface(r, a) for r, a in zip(rings, angles)]
        m.tube(path, radius, color, n=8)
        if stitch:
            for p, q in zip(path, path[1:]):
                count = max(1, round(dist(p, q) / .0045))
                for i in range(count):
                    ends = [
                        tuple(a + (b - a) * (i + t) / count for a, b in zip(p, q))
                        for t in (.19, .81)
                    ]
                    m.rod(*ends, radius * 1.13, "khaki", n=6)

    def fold(r1, r2, start, end, radius, color):
        # Bow each pleat along the length of the cloth as it wraps the limb.
        path = []
        for i in range(17):
            t = i / 16
            u = .12 + .76 * sin(pi * t)
            section = tuple(a + (b - a) * u for a, b in zip(r1, r2))
            path.append(surface(section, start + (end - start) * t, -.25 * radius))
        m.tube(path, radius, color, n=8)

    sleeve = [
        (.132, .226, -.244, .071, .068),
        (.162, .217, -.219, .073, .067),
        (.184, .208, -.202, .067, .064),
        (.193, .205, -.194, .072, .070),
        (.201, .202, -.190, .070, .071),
        (.208, .199, -.186, .063, .064),
        (.213, .197, -.185, .061, .060),
        (.221, .194, -.183, .066, .065),
        (.228, .191, -.182, .067, .066),
        (.235, .189, -.181, .063, .062),
        (.239, .187, -.180, .058, .055),
        (.245, .184, -.179, .052, .049),
    ]
    # Continue the same loft past the elbow crop for extended reload poses.
    forearm = [
        (-.093, .292, -.365, .079, .073),
        (-.024, .274, -.331, .077, .074),
        (.047, .254, -.298, .074, .071),
        (.072, .248, -.282, .078, .072),
        (.094, .239, -.271, .071, .067),
        (.114, .231, -.259, .074, .070),
    ]
    m.loft(forearm+sleeve, "fabric", axis="x", n=36)
    fold(forearm[2], forearm[3], 15, 128, .0028, "fabric")
    fold(forearm[4], forearm[5], 57, 152, .0018, "trim")
    for i, start, end, width, color in (
        (2, 42, 147, .0033, "fabric"),
        (4, 21, 107, .0024, "trim"),
        (5, 50, 158, .0013, "black"),
        (6, 18, 97, .0030, "fabric"),
        (7, 64, 170, .0020, "fabric"),
        (9, 12, 132, .0018, "trim"),
    ):
        fold(sleeve[i], sleeve[i + 1], start, end, width, color)
    seam(sleeve[1:], [39, 42, 46, 45, 48, 49, 47, 49, 51, 51, 52], .0016, "trim")
    seam(sleeve[1:], [44, 47, 51, 50, 53, 54, 52, 54, 56, 56, 57], .00065, "canvas", True)

    # The heel broadens below the thumb web; the palm shifts to the far
    # side of the grip before the fingers fold back towards the camera.
    palm = [
        (.229, .191, -.182, .046, .044),
        (.248, .184, -.179, .050, .047),
        (.265, .177, -.176, .049, .046),
        (.281, .171, -.174, .047, .045),
        (.289, .167, -.174, .046, .045),
        (.298, .163, -.174, .048, .048),
        (.305, .159, -.175, .051, .052),
        (.317, .157, -.176, .052, .056),
        (.329, .159, -.177, .049, .060),
        (.340, .166, -.177, .042, .061),
        (.355, .179, -.178, .032, .061),
        (.370, .185, -.180, .028, .059),
        (.385, .186, -.180, .025, .055),
        (.398, .184, -.178, .021, .049),
        (.408, .177, -.173, .013, .035),
        (.413, .173, -.169, .006, .020),
    ]
    m.loft(palm, "glove", axis="x", n=36)
    m.ell((.317, .150, -.204), (.033, .045, .032), "leather", rot=(8, 17, -9))
    seam(palm[4:12], [95, 99, 103, 107, 113, 124, 138, 147], .0012, "rubber")
    for i, a, b in ((4, 26, 133), (5, 52, 117), (6, 66, 102)):
        fold(palm[i], palm[i + 1], a, b, .0014, "glove")

    # Long index on the outside of the prop. Unequal joint spacing and
    # narrower tips keep the silhouette from reading as parallel tubes.
    index = [
        (.330, .180, -.148, .021, .021),
        (.352, .189, -.143, .024, .021),
        (.369, .194, -.139, .022, .020),
        (.383, .195, -.138, .019, .018),
        (.401, .193, -.137, .016, .015),
        (.418, .190, -.136, .017, .016),
        (.429, .188, -.136, .016, .015),
        (.442, .184, -.137, .014, .014),
        (.453, .181, -.138, .014, .014),
        (.466, .178, -.140, .013, .013),
        (.475, .177, -.141, .011, .011),
        (.481, .176, -.142, .006, .007),
        (.483, .176, -.142, .002, .003),
    ]
    if curled:
        # End at the knuckle. The curled index below wraps towards the thumb
        # rather than extending beyond the magazine like the firing hand.
        index = index[:5] + [(.412, .185, -.138, .012, .012),
                             (.419, .181, -.140, .006, .006)]
    m.loft(index, "glove", axis="x")
    seam(index[1:-1], [113, 115, 118, 120, 121, 120, 117, 114, 110, 105, 99], .00085, "leather")
    for i in ((3, 4) if curled else (4, 5, 7, 8)):
        fold(index[i], index[i + 1], 68, 188, .00105, "rubber")

    # Middle, ring and little finger. Each turns around the front on a
    # Y loft, then ends in a separate tapered leather fingertip on -Y.
    fingers = [
        (.372, .417, -.181, .0145, .006),
        (.368, .410, -.207, .0138, .004),
        (.366, .398, -.230, .0118, .003),
    ]
    if curled:
        fingers.insert(0, (.390, .428, -.150, .014, .002))
    for root, front, z, r, drop in fingers:
        arc = [
            (front - .020, .092, z + drop, r * .48, r * .59),
            (front - .012, .097, z + drop, r * .89, r * .85),
            (front - .005, .105, z + drop * .8, r, r),
            (front, .117, z - .005, r * 1.07, r * 1.03),
            (front + .002, .131, z - .013, r, r * .95),
            (front + .002, .149, z - .014, r, r * .94),
            (front, .165, z - .008, r * 1.04, r),
            (front - .006, .182, z + .003, r * 1.18, r * 1.05),
            (front - .016, .195, z + .008, r * 1.26, r * 1.13),
            (front - .026, .203, z + .011, r * 1.13, r),
            (front - .033, .208, z + .012, r * .64, r * .67),
        ]
        m.loft(arc, "glove", axis="y")
        m.ell((front - .035, .198, z + .012), (.025, r * 1.17, r * 1.19),
              "glove", rot=(0, 13, 9))
        m.ell((front - .038, .208, z + .013), (.021, r * .72, r),
              "rubber", rot=(0, 14, 7))
        m.tube([(x + rx * .76, y, h + rz * .64) for x, y, h, rx, rz in arc[1:-1]],
               .00085, "leather", n=8)
        if curled:
            # Thin flex pleats break up the smooth silhouette at each bend.
            for i in (3, 6):
                x, y, h, rx, rz = arc[i]
                path = [(x + rx*.99*cos(a), y + .0015*sin(2*a), h + rz*.99*sin(a))
                        for a in (radians(t) for t in range(-60, 76, 15))]
                m.tube(path, .00072, "rubber", n=6)

        last = front - .004
        tip = []
        for t, y, dz, width, height in (
            (0, .107, -.002, .22, .26), (.05, .106, -.001, .51, .57),
            (.14, .105, 0, .77, .81), (.27, .104, .001, .91, .94),
            (.44, .103, .001, .94, .95), (.56, .103, 0, .88, .88),
            (.68, .104, 0, 1.02, 1.00), (.82, .106, -.001, 1.04, 1.03),
            (.94, .110, -.002, .95, .95), (1, .114, -.003, .68, .75),
        ):
            tip.append((root + t * (last - root), y, z + drop + dz, r * width, r * height))
        m.loft(tip, "leather", axis="x")
        m.ell(((root + last) * .5, .095, z + drop + .002),
              ((last - root) * .39, r * .56, r * .79), "glove", rot=(-10, 6, 3))
        seam(tip[1:-1], [33, 45, 53, 55, 54, 50, 46, 38], .0008, "rubber")
        for i in (5, 6):
            fold(tip[i], tip[i + 1], -43, 41, .00095, "rubber")

    # Arched thumb crossing the near fingertips, with a stitched saddle,
    # a scuff cap and raised flex ribs on either side of the joint.
    thumb = [
        (.277, .158, -.174, .018, .021),
        (.286, .150, -.172, .031, .031),
        (.296, .139, -.169, .036, .037),
        (.307, .129, -.165, .036, .039),
        (.319, .120, -.161, .033, .037),
        (.331, .112, -.156, .028, .032),
        (.342, .106, -.153, .024, .027),
        (.350, .103, -.151, .022, .024),
        (.360, .101, -.149, .020, .021),
        (.369, .100, -.147, .021, .021),
        (.377, .100, -.146, .020, .019),
        (.383, .100, -.145, .018, .017),
        (.389, .100, -.144, .017, .016),
        (.398, .101, -.143, .017, .016),
        (.407, .102, -.143, .016, .015),
        (.414, .103, -.143, .013, .012),
        (.419, .104, -.143, .008, .008),
        (.421, .104, -.143, .003, .003),
    ]
    m.loft(thumb, "glove", axis="x", n=32)
    saddle = []
    for i, scale in enumerate((.20, .39, .48, .50, .50, .47, .42, .37, .18), 2):
        x, y, z, ry, rz = thumb[i]
        saddle.append((x, y - .52 * ry, z + .41 * rz, ry * scale, rz * scale))
    m.loft(saddle, "leather", axis="x")
    seam(thumb[2:16], [-16, -22, -26, -31, -36, -37, -39, -41, -39, -37, -33,
                       -28, -20, -9], .00135, "rubber")
    seam(thumb[2:16], [-10, -16, -20, -25, -30, -31, -33, -35, -33, -31, -27,
                       -22, -14, -3], .00068, "canvas", True)
    seam(thumb[2:15], [84, 82, 79, 80, 81, 85, 94, 97, 96, 94, 91, 85, 77],
         .00095, "leather")
    for i, a, b in ((3, -12, 47), (4, 20, 86), (5, 35, 82)):
        fold(saddle[i], saddle[i + 1], a, b, .0011, "glove")
    for i, width in ((9, .0017), (10, .0014), (11, .0012), (12, .0011)):
        fold(thumb[i], thumb[i + 1], -17, 83, width, "rubber")
    m.ell((.403, .094, -.136), (.0155, .0105, .0095), "leather", rot=(-25, 5, 7))
    fold(thumb[14], thumb[15], 19, 102, .0009, "glove")

    # Ribbed jacket hem and dark woven watchband.
    cuff = [
        (.231, .190, -.181, .057, .056),
        (.237, .188, -.180, .062, .060),
        (.241, .187, -.179, .061, .059),
        (.245, .185, -.179, .057, .054),
        (.254, .182, -.178, .053, .051),
    ]
    m.loft(cuff, "trim", axis="x", n=36)
    for i in (1, 2, 3):
        fold(cuff[i], cuff[i + 1], -34, 226, .00125, "fabric")
    band = [
        (.244, .185, -.179, .054, .051),
        (.248, .184, -.178, .057, .054),
        (.252, .182, -.178, .057, .054),
        (.265, .177, -.176, .055, .052),
        (.278, .172, -.175, .053, .051),
        (.283, .170, -.174, .053, .050),
        (.286, .169, -.174, .049, .047),
    ]
    if support:
        # The mirrored hand has a canvas closure, not a second mirrored watch.
        m.loft(band, "canvas", axis="x", n=36)
        for i in (1, 4):
            fold(band[i], band[i+1], -55, 244, .0013, "leather")
        for angle in (48, 76):
            seam(band[1:6], [angle]*5, .00075, "trim", True)
        return
    m.loft(band, "rubber", axis="x", n=40)
    for i in (1, 4):
        fold(band[i], band[i + 1], -34, 222, .0011, "leather")
    for i in range(7):
        a = 99 + 8 * i
        seam(band[1:6], [a, a, a + 1, a + 1, a], .0008, "glove")

    # Local dial frame: twelve along the forearm, three around the wrist.
    pitch, roll = radians(22), radians(25)
    noon = (cos(pitch), -sin(pitch) * sin(roll), sin(pitch) * cos(roll))
    three = (0, cos(roll), sin(roll))
    normal = (-sin(pitch), -cos(pitch) * sin(roll), cos(pitch) * cos(roll))
    origin = (.265, .154, -.130)

    def dial(angle, radius, height):
        a = radians(angle)
        return tuple(c + radius * (cos(a) * u + sin(a) * v) + height * w
                     for c, u, v, w in zip(origin, noon, three, normal))

    for bottom, top, r, r2, color in (
        (-.009, .001, .022, .024, "rubber"),
        (.001, .005, .024, .0235, "gunmetal"),
        (.005, .006, .0235, .022, "steel"),
        (.006, .007, .022, .021, "black"),
        (.007, .0076, .0195, .019, "gunmetal"),
        (.0076, .008, .0175, .0175, "black"),
    ):
        m.rod(dial(0, 0, bottom), dial(0, 0, top), r, color, r2=r2, n=48)
    m.tube([dial(a, .0184, .008) for a in range(0, 361, 6)], .001, "gunmetal", n=8)
    m.rod(dial(90, .021, .002), dial(90, .027, .002), .0032, "gunmetal")
    m.rod(dial(90, .026, .002), dial(90, .0275, .002), .0033, "steel")
    for a in range(0, 360, 30):
        major = a % 90 == 0
        m.rod(dial(a, .012 if major else .014, .0081), dial(a, .016, .0081),
              .00088 if major else .00053, "mint" if major else "white", n=8)
        m.rod(dial(a, .0204, .0069), dial(a, .022, .0066), .00048, "steel", n=6)
    for a, length, width, color in ((304, .009, .0010, "white"),
                                     (53, .013, .00075, "white"),
                                     (161, .015, .00043, "amber")):
        m.rod(dial(a, -.002, .0087), dial(a, length, .0087), width, color, r2=width * .55, n=8)
    m.rod(dial(0, 0, .008), dial(0, 0, .010), .00155, "brass", n=12)

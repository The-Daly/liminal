"""Optional Service Halls shadows. Floor pivot, +X forward, dimensions in metres."""
from math import cos, pi, sin, tau

from expedition_mesh import Model, Vector, bpy


def _strand(m, sections, color="black", n=12, across=(0, 1, 0)):
    """Tapered, flattened sweeps; carry the cross section through changes of direction."""
    points = [Vector(s[:3]) for s in sections]
    a = Vector(across)
    rings = []
    for i, (*_, width, depth) in enumerate(sections):
        tangent = (points[min(i+1, len(points)-1)] - points[max(0, i-1)]).normalized()
        a = (a - tangent*a.dot(tangent)).normalized()
        rings.append((points[i], a*width, tangent.cross(a)*depth))
    m._sweep(rings, n, color)


def _veil(m):
    # Twist the ridges out of phase so grazing light breaks up the opaque silhouette.
    points, faces = [], []
    n, rows = 64, 43
    for i in range(rows):
        t = i/(rows-1)
        z = 2*t
        swell = (.092 + .16*t + .16*t**5) * (1-.985*t**15)**.55
        x = -.081 + .064*sin(8*t+.6)
        y = .065*sin(10*t)*(1-t)
        for j in range(n):
            a = tau*j/n
            curl = a + .48*sin(t*6+a) + .28*sin(t*11-a)
            radius = swell*(1+.165*sin(5*curl+3*t)+.068*cos(11*a-9*t))
            points.append((x+.69*radius*cos(a), y+radius*sin(a), z))
            if i:
                k, h = i*n+j, i*n+(j+1)%n
                faces.append((k-n, h-n, h, k))
    faces.extend((tuple(reversed(range(n))), tuple(range(len(points)-n, len(points)))))
    m._surface("black", points, faces)

    # Scalloped wisps open slivers of negative space around a single dark core.
    for j in range(13):
        a = tau*j/13
        wisp = []
        bottom = .025 + .32*(1+sin(4*a+.28)) + .19*(1+cos(3*a))
        for k in range(23):
            t = k/22
            z = bottom + (1.88-bottom)*t
            turn = a+.39*sin(7*t+2*a)+.5*(1-t)
            spread = .13+.23*sin(pi*t)+.105*sin(8*t+a)*(1-t)
            w = .002 + (.068+.017*sin(3*a))*sin(pi*t**1.55)**2 + .044*t
            wisp.append((-.083+.64*spread*cos(turn), spread*sin(turn), z, w, .45*w))
        _strand(m, wisp, "sole" if j%4 == 0 else "black", 12, (-sin(a), cos(a), 0))


def _eye(m, side):
    # Arched apertures with uneven lids, a fine interruption and a pin of reflected light.
    for socket in (True, False):
        rings = []
        for j in range(17):
            u = (j-8)/8
            y = side*.096 + u*(.078 if socket else .058)
            z = 1.636 + side*.009 + .013*side*u + .011*(1-u*u)
            x = (.188 if socket else .218) - .035*side*u - .013*u*u
            size = (.002 + (1-u*u)**.72*(.043 if socket else .023))
            rings.append((x, y, z, size*(.89 if socket else .53), size))
        m.loft(rings, "black" if socket else "mint", axis="y", n=16)
    x, y, z = .232, .09*side, 1.646+.009*side
    m.ell((x, y, z), (.005, .006, .017), "black", rot=(side*9, 0, 0), n=16)
    m.ell((x+.005, y-.002, z+.008), (.002, .0025, .003), "mint", n=10)


def _grin(m):
    # Two offset dental arcs. Vary the crown width, tilt and contact line separately.
    for row, count in ((1, 19), (-1, 18)):
        for j in range(count):
            u = (2*j+1)/count-1
            y = .215*u
            x = .234-.073*u*u
            z = 1.439+.103*u*u+.009*u+.003*sin(13*u)
            height = (.035+.009*cos(j*2.7+row))*(1-.63*u*u)
            width = .193/count*(1+.08*sin(3.1*j+row))
            slope = .96*u+.04
            rings = []
            for t, fraction in ((0, .36), (.13, .75), (.42, 1), (.82, .94), (1, .51)):
                # Bend the root back into the shadow, leaving dark gaps between tips.
                dz = row*(.003+t*height)
                rings.append((x+.004-.018*t*t-.021*t**12, y-.52*slope*dz, z+dz,
                              .012*fraction, width*fraction))
            m.loft(rings[::row], "mint", n=12)


def smiler(m):
    _veil(m)
    m.ell((.035, 0, 1.536), (.198, .275, .282), "black", n=36)
    for side in (-1, 1):
        _strand(m, [
            (-.024, side*.04, 1.91, .055, .041),
            (.049, side*.148, 1.842, .082, .047),
            (.072, side*.239, 1.713, .078, .058),
            (.055, side*.279, 1.555, .051, .049),
            (.079, side*.245, 1.411, .034, .041),
            (.072, side*.154, 1.275, .023, .015),
            (.01, side*.123, 1.125, .003, .002),
        ], "sole", 18, (1, 0, 0))
        _eye(m, side)
    _grin(m)


def _leg(m, s):
    heel = -.036-.118*s
    knee = .108-.092*s
    m.loft([
        (heel, s*.176, .039, .042, .038),
        (heel, s*.176, .102, .037, .032),
        (heel-.009, s*.171, .178, .032, .029),
        (heel-.012, s*.17, .235, .034, .032),
        (heel+.006, s*.163, .332, .047, .039),
        (heel+.042, s*.161, .428, .052, .047),
        (knee-.05, s*.17, .519, .046, .043),
        (knee-.016, s*.173, .581, .041, .039),
        (knee, s*.171, .614, .052, .046),
        (knee+.001, s*.166, .642, .055, .047),
        (knee-.009, s*.162, .673, .049, .044),
        (knee-.029, s*.153, .716, .053, .046),
        (.035-.065*s, s*.14, .806, .064, .054),
        (-.021-.042*s, s*.115, .914, .069, .064),
        (-.055-.029*s, s*.094, 1.027, .078, .071),
        (-.063-.021*s, s*.078, 1.093, .082, .067),
        (-.073, s*.063, 1.154, .07, .053),
    ], "black", n=24)
    _strand(m, [
        (heel+.029, s*.177, .161, .005, .006),
        (heel+.038, s*.173, .272, .011, .008),
        (heel+.083, s*.176, .429, .014, .01),
        (knee+.021, s*.18, .577, .012, .009),
        (knee+.046, s*.174, .622, .032, .012),
        (knee+.042, s*.166, .65, .025, .009),
        (knee+.015, s*.164, .686, .004, .005),
    ], "sole")
    m.loft([(heel+.051, s*.185, 0, .097, .042),
            (heel+.055, s*.185, .008, .108, .05),
            (heel+.049, s*.185, .035, .105, .054),
            (heel+.026, s*.18, .061, .083, .046),
            (heel+.003, s*.175, .093, .05, .037),
            (heel, s*.176, .12, .03, .029)], "sole", n=20)
    for j in range(4):
        y = s*(.186+.022*(j-1.5))
        length = .222-.014*j
        _strand(m, [(heel+.09, y, .031, .016, .022),
                    (heel+.142, y, .026, .014, .018),
                    (heel+length-.02, y+.005*s, .018, .011, .014),
                    (heel+length, y+.008*s, .011, .009, .01),
                    (heel+length+.01, y+.009*s, .009, .003, .004)], "black")


def _hand(m, s, y, z):
    # Both palms press the same +X plane. One hand searches high, the other low.
    def p(x, spread, reach, width, thick):
        return (x, y+s*spread, z+s*reach, width, thick)

    _strand(m, [p(.663, -.006, -.023, .031, .026),
                p(.71, 0, .018, .036, .028),
                p(.739, .006, .061, .053, .027),
                p(.757, .009, .111, .07, .024),
                p(.765, .012, .145, .069, .023),
                p(.769, .011, .172, .05, .015)], "sole", 20)
    for i, length in enumerate((.208, .235, .212, .159)):
        root = (i-1.5)*.033+.011
        fan = (i-1.23)*.043
        sections = []
        for t, x, r in ((0, .762, .017), (.12, .772, .016), (.33, .757, .011),
                        (.45, .754, .013), (.52, .761, .012), (.71, .78, .009),
                        (.79, .783, .011), (.92, .789, .011), (1, .793, .005)):
            sections.append(p(x, root+fan*t+.007*sin(t*tau+i), .135+t*length, r, r*.86))
        _strand(m, sections, "black", 12, (1, 0, 0))
        _strand(m, [p(.693, root*.21, .042, .002, .002),
                    p(.719, root*.64, .087, .006, .005),
                    p(.741, root, .138, .007, .005),
                    p(.762, root+.007*sin(i), .164, .003, .003)], "rubber", 8)
    _strand(m, [p(.738, -.028, .076, .023, .024),
                p(.755, -.077, .108, .02, .018),
                p(.756, -.114, .139, .013, .012),
                p(.776, -.138, .168, .014, .012),
                p(.791, -.143, .207, .009, .009),
                p(.794, -.14, .217, .005, .005)], "black")


def _arm(m, s):
    y, z = (.596, 1.649) if s > 0 else (-.39, 1.007)
    elbow = Vector((.157, .53, 1.151) if s > 0 else (-.068, -.642, 1.214))
    shoulder = Vector((.005, .225*s, 1.741+.04*s))
    wrist = Vector((.699, y, z))
    upper = elbow-shoulder
    fore = wrist-elbow
    path = []
    for t, radius in ((-.11, .063), (.01, .096), (.105, .094), (.21, .074),
                      (.38, .064), (.53, .065), (.74, .047), (.87, .038)):
        pt = shoulder + upper*t
        pt.x -= .045*sin(pi*t)
        path.append((*pt, radius, radius*.87))
    path.append((*(elbow-.037*upper.normalized()+.03*fore.normalized()), .054, .051))
    for t, radius in ((.10, .046), (.18, .055), (.27, .056), (.45, .043),
                      (.60, .035), (.78, .031), (.91, .028), (1, .033)):
        pt = elbow + fore*t
        pt.z -= s*.065*sin(pi*t)
        path.append((*pt, radius, radius*.83))
    _strand(m, path, "black", 24, (0, 0, 1))
    for i in (-1, 1):
        cord = []
        for x0, y0, z0, r, _ in path[9:]:
            w = .22*r
            cord.append((x0, y0+i*.65*r, z0+.53*r, w, w*.68))
        _strand(m, cord, "sole", 10)
    _hand(m, s, y, z)


def duller(m):
    # The trunk leans away from the reaching hands; the head leans back in.
    m.loft([(-.065, 0, .988, .053, .065), (-.083, 0, 1.046, .09, .128),
            (-.091, 0, 1.11, .117, .156), (-.106, 0, 1.162, .103, .142),
            (-.111, .009, 1.229, .079, .101), (-.117, .013, 1.318, .072, .084),
            (-.111, .018, 1.406, .083, .096), (-.096, .017, 1.493, .105, .125),
            (-.075, .014, 1.565, .131, .16), (-.05, .007, 1.641, .137, .183),
            (-.027, 0, 1.71, .134, .229), (-.011, 0, 1.774, .126, .225),
            (.001, .016, 1.824, .109, .174), (.022, .024, 1.856, .09, .113),
            (.064, .03, 1.889, .082, .072), (.118, .038, 1.959, .072, .06),
            (.147, .04, 2.011, .038, .042)], "black", n=36)
    for s in (-1, 1):
        _leg(m, s)
        _arm(m, s)
        # Tension folds travel from the collar into the shoulder and up behind the ear.
        for i in range(3):
            _strand(m, [
                (.057, s*.034, 1.62+.021*i, .003, .002),
                (.101-.008*i, s*.069, 1.742+.019*i, .011, .008),
                (.077-.023*i, s*.15, 1.763+.015*i+.025*s, .014, .011),
                (.014-.018*i, s*.223, 1.799+.039*s, .015, .012),
                (-.042-.014*i, s*.153, 1.812+.01*i, .013, .009),
                (-.023, s*.071, 1.855, .012, .009),
                (.101, .038+s*.065, 1.974+.014*i, .005, .004),
            ], "sole", 12, (0, 0, 1))
        for i in range(4):
            z = 1.67-.048*i
            _strand(m, [
                (.07-.021*i, s*.028, z, .004, .003),
                (.08-.017*i, .012+s*(.097-.007*i), z+.029, .012, .01),
                (-.001-.022*i, .014+s*(.185-.011*i), z+.036, .014, .008),
                (-.101-.017*i, s*(.17-.014*i), z+.012, .01, .009),
                (-.162-.011*i, s*.076, z-.029, .004, .003),
            ], "sole", 10, (0, 0, 1))
    # A smooth, featureless oval pinched into a single oblique fold, never a lit eye.
    m.loft([(.23, .015, 1.838, .025, .026), (.236, .018, 1.863, .053, .056),
            (.229, .023, 1.901, .073, .075), (.215, .029, 1.958, .107, .091),
            (.196, .035, 2.013, .129, .105), (.181, .042, 2.063, .126, .106),
            (.165, .049, 2.107, .102, .091), (.158, .051, 2.134, .067, .061),
            (.154, .052, 2.147, .038, .033), (.154, .052, 2.15, .015, .014)],
           "rubber", n=36)
    for s in (-1, 1):
        _strand(m, [(.266, .014+s*.01, 1.857, .004, .002),
                    (.302, .002+s*.013, 1.913, .011, .005),
                    (.321, .016+s*.015, 1.967, .012, .005),
                    (.323, .043+s*.013, 2.019, .008, .004),
                    (.301, .07+s*.009, 2.066, .003, .002)], "sole", 10)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build in (("SM_LD_Smiler", smiler), ("SM_LD_Duller", duller)):
        model = Model()
        build(model)
        model.export(name)

"""Optional Service Halls shadows. Floor pivot, +X forward, dimensions in metres."""
from math import cos, pi, sin, sqrt, tau

from expedition_mesh import Model, Vector, bpy


def _strand(m, sections, color, n=12, across=(0, 1, 0)):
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
    n, rows = 48, 36
    for i in range(rows):
        t = i/(rows-1)
        z = 2*t
        swell = (.003 + .042*t + .57*t**5) * (1-.998*t**11)**.75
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
    m._surface("shroud", points, faces)

    # Strips tear away from the face and fray to individual filaments at the floor.
    for j in range(32):
        a = tau*j/32
        wisp = []
        bottom = .035+.69*(1+sin(17.3*j))+.08*cos(5*a)**2
        for k in range(17):
            t = k/16
            z = bottom + (1.77+.085*sin(a*7)-bottom)*t
            turn = a+.28*sin(8*t+a)+.52*(1-t)
            spread = .075+.26*sin(pi*t*.9)+.052*sin(12*t+3*a)*(1-t)
            w = .0007 + (.008 if j%3 else .041)*t**1.8*(1+.43*sin(13*t+4*a))
            wisp.append((-.087+.53*spread*cos(turn), spread*sin(turn), z, w, .42*w))
        _strand(m, wisp, "strand" if j%3 else "shroud", 7, (-sin(a), cos(a), 0))


def _surface_x(y, z):
    # Fit each arch to the curved void so the outer teeth still read in profile.
    return .035+.198*sqrt(1-(y/.326)**2-((z-1.536)/.282)**2)


def _eye(m, side):
    rings = []
    for j in range(23):
        u = side*(j-11)/11
        y = side*(.108+(.051+.003*side)*u)
        z = 1.636+.005*side+.014*u+.004*u*u
        size = .0009+(.015+.002*side)*(1-u*u)**.68*(1-.35*u)
        rings.append((_surface_x(y, z), y, z, .64*size, size))
    m.loft(rings, "glint", axis="y", n=14)


def _bite_line(u):
    return 1.421+.092*u*u+.042*u**6+.012*u+.002*sin(18*u)


def _grin(m):
    # Two offset dental arcs. Vary the crown width, tilt and contact line separately.
    for row, count in ((1, 41), (-1, 40)):
        for j in range(count):
            u = (2*j+1)/count-1
            y = .285*u
            z = _bite_line(u)
            height = (.025+.008*cos(j*2.7+row)+.004*sin(j*4.1))*(1-.81*u*u)
            width = .26/count*(1+.12*sin(2.31*j+row))
            slope = .5*u+.56*u**5+.085*sin(7*j+row)
            rings = []
            tip = .26+.22*sin(4.7*j)
            for t, fraction in ((0, tip), (.26, .78), (.71, 1), (.93, .84), (1, .53)):
                dz = row*(.0014+.001*sin(1.72*j)+t*height)
                cy = y-.66*slope*dz
                x = _surface_x(cy, z+dz)+.003-.006*t**6
                rings.append((x, cy, z+dz, .005*fraction, width*fraction))
            m.loft(rings[::row], "glint", n=9)

    # The outer serrations narrow to a continuous needle-fine return on each side.
    for side in (-1, 1):
        corner = []
        for j in range(18):
            t = j/17
            u = side*(.71+.31*t)
            y, z = .285*u, _bite_line(u)
            r = .00065+.0027*sin(pi*t)**.7
            corner.append((_surface_x(y, z)+.001, y, z, r, r))
        _strand(m, corner, "glint", 8, (1, 0, 0))


def smiler(m):
    _veil(m)
    m.ell((.035, 0, 1.536), (.198, .326, .282), "shroud", n=48)
    for side in (-1, 1):
        for j in range(9):
            hair = []
            for k in range(14):
                t = k/13
                z = 1.715-(.57+.29*cos(j*3.4))*t
                y = side*(.171+.154*sin(pi*min(1, t*1.6))+.009*j+.013*sin(12*t+j))
                r = .0006+.005*(1-t)**2
                hair.append((.045+.038*sin(6*t+j), y, z, r, .56*r))
            _strand(m, hair, "strand", 6, (1, 0, 0))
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
    ], "hide", n=24)
    _strand(m, [
        (heel+.029, s*.177, .161, .005, .006),
        (heel+.038, s*.173, .272, .011, .008),
        (heel+.083, s*.176, .429, .014, .01),
        (knee+.021, s*.18, .577, .012, .009),
        (knee+.046, s*.174, .622, .032, .012),
        (knee+.042, s*.166, .65, .025, .009),
        (knee+.015, s*.164, .686, .004, .005),
    ], "hide")
    m.loft([(heel+.051, s*.185, 0, .097, .042),
            (heel+.055, s*.185, .008, .108, .05),
            (heel+.049, s*.185, .035, .105, .054),
            (heel+.026, s*.18, .061, .083, .046),
            (heel+.003, s*.175, .093, .05, .037),
            (heel, s*.176, .12, .03, .029)], "hide", n=20)
    for j in range(4):
        y = s*(.186+.022*(j-1.5))
        length = .222-.014*j
        _strand(m, [(heel+.09, y, .031, .016, .022),
                    (heel+.142, y, .026, .014, .018),
                    (heel+length-.02, y+.005*s, .018, .011, .014),
                    (heel+length, y+.008*s, .011, .009, .01),
                    (heel+length+.01, y+.009*s, .009, .003, .004)], "hide")
        _strand(m, [(heel+.025, s*.176, .103, .002, .002),
                    (heel+.054, y, .079, .004, .004),
                    (heel+.093, y, .058, .005, .004),
                    (heel+.135, y, .04, .002, .002)], "hide", 8)


def _hand(m, s, y, z):
    # Both palms press the same +X plane. One hand searches high, the other low.
    def p(x, spread, reach, width, thick):
        return (x, y+s*spread, z+s*reach, width, thick)

    _strand(m, [p(.663, -.006, -.023, .031, .026),
                p(.71, 0, .018, .036, .028),
                p(.739, .006, .061, .053, .027),
                p(.757, .009, .111, .07, .024),
                p(.765, .012, .145, .069, .023),
                p(.769, .011, .172, .05, .015)], "hide", 20)
    for i, length in enumerate((.208, .235, .212, .159)):
        root = (i-1.5)*.033+.011
        fan = (i-1.23)*.043
        def spread(t):
            return root+fan*t+.007*sin(t*tau+i)

        sections = []
        for t, x, r in ((0, .762, .017), (.12, .772, .016), (.33, .757, .011),
                        (.45, .754, .013), (.52, .761, .012), (.71, .78, .009),
                        (.79, .783, .011), (.92, .789, .011), (1, .793, .005)):
            sections.append(p(x, spread(t), .135+t*length, r, r*.86))
        _strand(m, sections, "hide", 14, (1, 0, 0))
        # Narrow wrinkles bunch where a finger bends away from the partition.
        for joint, x, r in ((.45, .754, .013), (.79, .783, .011)):
            for crease in (-1, 1):
                ridge = []
                for k in range(9):
                    angle = (k-4)*.36
                    ridge.append(p(x-r*.97*cos(angle),
                                   spread(joint)+r*.88*sin(angle),
                                   .135+joint*length+.003*crease+.001*sin(2*angle+i),
                                   .00145, .00115))
                _strand(m, ridge, "hide", 6, (0, 0, 1))
        # Long, delaminating nail plates on the backs of the fingertips.
        _strand(m, [p(.779, spread(.83), .135+.83*length, .002, .002),
                    p(.778, spread(.89), .135+.89*length, .007, .0026),
                    p(.782, spread(.96), .135+.96*length, .006, .0022),
                    p(.788, spread(1), .142+length, .002, .001)], "strand", 10)
        _strand(m, [p(.693, root*.21, .042, .002, .002),
                    p(.719, root*.64, .087, .006, .005),
                    p(.741, root, .138, .007, .005),
                    p(.762, root+.007*sin(i), .164, .003, .003)], "hide", 8)
    _strand(m, [p(.738, -.028, .076, .023, .024),
                p(.755, -.077, .108, .02, .018),
                p(.756, -.114, .139, .013, .012),
                p(.776, -.138, .168, .014, .012),
                p(.791, -.143, .207, .009, .009),
                p(.794, -.14, .217, .005, .005)], "hide")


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
    _strand(m, path, "hide", 24, (0, 0, 1))
    # Follow the changing forearm normal so the cords sit against the skin.
    for i in (-2, -1, 0, 1, 2):
        cord = []
        lateral = fore.normalized().cross(Vector((0, 0, 1))).normalized()
        for j, (x0, y0, z0, r, _) in enumerate(path[9:]):
            angle = i*.55+.22*sin(j*.85+s)
            top = lateral.cross(fore).normalized()
            normal = lateral*(.82*sin(angle))+top*cos(angle)
            pt = Vector((x0, y0, z0)) + normal*r*(.69 if j in (0, 7) else .94)
            w = r*(.11+.036*cos(i+j))
            cord.append((*pt, w, w*.83))
        _strand(m, cord, "hide", 10)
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
            (.147, .04, 2.011, .038, .042)], "hide", n=36)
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
            ], "hide", 12, (0, 0, 1))
        for i in range(4):
            z = 1.67-.048*i
            _strand(m, [
                (.07-.021*i, s*.028, z, .004, .003),
                (.08-.017*i, .012+s*(.097-.007*i), z+.029, .012, .01),
                (-.001-.022*i, .014+s*(.185-.011*i), z+.036, .014, .008),
                (-.101-.017*i, s*(.17-.014*i), z+.012, .01, .009),
                (-.162-.011*i, s*.076, z-.029, .004, .003),
            ], "hide", 10, (0, 0, 1))
    # The blank front stays uninterrupted. Fine split fibres trail from the nape.
    m.loft([(.23, .015, 1.838, .025, .026), (.236, .018, 1.863, .053, .056),
            (.229, .023, 1.901, .073, .075), (.215, .029, 1.958, .107, .091),
            (.196, .035, 2.013, .129, .105), (.181, .042, 2.063, .126, .106),
            (.165, .049, 2.107, .102, .091), (.158, .051, 2.134, .067, .061),
            (.154, .052, 2.147, .038, .033), (.154, .052, 2.15, .015, .014)],
           "hide", n=48)
    for s in (-1, 1):
        for i in range(13):
            fibre = []
            for k in range(12):
                t = k/11
                x = .154-.169*sin(2.03*t)-.004*i
                y = .039+s*(.031+.004*i+.043*sin(pi*t)+.008*sin(8*t+i))
                z = 2.039+.022*cos(i*2.7)-t*(.211+.086*sin(i*3.6+s))
                r = .00055+.0034*(1-t)**1.7
                fibre.append((x, y, z, r, .64*r))
            _strand(m, fibre, "strand", 7)

    # Uneven ash-like corrugations in bind space; keep the floor, crown and
    # fingertip contact plane fixed. Coincident surfaces share the same warp.
    for vertex in m.bm.verts:
        p = vertex.co
        x, y, z = p
        fade = min(1., z*12, (2.15-z)*15, (.8-x)*10)
        crease = sin(117*z+19*y+2*sin(41*x)) + .44*sin(273*z+47*x-18*y)
        p.x += .0017*fade*crease
        p.y += .0014*fade*sin(132*z+2*cos(23*y)+45*x)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build in (("SM_LD_Smiler", smiler), ("SM_LD_Duller", duller)):
        model = Model()
        build(model)
        model.export(name)

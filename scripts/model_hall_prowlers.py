"""Two original Service Halls silhouettes. UE metres, facing +X, feet at Z=0.

Build both with py -3.13 -B scripts/model_hall_prowlers.py.
"""

from math import cos, sin, tau
from expedition_mesh import Model, Vector, bpy


def _strand(m, path, finish, n=12, flat=1.0):
    """Transport the cross section through bends without twisting the skin."""
    points = [Vector(p[:3]) for p in path]
    dirs = [(b-a).normalized() for a, b in zip(points, points[1:])]
    axis = dirs[0].orthogonal().normalized()
    rings = []
    for i, (p, node) in enumerate(zip(points, path)):
        tangent = (dirs[max(0, i-1)] + dirs[min(i, len(dirs)-1)]).normalized()
        axis = (axis - tangent * axis.dot(tangent)).normalized()
        r = node[3]
        rings.append((p, axis*r, tangent.cross(axis)*(r*flat)))
    m._sweep(rings, n, finish)


def _hand(m, wrist, direction, across, size, skin, nail, planted=False):
    """A spatulate palm tapering into four staggered digits and a hooked thumb."""
    origin = Vector(wrist)
    forward = Vector(direction).normalized()
    normal = forward.cross(Vector(across)).normalized()
    lateral = normal.cross(forward)

    def point(u, v, h):
        return origin + (forward*u + lateral*v + normal*h)*size

    palm = [(point(u, 0, h), lateral*(w*size), normal*(d*size)) for u, h, w, d in (
        (-.035, 0, .035, .032), (.008, 0, .047, .040),
        (.056, -.006, .061, .036), (.093, -.013, .069, .032),
        (.123, -.019, .062, .025), (.138, -.023, .041, .014))]
    m._sweep(palm, 12, skin)

    for k, length in enumerate((.126, .155, .145, .104)):
        spread = k-1.5
        bend = .050 if planted else .076 + .018*sin(k*2 + origin.y*6)
        nodes = [(*point(.104+length*u, spread*v, h), r*size)
                 for u, v, h, r in (
                     (0, .031, -.016, .016), (.21, .037, -.016, .017),
                     (.50, .045, -.024, .013), (.62, .048, -.028, .0145),
                     (.83, .052, -bend*.77, .011), (.91, .053, -bend, .010),
                     (.92 if planted else .81, .053, -bend-.006, .006))]
        _strand(m, nodes, skin, 8)
        tip = point(.104+length*(1.06 if planted else .64), spread*.054, -bend-.013)
        _strand(m, [(*nodes[-2][:3], .0105*size), (*nodes[-1][:3], .009*size),
                    (*tip, .0018*size)], nail, 6)
        if not planted:
            _strand(m, [(*point(u, spread*v, h), r*size) for u, v, h, r in (
                (.005, .013, .033, .005), (.063, .024, .027, .006),
                (.104, .031, .016, .003))], skin, 6)

    _strand(m, [(*point(u, v, h), r*size) for u, v, h, r in (
        (.025, -.021, .002, .025), (.055, -.061, -.002, .022),
        (.083, -.085, -.010, .018), (.114, -.101, -.027, .015),
        (.135, -.10, -.044, .012), (.141, -.088, -.053, .005))], skin, 8)


def _mask(m):
    # A long porcelain brow with pinched temples over a receding lower jaw.
    m.loft([(.365, -.028, .814, .117, .126), (.475, -.034, .792, .179, .174),
            (.586, -.046, .754, .195, .189), (.693, -.058, .716, .173, .166),
            (.789, -.071, .685, .141, .126), (.860, -.076, .654, .086, .077),
            (.897, -.076, .648, .050, .035)], "rubber", axis="x", n=28)
    m.loft([(.52, -.045, .823, .068, .065), (.615, -.053, .807, .156, .139),
            (.704, -.064, .790, .161, .114), (.791, -.070, .767, .139, .077),
            (.850, -.075, .734, .091, .058), (.911, -.076, .702, .054, .035),
            (.924, -.076, .691, .033, .021)], "khaki", axis="x", n=24)
    m.loft([(.590, -.046, .611, .096, .046), (.713, -.059, .579, .134, .054),
            (.797, -.066, .565, .091, .040), (.869, -.073, .574, .053, .023),
            (.887, -.075, .584, .036, .014)], "canvas", axis="x", n=20)
    m.ell((.908, -.076, .676), (.037, .055, .025), "black", n=14)
    for s in (-1, 1):
        # A cant to the brow keeps the stare level despite the tilted skull.
        z = .737 + s*.012
        y = -.073 + s*.095
        m.ell((.831, y, z), (.038, .057, .037), "black", (s*13, 0, s*25), n=16)
        m.ell((.863, y+s*.009, z), (.014, .022, .016), "amber", n=14)
        m.ell((.876, y+s*.009, z), (.004, .004, .012), "black", n=10)
        _strand(m, [(.612, -.053+s*.138, .827, .017),
                    (.722, -.065+s*.158, .81, .024),
                    (.802, y+s*.043, z+.042, .021),
                    (.847, y, z+.032, .016), (.89, -.075+s*.043, .746, .007)],
                "khaki", 12)
        _strand(m, [(.821, y+s*.026, .68, .011), (.774, y+s*.044, .641, .017),
                    (.708, y+s*.050, .605, .021), (.653, y+s*.054, .597, .010)],
                "canvas")
        for k in range(6):
            # Swept, wet-looking locks trail off the cheeks, clear of the eyes.
            t = k/5
            _strand(m, [(.65+.092*t, -.052+s*.137, .823-.070*t, .021),
                        (.59+.112*t, -.042+s*.187, .79-.114*t, .030),
                        (.505+.143*t, -.022+s*.195, .717-.174*t, .021),
                        (.467+.135*t, -.012+s*.171, .596-.161*t, .012),
                        (.491+.117*t, -.021+s*.153, .543-.170*t, .002)],
                    "black", 8, .55)


def hound():
    m = Model()
    # Hips, tucked waist, rib barrel and high withers in one continuous hide.
    m.loft([(-.879, .046, .612, .042, .051), (-.796, .044, .663, .154, .150),
            (-.673, .041, .692, .209, .207), (-.554, .026, .711, .188, .188),
            (-.426, .012, .754, .144, .155), (-.283, -.008, .775, .148, .169),
            (-.154, -.018, .782, .197, .227), (-.014, -.025, .788, .252, .297),
            (.123, -.026, .801, .274, .327), (.241, -.028, .824, .256, .314),
            (.342, -.038, .856, .218, .252), (.462, -.046, .831, .180, .189),
            (.554, -.052, .792, .134, .131)], "rubber", axis="x", n=32)
    for s in (-1, 1):
        lead = s < 0
        x, y = (.671, -.437) if lead else (.242, .457)
        # The lead arm catches the weight; the opposite elbow is tucked back.
        ex = .22 if lead else -.103
        _strand(m, [(.084, s*.138, .907, .131), (.204, s*.204, .922, .166),
                    (.241, s*.271, .862, .147), (.214, s*.333, .744, .114),
                    ((.23+ex)/2, s*.397, .611, .076), (ex, s*.426, .50, .073),
                    (ex+.042, s*.45, .446, .083), (ex+.118, s*.46, .376, .089),
                    (x-.137, y, .222, .056), (x-.051, y, .118, .038),
                    (x, y, .064, .045)], "rubber", 18)
        _hand(m, (x, y, .064), (1, s*.16, 0), (-s*.16, 1, 0),
              1, "canvas", "khaki", planted=True)
        # Reverse-folded hocks put the hind feet underneath the haunches.
        hip = -.658 + s*.068
        ankle = hip-.053
        _strand(m, [(hip-.076, s*.082, .723, .105), (hip, s*.156, .698, .171),
                    (hip+.094, s*.215, .631, .148), (hip+.193, s*.247, .519, .109),
                    (hip+.232, s*.261, .447, .074), (hip+.192, s*.271, .399, .079),
                    (hip+.077, s*.29, .353, .082), (hip-.112, s*.311, .270, .047),
                    (hip-.153, s*.31, .229, .048), (hip-.136, s*.301, .178, .043),
                    (ankle, s*.292, .066, .042)], "rubber", 16)
        _hand(m, (ankle, s*.292, .0512), (1, s*.07, 0), (-s*.07, 1, 0),
              .8, "canvas", "khaki", planted=True)
        _strand(m, [(x, y, .077, .015), (x-.135, y+s*.038, .241, .016),
                    (ex+.095, s*.526, .391, .024), (ex, s*.479, .507, .008)],
                "canvas", 10)
        # Blade ridges cast uneven shadows along the lifted shoulder.
        for k in range(5):
            u = .273-.073*k
            z = 1.088-.040*k
            _strand(m, [(u-.138, s*.060, z-.015, .019),
                        (u-.043, s*.137, z+.071-.022*s, .042),
                        (u+.025, s*.234, z-.024, .044),
                        (u+.046, s*.301, z-.145, .024),
                        (u+.068, s*.306, z-.233, .004)],
                    "black", 12, .68)
        for k in range(5):
            x0 = -.222+k*.073
            r = (.169, .198, .229, .251, .265)[k]
            _strand(m, [(x0-.080, -.02+s*r*.62, .90, .009),
                        (x0, -.02+s*r, .813, .017),
                        (x0+.032, -.02+s*r*.96, .717, .018),
                        (x0+.063, -.02+s*r*.73, .633, .011),
                        (x0+.095, -.02+s*r*.32, .587, .004)], "black", 10)
    _mask(m)
    return m


def _knot(m):
    # Offset the axis of each turn; cables duck into the core and emerge
    # through the next loop rather than making concentric rings.
    m.loft([(-.081, .064, .245, .127, .129), (-.042, .067, .367, .287, .241),
            (-.008, .025, .563, .354, .317), (.023, -.032, .687, .331, .349),
            (.036, -.066, .841, .274, .293), (.002, -.058, .987, .225, .198),
            (-.075, .004, 1.074, .111, .094)], "glove", n=22)
    for k in range(10):
        path = []
        phase = k*tau/10
        for j in range(23):
            a = phase + j*tau/23
            r = .36 + .065*sin(3*a+phase) - .085*cos(j*tau/22)
            depth = .175*sin(a*2+phase) + .19*cos(phase)
            path.append((depth + r*.34*cos(a), r*cos(a) - .25*depth,
                         .665 + r*sin(a)*1.09, .048+.020*sin(2*a-phase)))
        _strand(m, path, ("canvas", "glove", "leather", "glove")[k % 4], 12, .83)


def clump():
    m = Model()
    _knot(m)
    # Several independent footfalls; stagger the loaded wrists instead of
    # arranging radial spokes. Directions are the toes' local forward axes.
    for root, elbow, wrist, heading in (
        ((.15,-.17,.784), (.46,-.37,.461), (.34,-.466,.064), .05),
        ((-.14,.27,.657), (.30,.45,.618), (.43,.242,.064), -.54),
        ((.17,.095,.551), (-.18,.54,.363), (-.33,.47,.064), 1.16),
        ((-.19,-.08,.632), (-.46,.106,.433), (-.53,-.037,.064), 3.37),
        ((.016,-.06,.472), (-.333,-.434,.331), (-.40,-.342,.064), -1.75),
    ):
        a, b, c = map(Vector, (root, elbow, wrist))
        _strand(m, [(*a, .119), (*a.lerp(b, .35), .124), (*a.lerp(b, .76), .084),
                    (*b, .078), (*b.lerp(c, .19), .086), (*b.lerp(c, .38), .077),
                    (*b.lerp(c, .83), .043), (*c, .039)], "canvas", 14)
        _hand(m, c, (cos(heading), sin(heading), 0), (-sin(heading), cos(heading), 0),
              1, "canvas", "khaki", planted=True)

    # Cross some arms in front, leave others reaching outside the silhouette.
    # Each pose gives shoulder, elbow, wrist, reach and palm roll independently.
    poses = (
        ((-.14,.11,.70), (.03,.49,.82), (.35,.62,1.058), (.84,.34,.29), (0,-.4,1)),
        ((.02,-.17,.84), (-.23,-.50,.994), (.076,-.61,.755), (1,-.19,-.14), (0,.44,1)),
        ((.18,.083,.66), (.364,-.172,.877), (.602,-.253,.611), (1,.15,-.24), (0,1,.34)),
        ((-.23,-.113,.607), (-.355,.203,.84), (-.216,.265,1.196), (.31,-.19,1), (0,1,.1)),
        ((.087,-.084,.813), (.315,.144,1.086), (.17,-.127,1.263), (.83,-.52,.53), (0,.95,.21)),
        ((-.163,.17,.678), (-.47,.291,.607), (-.613,.062,.855), (-.6,-.8,.44), (0,-.1,1)),
        ((.047,-.184,.537), (.229,-.459,.456), (.487,-.575,.319), (.71,.31,-.65), (0,1,-.1)),
    )
    for k, (root, elbow, wrist, reach, across) in enumerate(poses):
        a, b, c = map(Vector, (root, elbow, wrist))
        bow = (c-b).cross(a-b).normalized()*.042
        skin = ("khaki", "canvas", "canvas", "canvas", "khaki", "glove", "canvas")[k]
        _strand(m, [(*a, .108), (*(a.lerp(b, .32)-bow), .106),
                    (*(a.lerp(b, .57)-bow*.7), .092), (*a.lerp(b, .86), .066),
                    (*b, .072), (*b.lerp(c, .13), .065),
                    (*(b.lerp(c, .32)+bow*.65), .080),
                    (*(b.lerp(c, .59)+bow*.83), .060),
                    (*b.lerp(c, .87), .038), (*c, .041)], skin, 14, .88)
        _hand(m, c, reach, across, 1.04, skin, "khaki")
        for side in (-1, 1):
            tendon = (c-b).normalized().cross(bow).normalized()*(side*.021)
            _strand(m, [(*(b+tendon), .015),
                        (*(b.lerp(c, .32)+bow*2.22+tendon), .012),
                        (*(b.lerp(c, .59)+bow*2.02+tendon), .010),
                        (*(b.lerp(c, .87)+bow*.71+tendon), .006),
                        (*(c+tendon), .004)], skin, 7)
    return m


def _ground(m, height):
    verts = m.bm.verts
    lo, hi = (Vector([op(v.co[i] for v in verts) for i in range(3)]) for op in (min, max))
    origin = Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z))
    scale = height / (hi.z-lo.z)
    for v in verts:
        v.co = (v.co-origin)*scale


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build, height in (("Hound", hound, 1.2), ("Clump", clump, 1.5)):
        model = build()
        _ground(model, height)
        model.export("SM_LD_" + name)

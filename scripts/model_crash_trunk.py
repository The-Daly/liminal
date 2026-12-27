"""Wall-struck sedan with a hinged cargo lid. UE metres, rear toward -Y.

The pivot is the floor at the wall. Use the body, not the skid trails, for
blocking. The open state contains only the empty trimmed luggage compartment.
"""
from math import cos, exp, pi, radians, sin, tau
from random import Random

from expedition_mesh import Model, bpy
from model_absorbed_car import AXLE, SIDES, scale_flakes, sections, skin, steps, wheel


HANDLE = (0., -3.65, .81)
HINGE = (0., -2.792, .979)
LIFT = radians(69)
FRONT, REAR = .414, 2.723
WALL = .012


def wheels(m):
    for side in SIDES:
        for d in (FRONT, REAR):
            start = len(m.bm.verts)
            wheel(m, side, False)
            m.bm.verts.ensure_lookup_table()
            angle = 0 if d == REAR else (.34 if side < 0 else -.105)
            center = side*.768
            for i in range(start, len(m.bm.verts)):
                v = m.bm.verts[i].co
                x, y = v.x-center, v.y-AXLE
                v.x = center + x*cos(angle) - y*sin(angle)
                v.y = -d + y*cos(angle) + x*sin(angle)
                if d == FRONT:
                    v.x -= side*.086*(v.z/.67)


def skids(m):
    """Interrupted tread strips with a common shallow yaw and independent slip."""
    rng = Random(486)
    for s in SIDES:
        end = 6.03 if s < 0 else 5.836

        def contact(d):
            u = (d-REAR)/3.3
            return s*.772 + .196*u*u + .025*sin(6*u)*u + s*.02*sin(11*u)*u

        # Broad rub under the darker grooves, thinning into broken shoulders.
        rows = []
        for t in steps(61):
            d = REAR+(end-REAR-.17)*t
            x = contact(d)
            left = rng.uniform(.074, .106)*(1-.87*t**3)
            right = rng.uniform(.069, .101)*(1-.97*t**4)
            rows.append([(x-left, -d, .00335), (x+right, -d, .00335)])
        skin(m, rows, (0, 0, -.0013), "canvas", False)
        for band in range(5):
            offset = (band-2)*.041
            start = REAR-.012+rng.uniform(0, .034)
            stop = end if band == 2 else end-rng.uniform(.013, .36)
            while start < stop-.035:
                length = min(stop-start, rng.uniform(.14, .73) if band in (0, 4)
                             else rng.uniform(.35, .97))
                rows = []
                for t in steps(1+int(length/.044)):
                    d = start+length*t
                    u = (d-REAR)/3.3
                    x = contact(d)+offset+rng.uniform(-.002, .002)
                    w = (.014 if band in (0, 4) else .018)*rng.uniform(.61, 1.)
                    w *= (.39+.61*min(1, min(t, 1-t)*10))*max(.21, 1-u**5)
                    rows.append([(x-w, -d, .004), (x+w, -d, .004)])
                key = "trim" if band in (0, 4) or start > 5.22 else "rubber"
                skin(m, rows, (0, 0, -.0015), key, False)
                start += length+rng.uniform(.015, .086 if band in (0, 4) else .034)


def buckle(d, u):
    # Diagonal accordion folds rise from the wall and die out at the cowl.
    crease = d+.077*u+.025*sin(6*u)+.037*exp(-((u+.26)/.18)**2)
    return ((.278-.14*u+.096*sin(5*u))*exp(-((crease-.215)/.079)**2)
            + .137*exp(-((crease-.475)/.071)**2)
            - .085*exp(-((crease-.362)/.064)**2)
            + .125*exp(-((d-.398)/.125)**2-((u-.66)/.24)**2))


def hood(m):
    def point(u, t):
        d = -WALL+t*(.689+.056*u*u)
        return (.68*u, -d, .832+.098*t+.018*(1-u*u)+buckle(d, u))
    ts = steps(32)
    skin(m, [[point(2*u-1, t) for u in steps(24)] for t in ts], (0, 0, -.032), "white")
    for s in SIDES:
        m.tube([point(s, t) for t in ts], .006, "gunmetal", n=7)
        m.tube([point(s*.8, t) for t in ts], .005, "reflect", n=7)
    for u in (-.61, -.57, -.225, .217, .563):
        m.tube([point(u+.021*sin(t*14), t) for t in ts[3:17]], .0035, "neutral", n=6)
    scale_flakes(m, point, [(-.76, .398, .073, .029), (.622, .572, .111, .018)],
                 (0, 0, 1), 502)
    # Visible inner fender edges through the skewed panel gaps.
    for s in SIDES:
        skin(m, [[point(s*.982, t), (s*.711, point(s, t)[1], .765)] for t in ts],
             (s*.009, 0, 0), "gunmetal")


def quarter(m, s):
    def arch(d):
        return [(d-.376*cos(t*pi), .335+.376*sin(t*pi)) for t in steps(24)]

    hems = [(-WALL, .245), (.023, .212)] + arch(FRONT) + [
        (.812, .206), (.919, .191), (1.16, .19), (1.74, .19), (2.215, .19),
        (2.329, .208)] + arch(REAR) + [(3.114, .214), (3.282, .212),
                                         (3.407, .24), (3.513, .272)]
    runs = []
    for d, low in hems:
        crush = max(0, 1-d/.81)
        rise = .53*buckle(d, s) if d < .81 else 0
        top = .926-.072*crush+rise+.041*min(1., max(0., (d-2.31)/.54))
        width = .905-.056*max(0., (d-3.16)/.36)**2
        width += .053*crush*sin(32*d+s)
        inner = .658-.14*min(1., max(0., (d-2.48)/.22))
        section = [(inner, top-.072), (inner, top), (.752, top-.004),
                   (width-.064, top-.019), (width-.02, top-.048),
                   (width, top-.107), (width-.001, low+.42*(top-low)),
                   (width-.008, low+.018), (width-.022, low),
                   (width-.083, low+.009), (width-.101, top-.111)]
        runs.append([(s*x, -d, z) for x, z in section])
    sections(m, runs, "white")
    for d in (FRONT, REAR):
        path = [(d-.386, .205), *arch(d), (d+.386, .205)]
        m.tube([(s*.897, -v, z+.004) for v, z in path], .012, "neutral", n=8)
        m.tube([(s*.881, -v, z-.005) for v, z in path], .016, "black", n=8)
    m.box((s*.859, -1.57, .19), (.099, 1.5, .075), "rubber", .012)
    m.box((s*.895, -1.57, .226), (.026, 1.496, .018), "steel", .005)
    for d, end in ((.813, .916), (1.739, 1.691), (2.311, 2.507)):
        m.tube([(s*x, -u, z) for x, u, z in ((.89, d, .213), (.905, d, .429),
                (.906, end, .755), (.9, end, .849), (.858, end, .901),
                (.808, end, .916))], .004, "black", n=6)
    for x, z, height, key in ((.907, .438, .063, "rubber"), (.916, .455, .008, "steel")):
        m.box((s*x, -1.57, z), (.018, 1.531, height), key, .003)
    for d in (1.546, 2.343):
        m.box((s*.907, -d, .787), (.016, .186, .055), "gunmetal", .007)
        m.box((s*.922, -d, .798), (.023, .159, .023), "steel", .007)
    if s > 0:
        m.box((.903, -2.98, .817), (.012, .162, .124), "gunmetal", .005)
        m.box((.907, -2.98, .817), (.013, .155, .116), "white", .005)


def cabin(m):
    def pane(u, t, rear):
        d = 2.787-.657*t-(.116-.049*t)*u*u if rear else .674+.608*t+(.101-.043*t)*u*u
        return u*(.782-.153*t), -d, .94+.451*t+.018*sin(pi*t)-.02*u*u

    us, ts = [2*t-1 for t in steps(24)], steps(9)
    for rear in (False, True):
        skin(m, [[pane(u, t, rear) for u in us] for t in ts],
             (0, .018 if rear else -.018, -.016), "glass")
        for t in (0., 1.):
            m.tube([pane(u, t, rear) for u in us], .021, "black")
        for s in SIDES:
            m.tube([pane(s, t, rear) for t in ts], .024, "black")

    for i in range(1, 10):
        m.tube([(x, y-.001, z+.001) for x, y, z in
                (pane(u*.958, i*.092, True) for u in us)], .0018, "neutral", n=5)
    # Low boot-side stop lamp behind the defroster; no luminous materials.
    m.box((0, -2.702, 1.011), (.335, .062, .047), "black", .011, rot=(-34, 0, 0))
    m.box((0, -2.73, 1.031), (.286, .009, .026), "red", .004, rot=(-34, 0, 0))
    roof = []
    for v in steps(12):
        row = []
        for u in us:
            x, y, z = pane(u, 1, False)
            other = pane(u, 1, True)[1]
            z += .013+.055*sin(pi*v)**.78-.021*u*u
            z -= .073*exp(-((v-.135)/.112)**2-((u+.59)/.252)**2)
            row.append((x*1.058, y+.017+(other-y-.034)*v, z))
        roof.append(row)
    skin(m, roof, (0, 0, -.044), "white")
    for s in SIDES:
        def side(t, v):
            x, y, z = pane(s, t, False)
            y -= .056
            end = pane(s, t, True)[1]+.144
            return (x+s*(.029+.014*sin(pi*v)), y+(end-y)*v, z+.042*t*sin(pi*v))
        skin(m, [[side(t, v) for v in steps(12)] for t in ts], (-s*.018, 0, 0), "glass")
        for t in (0, 1):
            edge = [side(t, v) for v in steps(16)]
            m.tube(edge, .021, "black")
            m.tube([(x+s*.017, y, z+.007) for x, y, z in edge], .006, "steel", n=7)
        for rear in (False, True):
            post = []
            for t in ts:
                x, y, z = pane(s, t, rear)
                a, b, h = side(t, int(rear))
                post.append([(x, y, z+.015), (x+s*.024, y, z+.019),
                             (a+s*.018, b, h+.009), (a, b, h-.026), (x, y, z-.022)])
            sections(m, post, "white")
        skin(m, [[(x+s*.012, -d, z) for d in (1.662, 1.741)]
                 for x, _, z in (side(t, .52) for t in ts)], (-s*.023, 0, 0), "black")
        m.tube([side(t, .822) for t in ts], .013, "black")
        m.tube([(s*.817, -.913, .963), (s*.886, -.916, .961),
                (s*.956, -.957, 1.009)], .022, "black")
        m.ell((s*.961, -.931, 1.018), (.117, .077, .069), "white", n=16)
        m.ell((s*.961, -.977, 1.014), (.108, .038, .061), "black", n=16)
        m.ell((s*.965, -.994, 1.015), (.095, .026, .052), "glass", n=16)
    # Fractures remain in the windscreen, not suspended on the wallpaper.
    rng = Random(9)
    for i in range(13):
        a = i*tau/13+rng.uniform(-.11, .11)
        line = []
        for j in range(rng.randrange(3, 10)):
            u = -.416+.055*j*cos(a)+rng.uniform(-.013, .013)
            t = .423+.093*j*sin(a)+rng.uniform(-.022, .022)
            if not 0 < t < 1:
                break
            x, y, z = pane(u, t, False)
            line.append((x, y+.002, z+.001))
        m.tube(line, .002, "neutral" if i%3 else "gunmetal", n=5)


def tail(x):
    return -3.587+.051*(x/.91)**2+.066*(x/.91)**8


def strip(m, left, right, z, height, depth, color, thickness=.019, n=20):
    rows = []
    for t in steps(n):
        x = left+(right-left)*t
        y = tail(x)-depth
        rows.append([(x, y, z-height/2), (x, y, z+height/2),
                     (x, y+thickness, z+height/2), (x, y+thickness, z-height/2)])
    sections(m, rows, color, False)


def tail_panel(m):
    profile = [(.178, -.041), (.185, .024), (.228, .063), (.289, .081),
               (.329, .122), (.398, .13), (.46, .094), (.494, .03),
               (.491, -.16), (.242, -.18)]
    sections(m, [[(x, tail(x)-d, z) for z, d in profile]
                 for x in (.887*(2*t-1) for t in steps(38))], "white")
    strip(m, -.89, .89, .364, .091, .145, "black", .039, 38)
    strip(m, -.884, .884, .421, .012, .125, "steel", .027, 38)
    strip(m, -.86, .86, .516, .103, .003, "white", .167)
    for s in SIDES:
        m.box((s*.852, -3.377, .359), (.106, .218, .235), "white", .022)
        m.box((s*.899, -3.387, .36), (.031, .253, .09), "black", .012)
        strip(m, s*.626, s*.823, .275, .048, .085, "red", .024)
        strip(m, s*.515, s*.87, .742, .395, -.006, "white", .147)
        strip(m, s*.521, s*.863, .737, .254, .024, "black", .047)
        for z, h, key in ((.671, .085, "red"), (.767, .085, "red"), (.832, .029, "brass")):
            strip(m, s*.536, s*.845, z, h, .036, key)
        strip(m, s*.537, s*.629, .767, .079, .039, "reflect")
        for i in range(17):
            x = s*(.545+.018*i)
            y = tail(x)-.037
            m.rod((x, y, .632), (x, y, .807), .002, "gunmetal" if i < 5 else "red", n=5)
        m.box((s*.884, -3.42, .733), (.023, .149, .189), "black", .011)
        m.box((s*.897, -3.424, .732), (.014, .129, .161), "red", .006)
        m.box((s*.899, -3.423, .795), (.016, .132, .024), "brass", .005)
    for r, y, color in ((.043, -3.664, "gunmetal"), (.037, -3.667, "black")):
        m.rod((-.598, -3.209, .153), (-.598, y, .153), r, color, n=20)


def luggage(m):
    # The liner, sill and latch remain visible after the lid lifts.
    m.box((0, -3.159, .442), (1.074, .778, .071), "rubber", .027)
    m.box((0, -2.782, .699), (1.088, .053, .513), "black", .019)
    m.box((0, -3.117, .478), (.966, .62, .016), "fabric", .006)
    for i in range(-6, 7):
        m.box((i*.069, -3.113, .488), (.012, .567, .006), "rubber")
    for s in SIDES:
        m.box((s*.542, -3.163, .704), (.091, .758, .497), "rubber", .025)
        m.box((s*.52, -3.171, .931), (.04, .765, .066), "gunmetal", .012)
        m.tube([(s*.511, -2.777, .954), (s*.511, -3.505, .954),
                (s*.51, -3.553, .931), (s*.51, -3.557, .595),
                (s*.483, -3.559, .562), (s*.002, -3.559, .562)], .012, "black")
        for d in (2.878, 3.361):
            m.tube([(s*.497, -d, .567), (s*.479, -d, .566), (s*.46, -d, .539),
                    (s*.482, -d, .525), (s*.497, -d, .529)], .004, "steel", n=8)
    m.box((0, -3.493, .522), (1.036, .128, .078), "black", .012)
    for i in range(-19, 20):
        m.box((i*.025, -3.489, .561), (.009, .085, .005), "gunmetal")
    m.box((0, -3.497, .561), (.109, .083, .014), "steel", .005)
    m.tube([(-.023, -3.50, .565), (-.023, -3.50, .591), (.023, -3.50, .591),
            (.023, -3.50, .565)], .005, "gunmetal", n=8)


def lift(y, z):
    _, hy, hz = HINGE
    return hy+(y-hy)*cos(LIFT)+(z-hz)*sin(LIFT), hz+(z-hz)*cos(LIFT)-(y-hy)*sin(LIFT)


def lid(m, opened):
    start = len(m.bm.verts)
    profiles = []
    for t in steps(28):
        x = .512*(2*t-1)
        y = tail(x)
        z = 1.002-.033*(x/.512)**2
        profiles.append([(x, -2.792, z-.026), (x, -2.974, z-.006), (x, -3.217, z),
                         (x, y+.067, z-.011), (x, y+.012, z-.029), (x, y-.005, z-.063),
                         (x, y-.007, .608), (x, y+.006, .583), (x, y+.045, .586),
                         (x, y+.049, z-.093), (x, y+.086, z-.064),
                         (x, -2.799, z-.069)])
    sections(m, profiles, "white")
    strip(m, -.511, .511, .612, .023, .017, "steel", .016)
    strip(m, -.481, .481, .894, .013, .014, "neutral", .018)
    m.box((0, -3.599, .712), (.438, .022, .141), "gunmetal", .009)
    m.box((0, -3.611, .707), (.391, .009, .105), "neutral", .004)
    m.box((0, -3.603, .817), (.269, .036, .062), "black", .009)
    m.box(HANDLE, (.215, .03, .026), "steel", .009)
    for s in SIDES:
        m.rod((s*.096, -3.613, .826), (s*.096, -3.65, .811), .012, "steel", n=10)
        m.rod((s*.166, -3.612, .737), (s*.166, -3.622, .737), .006, "steel", n=8)
    m.rod((0, -3.596, .861), (0, -3.618, .861), .015, "steel", n=16)
    m.box((0, -3.618, .861), (.004, .003, .017), "black", rot=(0, 12, 0))
    # Stamped reinforcement on the underside, with a central felt insert.
    m.box((0, -3.154, .924), (.917, .653, .041), "gunmetal", .017)
    m.box((0, -3.148, .902), (.817, .563, .022), "fabric", .009)
    m.box((0, -3.525, .747), (.934, .041, .271), "rubber", .013)
    for s in SIDES:
        m.tube([(s*.423, -2.888, .916), (s*.354, -2.908, .901),
                (s*.177, -3.353, .897), (s*.166, -3.462, .914)], .016, "gunmetal", n=8)
        for d in (2.902, 3.396):
            m.rod((s*.384, -d, .9), (s*.384, -d, .886), .009, "black", n=8)
    m.box((0, -3.506, .612), (.101, .065, .059), "gunmetal", .011)
    m.box((0, -3.481, .599), (.052, .024, .038), "black", .006)
    if opened:
        m.bm.verts.ensure_lookup_table()
        for i in range(start, len(m.bm.verts)):
            p = m.bm.verts[i].co
            p.y, p.z = lift(p.y, p.z)
    for s in SIDES:
        x = .467*s
        y, z = lift(-3.284, .917) if opened else (-3.284, .917)
        a, b = (x, -3.117, .659), (x, y, z)
        mid = tuple((u+v)*.5 for u, v in zip(a, b))
        m.rod(a, mid, .013, "black", n=10)
        m.rod(mid, b, .007, "steel", n=10)
        for p in (a, b):
            m.ell(p, (.026, .019, .018), "gunmetal", n=10)


def build(m, opened=False):
    skids(m)
    first_body_vertex = len(m.bm.verts)
    wheels(m)
    m.box((0, -1.772, .314), (1.337, 3.56, .271), "black", .044)
    m.box((0, -1.39, .602), (1.357, 2.79, .278), "gunmetal", .026)
    m.box((0, -1.736, .817), (1.515, 2.107, .211), "white", .023)
    for s in SIDES:
        quarter(m, s)
    hood(m)
    cabin(m)
    tail_panel(m)
    luggage(m)
    lid(m, opened)
    return first_body_vertex


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, opened in (("SM_LD_CrashClosed", False), ("SM_LD_CrashOpen", True)):
        model = Model()
        first = build(model, opened)
        body = [v.co for i, v in enumerate(model.bm.verts) if i >= first]
        bounds = [(round(min(p[i] for p in body), 5), round(max(p[i] for p in body), 5))
                  for i in range(3)]
        print(name, "UE body bounds", bounds, "skid end", min(v.co.y for v in model.bm.verts))
        if (max(abs(x) for x in bounds[0]) > 1.2 or bounds[1][0] < -3.8
                or bounds[1][1] > .022 or bounds[2][0] != 0. or bounds[2][1] > 2.55):
            raise ValueError("Crash outside wall envelope")
        model.export(name)

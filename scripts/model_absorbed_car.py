"""Two wall-cut sedan fronts. Metres, +Z up, nose -Y, wall/floor pivot at zero."""
from math import cos, exp, pi, sin, tau
from random import Random

from expedition_mesh import Model, bpy


WALL = .012
AXLE = -1.475
SIDES = (-1, 1)


def steps(n):
    return [i/n for i in range(n+1)]


def sections(m, rows, color, smooth=True, loop=False):
    """Loft consistently indexed closed profiles; wrap revolved parts at the seam."""
    n, count = len(rows[0]), len(rows)
    faces = []
    for j in range(count if loop else count-1):
        a, b = j*n, (j+1) % count*n
        for i in range(n):
            k = (i+1) % n
            faces.append((a+i, a+k, b+k, b+i))
    if not loop:
        faces.extend((tuple(range(n)), tuple(range((count-1)*n, count*n))))
    m._surface(color, [p for row in rows for p in row], faces, smooth=smooth)


def skin(m, rows, offset, color, smooth=True):
    sections(m, [r + [(x+offset[0], y+offset[1], z+offset[2])
                     for x, y, z in reversed(r)] for r in rows], color, smooth)


def scale_flakes(m, surface, centers, direction, seed):
    """Little raised scales of oxidized metal, clustered along buckled seams."""
    rng = Random(seed)
    for a, b, w, h in centers:
        for i in range(24):
            x, y = a+w*rng.uniform(-1, 1), b+h*rng.uniform(-1, 1)
            size = rng.uniform(.07, .36) if i else .82
            rim = []
            for k in range(8):
                t = tau*k/8
                r = size*rng.uniform(.45, 1.18)
                rim.append(surface(x+w*r*cos(t), y+h*r*sin(t)))
            u = surface(x, y)
            crown = [p+d*rng.uniform(.003, .009) for p, d in zip(u, direction)]
            root = [p-d*.012 for p, d in zip(u, direction)]
            m._surface(rng.choice(("rust", "gunmetal", "black", "black")), rim+[crown, root],
                       [(j, (j+1) % 8, k) for j in range(8) for k in (8, 9)], smooth=False)


def wheel(m, side, burnt):
    # The outer face of each wheel is recessed inside the rolled fender.
    def pt(x, r, a):
        return (side*x, AXLE+r*sin(a), .335+r*cos(a))

    def turn(profile, color, n=48):
        sections(m, [[pt(x, r, i*tau/n) for x, r in profile] for i in range(n)],
                 color, loop=True)

    rim = "gunmetal" if burnt else "steel"
    turn([(.676, .21), (.661, .244), (.663, .296), (.674, .321), (.693, .333),
          (.851, .333), (.869, .323), (.884, .296), (.886, .258), (.873, .211)],
         "rubber" if burnt else "black", 64)
    for x in (.696, .736, .776, .816):
        turn([(x, .33), (x+.002, .335), (x+.031, .335), (x+.033, .33)], "rubber")
    for r in (.226, .287, .302):
        x = .883 if r > .235 else .877
        turn([(x-.003, r-.003), (x+.003, r-.002), (x+.003, r+.002), (x-.003, r+.003)],
             "black")
    for i in range(52):
        a = tau*i/52
        sections(m, [[pt(x, r, a+da+k) for r, k in ((.313, 0), (.321, 0),
                                                    (.321, .062), (.313, .062))]
                     for x, da in ((.865, 0), (.877, .043))], "black", False)
    turn([(.696, .19), (.859, .19), (.881, .201), (.882, .215),
          (.866, .222), (.856, .204), (.695, .205)], rim)
    turn([(.838, .179), (.865, .188), (.867, .199), (.842, .197)], "gunmetal")
    m.rod(pt(.62, 0, 0), pt(.758, 0, 0), .187, "black", n=36)
    m.rod(pt(.756, 0, 0), pt(.79, 0, 0), .149, "rust" if burnt else "gunmetal", n=32)
    for i in range(12):
        a = i*tau/12
        if burnt and side == 1 and i in (2, 3, 8):
            continue
        sections(m, [[pt(x, r, a+da+t) for x, t in ((.816, -w), (h, -w*.79),
                                                       (h+.006, w*.63), (.816, w))]
                     for r, da, w, h in ((.051, 0, .229, .864), (.113, .06, .14, .873),
                                         (.18, .19, .094, .857), (.196, .196, .133, .85))],
                 rim, False)
    for r, x, color in ((.077, .869, rim), (.046, .876, "gunmetal"), (.035, .881, rim)):
        m.rod(pt(.795, 0, 0), pt(x, 0, 0), r, color, n=24)
    for i in range(5):
        a = i*tau/5
        m.rod(pt(.866, .057, a), pt(.872, .057, a), .011, "black", n=10)
        m.rod(pt(.871, .057, a), pt(.881, .057, a), .007, rim, n=6)


def shoulder(d):
    t = min(1., max(0., (2.335-d)/1.38))
    return .714+.206*t+.048*sin(pi*t), .638+.068*t


def wing(m, side, paint, burnt):
    # The lower hem follows the wheel opening instead of covering a solid block.
    arch = [(1.475+.388*cos(pi*t), .335+.388*sin(pi*t)) for t in steps(24)]
    hem = [(2.245, .232), (2.112, .197), (1.915, .19), (1.876, .201)] + arch + [
        (1.074, .198), (.956, .188), (.608, .174), (.12, .174), (-WALL, .174)]
    rings = []
    for d, low in hem:
        high, inner = shoulder(d)
        neck = max(0., (d-1.958)/.287)**2
        w = .905-.07*neck
        span = high-low
        profile = [(inner-.006, high-.027), (inner-.006, high), (inner+.049, high+.004),
                   (w-.085, high-.005), (w-.031, high-.03), (w-.006, high-.054),
                   (w, high-min(span*.47, .098)), (w-.002, low+span*.31),
                   (w-.012, low+.014), (w-.032, low), (w-.105, low+.008),
                   (w-.128, high-.1), (inner+.024, high-.057)]
        rings.append([(x*side, -d, z) for x, z in profile])
    sections(m, rings, paint)
    edge = [(side*.903, -d, z+.005) for d, z in hem[3:30]]
    m.tube(edge, .012, "rubber" if burnt else "neutral", n=9)
    m.tube([(side*.888, -d, z-.003) for d, z in hem[3:30]], .018, "black", n=9)
    m.box((side*.863, -.533, .186), (.088, 1.088, .065), "rubber", .013)
    # Door shut line, waist rubbing strip, belt seal and an interrupted handle.
    m.tube([(side*x, y, z) for x, y, z in ((.895, -.866, .21), (.907, -.872, .425),
            (.909, -.906, .773), (.898, -.894, .861), (.865, -.88, .9),
            (.818, -.85, .916))], .004, "black", n=7)
    for x, z, h, key in ((.905, .446, .062, "rubber"), (.915, .462, .009, "gunmetal"),
                         (.823, .916, .025, "black")):
        m.box((side*x, -.517, z), (.017, 1.052, h), key, min(.004, h*.25))
    m.box((side*.906, -.119, .796), (.016, .186, .054), "gunmetal", .007)
    m.box((side*.921, -.12, .808), (.024, .159, .022), "rubber" if burnt else "steel", .007)
    if not burnt:
        m.box((side*.906, -1.173, .755), (.013, .083, .026), "brass", .005)
    else:
        scale_flakes(m, lambda d, z: (side*.904, -d, z),
                     [(.852, .565, .092, .041), (.707, .514, .053, .023),
                      (1.967, .651, .049, .027)], (side, 0, 0), 177+side)


def hood(m, burnt, paint):
    def point(u, t):
        d = 2.335-1.38*t-.085*u*u*(1-t)
        high, width = shoulder(d)
        z = high+.026*(1-u*u)+.009*exp(-((abs(u)-.77)/.062)**2)+.003
        if burnt:
            # Thrown up on one hinge, with two sharp compression folds.
            v = t+.059*u
            z += (.098-.091*u)*(1-t)**2 + (.145*exp(-((v-.21)/.065)**2)
                  -.095*exp(-((v-.355)/.087)**2)+.093*exp(-((v-.497)/.071)**2))*(1-.55*u)
            d -= (.155-.089*u)*(1-t)**3
        return u*(width-.008), -d, z

    ts = steps(32 if burnt else 15)
    us = [-1, -.91, -.829, -.78, -.74, -.68, -.53, -.29, 0, .29, .53, .68, .74, .78, .829, .91, 1]
    skin(m, [[point(u, t) for u in us] for t in ts], (0, 0, -.021), "black" if burnt else paint)
    for s in SIDES:
        m.tube([point(s, t) for t in ts], .0043, "black", n=7)
        if not burnt:
            m.tube([point(s*.784, t) for t in ts], .002, "reflect", n=6)
    m.tube([point(u, 0) for u in us], .009, "rust" if burnt else "steel")
    if burnt:
        # Streaks follow the bent steel instead of a flat overlay.
        for u in (-.81, -.78, -.353, .19, .21, .36, .69):
            m.tube([point(u+.008*sin(t*23), t) for t in ts[:17]], .003,
                   "rust" if u < 0 else "gunmetal", n=6)
        scale_flakes(m, point, [(-.29, .043, .155, .017), (.547, .104, .119, .048),
                               (-.627, .239, .16, .014), (.11, .495, .162, .028),
                               (.737, .735, .066, .132)], (0, 0, 1), 131)


def cabin(m, burnt, paint):
    def glass(u, t):
        x = u*(.787-.156*t)
        y = -1.012+.689*t+(.103-.032*t)*u*u
        z = .937+.446*t+.021*sin(t*pi)-.021*u*u
        return x, y, z

    us = [2*t-1 for t in steps(24)]
    ts = steps(8)
    skin(m, [[glass(u, t) for u in us] for t in ts], (0, .019, -.012), "glass")
    for t in (0, 1):
        m.tube([glass(u, t) for u in us], .022, "black")
    # The same roof and glazing continue a few millimetres into the wallpaper.
    roof = []
    for t in steps(6):
        row = []
        for u in us:
            x, y, z = glass(u, 1.)
            row.append((x*1.042, (y-.016)*(1-t)+WALL*t, z+.019+.054*(2*t-t*t)-.014*u*u))
        roof.append(row)
    skin(m, roof, (0, 0, -.053), paint)
    for s in SIDES:
        def sideglass(t, k):
            x, y, z = glass(s, t)
            return x+s*(.024+.023*k), (y+.049)*(1-k)+WALL*k, z+.035*k*t
        skin(m, [[sideglass(t, k) for k in steps(4)] for t in ts],
             (-s*.019, 0, 0), "glass")
        m.tube([glass(s, t) for t in ts], .028, "black")
        m.tube([sideglass(t, 0) for t in ts], .023, "black")
        m.tube([(x+s*.019, y+.012, z+.009) for x, y, z in
                (glass(s, t) for t in ts)], .035, paint, n=14)
        m.tube([sideglass(1, k) for k in steps(6)], .018, "gunmetal" if burnt else "steel")
        if not (burnt and s > 0):
            m.tube([(s*.818, -.737, .963), (s*.859, -.74, .962),
                    (s*.909, -.702, .996), (s*.955, -.661, 1.005)], .021, "black")
            m.ell((s*.96, -.686, 1.024), (.118, .075, .067), paint, n=16)
            m.ell((s*.96, -.641, 1.021), (.109, .036, .063), "black", n=16)
            m.ell((s*.964, -.622, 1.021), (.094, .023, .052), "steel", n=16)
        else:
            m.tube([(.818, -.737, .963), (.883, -.737, .957), (.922, -.717, .903),
                    (.936, -.74, .81), (.922, -.791, .758)], .006, "black")
            m.ell((.985, -.793, .738), (.093, .056, .046), "black", n=16)
            m.ell((.994, -.835, .74), (.074, .025, .031), "gunmetal", n=12)
    # Pressed cowl slots and two articulated wipers sit proud of the curved glass.
    m.box((0, -.967, .919), (1.478, .133, .036), "rubber", .014)
    for i in range(-20, 21):
        m.box((i*.028, -.996, .938), (.012, .051, .004), "black")
    for u, v, slope in ((-.875, -.45, .09), (-.064, .405, .33 if burnt else .084)):
        a = glass(u, .021)
        x, y, z = glass(v, slope)
        m.rod((a[0], a[1]-.017, a[2]+.007), (x, y-.031, z+.025), .008, "gunmetal", n=8)
        m.tube([(x, y-.02, z+.017) for x, y, z in
                (glass(v+(t-.5)*.71, slope+.033*(t-.5)) for t in steps(8))],
               .008, "black", n=7)
    if burnt:
        rng = Random(221)
        for u, t in ((-.43, .39), (.49, .69)):
            for i in range(11):
                angle = tau*i/11+rng.uniform(-.21, .21)
                path = []
                for k in range(rng.randint(3, 11)):
                    a = u+.052*k*cos(angle)+(rng.uniform(-.012,.012) if k else 0)
                    b = t+.092*k*sin(angle)+(rng.uniform(-.026,.026) if k else 0)
                    if abs(a) > .99 or not 0 < b < 1:
                        break
                    x, y, z = glass(a, b)
                    path.append((x, y-.001, z+.001))
                m.tube(path, .002, "neutral" if i % 3 else "black", n=5)
                if len(path) > 4:
                    x, y, z = glass(a*.62+u*.38, b*.62+t*.38)
                    m.rod(path[2], (x, y-.001, z+.001), .0016, "black", r2=.0006, n=5)


def nose(x):
    return -2.338+.099*(x/.87)**2+.071*(x/.87)**8


def trim(m, left, right, z, height, d, color, depth=.016, count=24):
    rows = []
    for t in steps(count):
        x = left+(right-left)*t
        y = nose(x)-d
        rows.append([(x, y, z-height*.5), (x, y, z+height*.5),
                     (x, y+depth, z+height*.5), (x, y+depth, z-height*.5)])
    sections(m, rows, color, False)


def fascia(m, burnt, paint):
    # Wrap the impact beam around the valance and roll the top and lower returns.
    profile = ((.176, -.063), (.183, .025), (.209, .062), (.278, .09),
               (.304, .112), (.355, .112), (.377, .09), (.436, .073),
               (.458, .043), (.453, -.095), (.239, -.123))
    sections(m, [[(x, nose(x)-d, z) for z, d in profile]
                 for x in (.891*(2*t-1) for t in steps(36))], paint)
    trim(m, -.884, .884, .33, .074, .121, "black", .041, 44)
    trim(m, -.876, .876, .375, .009, .102, "gunmetal" if burnt else "steel")
    trim(m, -.399, .399, .236, .078, .093, "black", .048)
    for i in range(-7, 8):
        x = i*.05
        m.box((x, nose(x)-.096, .236), (.009, .013, .077), "gunmetal")
    for s in SIDES:
        m.box((s*.858, -2.104, .329), (.099, .183, .249), paint, .024)
        m.box((s*.901, -2.082, .331), (.039, .233, .071), "black", .009)
        trim(m, s*.523, s*.751, .253, .074, .092, "black", .034)
        if not burnt:
            trim(m, s*.551, s*.726, .256, .046, .096, "glass", .013)
    trim(m, -.874, .874, .576, .282, -.011, paint, .162, 32)
    trim(m, -.386, .386, .584, .237, .012, "gunmetal" if burnt else "steel", .047)
    trim(m, -.372, .372, .584, .208, .02, "black", .014)
    if burnt:
        for i in range(-24, 25):
            x = i*.015
            m.box((x, nose(x)-.022, .584), (.005, .01, .2), "gunmetal" if i%7 else "rust")
        for z in (.511, .641):
            m.tube([(x, nose(x)-.037, z+.016*sin(13*x)) for x in
                    (.742*t-.371 for t in steps(16))], .012, "rust", n=8)
        for x in (-.34, .27):
            m.tube([(x, -2.317, .67), (x+.039, -2.371, .729), (x-.019, -2.295, .812),
                    (x-.161, -2.181, .825), (x-.224, -1.937, .731)], .017, "rubber")
    else:
        for i in range(7):
            trim(m, -.371, .371, .493+.03*i, .009, .03, "steel")
        for i in range(-5, 6):
            x = i*.063
            m.box((x, nose(x)-.024, .585), (.006, .011, .198), "gunmetal")
    # Blank pressed number plate holder, not a readable label.
    if not burnt:
        m.box((0, -2.456, .346), (.395, .021, .128), "gunmetal", .009)
        m.box((0, -2.469, .346), (.367, .008, .103), "neutral", .003)
        for s in SIDES:
            m.rod((.158*s, -2.471, .376), (.158*s, -2.478, .376), .006, "steel", n=8)
    for s in SIDES:
        trim(m, s*.41, s*.847, .59, .201, .013, "black", .033)
        for i, (a, b) in enumerate(((.425, .57), (.585, .751), (.764, .837))):
            trim(m, s*a, s*b, .592, .172, .022, "gunmetal", .015)
            x = s*(a+b)*.5
            if burnt and (s > 0 or i == 1):
                m.rod((x, nose(x)-.02, .591), (x, nose(x)-.034, .591),
                      min((b-a)*.41,.068), "black", n=16)
                m.rod((x, nose(x)-.027, .591), (x, nose(x)-.05, .591), .021, "rust", n=10)
                continue
            trim(m, s*(a+.008), s*(b-.008), .591, .147, .031,
                 "rust" if i == 2 else ("glass" if burnt else "reflect"), .016)
            for j in range(1, 10):
                u = s*(a+.008+(b-a-.016)*j/10)
                m.rod((u, nose(u)-.032, .523), (u, nose(u)-.032, .66),
                      .0022, "brass" if i == 2 else "steel", n=6)


def impact(m):
    """One folded front corner, stove-in roof and grounded, nose-down attitude."""
    for v in m.bm.verts:
        x, y, z = v.co
        hit = max(0., (x+.25)/1.16)**1.65 * max(0., (-y-1.76)/.72)**2
        y += .262*hit
        z += hit*(.203+.059*sin(x*16))
        roof = max(0., (z-1.)/.45)
        z -= roof*(.246*exp(-((x-.31-y*.23)/.41)**2)+.051*exp(-((x+.33)/.13)**2))
        # Preserve a flush cut at the wall; the nose takes the pitch in full.
        y += .255*(.436-z)*min(1., max(0., -y/.99))
        v.co = (x, y, z+.325*y+.105*x)
    floor = min(v.co.z for v in m.bm.verts)
    for v in m.bm.verts:
        v.co.z -= floor


def build(m, burnt=False):
    paint = "rubber" if burnt else "white"
    m.box((0, -1.104, .421), (1.318, 2.218, .509), "black", .056)
    m.box((0, -.481, .786), (1.536, .98, .254), paint, .031)
    m.box((0, -1.582, .653), (1.302, 1.02, .128), "gunmetal", .025)
    for s in SIDES:
        wheel(m, s, burnt)
        wing(m, s, paint, burnt)
    hood(m, burnt, paint)
    cabin(m, burnt, paint)
    fascia(m, burnt, paint)
    if burnt:
        impact(m)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, damaged in (("SM_LD_IngressSedan", False), ("SM_LD_IngressBurnt", True)):
        model = Model()
        build(model, damaged)
        bounds = [(min(v.co[i] for v in model.bm.verts), max(v.co[i] for v in model.bm.verts))
                  for i in range(3)]
        print(name, "UE bounds", [(round(a, 5), round(b, 5)) for a, b in bounds])
        if (max(abs(x) for x in bounds[0]) > 1.08 or bounds[1][0] < -2.5
                or bounds[1][1] > .022 or abs(bounds[2][0]) > .00001 or bounds[2][1] >= 2.45):
            raise ValueError("Vehicle outside wall placement envelope")
        model.export(name)

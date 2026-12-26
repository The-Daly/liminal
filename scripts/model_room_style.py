"""Personal-room display pieces. Metres, +X towards the viewer."""

from math import cos, pi, sin, sqrt, tau

from expedition_mesh import Model, bpy


def _skin(m, rings, color, loop=False):
    """Join sampled fabric sections; a returned lip can close onto its first ring."""
    n = len(rings[0])
    faces = []
    for i in range(len(rings) if loop else len(rings)-1):
        a, b = i*n, (i+1) % len(rings)*n
        for j in range(n):
            k = (j+1) % n
            faces.append((a+j, a+k, b+k, b+j))
    if not loop:
        faces.extend((tuple(reversed(range(n))), tuple(range(len(rings)*n-n, len(rings)*n))))
    m._surface(color, [v for ring in rings for v in ring], faces)


class _Drape:
    """Rows of (drop from hook, X, Y, depth radius, half-width, fold amplitude)."""

    def __init__(self, m, rows, n=48):
        self.rows = rows
        rings = [[self._point(row, sin(j*tau/n), 1 if cos(j*tau/n) >= 0 else -1)
                  for j in range(n)] for row in reversed(rows)]
        _skin(m, rings, "fabric")

    @staticmethod
    def _point(row, u, side):
        d, x, y, depth, width, ripple = row
        fold = sin(14*u+4*d) + .53*sin(23*u-6*d) + .3*cos(9*u+17*d)
        return (x+side*(depth+ripple*fold)*max(0., 1-u*u)**.39, y+width*u, -d)

    def front(self, u, d, offset=0.):
        for a, b in zip(self.rows, self.rows[1:]):
            if a[0] <= d <= b[0]:
                t = (d-a[0])/(b[0]-a[0])
                p, q = self._point(a, u, 1), self._point(b, u, 1)
                return p[0]+t*(q[0]-p[0])+offset, p[1]+t*(q[1]-p[1]), -d
        raise ValueError(f"Outside cloth at {d}")

    def seam(self, m, left, right, d, radius, color, count=20):
        m.tube([self.front(left+(right-left)*i/count, d) for i in range(count+1)],
               radius, color, n=6)


def _hanger(m, neck):
    m.rod((0., 0., -.055), (.023, 0., -.055), .055, "leather", .048)
    m.rod((.017, 0., -.055), (.151, 0., -.055), .04, "brass")
    m.rod((.148, 0., -.055), (.164, 0., -.055), .045, "brass", .036)
    hook = [(.127, .047, -.069)]
    hook.extend((.127, .047*cos(i*pi/12), -.055+.047*sin(i*pi/12)) for i in range(13))
    m.tube(hook+[(.127, -.043, -.079), (.127, 0., -.111), (.127, 0., -neck)],
           .008, "steel", n=8)
    m.rod((.127, 0., -neck), (.127, 0., .035-neck), .016, "brass", .012)
    for s in (-1, 1):
        m.tube([(.127, 0., -neck), (.126, s*.069, -neck-.012),
                (.135, s*.232, -neck-.081), (.145, s*.296, -neck-.112),
                (.148, s*.3, -neck-.137), (.14, s*.256, -neck-.153)],
               .025, "leather", n=10)
    m.rod((.14, -.26, -neck-.153), (.14, .26, -neck-.153), .012, "leather")
    m.rod((.147, 0., -neck), (.156, 0., -neck), .009, "brass", n=10)


def _snap(m, p, radius=.012):
    x, y, z = p
    m.rod((x-.005, y, z), (x+.006, y, z), radius, "brass", radius*.87, n=10)


def _sleeve(m, s, coat):
    top, end = (.25, 1.04) if coat else (.332, 1.35)
    def drop(t):
        return top+(end-top)*t

    rows = [(drop(t), x, y*s, depth, width, fold) for t, x, y, depth, width, fold in (
        (0., .145, .258, .041, .042, .001), (.035, .146, .292, .079, .082, .003),
        (.103, .148, .327, .105, .105, .004), (.24, .149, .356, .097, .094, .004),
        (.39, .16, .374, .091, .074, .006), (.5, .171, .373, .079, .071, .003),
        (.54, .181, .366, .094, .08, .006), (.568, .186, .363, .08, .077, .003),
        (.66, .197, .34, .086, .091, .004), (.804, .224, .328, .086, .092, .005),
        (.86, .227, .321, .092, .089, .006), (.9, .229, .318, .072, .068, .003),
        (.92, .23, .316, .069, .067, .002), (.986, .232, .312, .066, .065, .002),
        (1., .232, .312, .062, .061, .001))]
    arm = _Drape(m, rows, 24)
    if coat:
        for t in (.914, .971):
            arm.seam(m, -.93, .93, drop(t), .004, "leather", 10)
        _snap(m, arm.front(.36*s, drop(.94)))
    else:
        for t in (.773, .807, .89):
            arm.seam(m, -.96, .96, drop(t), .006, "khaki", 12)
        for i in range(-5, 6):
            m.tube([arm.front(i*.17, drop(t)) for t in (.913, .986, .995)],
                   .0035, "fabric", n=5)


def sweater(m):
    _hanger(m, .238)
    body = _Drape(m, [
        (.287, .137, 0., .068, .112, .002), (.317, .138, 0., .089, .205, .003),
        (.362, .145, 0., .108, .306, .004), (.418, .145, 0., .119, .319, .004),
        (.52, .148, 0., .115, .302, .005), (.648, .15, 0., .108, .286, .006),
        (.811, .148, .003, .096, .276, .008), (.978, .156, -.006, .107, .283, .01),
        (1.097, .161, -.006, .121, .292, .009), (1.147, .161, -.005, .103, .27, .006),
        (1.163, .162, -.004, .094, .26, .003), (1.251, .166, 0., .089, .259, .003),
        (1.265, .166, 0., .082, .254, .002)])
    for s in (-1, 1):
        _sleeve(m, s, False)
    # A turned crew neck, with a lower front edge and a ribbed welt.
    angles = [tau*i/64 for i in range(64)]
    _skin(m, [[(.146+rx*cos(t), ry*sin(t), -d-.036*cos(t)+.002*cos(24*t))
               for t in angles] for d, rx, ry in (
        (.347, .108, .157), (.296, .102, .135), (.285, .092, .124),
        (.291, .077, .109), (.337, .076, .106))], "fabric", loop=True)
    m.tube([(.147+.104*cos(t), .136*sin(t), -.309-.036*cos(t))
            for t in angles+[tau]], .005, "khaki", n=6)
    # A contrasting knitted yoke over five paired twisting cables.
    for d in (.43, .553, .574, 1.15):
        body.seam(m, -.94, .94, d, .005, "khaki", 32)
    for sign in (-1, 1):
        m.tube([body.front(i*.075, .492+sign*.038*cos(i*pi/2), .002)
                for i in range(-12, 13)], .006, "khaki", n=6)
    for band in range(-2, 3):
        for sign in (-1, 1):
            points = []
            for i in range(49):
                phase = i*pi/6 + band*pi
                points.append(body.front(.321*band+sign*.048*sin(phase),
                                         .598+.53*i/48, .005+sign*.006*cos(phase)))
            m.tube(points, .007, "fabric", n=6)
    for i in range(-17, 18):
        m.tube([body.front(i*.054, d) for d in (1.164, 1.25, 1.26)], .004, "fabric", n=5)


def _panel(m, body, boundary, color):
    # A turned edge on a separate cloth flap, fitted to the underlying drape.
    outer = [body.front(u, d, lift) for u, d, lift in boundary]
    inner = [body.front(u, d, -.007) for u, d, _ in boundary]
    _skin(m, [inner, outer], color)
    m.tube(outer+[outer[0]], .003, "leather", n=5)


def coat(m):
    _hanger(m, .144)
    body = _Drape(m, [
        (.176, .139, 0., .075, .112, .002), (.208, .142, 0., .087, .19, .003),
        (.268, .144, 0., .111, .318, .003), (.355, .143, 0., .118, .321, .004),
        (.474, .142, 0., .111, .306, .004), (.601, .143, 0., .093, .266, .004),
        (.656, .146, 0., .089, .259, .003), (.726, .147, 0., .098, .281, .006),
        (.891, .149, 0., .107, .306, .009), (1.045, .153, 0., .113, .33, .011),
        (1.216, .157, .002, .118, .351, .012), (1.33, .16, .004, .126, .37, .012),
        (1.35, .158, .004, .121, .367, .011)])
    for s in (-1, 1):
        _sleeve(m, s, True)
        _panel(m, body, [(s*u, d, h) for u, d, h in (
            (.07, .193, .018), (.75, .232, .02), (.58, .332, .034),
            (.71, .343, .024), (.094, .514, .023), (.02, .326, .01))], "fabric")
        _panel(m, body, [(s*u, d, h) for u, d, h in (
            (.29, .816, .018), (.76, .752, .02), (.77, .82, .022),
            (.35, .88, .021), (.29, .856, .018))], "fabric")
        _snap(m, body.front(s*.49, .835, .022), .01)
        for d in (.446, .553, .731, .878, 1.03, 1.181):
            _snap(m, body.front(s*.205, d, .004))
    m.tube([body.front(.109, r[0], .004) for r in body.rows[3:-1]], .004, "leather", n=6)
    for d in (.594, .666, 1.329):
        body.seam(m, -.97, .97, d, .004, "leather", 32)
    m.loft([(.145, 0., -d, rx, ry) for d, rx, ry in (
        (.663, .1, .267), (.655, .104, .271), (.602, .104, .271), (.595, .101, .267))],
        "fabric", n=40)
    m.tube([(.259, y, z) for y, z in ((-.063, -.668), (.063, -.668), (.063, -.591),
            (-.063, -.591), (-.063, -.668))], .007, "brass", n=8)
    m.rod((.259, -.06, -.63), (.259, .021, -.63), .005, "brass", n=8)
    for i in range(3):
        y = .094+.033*i
        x = .145+.104*sqrt(1-(y/.271)**2)
        m.rod((x-.002, y, -.63), (x+.003, y, -.63), .006, "leather", n=8)


def hat(m):
    # Turned stand with a brass foot and a dark rounded support under the brim.
    m.loft([(0., 0., z, r, r) for z, r in (
        (0., .122), (.009, .129), (.021, .124), (.031, .105),
        (.034, .064), (.048, .041), (.06, .032))], "leather")
    m.rod((0., 0., .012), (0., 0., .017), .129, "brass")
    m.rod((0., 0., .05), (0., 0., .167), .019, "brass", .015)
    m.ell((0., -.014, .202), (.131, .148, .067), "leather")
    # Gradually roll the crown's section through a half-turn into the drooping tip.
    rings = []
    for y, z, rx, ry, angle in (
        (-.034, .193, .146, .17, 0), (-.034, .235, .151, .171, 0),
        (-.034, .261, .14, .155, 0), (-.039, .282, .144, .156, 0),
        (-.041, .302, .127, .134, 0), (-.037, .349, .106, .117, .16),
        (-.021, .395, .088, .094, .53), (.01, .425, .076, .074, 1.01),
        (.053, .446, .066, .054, pi/2), (.097, .437, .054, .05, 1.98),
        (.137, .405, .043, .04, 2.54), (.154, .367, .03, .028, 2.92),
        (.164, .324, .016, .014, pi)):
        ring = []
        for j in range(40):
            t = j*tau/40
            r = 1+.055*sin(6*t+z*24)+.031*sin(10*t+z*16)
            v = ry*sin(t)*(1+(r-1)*cos(angle))
            ring.append((rx*cos(t)*r, y+v*cos(angle), z-v*sin(angle)))
        rings.append(ring)
    _skin(m, rings, "fabric")

    # Plush rolled fur: the silhouette and small ridges vary around the crown.
    rings = []
    for i in range(12):
        a = i*tau/12
        ring = []
        for j in range(112):
            t = j*tau/112
            fuzz = .003*sin(27*t+2*a)+.002*cos(43*t-3*a)
            ring.append(((.146+.023*cos(a)+fuzz)*cos(t),
                         -.032+(.17+.023*cos(a)+fuzz*cos(t))*sin(t),
                         .211+(.041+fuzz)*sin(a)+.007*sin(3*t)))
        rings.append(ring)
    _skin(m, rings, "white", loop=True)
    puff = []
    for i in range(1, 22):
        a = i*pi/22-pi/2
        ring = []
        for j in range(40):
            t = tau*j/40
            r = .057+.004*cos(11*t+5*a)*sin(16*a)+.002*sin(17*t-9*a)
            ring.append((r*cos(a)*cos(t), .166+r*cos(a)*sin(t), .298+r*sin(a)))
        puff.append(ring)
    _skin(m, puff, "white")


def curio(m):
    # Leather case, Bakelite baffle and individual louvers over a round speaker.
    for s in (-1, 1):
        m.box((0., s*.153, .013), (.135, .06, .026), "rubber", .006)
    m.box((0., 0., .146), (.169, .434, .255), "leather", .023)
    m.box((.078, 0., .145), (.024, .411, .229), "brass", .01)
    m.box((.086, 0., .145), (.017, .402, .218), "gunmetal", .008)
    m.rod((.092, -.085, .144), (.099, -.085, .144), .099, "brass", n=36)
    m.rod((.098, -.085, .144), (.101, -.085, .144), .093, "black", n=36)
    for i in range(-9, 10):
        half = sqrt(.092**2-(.0095*i)**2)
        m.rod((.102, -.085-half, .144+i*.0095), (.102, -.085+half, .144+i*.0095),
              .0026, "steel", n=6)
    for side in (-1, 1):
        m.box((.105, -.085+side*.055, .144), (.006, .006, .155), "brass")
    m.rod((.102, -.085, .144), (.108, -.085, .144), .029, "gunmetal", n=20)
    m.rod((.106, -.085, .144), (.11, -.085, .144), .021, "brass", n=20)
    m.ell((.111, -.085, .144), (.006, .012, .012), "amber", n=12)
    # A single needle marks the otherwise unlabelled frequency band.
    m.box((.097, .103, .196), (.014, .164, .087), "brass", .006)
    m.box((.103, .103, .196), (.008, .153, .074), "glass", .003)
    for i in range(29):
        h = .02 if i % 4 == 0 else .009
        m.box((.108, .033+i*.005, .219-h/2), (.003, .0016, h), "khaki")
    for z in (.176, .189):
        m.box((.108, .103, z), (.003, .141, .002), "khaki")
    m.box((.11, .127, .195), (.003, .003, .057), "amber")
    for y, r in ((.057, .027), (.14, .038)):
        m.rod((.094, y, .1), (.105, y, .1), r+.006, "brass", n=24)
        m.rod((.103, y, .1), (.133, y, .1), r, "rubber", n=24)
        for j in range(18):
            t = tau*j/18
            a, b = y+r*sin(t), .1+r*cos(t)
            m.rod((.108, a, b), (.131, a, b), .0017, "gunmetal", n=5)
        m.rod((.131, y, .1), (.136, y, .1), r*.78, "steel", n=20)
        m.box((.137, y, .1+r*.52), (.0025, .003, r*.52), "black")
    for s in (-1, 1):
        m.box((0., s*.159, .28), (.049, .037, .024), "brass", .004)
        m.rod((.022, s*.159, .28), (.029, s*.159, .28), .007, "black", n=8)
    m.tube([(0., y, z) for y, z in ((-.159, .286), (-.159, .311), (-.15, .328),
            (-.131, .336), (.131, .336), (.15, .328), (.159, .311), (.159, .286))],
           .011, "leather", n=10)
    m.rod((0., -.117, .336), (0., .117, .336), .014, "rubber", n=16)
    for i in range(5):
        m.box((.045, .018+i*.025, .276), (.027, .019, .016),
              "brass" if i == 3 else "black", .002)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, author in (("Sweater", sweater), ("Coat", coat), ("Hat", hat), ("Curio", curio)):
        model = Model()
        author(model)
        model.export("SM_LD_"+name)

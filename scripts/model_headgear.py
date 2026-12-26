"""Wearable winter hat. Origin is 15 mm below the skull summit, facing -X."""

from math import cos, pi, sin, tau

from expedition_mesh import Model, bpy


def _join(m, rings, color, rolled=False):
    n = len(rings[0])
    faces = []
    for i in range(len(rings) if rolled else len(rings)-1):
        a, b = i*n, (i+1) % len(rings)*n
        for j in range(n):
            k = (j+1) % n
            faces.append((a+j, a+k, b+k, b+j))
    if not rolled:
        faces.extend((tuple(reversed(range(n))), tuple(range(len(rings)*n-n, len(rings)*n))))
    m._surface(color, [p for ring in rings for p in ring], faces)


def _crown(m):
    # The first two sections return inside the cuff, leaving room for the skull.
    # Successive sections pitch backwards over the fold, then down to the tassel.
    # X, Y, Z, fore-aft radius, lateral radius, pitch, gathering.
    sections = (
        (0., 0., .026, .071, .067, 0., 0.),
        (0., 0., .011, .088, .081, 0., 0.),
        (0., 0., .012, .109, .098, 0., .001),
        (0., 0., .031, .104, .096, 0., .003),
        (.003, 0., .044, .107, .099, 0., .003),
        (.006, .001, .058, .097, .091, .018, .004),
        (.009, .002, .081, .091, .086, .10, .004),
        (.021, .005, .108, .080, .076, .31, .003),
        (.044, .009, .132, .067, .069, .69, .003),
        (.073, .014, .147, .055, .060, 1.05, .002),
        (.105, .020, .152, .047, .053, 1.54, .002),
        (.139, .026, .144, .041, .045, 2.10, .002),
        (.164, .031, .127, .034, .036, 2.53, .002),
        (.177, .035, .096, .024, .026, 2.86, .001),
        (.181, .039, .062, .013, .013, 3.03, 0.),
    )
    rings = []
    for i, (x, y, z, rx, ry, angle, gather) in enumerate(sections):
        ring = []
        for j in range(80):
            t = j*tau/80
            # Narrow raised knit ribs over broad, travelling compression folds.
            fold = sin(6*t-.29*i) + .48*sin(9*t+.41*i) + .21*cos(24*t+.1*i)
            u = (rx+gather*fold)*cos(t)
            v = (ry+gather*fold)*sin(t)
            ring.append((x+u*cos(angle), y+v, z-u*sin(angle)))
        rings.append(ring)
    _join(m, rings, "fabric")


def _cuff(m):
    # A hollow roll, swept up at the brow to clear the field visor.
    rings = []
    for i in range(12):
        a = i*tau/12
        ring = []
        for j in range(112):
            t = j*tau/112
            tuft = .0016*sin(31*t+2*a) + .0011*cos(47*t-3*a)
            x = (.108+.024*cos(a)+tuft*sin(t))*cos(t)
            y = (.096+.024*cos(a)+tuft*cos(t))*sin(t)
            lift = -.004*cos(t)
            z = lift+(.031+tuft*cos(a))*sin(a)
            ring.append((x, y, z))
        rings.append(ring)
    _join(m, rings, "white", rolled=True)


def _pompom(m):
    rings = []
    for i in range(1, 18):
        a = i*pi/18-pi/2
        ring = []
        for j in range(36):
            t = j*tau/36
            tuft = .003*sin(11*t+4*a)*cos(13*a) + .0017*cos(15*t-7*a)
            r = .038 + tuft*cos(a)
            ring.append((.184+r*cos(a)*cos(t), .040+r*cos(a)*sin(t),
                         .044+r*sin(a)))
        rings.append(ring)
    _join(m, rings, "white")


def build(m):
    _crown(m)
    _cuff(m)
    _pompom(m)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hat = Model()
    build(hat)
    hat.export("SM_LD_WornHat")

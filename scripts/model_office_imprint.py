"""The desk is gone. Only the shelter of its top and the feet remain in the pile."""

from math import atan2, cos, exp, hypot, sin, tau
from random import Random


# Linear field tints before the M_Field grain pass. Edge matches the mean
# world-aligned carpet; the rust is absorbed dye, not reflective metal.
FINISHES = {
    "imprint_edge":   (.276, .203, .066, .92, 0),
    "imprint_dry":    (.308, .231, .085, .97, 0),
    "imprint_fiber":  (.339, .256, .099, .98, 0),
    "imprint_press":  (.201, .142, .046, .86, 0),
    "imprint_wick":   (.245, .121, .038, .93, 0),
    "imprint_oxide":  (.153, .058, .019, .92, 0),
}

NAME = "SM_LD_Imprint"
CY = -.394
FEET = ((-.556, -.139), (.553, -.141), (-.553, -.646), (.556, -.644))
CLEAN = 3


def ease(x):
    x = min(1., max(0., x))
    return x*x*(3.-2.*x)


def perimeter(t):
    # A little more traffic reached the front where the chair used to be.
    x, y = cos(t), sin(t)
    scale = (x**12 + y**12)**(-1/12)
    fray = .011*sin(19*t) + .009*cos(38*t) + .006*sin(71*t+1)
    rubbed = .125*exp(-((x+.095)/.32)**2) if y < 0 else 0.
    return .673*x*scale*(1+fray), CY+.348*y*scale*(1+1.45*fray-rubbed)


def pressure(x, y):
    """Rounded rectangular desk glides. Distances are in units of one half-pad."""
    i = (x > 0) + 2*(y < CY)
    a, b = FEET[i]
    u, v = (x-a)/.030, (y-b)/.026
    return i, (abs(u)**3.5 + abs(v)**3.5)**(1/3.5), atan2(v, u)


def nap(x, y):
    i, d, t = pressure(x, y)
    along = sin(x*24+y*7) + .55*cos(y*55-x*12) + .27*sin(x*130+y*18)
    height = .00275 + .00018*along + .00016*sin(222*x + 77*y)
    if d < 2:
        # A flattened floor, a sloping shoulder, then a lip of displaced yarn.
        h = .00053 + (height-.00053)*ease((d-.70)/.45)
        return h + .00073*exp(-((d-1.19)/.21)**2), 1.
    a, b = perimeter(atan2((y-CY)/.348, x/.673))
    inset = hypot(a-x, b-y)
    dryness = ease((inset + .012*along)/.10)
    return .00045 + (height-.00045)*ease(inset/.052), dryness


def dye(x, y, rng):
    i, d, t = pressure(x, y)
    if d < 2:
        if i != CLEAN:
            # One-sided seepage and breaks in the transfer, not three printed rings.
            bleed = .22*sin(t+3*i) + .13*cos(4*t+i) + .09*sin(9*t+2*i)
            q = rng.random()
            if .64 < d < 1.02+.29*bleed and q < .68+.28*sin(t*3+i):
                return "imprint_oxide"
            if d < 1.35+bleed and q < (.44 if d < .63 else .91):
                return "imprint_wick"
        if d < .97:
            return "imprint_press"
        if d < 1.15:
            return "imprint_edge"
        if d < 1.33 and rng.random() < .63:
            return "imprint_fiber"
    _, dryness = nap(x, y)
    if rng.random() > dryness:
        return "imprint_edge"
    return "imprint_dry"


def felt(m, rng):
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt

    # Constrain only the perimeter. Sample much more finely under each foot
    # than in the open spans, so all four hollows belong to the same skin.
    count = 480
    points = []
    for j in range(count):
        x, y = perimeter(tau*j/count)
        q = rng.uniform(.965, 1.018) - .047*rng.random()**7
        points.append(Vector((x*q, CY+(y-CY)*q)))
    for j in range(35):
        for k in range(67):
            x = (k-33+rng.uniform(-.38,.38))*.021
            y = CY+(j-17+rng.uniform(-.38,.38))*.021
            if pressure(x, y)[1] > 2.1:
                points.append(Vector((x, y)))
    for x, y in FEET:
        points.append(Vector((x, y)))
        for radius, segments in ((.38, 11), (.65, 20), (.79, 31), (.94, 36),
                                 (1.06, 40), (1.19, 40), (1.34, 36), (1.53, 32),
                                 (1.81, 28), (2.07, 22)):
            for j in range(segments):
                t = tau*(j+rng.uniform(-.31,.31))/segments
                a, b = cos(t), sin(t)
                r = (radius+rng.uniform(-.027,.027))/(abs(a)**3.5+abs(b)**3.5)**(1/3.5)
                points.append(Vector((x+.030*r*a, y+.026*r*b)))

    xy, _, triangles, *_ = delaunay_2d_cdt(points, [], [list(range(count))], 1, .00025, False)
    slots = {key: m.slots.setdefault(key, len(m.slots)) for key in FINISHES}
    bm = m.bm
    vertices = {}
    for tri in triangles:
        for index in tri:
            if index not in vertices:
                x, y = xy[index]
                vertices[index] = bm.verts.new((x, y, nap(x,y)[0]))
        face = bm.faces.new([vertices[index] for index in tri])
        p = face.calc_center_median()
        face.material_index = slots[dye(p.x, p.y, rng)]
        face.smooth = True

    # Close toward a single floor contact rather than extruding a visible hem.
    center = bm.verts.new((0, CY, 0))
    border = [e for e in bm.edges if e.is_boundary]
    for e in border:
        for v in e.verts:
            v.co.z = .00012
        face = bm.faces.new((*e.verts, center))
        face.material_index = slots["imprint_edge"]


def tuft(m, x, y, angle, length, width, z, color):
    # A tapered, bent bundle. Sink both ends into the pile.
    dx, dy = cos(angle), sin(angle)
    a, b = dx*length*.5, dy*length*.5
    r = width*.5
    m._surface(color, [(x-a,y-b,.00013), (x-dy*r,y+dx*r,z*.73),
                       (x,y,z), (x+dy*r,y-dx*r,z*.73), (x,y,.00009),
                       (x+a,y+b,.00015)],
               [(tip, j, j%4+1) for tip in (0,5) for j in range(1,5)])


def build(m):
    rng = Random(7831)
    felt(m, rng)
    # Tufts on the boundary leave gaps where the real carpet shows through.
    for j in range(325):
        t = tau*(j+rng.random())/325
        x, y = perimeter(t)
        spread = rng.uniform(.94, 1.024)
        for _ in range(rng.randint(1,4)):
            u = x*spread + rng.uniform(-.007,.007)
            v = CY + (y-CY)*spread + rng.uniform(-.006,.006)
            tuft(m, u, v, t+rng.uniform(-.8,.8), rng.uniform(.009,.036),
                 rng.uniform(.0013,.004), rng.uniform(.0015,.0034),
                 rng.choice(("imprint_edge","imprint_dry","imprint_dry","imprint_fiber")))

    # Bent strands run together in short sweeps. Avoid crossing the dents.
    for _ in range(620):
        x, y = rng.uniform(-.64,.64), CY+rng.uniform(-.30,.30)
        if pressure(x,y)[1] < 2.1:
            continue
        z, dry = nap(x,y)
        if dry < .42:
            continue
        t = 1.37 + .38*sin(12*x+y*8) + rng.uniform(-.24,.24)
        tuft(m, x, y, t, rng.uniform(.010,.029), rng.uniform(.0017,.0038),
             z+rng.uniform(.0006,.00145), rng.choice(("imprint_edge","imprint_fiber")))
    for i, (a,b) in enumerate(FEET):
        for _ in range(50):
            t = rng.random()*tau
            r = rng.uniform(1.15,1.88)
            x, y = a+.031*r*cos(t), b+.028*r*sin(t)
            color = "imprint_fiber" if i == CLEAN or rng.random() < .4 else "imprint_wick"
            tuft(m,x,y,t+rng.uniform(-.4,.4),rng.uniform(.006,.014),.0019,
                 nap(x,y)[0]+.00095,color)


if __name__ == "__main__":
    from expedition_mesh import Model, bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model()
    build(model)
    model.export(NAME)

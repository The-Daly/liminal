"""Field medical cot, metres, head +Y, drop on -X, origin at floor centre.

Run py -3.13 scripts/model_cot.py to generate Saved/Models/SM_LD_Cot.fbx.
"""

from math import cos, exp, pi, sin, sqrt
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from model_service_props import export_assets


def _cloth(m, point, us, vs, color):
    """Join two contoured skins along their common perimeter, leaving a soft welt."""
    width = len(vs)
    count = len(us)*width
    verts = [point(u, v, face) for face in (1, -1) for u in us for v in vs]
    faces = []
    for i in range(len(us)-1):
        for j in range(width-1):
            a = i*width + j
            quad = (a, a+width, a+width+1, a+1)
            faces.append(quad)
            faces.append(tuple(k+count for k in reversed(quad)))
    rim = (list(range(0, count-width, width)) + list(range(count-width, count-1))
           + list(range(count-1, width-1, -width)) + list(range(width-1, 0, -1)))
    for a, b in zip(rim, rim[1:]+rim[:1]):
        faces.append((b, a, a+count, b+count))
    m._surface(color, verts, faces)


def _soft_axis(n):
    # Extra samples at the rolled edges where the curvature is greatest.
    return [-cos(pi*i/n) for i in range(n+1)]


def _stitches(m, path, count, color="white"):
    for i in range(count):
        m.rod(path((i+.13)/count), path((i+.71)/count), .0011, color, n=5)


def _pillow(m):
    def point(u, v, face):
        x = .014 + .434*u*(1-.081*v**8) + .015*v
        y = .844 + .289*v*(1-.088*u**8) - .020*u
        edge = (1-u*u)*(1-v*v)
        seam = .792 + .006*sin(5*u+v) + .004*cos(7*v-u)
        if face < 0:
            return x, y, seam-.005-.047*edge**.38
        # Uneven fill around a compressed hollow, with small puckers at the seam.
        hollow = exp(-7*(u+.08)**2-5*(v-.06)**2)
        tuck = (u**6*sin(31*v+4*u+2*sin(8*v)) + v**6*sin(41*u-4*v))
        loft = .120 - .057*hollow + .006*sin(6*u+v)*cos(5*v)
        return x, y, seam+.005+loft*edge**.49+.006*tuck

    _cloth(m, point, _soft_axis(44), _soft_axis(32), "white")
    for s in (-1, 1):
        for along_x in (True, False):
            def edge(t, inset=1):
                a, b = (2*t-1)*inset, s*inset
                return point(a, b, 1) if along_x else point(b, a, 1)

            m.tube([edge(i/48) for i in range(49)], .0035, "reflect", n=8)
            _stitches(m, lambda t: edge(t, .972), 34 if along_x else 23, "neutral")


def _mattress(m):
    # Keep the pad below the fitted sheet, including around the rolled edges.
    m.box((0, 0, .646), (1.132, 2.330, .144), "white", .062)

    def sheet(u, v, face):
        x = .571*u*(1-.037*v**12)
        y = 1.173*v*(1-.023*u**12)
        fullness = sqrt((1-u**8)*(1-v**16))
        if face < 0:
            return x, y, .704-.012*fullness
        creases = .004*(u**6*sin(59*v+7*u) + v**8*sin(23*u-6*v))
        # Pull the fabric toward the seams rather than dimpling the middle.
        tension = .0025*u**4*sin(13*v+2*u)+.0015*v**4*cos(18*u+3*v)
        return x, y, .728+.038*fullness+creases+tension

    _cloth(m, sheet, _soft_axis(24), _soft_axis(50), "white")
    for s in (-1, 1):
        for swap in (True, False):
            edge = [sheet(t, s, 1) if swap else sheet(s, t, 1) for t in _soft_axis(56)]
            m.tube(edge, .004, "neutral", n=8)
        # Reinforced webbing lift loops sewn to both sides of the mattress.
        for y in (-.265, .565):
            for d in (-.110, .110):
                m.box((s*.572, y+d, .658), (.009, .044, .073), "neutral", .004)
            m.tube([(s*x, y+d, .658) for x, d in (
                (.573,-.109), (.592,-.094), (.598,-.073), (.598,.073),
                (.592,.094), (.573,.109))], .009, "canvas")


def _blanket(m):
    # Distance along the fabric: straight run, quarter turn over the pad,
    # then a hanging skirt. The second fold ends above the first hem.
    bend, radius = 1.028, .077
    drop = bend + radius*pi/2
    for layer, length in enumerate((.305, .179)):
        start = .012 if layer else 0
        end = drop + length
        us = ([start+(bend-start)*i/38 for i in range(38)]
              + [bend+radius*pi*i/24 for i in range(12)]
              + [drop+length*i/10 for i in range(11)])

        def point(u, v, face):
            angle = max(0, min(pi/2, (u-bend)/radius))
            fall = max(0, u-drop)
            t = fall/length
            y = -.739+.385*v+.009*sin(4*u+v)+.009*layer
            x = .514-min(u, bend)-radius*sin(angle)
            z = .703+radius*cos(angle)-fall
            z += t*(.017*sin(4*v+.7)+.010*cos(9*v)+.016*v)
            folds = .005*sin(14*v+3*u) + .003*cos(31*v-7*u)
            folds += t*(.012*sin(8*v+u)+.004*cos(19*v))
            thickness = .012-.005*v**10-.004*exp(-((u-end)/.016)**2)
            offset = .025*layer+face*thickness+folds
            return x-offset*sin(angle), y, z+offset*cos(angle)

        _cloth(m, point, us, _soft_axis(38), "neutral_trim" if layer else "bntg")
        for s in (-1, 1):
            m.tube([point(u, s, 1) for u in us], .0038, "fabric", n=8)
        m.tube([point(end, i/24, 1) for i in range(-24, 25)], .005, "fabric", n=8)
        _stitches(m, lambda t: point(end-.012, 1.96*t-.98, 1), 40)
        if layer:
            for s in (-1, 1):
                _stitches(m, lambda t: point(start+t*(end-start), s*.955, 1), 67)
            # Twin woven stripes continue round the bend, not across the air.
            for v, w in ((-.812, .028), (-.729, .009)):
                def stripe(u, across, face):
                    x, y, z = point(u, across, 1)
                    a = max(0, min(pi/2, (u-bend)/radius))
                    return x-face*.0016*sin(a), y, z+face*.0016*cos(a)

                _cloth(m, stripe, us, [v-w, v, v+w], "reflect")
    m.tube([(.504, -.735+.380*v, .792+.005*sin(14*v)+.003*cos(31*v))
            for v in _soft_axis(40)], .024, "neutral_trim", n=14)


def _caster(m, x, s):
    y = s*.987
    # Crown the rubber tyre and inset the wheel hub on both sides.
    m.loft([(x+d, y, .072, r, r) for d, r in (
        (-.024,.060), (-.022,.068), (-.015,.072), (.015,.072),
        (.022,.068), (.024,.060))], "rubber", axis="x", n=24)
    for side in (-1, 1):
        def axle(a, b, radius, color, n=16):
            m.rod((x+side*a, y, .072), (x+side*b, y, .072), radius, color, n=n)

        axle(.022, .026, .051, "steel", 20)
        axle(.026, .028, .038, "gunmetal")
        axle(.028, .033, .021, "steel")
        axle(.033, .044, .013, "gunmetal", 6)
        m.box((x+side*.035, s*.963, .118), (.010, .039, .119), "steel",
              .004, rot=(s*28, 0, 0))
    m.box((x, s*.940, .164), (.086, .064, .014), "steel", .006)
    for z, radius, color in ((.170, .038, "gunmetal"), (.182, .034, "steel"),
                             (.194, .022, "gunmetal")):
        m.rod((x,s*.940,z), (x,s*.940,z+.014), radius, color)
    if s < 0:
        m.box((x, -1.025, .154), (.067,.091,.013), "red", .005, rot=(-12,0,0))
        m.rod((x,-.957,.145), (x,-1.011,.150), .009, "steel")
        for i in range(4):
            m.box((x,-1.060+.009*i,.168-.002*i), (.050,.003,.003), "rubber")


def _frame(m):
    m.box((0, 0, .553), (1.174, 2.366, .050), "gunmetal", .020)
    for side in (-1, 1):
        x = side*.560
        m.rod((x,-1.188,.520), (x,1.188,.520), .029, "steel", n=20)
        for y in (-.938, -.534, .534, .938):
            m.rod((x,y-.039,.520), (x,y+.039,.520), .035, "gunmetal")
    for s in (-1, 1):
        m.rod((-.577,s*1.191,.525), (.577,s*1.191,.525), .030, "steel")
        m.rod((-.496,s*.940,.204), (.496,s*.940,.204), .022, "steel")
        m.rod((-.500,s*.534,.204), (.500,s*.534,.204), .020, "steel")
        for side in (-1, 1):
            x = side*.485
            _caster(m, x, s)
            # Trolley buffers define the footprint, including the blanket.
            m.box((side*.576,s*1.187,.535), (.148,.146,.097), "rubber", .034)
            m.box((side*.576,s*1.187,.540), (.146,.144,.021), "steel", .009)
            m.rod((x,s*.534,.204), (x,s*.940,.204), .019, "gunmetal")
            for i in (-1, 1):
                leg_x = x+side*i*.023
                p = (leg_x, s*(.737+i*.203), .204)
                q = (leg_x, s*(.737-i*.203), .511)
                m.rod(p, q, .021, "steel", n=16)
                for a, b in ((.025,.115), (.885,.975)):
                    m.rod(tuple(l+(h-l)*a for l,h in zip(p,q)),
                          tuple(l+(h-l)*b for l,h in zip(p,q)), .025, "gunmetal")
                m.rod((side*.455,q[1],.511), (side*.574,q[1],.511), .023, "steel")
            for y, z in ((s*.737,.3575), (s*.534,.204), (s*.940,.204)):
                m.rod((side*.437,y,z), (side*.534,y,z), .014, "gunmetal")
                m.rod((side*.528,y,z), (side*.537,y,z), .027, "steel")
                m.rod((side*.536,y,z), (side*.547,y,z), .015, "gunmetal", n=6)


def build(m):
    _frame(m)
    _mattress(m)
    _pillow(m)
    _blanket(m)


if __name__ == "__main__":
    export_assets((("SM_LD_Cot", build, (1.30, 2.52, .92)),))

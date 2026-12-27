"""The Chair Knot, a single floor-pivoted Level 0 landmark in metres.

Build with py -3.13 -B scripts/model_lost_chairs.py.
"""

from math import copysign, cos, exp, sin, tau

from expedition_mesh import Model, Vector, bpy, rotate


def _tube(m, coords, radius=.012, finish="steel"):
    """Round the bends of a single continuous length of cold-formed tube."""
    keys = [Vector(point) for point in coords]
    points = [keys[0]]
    for a, b, c in zip(keys, keys[1:], keys[2:]):
        r = min(.047, .43*(b-a).length, .43*(b-c).length)
        start = b + (a-b).normalized()*r
        end = b + (c-b).normalized()*r
        for k in range(5):
            t = k/4
            points.append(start*(1-t)**2 + b*(2*t*(1-t)) + end*t*t)
    points.append(keys[-1])
    axis = (points[1]-points[0]).orthogonal().normalized()
    rings = []
    for i, p in enumerate(points):
        tangent = (points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        axis = (axis - tangent*axis.dot(tangent)).normalized()
        rings.append((p, axis*radius, tangent.cross(axis)*radius))
    m._sweep(rings, 10, finish)


def _pad(m, sections, finish, back=False):
    """Superelliptic bolsters; each section wraps the same bent plywood mould."""
    n = 48
    verts, faces = [], []
    for z, w, h in sections:
        start = len(verts)
        for k in range(n):
            angle = k*tau/n
            u = w*copysign(abs(cos(angle))**.45, cos(angle))
            v = h*copysign(abs(sin(angle))**.45, sin(angle))
            if back:
                # Side wings scoop forward. The three stitched channels fade
                # before reaching the welt around the backrest.
                curve = .24*v - 1.09*u*u
                if z < 0:
                    curve += .008*exp(-42*v*v)*sum(exp(-((u-a)/.011)**2)
                                                   for a in (-.098, 0, .098))
                verts.append((.239+z+curve, u, .307+v))
            else:
                dish = .28*v*v - .017*max(0, -u/.224)**4
                verts.append((u, v, z+dish))
            if start:
                p, q = start+k, start+(k+1)%n
                faces.append((p-n, q-n, q, p))
        if start == 0:
            faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(start, start+n)))
    m._surface(finish, verts, faces)


def _upholstery(m, cloth, welt):
    # Waterfall seat front, compressed sitting hollow, slim double-layer pan.
    _pad(m, [(-.054,.066,.069), (-.052,.166,.17), (-.041,.212,.219),
             (-.028,.218,.226)], "leather")
    _pad(m, [(-.032,.210,.218), (-.022,.222,.230), (.010,.226,.235),
             (.036,.222,.231), (.056,.205,.215), (.063,.175,.184),
             (.060,.119,.121), (.055,.048,.052)], cloth)
    _pad(m, [(.008,.226,.235), (.011,.229,.238), (.014,.226,.235)], welt)
    _pad(m, [(-.049,.036,.027), (-.048,.096,.060), (-.045,.149,.092),
             (-.038,.195,.109), (-.018,.22,.118), (.002,.224,.119),
             (.020,.215,.113)], cloth, True)
    _pad(m, [(-.008,.224,.119), (-.005,.227,.122), (-.002,.224,.119)], welt, True)
    _pad(m, [(.016,.216,.113), (.027,.214,.110), (.035,.188,.097),
             (.038,.112,.073), (.039,.054,.039)], "leather", True)


def _visitor(m, fabric, welt, arms):
    _upholstery(m, fabric, welt)
    # Cross ties are deliberately visible when the chair is inverted.
    for x in (-.137,.138):
        m.rod((x,-.206,-.062),(x,.206,-.062),.014,"gunmetal",n=10)
        for s in (-1,1):
            y = s*.119
            m.rod((x,y,-.081),(x,y,-.043),.019,"steel",n=12)
            m.rod((x,y,-.084),(x,y,-.080),.009,"black",n=6)
    for s in (-1,1):
        y = s*.20
        _tube(m, [(-.246,s*.243,-.443),(-.181,y,-.062),
                  (.163,y,-.062),(.233,s*.24,-.443)], .014)
        for x, dx, dy in ((-.246,.006,.243),(.233,-.006,.24)):
            m.rod((x,s*dy,-.45),(x+dx,s*(dy-.003),-.411),.0175,"rubber",n=12)
            m.rod((x+dx,s*(dy-.003),-.414),(x+dx,s*(dy-.004),-.405),
                  .018,"gunmetal",n=12)
        y = s*.148
        _tube(m, [(.061,y,-.060),(.201,y,-.060),(.223,y,.025),
                  (.247,y,.247),(.274,y,.379)], .0125)
        for z in (.244,.355):
            x = .252 + .24*(z-.307)
            m.rod((x-.023,y,z),(x+.016,y,z),.019,"gunmetal",n=12)
            m.rod((x+.016,y,z),(x+.022,y,z),.011,"steel",r2=.008,n=8)
        if arms:
            _tube(m, [(-.132,s*.198,-.060),(-.139,s*.262,-.059),
                      (-.159,s*.262,.190),(.159,s*.262,.190),
                      (.148,s*.262,-.061),(.136,s*.197,-.061)], .011)
            m.loft([(x,s*.262,.202,w,h) for x,w,h in (
                (-.174,.017,.010),(-.159,.031,.019),(-.117,.035,.022),
                (.116,.033,.018),(.150,.029,.015),(.163,.017,.009))],
                "rubber", axis="x", n=14)
    # Faded property strip and broken barcode on the exposed seat underside.
    m.box((0,-.056,-.054),(.072,.107,.003),"khaki")
    for k in (0,1,3,4,7,9,10,12,15,16,19):
        m.box((.014,-.095+k*.004,-.0558),(.025,.001+k%3*.0006,.001),"sole")


# Positions are seat centres, not feet. Two visitors stand on their glides;
# the others turn through the space between a back and the next pair of legs.
_STACK = (
    ((-.052,-.304,.452), (0,0,-28), "fabric","trim", True),
    ((.075,.307,.452), (0,0,154), "canvas","khaki", False),
    ((-.084,-.035,.832), (87,-17,29), "leather","rust", False),
    ((.142,.036,1.166), (166,27,-48), "trim","canvas", True),
    ((-.145,.06,1.515), (-42,77,24), "fabric","trim", False),
    ((.056,-.083,1.915), (193,-21,49), "canvas","khaki", True),
)


def build():
    m = Model()
    for pos, angles, cloth, welt, arms in _STACK:
        first = len(m.bm.verts)
        _visitor(m, cloth, welt, arms)
        matrix = rotate(angles)
        m.bm.verts.ensure_lookup_table()
        for i in range(first,len(m.bm.verts)):
            v = m.bm.verts[i]
            v.co = matrix @ v.co + Vector(pos)
    lo, hi = [Vector([op(v.co[i] for v in m.bm.verts) for i in range(3)])
              for op in (min, max)]
    origin = Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z))
    for v in m.bm.verts:
        v.co -= origin
    if hi.z-lo.z > 2.65 or max(hi.x-lo.x,hi.y-lo.y) > 2.24:
        raise ValueError("Chair Knot exceeds placement bounds")
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build().export("SM_LD_ChairKnot")

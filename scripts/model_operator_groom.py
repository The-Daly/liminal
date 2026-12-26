"""Removable crew hair and field markings. Run py -3.13 scripts/model_operator_groom.py.

Read the three existing skeletal FBXs in their neutral pose. No source mesh,
texture or rig is exported. All accessories retain the crew's floor origin.
"""

from math import atan2, cos, exp, pi, radians, sin, tau
from random import Random
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from expedition_mesh import Model, OUT, Vector, bpy
from mathutils.bvhtree import BVHTree


ROLES = ("Patrol", "Worker", "Scout")
HAIR = "fabric"
# Azimuth from face centre, angle from crown. The recesses pass above the ears.
HAIRLINE = tuple((radians(a), radians(p)) for a,p in (
    (0,66), (12,65), (23,64), (32,62), (39,69), (49,72), (55,82),
    (64,89), (68,98), (71,100), (76,100), (78,98), (81,87), (88,81), (99,80),
    (111,82), (118,87), (123,101), (128,116), (139,121), (157,126), (180,128)))
KNOT = Vector((.93, 0, .44)).normalized()
CROWN = Vector((.31, .08, .96)).normalized()


def _skin(role, index):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = OUT / f"SK_LD_{role}.fbx"
    if not path.is_file():
        raise FileNotFoundError(path)
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=False)
    actor, = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    data = actor.data
    material = next(i for i,m in enumerate(data.materials) if m.name == f"Face{index}")
    # Reverse the same FBX Y reflection as Model.to_object. Use the actual
    # subdivided skin, excluding the old hair cards, brows, eyes and headgear.
    pts = [actor.matrix_world @ v.co for v in data.vertices]
    for p in pts:
        p.y = -p.y
    faces = [tuple(f.vertices) for f in data.polygons if f.material_index == material
             and all(pts[i].z > 1.51 for i in f.vertices)]
    surface = BVHTree.FromPolygons(pts, faces)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return surface


def _direction(a, p):
    return Vector((-cos(a)*sin(p), sin(a)*sin(p), cos(p)))


def _limit(a, style):
    az = abs(atan2(sin(a), cos(a)))
    for (start,lo),(stop,hi) in zip(HAIRLINE, HAIRLINE[1:]):
        if az <= stop:
            t = (az-start)/(stop-start)
            p = lo+(hi-lo)*t
            if az < 1.0:
                p += (-.046,.017,.005)[style-1]*(1-az)
            return p + .012*sin(17*a) + .008*sin(27*a+1) + .009*sin(3*a)
    raise ValueError(a)


def _margin(d, style):
    return _limit(atan2(d.y,-d.x),style) - atan2((d.x*d.x+d.y*d.y)**.5,d.z)


def _part(d):
    return d.y - (.31*d.z - .16*d.x + .047)


class Scalp:
    def __init__(self, surface, index, style):
        self.skin = surface
        self.origin = Vector((.012 if index != 2 else -.001, 0, 1.668))
        self.style = style
        self.rng = Random(9011 + 31*index + style)

    def sample(self, d):
        point, _, _, dist = self.skin.ray_cast(self.origin,d,.165)
        if point is None or dist < .042:
            raise ValueError(f"Scalp miss: {d}")
        margin = _margin(d,self.style)
        fade = min(1, max(0, margin/.24))**.66
        x,y,z = d
        if self.style == 1:
            phase = 35*d.dot(CROWN) + 3*sin(5*y+2*x) + 1.5*sin(6*x-y)
            depth = .0034+.0065*z*z+.0013*sin(phase)
        elif self.style == 2:
            depth = .006+.005*z+.003*d.dot(KNOT)
            depth += .0007*sin(48*atan2(y,.44*x-.93*z)+2*x)
        else:
            # A defined asymmetric part with more lift above the swept temple.
            part = _part(d)
            top = max(0,z)
            depth = .006 + top*(.009 if part > 0 else .016)
            depth += .009*exp(-5*(x+.56)**2-6*(y+.24)**2)
            depth -= .012*exp(-(part/.054)**2)*top
            depth += .001*sin(23*x+8*y+2*sin(4*y))
        return point+d*(.00065+fade*depth)

    def foundation(self, m):
        # Tuck the hem just below the skin. It is a closed surface even at
        # the temples where short flyaways interrupt the hairline.
        n, rows = 144, 27
        points = [self.sample(Vector((0,0,1)))]
        faces = []
        for row in range(1,rows+2):
            first = len(points)
            for i in range(n):
                a = tau*i/n
                d = _direction(a,_limit(a,self.style)*min(1,row/rows))
                points.append(self.sample(d) - d*(.0025 if row > rows else 0))
                p,q = first+i,first+(i+1)%n
                faces.append((0,p,q) if row == 1 else (p-n,p,q,q-n))
        points.append(self.origin.copy())
        for i in range(n):
            faces.append((len(points)-1,first+(i+1)%n,first+i))
        m._surface(HAIR,points,faces)

    def flow(self, d):
        if self.style == 1:
            v = CROWN + CROWN.cross(d)*(.29+.13*sin(15*d.x))
        elif self.style == 2:
            v = KNOT + KNOT.cross(d)*.13
        else:
            side = 1 if _part(d) > 0 else -1
            v = Vector((.70+abs(d.y),side*(.88+.38*d.z),.33-side*d.y))
        return (v-d*v.dot(d)).normalized()


def _strand(m, path, normals, width, thickness, sides=4):
    """Swept, tapered locks. Width follows the surface, not a world axis."""
    rings = []
    for i,(p,n) in enumerate(zip(path,normals)):
        t = i/(len(path)-1)
        tangent = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        across = tangent.cross(n).normalized()
        taper = .084+.916*sin(pi*t)**.65
        rings.append((p, across*(width*taper), across.cross(tangent)*(thickness*taper)))
    m._sweep(rings,sides,HAIR)


def _locks(m, scalp):
    rng, style = scalp.rng, scalp.style
    # Comb in short overlapping courses. Longer locks kiss the underlying
    # surface at both ends, with a few thinner wisps breaking the silhouette.
    for j in range(680):
        a = rng.uniform(-pi,pi)
        edge = j < 170
        near_part = style == 3 and 170 <= j < 255
        radius = rng.uniform(.965,1.015) if edge else rng.random()**.52
        d = _direction(a,_limit(a,style)*radius)
        if near_part:
            b = rng.uniform(-.96,.36)
            d = Vector((sin(b),.31*cos(b)-.16*sin(b)+.047+(-1)**j*.045,cos(b))).normalized()
        fine = j%3 == 0
        width = rng.uniform(.00017,.00042) if fine else rng.uniform(.00062,.00182)
        length = rng.uniform(.17,.33) if style == 1 else rng.uniform(.38,.82)
        if fine:
            length *= .80
        steps = 7 if style == 1 else 10
        lift = rng.uniform(.001,.0034) if fine else rng.uniform(.0004,.0019)
        phase = rng.random()*tau
        drift = rng.uniform(-.18,.18)
        path, normals = [], []
        for i in range(steps+1):
            t = i/steps
            if i and _margin(d,style) < -.01:
                break
            p = scalp.sample(d)
            wave = sin(9*t+phase)*(.00072 if style == 1 else .00035)
            path.append(p+d*((lift+wave)*sin(pi*t)-.00034))
            normals.append(d)
            tangent = scalp.flow(d)
            if (style == 1 and d.dot(CROWN) > .996) or (style == 2 and d.dot(KNOT) > .992):
                break
            sway = drift + (.40 if style == 1 else .087)*sin(8*t+phase)
            d = (d+(tangent+d.cross(tangent)*sway)*(length/steps)).normalized()
        if len(path) > 3:
            _strand(m,path,normals,width,width*.61)


def _fringe(m, scalp):
    # Short, uneven baby hairs taper out over the temples and nape. Start
    # from the skin beyond the hem and curve back into the combed layer.
    rng = scalp.rng
    for i in range(300):
        a = tau*(i+rng.random())/300
        drift = rng.uniform(-.032,.032) + .037*sin(a)
        reach = rng.uniform(.013,.054) * (1.6 if i%11 == 0 else 1)
        path, normals = [], []
        for j in range(6):
            t = j/5
            b = a+drift*t
            d = _direction(b,_limit(b,scalp.style)+reach-(reach+.068)*t)
            path.append(scalp.sample(d)+d*(.0013*sin(pi*t)-.00055))
            normals.append(d)
        _strand(m,path,normals,rng.uniform(.00011,.00037),.00014)


def _tie(m, scalp):
    # Compact tucked coil high on the occiput, not a loose ponytail over
    # the collar. The loops run around and back into the centre of the tie.
    root = scalp.sample(KNOT)
    u = Vector((0,1,0))
    v = KNOT.cross(u)
    m.rod(root-KNOT*.010,root+KNOT*.018,.023,HAIR,r2=.020,n=24)
    m.rod(root+KNOT*.005,root+KNOT*.012,.024,"rubber",n=24)
    for j in range(132):
        a = j*tau/132
        fine = j%3 == 2
        size = scalp.rng.uniform(.035,.041)
        path, normals = [], []
        for i in range(12):
            t = i/11
            b = a+2.05*t+.09*sin(6*t+3*a)
            radial = u*cos(b)+v*sin(b)
            r = .010*(1-t) + size*sin(pi*t)**.78
            axial = .034-.024*cos(pi*t)-.008*t**9
            path.append(root + radial*r + KNOT*axial)
            normals.append(radial*sin(pi*t)-KNOT*cos(pi*t))
        _strand(m,path,normals,.00049 if fine else .0033,.00047 if fine else .0025,6)


def _mark(m, surface, style):
    # Two worn cheek swipes or two small inspection dashes above the outer
    # brow. Project *every* edge sample to the neutral face, not a flat card.
    rng = Random(119+style)
    if style == 1:
        strokes = [(.024,1.626,.030,.009,.0027),(.032,1.620,.018,.006,.0012)]
        color = "rubber"
    else:
        strokes = [(-.043,1.677,-.006,.013,.0017),(-.050,1.677,-.004,.008,.0011)]
        color = "khaki"
    for y,z,dy,dz,width in strokes:
        points, faces = [], []
        length = (dy*dy+dz*dz)**.5
        steps = round(length/.001)
        for i in range(steps+1):
            t = i/steps
            for side in (-1,1):
                w = side*width*(.19+.81*sin(pi*t)**.46)*rng.uniform(.78,1.12)
                origin = (-.2,y+t*dy-dz*w/length,z+t*dz+dy*w/length+.0005*sin(t*5))
                p = surface.ray_cast(origin,(1,0,0),.2)[0]
                if p is None:
                    raise ValueError("Mark missed skin")
                for depth in (.00018,.00051):
                    points.append((p.x-depth,p.y,p.z))
            if i:
                k = i*4
                for a,b in ((0,1),(1,3),(3,2),(2,0)):
                    faces.append((k-4+a,k-4+b,k+b,k+a))
        faces.extend(((0,2,3,1),(k,k+1,k+3,k+2)))
        m._surface(color,points,faces)


def main():
    for index,role in enumerate(ROLES):
        skin = _skin(role,index)
        for style in (1,2,3):
            m = Model()
            scalp = Scalp(skin,index,style)
            scalp.foundation(m)
            _locks(m,scalp)
            _fringe(m,scalp)
            if style == 2:
                _tie(m,scalp)
            m.export(f"SM_LD_Hair{role}{style}")
        for style in (1,2):
            m = Model()
            _mark(m,skin,style)
            m.export(f"SM_LD_Mark{role}{style}")


if __name__ == "__main__":
    main()

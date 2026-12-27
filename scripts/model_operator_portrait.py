"""Neutral head accessories for the operator fitting actors, not replacement rigs.

py -3.13 -B scripts/model_operator_portrait.py
Exports SM_LD_Portrait{Patrol,Worker,Scout}{1,2,3} in the original floor space.
The fabric slot takes M_LD_Fibre; the tied style also uses M_Field_rubber.
"""
from math import atan2, cos, exp, pi, sin, tanh, tau
from random import Random

from expedition_mesh import Model, Vector, bmesh
import model_operator_groom as groom


class FibreMesh(Model):
    """Shade the outside of a lock as a bundle rather than a polished rod."""

    def __init__(self):
        super().__init__()
        self.fibre_normals = {}
        self.values = {}
        self.dye = Random(726)

    def _sweep(self, rings, n, color, capped=True):
        if color == groom.HAIR and len(rings) > 2:
            start = len(self.bm.verts)
            # Vary neighbouring fibres independently of the guide RNG. UV0.x
            # stores a linear dye multiplier, so the colour follows every tip.
            dye = self.dye.uniform(.53, 1.72)
            for i, (_, across, out) in enumerate(rings):
                # Keep a gentle transverse roll instead of a hard corner on
                # every side. The normal FBX pipeline reflects Y on export.
                u, v = across.normalized(), out.normalized()
                for j in range(n):
                    a = tau*j/n
                    normal = (v*(.72+.28*sin(a))+u*(.36*cos(a))).normalized()
                    self.fibre_normals[start+i*n+j] = (normal.x, -normal.y, normal.z)
                    self.values[start+i*n+j] = dye*(.60+.57*i/(len(rings)-1))*(.88+.12*sin(a))
        super()._sweep(rings, n, color, capped)

    def to_object(self, name):
        # Choose diagonals before authoring the split normals. Letting the
        # exporter tessellate slender quads can invalidate a tip normal.
        bmesh.ops.triangulate(self.bm, faces=list(self.bm.faces), quad_method="BEAUTY")
        obj = super().to_object(name)
        uv = obj.data.uv_layers.active.data
        for loop in obj.data.loops:
            uv[loop.index].uv = (self.values.get(loop.vertex_index, .46), .5)
        obj.data.normals_split_custom_set_from_vertices([
            self.fibre_normals.get(i, (0, 0, 0)) for i in range(len(obj.data.vertices))])
        obj.data.update()
        return obj


def _filament(m, path, normals, width, aspect=.46):
    """A low arched fibre, first sample rooted, last sample a fine point."""
    rings = []
    for i, (p, normal) in enumerate(zip(path, normals)):
        t = i/(len(path)-1)
        tangent = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized()
        across = tangent.cross(normal).normalized()
        taper = (.48+.52*min(1, 4*t))*(1-t**1.65)**1.32
        radius = max(.000036, width*taper)
        rings.append((p, across*radius, across.cross(tangent)*max(.000023, radius*aspect)))
    m._sweep(rings, 4, groom.HAIR)


class Portrait(groom.Scalp):
    def __init__(self, surface, index, style):
        super().__init__(surface, index, style)
        self.index = index
        self.tie = Vector((.98, 0, -.19)).normalized() if index == 2 else groom.KNOT

    def sample(self, d):
        p, _, _, dist = self.skin.ray_cast(self.origin, d, .165)
        if p is None or dist < .042:
            raise ValueError("Missed fitted scalp")
        x, y, z = d
        fade = min(1, max(0, groom._margin(d, self.style) / .22))
        fade = fade*fade*(3-2*fade)
        top = max(0, z)
        # Broad waves in the undercoat. High-frequency detail belongs on
        # the flowing outer fibres, not baked into every guide's path.
        if self.style == 1:
            u = 12*y + 3*sin(3*x-2*z)
            lift = .003+.0068*top+.0014*sin(u)+.00085*cos(13*x+3*y)
            if self.index == 1:
                lift += .0015*sin(17*x+9*z)*cos(15*y-7*z)
        elif self.style == 2:
            u = atan2(y, self.tie.z*x-self.tie.x*z)
            lift = .005+.005*top+.002*d.dot(self.tie)
            lift += .0011*sin(16*u+2*x)*(1-d.dot(self.tie)**2)
        else:
            part = groom._part(d)
            lift = .005+top*(.011-.004*tanh(part/.07))
            lift += .008*exp(-5*(x+.56)**2-6*(y+.24)**2)
            lift -= .009*exp(-(part/.065)**2)*top
            lift += .0019*cos(14*x+5*y+2*sin(3*y+z))
        if self.index == 0 and self.style != 3:
            # The swept part already fills the band; extra lift there would
            # crush thin strands against the headset during fitting.
            lift += .009*exp(-((p.x-.014)/.052)**2)*max(0, z)**2
        return p + d*(.00038+fade*lift)

    def flow(self, d):
        if self.style == 1:
            v = groom.CROWN + groom.CROWN.cross(d)*(.33+.16*sin(4*d.x))
        elif self.style == 2:
            v = self.tie + self.tie.cross(d)*.11
        else:
            return super().flow(d)
        return (v-d*v.dot(d)).normalized()


def _courses(m, scalp):
    rng, style = scalp.rng, scalp.style
    # Three offset filaments per lock share the same guide but split at
    # their tips. Stagger the courses at the part and the front hairline.
    for j in range(636):
        a = tau*(j+rng.random())/103
        d = groom._direction(a, groom._limit(a, style)*(
            rng.uniform(.94, 1.008) if j < 103 else rng.random()**.51))
        if style == 3 and 103 <= j < 151:
            b = rng.uniform(-1.02, .35)
            y = .31*cos(b)-.16*sin(b)+.047+(-1)**j*.052
            d = Vector((sin(b), y, cos(b))).normalized()
        if scalp.index == 2 and d.z > .56:
            continue  # The cap hides the upper courses.
        crop = style == 1
        steps = 10 if crop else 12
        curl = crop and scalp.index == 1
        length = rng.uniform(.28, .50) if crop else rng.uniform(.48, .86)
        lift = rng.uniform(.0009, .0031) if style != 2 else rng.uniform(.0007, .0021)
        phase = 5*d.y+3*d.z+2*d.x+rng.uniform(-.67, .67)
        drift = rng.uniform(-.13, .13)
        guide = []
        for i in range(steps+1):
            t = i/steps
            v = scalp.flow(d)
            cross = d.cross(v)
            if v.length < .9 or groom._margin(d, style) < -.025:
                break
            guide.append((scalp.sample(d), d, cross))
            if (crop and d.dot(groom.CROWN) > .995) or (style == 2 and d.dot(scalp.tie) > .99):
                break
            wave = (.55 if curl else .33 if crop else .18)*sin((6.2 if curl else 4.7)*t+phase)
            d = (d+(v+cross*(drift+wave))*(length/steps)).normalized()
        if len(guide) < 4:
            continue
        width = .00038+.00084*rng.random()**1.6
        for flank in (0, -1, 1):
            path, normals = [], []
            spread = rng.uniform(.00038, .00152)
            for k, (p, n, across) in enumerate(guide):
                t = k/(len(guide)-1)
                arc = sin(pi*t)
                offset = flank*spread*(.32+.8*t+.21*sin(5*t+phase))
                height = arc*(lift+.00038*sin(5*t+phase+flank)+abs(flank)*.00038)
                path.append(p+n*(height-.00036)+across*offset)
                normals.append(n)
            # Relax the sampled surface irregularities before sweeping.
            path[1:-1] = [(a+2*b+c)*.25 for a,b,c in zip(path, path[1:], path[2:])]
            w = width if not flank else rng.uniform(.000115, .00034)
            _filament(m, path, normals, w)


def _edges(m, scalp):
    """Short tapered groups, not a single continuous band of fringe."""
    rng, style = scalp.rng, scalp.style
    for i in range(242):
        infill = i >= 108
        a = ((i-108+rng.random())*.015-1.005 if infill else
             (i+rng.random())*tau/108-pi)
        front = abs(a) < .93
        temple = 1.03 < abs(a) < 1.35
        nape = abs(a) > 2.23
        reach = rng.uniform(.022, .066)
        drift = rng.uniform(-.038, .038)
        if front:
            reach += (.042, .015, .083)[style-1]*rng.uniform(.33, 1.36)
            reach *= .90+.29*sin(17*a+style)+.15*cos(27*a)
            drift += (.092, -.035, .18)[style-1]*(1 if a < .4 else -1)
            drift += .041*sin(13*a+style)
            if infill:
                reach *= .54
                drift *= .74
            if -.76 < a < -.42:
                reach *= .54  # Keep the inspection marks clear.
        elif temple or nape:
            reach *= 2.6 if style != 2 else 1.8
            drift += .037*sin(a)
        else:
            reach *= .58  # Ear recess.
        for k in range(4):
            b = a + rng.uniform(-.018, .018)
            end = reach*rng.uniform(.46, 1.16)
            lean = drift + rng.uniform(-.019, .019)
            lift = rng.uniform(.0007, .0023)
            bend = rng.uniform(-.026, .026)
            path, normals = [], []
            for j in range(8):
                t = j/7
                az = b+lean*t+bend*sin(pi*t)
                angle = groom._limit(az, style) + end*(1-t)-.172*t
                d = groom._direction(az, angle)
                p = scalp.sample(d)
                path.append(p+d*(lift*sin(pi*t)-.00058*t))
                normals.append(d)
            w = rng.uniform(.00011, .00028) if k else rng.uniform(.00032, .00061)
            _filament(m, path[::-1], normals[::-1], w)

    # Separate wisps roll forward in front of the ear. Use a continuous
    # descent rather than tracing the abrupt ear cutout on the foundation.
    for side in (-1, 1):
        for _ in range(35):
            a = rng.uniform(1.15, 1.305)
            top = rng.uniform(1.32, 1.53)
            end = rng.uniform(1.76, 1.965) - abs(a-1.24)*.96
            bend = rng.uniform(.014, .073)
            lean = rng.uniform(-.07, .036)
            path, normals = [], []
            for j in range(11):
                t = j/10
                az = side*(a+lean*t+bend*sin(5*t))
                d = groom._direction(az, top+t*(end-top))
                path.append(scalp.sample(d)+d*(.00142*sin(pi*t)-.00043*(1-t)))
                normals.append(d)
            _filament(m, path, normals, rng.uniform(.00013, .00037))


def _headwear(m, index):
    # Neutral rig includes the headset on Patrol and the work cap on Scout.
    # Tuck the crown only, before adding the external knot and brow details.
    for v in m.bm.verts:
        p = v.co
        if index == 2 and p.z > 1.686:
            p.z = 1.686+.058*tanh((p.z-1.686)/.058)
            blend = min(1, (p.z-1.686)/.011)
            r = (((p.x-.015)/.097)**2 + (p.y/.078)**2)**.5
            if r > .9:
                scale = 1-blend*(1-(.9+.09*tanh((r-.9)/.09))/r)
                p.x = .015+(p.x-.015)*scale
                p.y *= scale
        elif index == 0 and p.z > 1.691:
            r = ((p.y/.086)**2+((p.z-1.691)/.095)**2)**.5
            if r > .96:
                blend = exp(-((p.x-.014)/.023)**4)
                scale = 1-blend*(1-(.96+.035*tanh((r-.96)/.035))/r)
                p.y *= scale
                p.z = 1.691+(p.z-1.691)*scale


def _knot(m, scalp):
    if scalp.index != 2:
        groom._tie(m, scalp)
        return
    # Low, rolled chignon under the cap rather than a knot through its back.
    axis = scalp.tie
    root = scalp.sample(axis)
    u = Vector((0, 1, 0))
    v = axis.cross(u)
    m.rod(root-axis*.012, root+axis*.018, .019, groom.HAIR, n=24)
    m.rod(root+axis*.003, root+axis*.011, .020, "rubber", n=24)
    for i in range(108):
        a = tau*i/108
        size = scalp.rng.uniform(.029, .034)
        path, normals = [], []
        for j in range(12):
            t = j/11
            angle = a+2.42*t+.09*sin(7*t+3*a)
            radial = u*cos(angle)+v*sin(angle)
            p = root+axis*(.028-.019*cos(pi*t)-.008*t**7)
            path.append(p+radial*(.011*(1-t)+size*sin(pi*t)**.77))
            normals.append(radial*sin(pi*t)-axis*cos(pi*t))
        w = scalp.rng.uniform(.00165, .00278) if i%3 else .00032
        groom._strand(m, path, normals, w, .75*w, 5)


def _brows(m, scalp):
    # Centre lines measured on Brows1 and Brows5 of the neutral FBXs.
    # Cast against FaceN, never against the iris, lid cards or old groom.
    scout = scalp.index == 2
    rng = scalp.rng
    for side in (-1, 1):
        for i in range(202):
            start = rng.uniform(0, .91)**1.09
            span = rng.uniform(.074, .165)*(.38+.7*min(1, start*5))
            rise = .004*exp(-start*5) + rng.uniform(-.001, .0021)
            height = rng.uniform(-.0027, .0026)
            stop = min(rng.uniform(.928, 1.0), start+span)
            path = []
            for j in range(5):
                t = j/4
                a = start+t*(stop-start)
                y = .013+.042*a if scout else .010+.050*a
                z = 1.661+.0088*sin(2.65*a) if scout else 1.658+.0046*sin(pi*a)**.64
                shape = (.82 if scout else 1)*(.95-.54*a**3)
                z += shape*(height+rise*(t-.45)+.00054*sin(pi*t))
                z += side*.00066*sin(5*a+.35)
                p, _, _, _ = scalp.skin.ray_cast((-.16, side*y, z), (1, 0, 0), .14)
                if p is None:
                    raise ValueError("Brow projection missed neutral face")
                p.x -= .00010+.00068*sin(pi*t)+.00032*t
                path.append(p)
            w = rng.uniform(.000105, .000225)*(.91 if scout else 1)*(1-.32*start**3)
            _filament(m, path, [Vector((-1, 0, 0))]*5, w, .72)


def build(surface, index, style):
    scalp = Portrait(surface, index, style)
    m = FibreMesh()
    scalp.foundation(m)
    # Break the dense undercoat back into the scalp at the temples and
    # forehead. Let the individually tapered roots define the outline.
    for vertex in m.bm.verts:
        d = (vertex.co - scalp.origin).normalized()
        if d.length and d.x < -.25:
            az = atan2(d.y, -d.x)
            margin = groom._margin(d, style)
            edge = .068 + .021*sin(38*az) + .009*sin(85*az)
            vertex.co -= d*(.0036*max(0., min(1., 1-margin/edge)))
    _courses(m, scalp)
    _edges(m, scalp)
    if index != 1:
        _headwear(m, index)
    if style == 2:
        _knot(m, scalp)
    _brows(m, scalp)
    return m


if __name__ == "__main__":
    for index, role in enumerate(groom.ROLES):
        surface = groom._skin(role, index)
        for style in (1, 2, 3):
            build(surface, index, style).export(f"SM_LD_Portrait{role}{style}")

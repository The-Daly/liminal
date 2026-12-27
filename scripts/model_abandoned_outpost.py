"""A borrowed bedroom and a separate carpet trace, in wall-local metres.

Run py -3.13 -B scripts/model_abandoned_outpost.py. Front is -Y. Neither
mesh includes a light, gameplay pickup, collision primitive or room shell.
"""
from math import cos, exp, pi, sin, tau
from random import Random

from expedition_mesh import Model, Vector, bpy, rotate
from model_cot import _cloth, _pillow, _soft_axis
from model_lost_chairs import _visitor
from model_lost_sofa import padded
from model_room_style import sweater


BED = -2.31
BULB = (-1.242, -.425, 1.145)
AXIS = Vector((.31, -.34, -.888)).normalized()


def _place(m, before, xyz, angles):
    # Bevels recycle BMesh slots. Index slices can catch older geometry.
    matrix = rotate(angles)
    shift = Vector(xyz)
    for v in m.bm.verts:
        if v not in before:
            v.co = matrix @ v.co + shift


def _quilt(m):
    # Arc length across the bed: two unequal hanging edges, rolled at the
    # mattress corners. A diagonal fold leads back to the empty pillow.
    radius = .066
    bend = .477
    turn = bend+radius*pi/2
    across = ([-turn-.102*(8-i)/8 for i in range(8)]
              + [-bend-radius*pi*i/20 for i in range(10,0,-1)]
              + [bend*i/24 for i in range(-24,25)]
              + [bend+radius*pi*i/20 for i in range(1,11)]
              + [turn+.244*i/12 for i in range(1,13)])

    def point(u, v, face, extra=0):
        a = min(pi/2, max(0, (abs(u)-bend)/radius))
        side = 1 if u > 0 else -1
        drop = max(0, abs(u)-turn)
        x = side*(min(bend, abs(u))+radius*sin(a))
        start = -.721-.082*sin(5*u+.5)-.221*exp(-17*(u-.29)**2)
        end = -2.111+.021*sin(9*u)-.03*u
        y = start+(end-start)*v
        z = .437+radius*cos(a)-drop
        z += drop*(.089*cos(13*v+u)+.105*sin(9*v))
        s = 5*u+2*v
        ruck = .047*exp(-82*(v-.19-.10*sin(s))**2)
        ruck += .036*exp(-64*(v-.48+.3*u)**2)-.019*exp(-13*u*u-15*(v-.6)**2)
        waves = .011*sin(24*u+7*v+sin(11*v))+ .006*sin(47*u-5*v)
        waves += .007*sin(33*v+9*u)+.004*sin(77*u+14*v)
        offset = .010*face+extra+waves+ruck*cos(a)+.017*sin(29*v+1.7)*sin(a)
        return BED+x+side*offset*sin(a), y, z+offset*cos(a)

    along = [i/46 for i in range(47)]
    _cloth(m, point, across, along, "bntg")
    for i in (0, -1):
        m.tube([point(across[i],v,1) for v in along], .0045, "trim", n=7)
        m.tube([point(u,along[i],1) for u in across], .004, "trim", n=7)
    # A lighter binding folded back over the unmade end and worn woven bands.
    for lo, hi, height, finish in (
            (.002,.098,.010,"neutral_trim"), (.120,.128,.004,"khaki"),
            (.804,.819,.005,"khaki"), (.838,.897,.005,"neutral_trim"),
            (.916,.931,.005,"khaki")):
        def strip(u, v, face):
            return point(u, v, 1, height if face > 0 else -.001)

        _cloth(m, strip, across, [lo+(hi-lo)*j/5 for j in range(6)], finish)


def bed(m):
    for s in (-1, 1):
        x = BED+.509*s
        m.box((x,-1.142,.276),(.052,2.149,.076),"gunmetal",.008)
        for y, top in ((-.104,.855),(-2.185,.521)):
            m.rod((x,y,.014),(x,y,top),.025,"gunmetal")
            m.rod((x,y,0),(x,y,.035),.029,"rubber")
            m.rod((x,y,top-.008),(x,y,top+.006),.026,"steel")
            m.ell((x,y,top+.006),(.025,.025,.011),"gunmetal",n=12)
            m.rod((x,y-.029,.277),(x,y-.021,.277),.012,"steel",n=6)
    for y, z in ((-.104,.833),(-.104,.498),(-2.185,.496),(-2.185,.28)):
        m.rod((BED-.51,y,z),(BED+.51,y,z),.021,"gunmetal")
    for i in range(-4,5):
        x = BED+.106*i
        m.rod((x,-.104,.49),(x,-.104,.837),.010,"gunmetal",n=10)
    for i in range(10):
        m.box((BED,-.224-i*.206,.287), (1.008,.101,.036),"leather",.006)

    def ticking(x, y, z):
        ripple = .006*sin(19*y+9*x)*cos(17*x+3*y)
        return BED+x, y-1.139, z+.385+ripple

    sheet = padded(m, (1.052,2.025,.173), .06, ticking, "reflect", (24,42,8))
    for side in (-1,1):
        m.tube([sheet(side,v,.59) for v in _soft_axis(42)],.003,"neutral_trim",n=6)
    before = set(m.bm.verts)
    _pillow(m)
    _place(m, before, (BED+.012,-1.285,-.291), (0,0,3))
    _quilt(m)


def _lamp(m):
    bx, by = -1.471, -.238
    m.loft([(bx,by,z,r,r) for z,r in (
        (.741,.105),(.751,.111),(.763,.108),(.782,.078),(.786,.045),
        (.803,.033))], "fabric", n=32)
    m.rod((bx,by,.744),(bx,by,.755),.113,"rubber",n=32)
    m.rod((bx,by,.795),(bx,by,.83),.029,"brass")
    m.rod((bx+.06,by-.04,.77),(bx+.06,by-.04,.788),.011,"sole")
    center = Vector(BULB)
    top = center-AXIS*.142
    joints = [Vector((bx,by,.817)), Vector((-1.55,-.19,1.157)), top]
    for start, end in zip(joints,joints[1:]):
        off = (end-start).cross(Vector((0,1,0))).normalized()*.021
        for p in (off,-off):
            m.rod(start+p,end+p,.008,"fabric",n=12)
        axis = (end-start).normalized()
        u = axis.cross(off).normalized()
        wire = [start.lerp(end,.08+.45*t)+off*(.54+.22*sin(78*t))+.004*u*cos(78*t)
                for t in (i/104 for i in range(105))]
        m.tube(wire,.0018,"steel",n=5)
        m.rod(start+off*.54,start-off,.003,"steel")
        m.rod(start.lerp(end,.53)+off,start.lerp(end,.53)-off,.003,"steel")
    for p in joints:
        d = Vector((0,.027,0))
        m.rod(p-d,p+d,.032,"fabric")
        m.rod(p-1.16*d,p+1.16*d,.014,"brass",n=8)
        m.rod(p-1.25*d,p-d,.007,"steel",n=6)
    m.rod(top,center-AXIS*.043,.036,"gunmetal",n=24)
    m.rod(center-AXIS*.054,center-AXIS*.018,.021,"neutral",n=16)
    m.ell(BULB,(.037,.037,.037),"white",n=20)

    # Spun enamel bell with a separate interior and a rolled open lip.
    u = AXIS.orthogonal().normalized()
    v = AXIS.cross(u)
    profile = [(-.105,.034),(-.102,.046),(-.096,.048),(-.084,.068),
               (-.06,.086),(.021,.124),(.042,.128),(.047,.133),(.051,.133),
               (.051,.127),(.042,.124),(.021,.120),(-.06,.082),(-.084,.064),
               (-.096,.044),(-.101,.034)]
    points, faces = [], []
    n = 40
    for a, r in profile:
        points.extend(center+AXIS*a+(u*cos(i*tau/n)+v*sin(i*tau/n))*r for i in range(n))
    for k in range(len(profile)):
        for i in range(n):
            p,q = k*n+i,k*n+(i+1)%n
            faces.append((p,q,(q+n)%len(points),(p+n)%len(points)))
    before = set(m.bm.faces)
    m._surface("fabric",points,faces)
    for f in m.bm.faces:
        if f not in before:
            p = f.calc_center_median()-center
            if f.normal.dot(p-AXIS*p.dot(AXIS)) < -.01:
                f.material_index = m.slots["reflect"]
    m.tube([(bx,by+.07,.748),(-1.52,-.107,.748),(-1.547,-.053,.746),
            (-1.548,-.037,.724),(-1.547,-.035,.517),(-1.463,-.037,.246),
            (-1.382,-.039,.22)],.004,"rubber",n=8)
    m.box((-1.373,-.017,.222),(.078,.031,.108),"neutral_trim",.005)
    m.rod((-1.373,-.029,.222),(-1.373,-.048,.222),.023,"rubber")


def _paper(m):
    rng = Random(43)
    # Tacked-up scraps, a hand-drawn horizon and a crossed-off calendar.
    for x,z,w,h,angle in ((-1.422,1.47,.254,.187,-7),(-1.058,1.327,.271,.368,3)):
        before = set(m.bm.verts)
        m.box((0,-.009,0),(w,.003,h),"reflect")
        m.box((0,-.012,h/2),(.074,.002,.037),"khaki",rot=(0,9,0))
        if h > .25:
            m.box((0,-.011,.113),(.244,.002,.058),"bntg")
            for i in range(7):
                for j in range(5):
                    a,b = -.099+i*.033, .052-j*.042
                    m.box((a,-.012,b),(.027,.002,.028),"neutral_trim")
                    if 7*j+i < 23:
                        for r in (-41,39):
                            m.box((a,-.014,b),(.003,.002,.034),"rust",rot=(0,r,0))
        else:
            m.box((0,-.012,.005),(.224,.002,.147),"neutral")
            m.rod((.038,-.013,.033),(.038,-.016,.033),.025,"khaki",n=20)
            for i in range(40):
                height = .044+.019*sin(i*.27)+rng.uniform(0,.012)
                m.box((-.107+i*.0055,-.017,-.066+height/2),(.0057,.002,height),"trim")
        _place(m, before, (x,0,z), (0,angle,0))

    before = set(m.bm.verts)
    for i in (-1,1):
        m.box((.093*i,0,.006),(.188,.224,.012),"leather",.004)
        m.box((.093*i,0,.017),(.178,.211,.014),"reflect",.004)
        for k in range(10):
            w = rng.uniform(.066,.142)
            m.box((.093*i-.07+w/2,.074-k*.014,.0245),(w,.002,.001),"trim")
    m.tube([(0,-.144,.029),(-.006,-.103,.031),(0,.103,.031)],.003,"rust")
    _place(m,before,(-1.142,-.453,.741),(0,0,-11))


def desk(m):
    m.box((-1.212,-.368,.715),(.858,.637,.052),"leather",.009)
    m.box((-1.212,-.687,.716),(.851,.005,.013),"neutral_trim",.002)
    for x in (-1.591,-.833):
        for y in (-.103,-.64):
            m.box((x,y,.347),(.052,.054,.694),"gunmetal",.004)
            m.box((x,y,.013),(.059,.061,.026),"sole",.004)
        m.box((x,-.368,.28),(.041,.557,.038),"gunmetal",.004)
    m.box((-1.212,-.103,.403),(.754,.037,.134),"leather",.005)
    m.box((-1.212,-.397,.632),(.701,.552,.107),"neutral",.004)
    m.box((-1.212,-.678,.632),(.704,.024,.103),"leather",.005)
    m.tube([(-1.291,-.68,.631),(-1.291,-.713,.631),(-1.281,-.723,.631),
            (-1.143,-.723,.631),(-1.133,-.713,.631),(-1.133,-.68,.631)],
           .006,"brass")
    _lamp(m)
    _paper(m)


def chair(m):
    before = set(m.bm.verts)
    _visitor(m, "fabric", "neutral_trim", False)
    _place(m, before, (-1.212,-1.018,.45), (0,0,-75))
    # The original foot ferrules are slightly angled.
    for v in m.bm.verts:
        if v not in before:
            v.co.z = max(.0,v.co.z)


def _linen(m, x, y, z, cloth, seed):
    def folded(a,b,c):
        crease = .006*sin(26*a+8*b+seed)+.005*cos(18*b+11*a)
        return (x+a+.02*b, y+b+.008*cos(17*a+seed), z+c+crease)

    padded(m, (.485,.364,.092), .039, folded, cloth, (18,12,6))
    m.tube([folded(i*.011,-.181,0) for i in range(-18,19)],.003,"trim",n=6)


def storage(m):
    # One reused shelving bay, part linen closet and part hanging rail.
    for x in (1.024,1.81,2.802):
        for y in (-.065,-.57):
            m.box((x,y,.947),(.041,.04,1.894),"gunmetal",.004)
            m.box((x,y,.016),(.075,.071,.032),"sole",.004)
            if y < -.5:
                for i in range(18):
                    m.box((x,y-.02,.102+.098*i),(.012,.003,.026),"black",.001)
    for z in (.121,.454,.861,1.285,1.883):
        width = 1.826 if z in (.121,.454,1.883) else .786
        x = 1.913 if width > 1 else 1.417
        m.box((x,-.318,z),(width,.502,.044),"neutral",.006)
        m.box((x,-.569,z-.01),(width,.015,.045),"gunmetal",.003)
    m.box((2.306,-.037,1.774),(.949,.052,.117),"leather",.004)
    before = set(m.bm.verts)
    sweater(m)
    _place(m,before,(2.298,-.062,1.807),(0,0,-90))
    for x in (1.4,2.3):
        for i, cloth in enumerate(("khaki","canvas","neutral_trim")):
            _linen(m,x+.017*sin(39*i),-.345,.192+.09*i,cloth,i+x)
    for i in range(3):
        _linen(m,1.44-.012*i,-.361,.532+.092*i,("bntg","trim","bntg")[i],i)
    for i, cloth in enumerate(("canvas","neutral_trim","khaki","trim","fabric","neutral")):
        x = 1.162+.093*i
        h = .31+.021*cos(7*i)
        m.box((x,-.335,.883+h/2),(.088,.314,h),cloth,.006)
        m.box((x,-.494,.882+h*.69),(.058,.004,.083),"reflect",.0015)
        m.rod((x,-.49,.952),(x,-.495,.952),.016,"steel",n=12)
        m.rod((x,-.495,.952),(x,-.496,.952),.012,"black",n=12)
    for x in (1.250,1.56):
        for z in (1.432,1.664):
            m.rod((x,-.53,z),(x,-.164,z),.119,"canvas",n=24)
            m.tube([(x+.111*t*cos(17*t),-.531,z+.111*t*sin(17*t))
                    for t in (i/64 for i in range(65))],.005,"khaki",n=6)
            for y in (-.472,-.233):
                m.rod((x,y,z),(x,y+.031,z),.122,"leather",n=24)


def bedroom():
    m = Model()
    for author in (bed, desk, chair, storage):
        before = set(m.bm.verts)
        author(m)
        verts = [v for v in m.bm.verts if v not in before]
        bounds = [(min(v.co[i] for v in verts),max(v.co[i] for v in verts)) for i in range(3)]
        print(author.__name__, "UE metres", bounds)
        (x0,x1),(y0,y1),(z0,z1) = bounds
        if not (-3 <= x0 < x1 <= 3 and (x1 <= -.7 or x0 >= .7)
                and -2.5 <= y0 < y1 <= 0 and 0 <= z0 < z1 < 2.65):
            raise ValueError(bounds)
    print("Bulb UE metres", BULB)
    return m


def _blot(m, rng, x, y, rx, ry, phase, height, count):
    # Low radial islands: the perimeter wicks out in lobes, with independent
    # grain-sized interruptions rather than a smooth oval decal.
    ring = []
    for i in range(count):
        a = tau*i/count
        d = 1+.14*sin(3*a+phase)+.115*cos(7*a+phase)+.055*sin(18*a)+rng.uniform(-.12,.12)
        ring.append((x+rx*cos(a)*d, y+ry*sin(a)*d))
    verts = [(a,b,z) for z in (.002,height) for a,b in ring]
    verts += [(x,y,.002),(x,y,height)]
    faces = []
    for i in range(count):
        j = (i+1)%count
        faces.extend(((i,j,j+count,i+count),(2*count,j,i),(2*count+1,i+count,j+count)))
    m._surface("oldblood",verts,faces,smooth=False)


def trail():
    m, rng = Model(), Random(3701)
    _blot(m,rng,-1.327,-1.788,.38,.412,.34,.00375,168)
    for i in range(73):
        a, d = rng.uniform(0,tau),rng.uniform(.76,1.44)
        w = .005+.068*rng.random()**4
        _blot(m,rng,-1.327+.357*d*cos(a),-1.788+.382*d*sin(a),
              w,w*rng.uniform(.6,1.6),a,rng.uniform(.0025,.00363),16)

    def center(t):
        return -1.318-.238*sin(5.4*t)+.058*sin(13*t)

    # Tines break independently across the pile. Keep the farthest strand
    # exactly at the edge of the seven-metre placement, even at the bends.
    for i in range(-7,8):
        offset = i*.031+rng.uniform(-.009,.009)
        width = rng.uniform(.018,.042) if abs(i)<4 else rng.uniform(.004,.013)
        stop = 1. if i == 0 else rng.uniform(.65,.996)
        t = rng.uniform(.004,.045)
        # Two scuffed stretches where most, but not all, of the print lifts.
        breaks = [(rng.uniform(.317,.347),rng.uniform(.364,.401)),
                  (rng.uniform(.537,.582),rng.uniform(.602,.642))] if i%5 != 2 else []
        while t < stop:
            if breaks and t >= breaks[0][0]:
                t = max(t, breaks.pop(0)[1])
                continue
            end = min(stop,t+rng.uniform(.08,.245)*(1-.35*t))
            if breaks:
                end = min(end,breaks[0][0])
            height = rng.uniform(.00245,.00352)
            phase = rng.uniform(0,tau)

            def band(u, v, face):
                a = t+(end-t)*u
                line = center(a)+offset*(1-.46*a)+.009*sin(32*a+phase)
                radius = width*(1-.67*a)*(.11+.89*sin(pi*u)**.42)
                radius *= 1+.23*sin(174*a+phase)+.12*cos(373*a)
                return line+v*radius, -1.812-5.188*a, height if face > 0 else .002

            _cloth(m,band,[j/42 for j in range(43)],[-1,1],"oldblood")
            if end >= stop:
                break
            t = max(end,min(end+rng.uniform(.006,.039)*(.73+1.9*t),stop-.012))
    for i in range(132):
        t = rng.uniform(.075,.974)
        x = center(t)+rng.choice((-1,1))*rng.uniform(.10,.38)*(1-.41*t)
        w = rng.uniform(.003,.020)*(1-.58*t)
        _blot(m,rng,x,-1.812-5.188*t,w,w*rng.uniform(1.1,6.1),i,rng.uniform(.0024,.0037),12)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bedroom().export("SM_LD_Outpost")
    trail().export("SM_LD_OutpostTrail")

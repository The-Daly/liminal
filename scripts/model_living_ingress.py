"""The sitting room that never made it through the wall.

py -3.13 -B scripts/model_living_ingress.py
Metres, front -Y, wallpaper at Y=0, carpet at Z=0. Only the surviving
fragments are exported; no wall, lights, blockers or map content.
"""
from math import cos, exp, sin, tau

from expedition_mesh import Model, Vector, bmesh, bpy, rotate
from model_lost_sofa import padded


def _welt(m, surface, axis, depth, finish, r=.0027):
    # Use the same distorted cover for the seams as for the filling.
    path = []
    for a, b in ((-1,-1), (1,-1), (1,1), (-1,1)):
        for k in range(28):
            pair = [a, b]
            pair[int(a != b)] *= 1-k/14
            pair.insert(axis, depth)
            path.append(surface(*pair))
    m.tube(path+[path[0]], r, finish, n=6)


def _leg(m, x, y, top, dx, dy):
    def ring(z, r):
        return x+dx*(1-z/top), y+dy*(1-z/top), z, r, r

    m.loft([ring(z, r) for z, r in (
        (.026,.019), (.049,.021), (top*.66,.028), (top-.022,.033),
        (top-.012,.036), (top,.035))], "leather", n=16)
    m.loft([ring(z, r) for z, r in (
        (.006,.016), (.012,.018), (.043,.022), (.048,.022))], "brass", n=16)
    m.loft([ring(0,.014), ring(.008,.017)], "sole", n=12)


def _seat(m, x0, y0, z0, w, d, h, cloth, seam, wear):
    def cover(x, y, z):
        u, v = 2*x/w, 2*y/d
        belly = (1-u*u)*(1-v*v)
        hollow = exp(-4*(u+.12*wear)**2-5*(v-.12)**2)
        creases = sum(exp(-7*(v+.8)**2-450*(u-a+.27*a*(v+1))**2)
                      for a in (-.76, -.48, .51, .68))
        lip = .004*sin(20*u+wear+19*z)*exp(-18*(v+1)**2)
        return (x0+x+.004*wear*v, y0+y+lip,
                z0+z+max(0,2*z/h)*(.021*belly-(.040+.008*wear)*hollow-.011*creases)
                +.003*u*wear)

    s = padded(m, (w,d,h), h*.33, cover, cloth, (36,26,8))
    for depth in (-.68, .68):
        _welt(m, s, 2, depth, seam)


def _back(m, x0, y0, z0, width, height, cloth, seam, side):
    # A shallow wrap around the shoulders. Puckers meet the covered buttons.
    def panel(x, y, z):
        u, v = 2*x/width, 2*z/height
        tuck = 0.
        for a in (-.43, .43):
            dx, dz = x-a*width/2, z-.043
            d = dx*dx+dz*dz
            tuck += .033*exp(-d/.0016)+.010*exp(-d/.011-1650*(abs(dx)-abs(dz))**2)
        crease = .006*sin(32*u+6*v+side)*exp(-15*(v+.82)**2)
        puff = .032*(1-u*u)*(1-v*v)
        return (x0+x+.009*side*v, y0+y+.19*z-.031*u*u
                +max(0,-y/.076)*(tuck+crease-puff),
                z0+z-.018*u*u+.005*sin(5*u+side))

    s = padded(m, (width,.152,height), .062, panel, cloth, (36,8,32))
    _welt(m, s, 1, -.56, seam)
    for a in (-.43, .43):
        x, y, z = panel(a*width/2, -.076, .043)
        m.ell((x,y-.004,z), (.014,.009,.014), seam, n=14)


def _throw(m):
    # The one loose cushion is caught between the left arm and the back.
    matrix = rotate((-19, -13, 12))

    def cover(x, y, z):
        u, v = x/.204, z/.193
        fullness = (1-u*u)*(1-v*v)
        pinch = .007*sin(22*u+6*v)*exp(-16*(abs(v)-.89)**2)
        return Vector((-.656,-.501,.638)) + matrix @ Vector((
            x*(.90+.1*v*v), y*(1+.88*fullness)+pinch, z*(.92+.08*u*u)))

    s = padded(m, (.408,.148,.386), .048, cover, "khaki", (24,8,24))
    _welt(m, s, 1, 0., "leather", .0035)
    for base in (-.53, -.46, .36, .43):
        line = [s(u, -1, base+.135*cos(7*u)) for u in (i/24 for i in range(-23,24))]
        m.tube(line, .0032, "patch", n=6)


def couch(m):
    padded(m, (2.11,.896,.139), .035, lambda x,y,z:(x,y-.47,z+.218),
           "bntg", (44,18,6))
    padded(m, (2.10,.152,.605), .047, lambda x,y,z:(x,y-.113+.12*z,z+.56),
           "bntg", (42,8,18))
    m.box((0,-.473,.142), (2.064,.844,.056), "leather", .014)
    m.box((0,-.897,.151), (2.027,.007,.008), "brass", .002)
    for i in (-1, 0, 1):
        _seat(m, .59*i, -.602, .365, .583, .635, .164, "bntg", "bntg_trim", i)
        _back(m, .592*i, -.257, .665, .588, .505, "bntg", "bntg_trim", i)
    for side in (-1, 1):
        for foot in (-1, 1):
            _leg(m, .93*side, -.47+.325*foot, .14, .05*side, .052*foot)

        def roll(x, y, z):
            r = exp(-((z-.157)/.074)**2)
            return (side*.976+x*(1+.32*r)+side*(.06*z+.004*sin(31*y)*r),
                    y-.472-.026*z, z+.451+.115*y+.009*cos(13*y)+.005*sin(37*y)*r)

        arm = padded(m, (.183,.903,.458), .069, roll, "bntg", (12,36,18))
        _welt(m, arm, 1, -.90, "bntg_trim")
        _welt(m, arm, 0, .54*side, "bntg_trim")
    _throw(m)


def chair(m):
    _seat(m, 0,-.395,.391,.54,.536,.129,"canvas","khaki",-.6)
    _back(m, 0,-.123,.697,.55,.544,"canvas","khaki",0)
    m.box((0,-.39,.312), (.598,.516,.06), "leather", .022)
    m.box((0,-.65,.313), (.539,.009,.012), "neutral_trim", .003)
    for s in (-1, 1):
        # One continuous bowed rear stile from the glide to the high shoulder.
        m.loft([(s*x,y,z,w,d) for x,y,z,w,d in (
            (.331,-.078,0,.017,.018), (.323,-.085,.042,.019,.02),
            (.299,-.153,.242,.025,.026), (.295,-.175,.325,.026,.030),
            (.294,-.179,.42,.026,.032), (.291,-.151,.601,.024,.034),
            (.287,-.092,.808,.023,.031), (.277,-.056,.911,.023,.024),
            (.271,-.049,.931,.018,.016), (.268,-.048,.936,.012,.009))],
            "leather", n=18)
        m.loft([(s*x,y,z,w,d) for x,y,z,w,d in (
            (.349,-.678,0,.017,.018), (.34,-.666,.05,.019,.02),
            (.3,-.582,.304,.027,.033), (.301,-.579,.392,.026,.033),
            (.305,-.580,.48,.022,.027), (.312,-.602,.58,.026,.032),
            (.315,-.613,.606,.028,.037))], "leather", n=18)
        # Sculpted palm rest with an inset padded strip and brass joint caps.
        m.loft([(s*x,y,z,r,t) for x,y,z,r,t in (
            (.315,-.687,.594,.019,.009), (.315,-.675,.594,.045,.022),
            (.315,-.627,.596,.053,.026), (.313,-.55,.603,.048,.024),
            (.308,-.422,.615,.043,.019), (.298,-.286,.634,.036,.019),
            (.289,-.146,.678,.035,.025), (.285,-.123,.682,.029,.021))],
            "leather", axis="y", n=20)
        m.loft([(s*.312,y,z,w,h) for y,z,w,h in (
            (-.649,.614,.024,.007), (-.613,.619,.037,.014),
            (-.53,.628,.035,.016), (-.414,.635,.031,.014),
            (-.346,.641,.022,.007))], "canvas", axis="y", n=18)
        for y, z in ((-.58,.316), (-.174,.319), (-.151,.666)):
            m.rod((s*.310,y,z), (s*.329,y,z), .011, "brass", n=14)
            m.rod((s*.329,y,z), (s*.33,y,z), .005, "leather", n=8)
        for i in range(4):
            y = -.494+.08*i
            m.rod((s*.284,y,.328), (s*.304,y+.036,.598+.012*i), .009,
                  "leather", r2=.012, n=12)
    for z, y in ((.515,-.073), (.839,-.019)):
        m.rod((-.293,y,z), (.293,y,z), .019, "leather", n=16)


def _lamp(m, x, y, base):
    def turned(profile, finish):
        m.loft([(x,y,base+z,r,r) for z,r in profile], finish, n=40)

    turned([(0,.09), (.009,.105), (.019,.104), (.026,.092), (.033,.085)], "leather")
    turned([(.027,.091), (.036,.092), (.043,.076)], "brass")
    vase = [(.039,.064), (.059,.056), (.085,.082), (.126,.098),
            (.16,.101), (.201,.094), (.243,.075), (.287,.042), (.302,.036), (.324,.035)]
    turned(vase, "patch")
    for k in range(24):
        a = tau*k/24
        m.tube([(x+r*cos(a),y+r*sin(a),base+z) for z,r in vase], .0023, "khaki", n=6)
    turned([(.32,.038), (.333,.04), (.338,.033), (.341,.017), (.395,.014),
            (.402,.023), (.447,.022)], "brass")
    turned([(.439,.021), (.473,.026), (.501,.043), (.531,.045),
            (.557,.036), (.571,.018), (.576,.006)], "neutral")

    # Folded linen, hollow on both ends. The harp, bulb and pull are visible
    # underneath, with a rolled binding that follows the actual pleats.
    n = 112
    verts, faces = [], []
    for j, (z, r) in enumerate(((.378,.249), (.682,.127), (.682,.123), (.378,.245))):
        for i in range(n):
            a = tau*i/n
            radius = r+(.008 if i%2 else -.006)
            verts.append((x+radius*cos(a), y+radius*sin(a), base+z))
            p, q = j*n+i, j*n+(i+1)%n
            faces.append((p, q, (q+n)%(4*n), (p+n)%(4*n)))
    m._surface("white", verts, faces, smooth=False)
    for start in (0, n):
        m.tube(verts[start:start+n]+[verts[start]], .0048, "khaki", n=6)
    for k in range(4):
        a = k*tau/4
        m.rod((x,y,base+.675), (x+.125*cos(a),y+.125*sin(a),base+.68), .002, "brass")
    for s in (-1, 1):
        m.tube([(x+s*u,y,base+z) for u,z in (
            (0,.375), (.068,.419), (.074,.447), (.074,.580),
            (.055,.643), (.036,.663), (0,.675))], .003, "brass")
    turned([(.664,.015), (.682,.014), (.702,.006)], "brass")
    m.ell((x,y,base+.704), (.012,.012,.017), "leather", n=16)
    chain = [(x-.014-.027*t,y-.006-.023*t,base+.426-.205*t) for t in (i/16 for i in range(17))]
    m.tube(chain, .0015, "brass", n=6)
    for p in chain:
        m.ell(p, (.003,.003,.003), "brass", n=8)
    m.ell(chain[-1], (.008,.008,.018), "leather", n=14)
    m.tube([(x+dx,y+dy,base+.004) for dx,dy in (
        (0,.08),(-.036,.119),(-.092,.142),(-.18,.139),(-.229,.15),
        (-.253,.181),(-.261,.209),(-.255,.249),(-.226,.322),(-.228,.415))],
        .0038, "rubber", n=8)


def table(m):
    # A shallow two-drawer telephone table with the left drawer slightly ajar.
    for s in (-1, 1):
        for d in (-1, 1):
            _leg(m, s*.51,-.348+d*.23,.554,.054*s,.051*d)
        m.box((s*.568,-.346,.618), (.038,.598,.177), "leather", .005)
    m.box((0,-.346,.539), (1.164,.582,.035), "leather", .006)
    m.box((0,-.323,.617), (1.104,.552,.143), "sole", .003)
    for s in (-1, 1):
        y = -.706 if s < 0 else -.653
        x = s*.275
        m.box((x,y+.062,.624), (.527,.11,.116), "leather", .005)
        m.box((x,y,.626), (.54,.029,.136), "leather", .007)
        m.box((x,y-.016,.626), (.498,.012,.098), "rust", .005)
        m.box((x,y-.022,.626), (.487,.009,.087), "leather", .004)
        for a in (-.068,.068):
            m.rod((x+a,y-.024,.632), (x+a,y-.034,.632), .016, "brass")
            m.rod((x+a,y-.029,.632), (x+a,y-.055,.632), .006, "brass")
        m.tube([(x+dx,y-.055,.632+dz) for dx,dz in (
            (-.068,0), (-.055,-.012), (-.043,-.016), (.043,-.016), (.055,-.012), (.068,0))],
            .006, "brass")
    for z, w, d, h, finish in (
            (.708,1.21,.646,.028,"leather"), (.721,1.224,.655,.008,"brass"),
            (.74,1.238,.668,.034,"leather")):
        m.box((0,-.346,z), (w,d,h), finish, min(.011,h*.35))
    # Old water rings on the veneer, interrupted where the finish was rubbed.
    for x, y, r in ((-.330,-.431,.046), (-.306,-.420,.043)):
        m.tube([(x+r*cos(i*.16),y+r*sin(i*.16),.7571) for i in range(33)],
               .00105, "neutral_trim", n=5)
    _lamp(m, .284,-.341,.757)


def _cut(m, point, normal):
    bm = m.bm
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts,*bm.edges,*bm.faces],
                           plane_co=point, plane_no=normal, clear_outer=True, dist=.000001)
    rim = [e for e in bm.edges if e.is_boundary]
    caps = bmesh.ops.holes_fill(bm, edges=rim, sides=0)["faces"]
    for f in caps:
        f.smooth = False
        f.material_index = m.slots["leather"]
    bmesh.ops.triangulate(bm, faces=caps)


def build(author, angles, y, z):
    m = Model()
    author(m)
    matrix = rotate(angles)
    for v in m.bm.verts:
        v.co = matrix @ v.co + Vector((0,y,z))
    # A real slice, not a squashed or bent end. Keep the back cap just inside
    # the wallpaper so the silhouettes disappear cleanly at oblique angles.
    _cut(m, (0,.012,0), (0,1,0))
    _cut(m, (0,0,0), (0,0,-1))
    mid = (min(v.co.x for v in m.bm.verts)+max(v.co.x for v in m.bm.verts))/2
    for v in m.bm.verts:
        v.co.x -= mid
        v.co.z = max(0., v.co.z)
    bounds = [(min(v.co[i] for v in m.bm.verts), max(v.co[i] for v in m.bm.verts))
              for i in range(3)]
    (x0,x1), (y0,y1), (z0,z1) = bounds
    if not (-1.175 <= x0 < x1 <= 1.175 and -1.65 <= y0 < y1 <= .02
            and abs(z0) < .00001 and z1 < 2.6):
        raise ValueError(bounds)
    print(author.__name__, "UE bounds (m)", bounds)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for author, angles, y, z in (
            (couch, (0,8,13), .185,-.138),
            (table, (0,-3,9), .112,-.032),
            (chair, (-13,-17,-9), -.092,-.224)):
        build(author, angles, y, z).export("SM_LD_Ingress" + author.__name__.title())

"""Two freestanding Threshold anomalies. Floor pivots, +X front, metres."""
from math import cos, pi, sin, tau

from expedition_mesh import Model, Vector, bmesh, bpy, rotate

WOOD = "leather"
EDGE = "rust"
GILT = "brass"


def place(m, first, xyz, angles):
    bm = m.bm
    bm.verts.ensure_lookup_table()
    matrix = rotate(angles).to_4x4()
    matrix.translation = Vector(xyz)
    bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts[first:])


def turned(m, x, y, profile, finish, n=24):
    m.loft([(x,y,z,r,r) for z,r in profile], finish, n=n)


def chair(m, pos, angles, high=False):
    first = len(m.bm.verts)
    # Bentwood drum, welted cushion and brass upholstery tacks.
    m.loft([(0,0,z,r,.94*r) for z,r in
            [(-.049,.207),(-.042,.228),(-.009,.234),(0,.227)]], WOOD, n=32)
    m.loft([(0,0,z,r,.94*r) for z,r in
            [(-.005,.218),(.006,.23),(.027,.22),(.039,.183),(.044,.09)]],
           "fabric", n=32)
    for j in range(20):
        a = tau*j/20
        m.ell((.232*cos(a),.218*sin(a),-.018),(.005,)*3,GILT,n=8)
    for s in (-1,1):
        for d in (-1,1):
            # The inverted chair's feet draw out into increasingly thin roots.
            leg = [(-.037,.138,.131,.024),(-.067,.15,.143,.026),
                   (-.099,.158,.15,.018),(-.179,.15,.14,.014),
                   (-.276,.145,.141,.012),(-.367,.162,.16,.013),
                   (-.419,.176,.175,.017),(-.437,.179,.177,.013)]
            if high:
                leg += [(-.51,.18,.184,.011),(-.622,.16,.209,.006),(-.69,.141,.23,.002)]
            m.loft([(d*x,s*y,z,r,r) for z,x,y,r in reversed(leg)], WOOD,n=10)
            turned(m,.155*d,.146*s,[(-.103,.019),(-.094,.022),(-.086,.022)],GILT,n=10)
            if not high:
                turned(m,.179*d,.177*s,[(-.45,.014),(-.435,.015)],GILT,n=10)
        m.tube([(-.16,.127*s,-.025),(-.19,.149*s,.061),(-.206,.17*s,.212),
                (-.246,.184*s,.387),(-.265,.171*s,.478),(-.267,.147*s,.512)],
               .019,WOOD,n=10)
        m.tube([(-.208,.168*s,.232),(-.138,.215*s,.21),(-.028,.235*s,.201),
                (.109,.227*s,.222),(.148,.218*s,.211),(.162,.21*s,.177),
                (.147,.206*s,.153),(.124,.204*s,.151),(.112,.205*s,.17)],.015,WOOD)
        m.tube([(.137,.138*s,-.01),(.128,.175*s,.07),(.097,.199*s,.143),
                (.093,.225*s,.211)],.012,EDGE,n=8)
        # Opposed lyre scrolls within the back hoop.
        m.tube([(-.19,0,.069),(-.203,.065*s,.112),(-.214,.123*s,.194),
                (-.227,.131*s,.274),(-.245,.087*s,.357),(-.25,.061*s,.414),
                (-.25,.076*s,.446),(-.25,.109*s,.444),(-.25,.115*s,.418),
                (-.25,.098*s,.409)],.011,EDGE,n=8)
        m.ell((-.244,.098*s,.409),(.012,.014,.014),GILT,n=8)
    m.tube([(-.26,.174*cos(a),.461+.102*sin(a))
            for a in (pi*i/20 for i in range(21))],.021,WOOD)
    m.loft([(-.184,0,.01,.013,.05),(-.2,0,.13,.011,.025),
            (-.22,0,.25,.012,.017),(-.244,0,.412,.014,.039),
            (-.26,0,.502,.013,.083),(-.26,0,.55,.012,.053)],WOOD,n=12)
    m.ell((-.245,0,.508),(.008,.025,.033),GILT,n=12)
    m.ell((-.237,0,.508),(.005,.015,.022),"glass",n=10)
    m.tube([(.207*cos(i*pi/16),.207*sin(i*pi/16),-.23) for i in range(33)],.011,WOOD,n=8)
    place(m,first,pos,angles)


def coffee(m, x, y, z, angle):
    turned(m,x,y,[(.763,.035),(.766,.066),(.775,.084),(.778,.082),
                  (.771,.053),(.77,.024)],"white",n=28)
    first = len(m.bm.verts)
    turned(m,0,0,[(0,.027),(.005,.028),(.01,.026),(.021,.039),(.044,.046),
                  (.069,.049),(.07,.046),(.024,.036),(.012,.02)],"white")
    turned(m,0,0,[(.052,.044),(.055,.046)],"sole")
    turned(m,0,0,[(.062,.0488),(.065,.0492)],GILT)
    m.tube([(.046+.029*sin(t),0,.04+.02*cos(t))
            for t in (pi*i/12 for i in range(13))]+[(.032,0,.022)],.005,"white")
    place(m,first,(x,y,z),angle)


def chairs(m):
    turned(m,0,0,[(.064,.063),(.093,.085),(.124,.079),(.17,.042),
                  (.235,.055),(.264,.06),(.289,.042),(.49,.032),(.53,.053),
                  (.585,.045),(.631,.07),(.686,.177),(.709,.185)],WOOD,n=32)
    for z,r in [(.1,.086),(.266,.061),(.532,.055),(.692,.184)]:
        turned(m,0,0,[(z-.006,r),(z,r+.003),(z+.006,r)],GILT)
    for i in range(4):
        a = pi*(i+.5)/2
        m.tube([(r*cos(a),r*sin(a),z) for r,z in
                [(.027,.24),(.102,.162),(.169,.115),(.257,.112),(.323,.093),
                 (.349,.06),(.331,.032),(.297,.045),(.3,.06)]],.024,WOOD,n=12)
        turned(m,.33*cos(a),.33*sin(a),[(0,.032),(.012,.035),(.034,.025)],GILT)
    turned(m,0,0,[(.685,.438),(.705,.447),(.727,.449),(.729,.494),
                  (.742,.502),(.758,.50),(.763,.489)],WOOD,n=64)
    for r,z in [(.501,.749),(.448,.72),(.425,.762)]:
        m.tube([(r*cos(i*pi/32),r*sin(i*pi/32),z) for i in range(65)],.003,GILT,n=6)
    coffee(m,.253,-.164,.769,(0,0,-35))
    coffee(m,.182,.212,.903,(-23,12,53))
    for i in range(3):
        m.ell((.201,.235,.794+i*.031),(.005,.005,.008+i*.002),WOOD,n=10)
    chair(m,(-.09,-.755,.45),(0,0,72))
    chair(m,(.14,.788,.45),(0,0,-114))
    chair(m,(-.134,-.346,1.4),(-56,19,27))
    chair(m,(.116,.336,1.528),(59,-29,136))
    chair(m,(-.2,0,2.05),(180,0,180),high=True)


SPRING = 1.79


def arch(m, x, inside, outside, depth, finish):
    # A continuous extruded architrave, open at the spring line.
    pts, faces = [], []
    for i in range(49):
        a = pi*i/48
        for dx,r in [(-1,inside),(-1,outside),(1,outside),(1,inside)]:
            pts.append((x+dx*depth/2,r*cos(a),SPRING+r*sin(a)))
        if i:
            for k in range(4):
                p,q = 4*i+k,4*i+(k+1)%4
                faces.append((p-4,q-4,q,p))
    faces.extend([(0,1,2,3),(195,194,193,192)])
    m._surface(finish,pts,faces,smooth=False)


def panel(m, side, y, z, w, h):
    # Routed bevels with a narrow shadow reveal and raised central field.
    pts,faces = [],[]
    for i,(depth,inset) in enumerate([(.028,0),(.042,.01),(.044,.021),
                                      (.032,.033),(.033,.041),(.046,.055)]):
        for j,(sy,sz) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
            pts.append((depth*side,y+sy*(w/2-inset),z+sz*(h/2-inset)))
            if i:
                p,q = i*4+j,i*4+(j+1)%4
                faces.append((p-4,q-4,q,p))
    faces.extend([(0,1,2,3),(23,22,21,20)])
    m._surface("neutral_trim",pts,faces,smooth=False)
    m.box((.046*side,y,z),(.006,w-.111,h-.111),"fabric")


def knob(m, s):
    # Backplate with an oval escutcheon, keyhole and fluted brass grip.
    y = .412
    m.ell((s*.032,y,.974),(.009,.036,.108),GILT,n=20)
    m.ell((s*.039,y,.929),(.004,.008,.008),"black",n=10)
    m.box((s*.041,y,.919),(.003,.009,.016),"black")
    for z in (.887,1.061):
        m.ell((s*.037,y,z),(.004,.005,.005),"gunmetal",n=10)
    m.loft([(s*x,y,1.01,r,r) for x,r in
            [(.036,.033),(.043,.035),(.049,.031),(.053,.017),
             (.071,.013),(.078,.019),(.083,.018),(.092,.034),
             (.104,.04),(.117,.037),(.127,.027),(.131,.014)]],GILT,axis="x")
    for i in range(14):
        a = tau*i/14
        m.tube([(s*x,y+r*cos(a),1.01+r*sin(a)) for x,r in
                [(.087,.023),(.097,.038),(.106,.04),(.12,.035),(.128,.019)]],
               .0018,GILT,n=6)
    m.ell((s*.13,y,1.01),(.006,.014,.014),WOOD,n=12)


def door(m):
    # A broad plinth and twin fluted pilasters stand alone, with no wall or portal.
    m.box((0,0,.014),(.348,1.472,.028),WOOD,.006)
    m.box((0,0,.031),(.238,1.12,.012),GILT,.003)
    arch(m,0,.505,.674,.164,"khaki")
    for s in (-1,1):
        y = s*.59
        m.box((0,y,.91),(.165,.17,1.76),"khaki")
        for z,dx,dy,dz in [(.028,.52,.283,.056),(.078,.357,.248,.046),
                            (.154,.236,.22,.116),(.221,.254,.234,.03),
                            (1.708,.207,.207,.044),(1.747,.236,.225,.038),
                            (1.778,.254,.24,.024)]:
            m.box((0,y,z),(dx,dy,dz),"white",.005)
        for side in (-1,1):
            for j in range(-2,3):
                turned(m,.082*side,y+j*.027,[(.231,.009),(.265,.012),
                                             (1.66,.012),(1.69,.009)],"white",n=12)
            m.ell((.121*side,y,.158),(.011,.054,.055),"khaki",n=16)
            for i in range(8):
                a = i*pi/4
                m.ell((side*.132,y+.028*sin(a),.158+.028*cos(a)),(.006,.009,.021),
                      "white",rot=(-45*i,0,0),n=10)
    for s in (-1,1):
        for radius,r,finish in [(.519,.016,"white"),(.553,.006,GILT),
                                (.607,.019,"white"),(.657,.018,"white")]:
            m.tube([(s*.084,radius*cos(i*pi/48),SPRING+radius*sin(i*pi/48))
                    for i in range(49)],r,finish,n=12)
        m.box((s*.091,0,2.387),(.047,.118,.2),"white",.006)
        m.ell((s*.114,0,2.392),(.018,.039,.059),GILT,n=18)
        for j in range(1,16):
            a = j*pi/16
            m.ell((s*.084,.575*cos(a),SPRING+.575*sin(a)),(.009,.01,.01),GILT,n=8)
    for z in (.32,1.016,1.654):
        turned(m,.089,-.503,[(z+h,r) for h,r in
               [(-.077,.008),(-.069,.016),(-.058,.011),(-.054,.014),
                (.054,.014),(.058,.011),(.069,.016),(.077,.008)]],GILT,n=14)
        for offset in (-.036,0,.036):
            turned(m,.089,-.503,[(z+offset-.003,.015),(z+offset+.003,.015)],WOOD,n=14)
    first = len(m.bm.verts)
    m.box((0,0,.919),(.064,.984,1.742),"fabric")
    # Convex semicircular crown over the straight lower slab.
    arc = [(.492*cos(i*pi/48),SPRING+.492*sin(i*pi/48)) for i in range(49)]
    pts = [(x,y,z) for x in (-.032,.032) for y,z in arc]
    faces = [(i,(i+1)%49,(i+1)%49+49,i+49) for i in range(49)]
    faces.extend([tuple(range(49)),tuple(range(97,48,-1))])
    m._surface("fabric",pts,faces,smooth=False)
    for s in (-1,1):
        for y in (-.181,.181):
            for z,h in [(.331,.348),(.755,.397),(1.39,.714)]:
                panel(m,s,y,z,.326,h)
        for r,w in [(.428,.015),(.39,.008),(.091,.011)]:
            m.tube([(.036*s,r*cos(i*pi/32),SPRING+r*sin(i*pi/32))
                    for i in range(33)],w,"neutral_trim",n=10)
        for i in range(1,8):
            a = i*pi/8
            m.rod((.036*s,.09*cos(a),SPRING+.09*sin(a)),
                  (.036*s,.393*cos(a),SPRING+.393*sin(a)),.009,"neutral_trim",n=10)
        m.box((s*.036,0,SPRING),(.019,.876,.026),"neutral_trim",.004)
        m.box((s*.033,0,.094),(.007,.887,.063),GILT,.002)
        knob(m,s)
    m.box((0,.492,1.01),(.039,.005,.13),GILT,.002)
    m.box((0,.499,1.01),(.023,.012,.031),"steel",.003)
    for z in (.32,1.016,1.654):
        m.box((.03,-.471,z),(.01,.069,.096),GILT)
    # Rotate about the outside hinge barrel, not the slab's centre.
    angles = (0,0,-68)
    origin = Vector((.089,-.503,0)) + rotate(angles) @ Vector((-.034,.5,0))
    place(m,first,origin,angles)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build, limits in [("Chairs",chairs,(2.6,2.6,2.74)),
                                ("BlindDoor",door,(2.4,1.8,2.5))]:
        model = Model()
        build(model)
        bounds = [(min(v.co[i] for v in model.bm.verts),max(v.co[i] for v in model.bm.verts))
                  for i in range(3)]
        print(name, "UE bounds", bounds)
        assert abs(bounds[2][0]) < 1e-6
        assert all(hi-lo <= limit+1e-6 for (lo,hi),limit in zip(bounds,limits))
        model.export("SM_LD_"+name)

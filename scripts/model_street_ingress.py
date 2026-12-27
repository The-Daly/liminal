"""Three isolated office intrusions. UE metres, wallpaper Y=0, viewers at -Y."""
from math import cos, pi, radians, sin, tau
from random import Random

from expedition_mesh import Model, Vector, bmesh, bpy, rotate
from model_archive import _type


def transform(m, previous, angles, translation):
    matrix = rotate(angles)
    for v in m.bm.verts:
        if v not in previous:
            v.co = matrix @ v.co + Vector(translation)


def section(m, a, b, color, bevel=0):
    n = len(a)
    sides = [(j, (j+1)%n, (j+1)%n+n, j+n) for j in range(n)]
    m._surface(color, a+b, sides+[tuple(reversed(range(n))), tuple(range(n,2*n))],
               bevel, smooth=False)


def lettering(m, words, x, y, z, width, height, color, angle=0):
    # Looking along UE +Y, screen right is -X. Do not reflect the FBX twice.
    verts, faces = _type(words)
    sx = width / (2*max(abs(p[0]) for p in verts))
    sz = height / (2*max(abs(p[1]) for p in verts))
    c, s = cos(radians(angle)), sin(radians(angle))
    points = [(x-u*sx*c+v*sz*s, y-d*.052, z+u*sx*s+v*sz*c) for u,v,d in verts]
    m._surface(color, points, faces, smooth=False)


def bolt(m, x, y, z, r=.011):
    m.rod((x,y,z),(x,y-.003,z),r*1.35,"gunmetal",n=12)
    m.rod((x,y-.002,z),(x,y-.010,z),r,"steel",n=6)


def drilled_post(m):
    # A real open-backed channel. Each web cell closes around its punched hole.
    points, faces, index = [], [], {}

    def loop(coords):
        ids = []
        for q in coords:
            key = tuple(round(v,6) for v in q)
            if key not in index:
                index[key] = len(points)
                points.append(key)
            ids.append(index[key])
        return ids

    def bridge(a, b, omit=()):
        for j in range(12):
            k = (j+1)%12
            if j not in omit:
                faces.append((a[j],a[k],b[k],b[j]))

    for i in range(37):
        z = .317+i*.036
        outer, inner = [], []
        for y in (-.004, .001):
            angles = [pi/4+j*tau/12 for j in range(12)]
            outer.append(loop([(.023*cos(t)/max(abs(cos(t)),abs(sin(t))), y,
                                z+.018*sin(t)/max(abs(cos(t)),abs(sin(t)))) for t in angles]))
            inner.append(loop([(.006*cos(t),y,z+.006*sin(t)) for t in angles]))
            bridge(outer[-1],inner[-1])
        bridge(*inner)
        omit = ([] if i==36 else [0,1,2]) + ([] if i==0 else [6,7,8])
        bridge(*outer,omit)
    m._surface("steel",points,faces,smooth=False)
    for s in (-1,1):
        m.box((s*.027,.014,1.201),(.005,.037,1.814),"steel",.001,(0,0,-s*18))
        m.box((s*.038,.031,1.201),(.019,.005,1.814),"steel",.001)
    m.box((0,-.001,1.859),(.046,.005,.456),"steel")
    m.box((0,.008,.235),(.07,.044,.213),"gunmetal",.004)
    m.box((0,.007,.157),(.155,.129,.019),"rust",.004)
    for z in (.21,.291):
        bolt(m,0,-.014,z)
    for x in (-.059,.059):
        m.rod((x,0,.164),(x,0,.185),.012,"steel",n=6)


def stop(m):
    # Head twist and lean put one edge of the sign inside the wall.
    drilled_post(m)
    transform(m,set(),(-4,0,23),(.047,-.272,0))
    fixed = set(m.bm.verts)
    for y, r, thickness, color in ((0,.416,.009,"steel"),(-.005,.412,.003,"red"),
                                    (-.007,.394,.002,"white"),(-.009,.369,.0025,"red")):
        h = r*(2**.5-1)
        outline = [(r,h),(h,r),(-h,r),(-r,h),(-r,-h),(-h,-r),(h,-r),(r,-h)]
        section(m,[(x,y-thickness*.5,z) for x,z in outline],
                  [(x,y+thickness*.5,z) for x,z in outline],color,.0007)
    lettering(m,"STOP",0,-.011,0,.671,.223,"white")
    for z in (-.237,.237):
        bolt(m,0,-.010,z,.009)
        m.box((0,.013,z),(.118,.024,.055),"gunmetal",.004)
    rng = Random(762)
    for _ in range(23):
        x = rng.uniform(-.144,.135)
        m.ell((x,-.0103,rng.uniform(-.358,-.307)),
              (rng.uniform(.001,.009),.00055,rng.uniform(.001,.004)),"rust",n=8)
    transform(m,fixed,(-5,-5,23),(0,-.171,1.948))

    # Two concrete curb stones: a saw joint and exposed chipped ends, no roadway.
    for side in (-1,1):
        profile = [(.009,0),(-.383,0),(-.365,.092),(-.353,.128),
                   (-.333,.147),(-.311,.154),(.009,.154)]
        seam = [(.317+side*.003,y,z) for y,z in profile]
        end = [(side*(.834+rng.uniform(-.053,.054)),y,z) for y,z in profile]
        section(m,seam,end,"neutral",.003)
        for _ in range(24):
            x = (.317 + rng.uniform(.01,.47)) if side>0 else rng.uniform(-.76,.30)
            z = rng.uniform(.011,.085)
            m.ell((x,-.382+z*.19,z),(rng.uniform(.003,.014),.0025,.005),
                  rng.choice(("canvas","trim","neutral_trim")),n=6)


def rail(m, x, end):
    # Rolled flat-bottom rail: broad flange, narrow web, radiused running table.
    half = [(.072,0),(.072,.009),(.063,.014),(.018,.023),(.009,.033),
            (.008,.092),(.012,.104),(.031,.112),(.033,.117),(.033,.129)]
    profile = half+[(-u,z) for u,z in reversed(half)]
    for a,b in ((.009,-1.323),(-1.333,end)):
        section(m,[(x+u,a,.099+z) for u,z in profile],
                  [(x+u,b,.099+z) for u,z in profile],"rust",.0017)
        m.box((x,(a+b)/2,.232),(.068,a-b,.019),"steel",.006)
        m.box((x,(a+b)/2,.241),(.039,a-b-.005,.002),"reflect",.0008)
    for s in (-1,1):
        m.box((x+s*.017,-1.328,.161),(.021,.462,.070),"gunmetal",.004)
        for y in (-1.512,-1.391,-1.265,-1.144):
            m.rod((x+s*.026,y,.163),(x+s*.041,y,.163),.016,"steel",n=6)


def crossbuck(m):
    # The foreshortened left arms end in the paper. Lettering follows each blade.
    for deg,y in ((32,-.025),(-32,-.050)):
        c,s = cos(radians(deg)),sin(radians(deg))
        def blade(mid,length,depth,height,offset,color):
            m.box((-mid*c,y+offset,mid*s),(length,depth,height),color,.003,(0,deg,0))
        blade(.112,1.37,.021,.177,0,"steel")
        blade(.112,1.36,.006,.167,-.012,"white")
        if deg == 32:
            for t,word,w in ((-.461,"R",.084),(-.293,"AIL",.219),(.483,"ROAD",.461)):
                lettering(m,word,-t*c,y-.0155,t*s,w,.098,"black",deg)
        else:
            lettering(m,"CROSSING",-.106*c,y-.0155,.106*s,1.146,.103,"black",deg)
        for t in (-.54,.766):
            bolt(m,-t*c,y-.015,t*s,.006)
    for z in (-.055,.055):
        bolt(m,0,-.065,z,.008)


def signal(m,x,y,z):
    # A black target, potted lens and thin wraparound visor. No powered emitters.
    for r,offset,depth,key in ((.146,0,.016,"black"),(.106,-.01,.041,"gunmetal"),
                               (.092,-.048,.013,"rubber"),(.082,-.059,.007,"rust")):
        m.rod((x,y+offset,z),(x,y+offset-depth,z),r,key,n=32)
    m.ell((x,y-.064,z),(.075,.022,.075),"glass",n=24)
    for j in range(-4,5):
        h = j*.013
        m.tube([(x+d,y-.064-.022*(1-(h*h+d*d)/.075**2)**.5,z+h)
                for d in (-.045,-.025,0,.025,.045)],.00135,"red",n=6)
    curve = [(-.19+(pi+.38)*j/24) for j in range(25)]
    def visor(r):
        return [(x+r*cos(t),y-.043,z+r*sin(t)) for t in curve] + [
            (x+r*cos(t),y-.127-.072*sin(t),z+r*sin(t)) for t in reversed(curve)]
    # Join the curved skins explicitly so a triangulator cannot cap across the hood.
    points = visor(.104)+visor(.108)
    faces = [(j,(j+1)%50,(j+1)%50+50,j+50) for j in range(50)]
    for i in (0,50):
        faces.extend((i+j,i+j+1,i+48-j,i+49-j) for j in range(24))
    m._surface("gunmetal",points,faces)
    for s in (-1,1):
        bolt(m,x+s*.092,y-.014,z-.073,.006)


def crossing(m):
    rng = Random(911)
    for j,y in enumerate((-.127,-.631,-1.072,-1.747)):
        length = (2.16,2.208,2.193,2.178)[j]
        m.box((0,y,.042),(length,.216,.084),"leather",.011)
        for _ in range(12):
            x = rng.uniform(-1.,.85)
            v = y+rng.uniform(-.09,.09)
            m.rod((x,v,.083),(min(x+rng.uniform(.045,.34),1.056),v+.005,.0835),
                  rng.uniform(.0012,.0027),"rubber",.00065,n=5)
        for x in (-.7515,.7515):
            m.box((x,y,.091),(.302,.189,.016),"gunmetal",.003)
            for s in (-1,1):
                u = x+.11*s
                m.box((x+s*.084,y,.111),(.053,.116,.019),"rust",.003)
                for v in (y-.056,y+.056):
                    m.rod((u,v,.097),(u,v,.124),.018,"steel",n=6)
                m.tube([(u,y-.035,.109),(u-.037*s,y-.035,.135),
                        (u-.052*s,y,.121),(u-.037*s,y+.035,.135),(u,y+.035,.109)],
                       .007,"gunmetal",n=7)
    rail(m,-.7515,-2.187)
    rail(m,.7515,-2.043)
    for _ in range(110):
        x,y = rng.choice((-1,1))*rng.uniform(.47,1.057),rng.uniform(-1.95,-.049)
        r = rng.uniform(.009,.033)
        m.ell((x,y,r*.53),(r,r*.77,r*.53),rng.choice(("neutral","neutral_trim","rubber")),
              rot=(0,0,rng.uniform(0,180)),n=6)

    m.rod((.525,-.045,.069),(.525,-.045,2.105),.055,"steel",n=20)
    m.rod((.525,-.074,0),(.525,-.074,.235),.083,"gunmetal",.061,n=16)
    for z in (.22,1.24,1.445,1.933,2.02):
        m.rod((.525,-.055,z-.018),(.525,-.055,z+.018),.065,"gunmetal")
    m.box((.525,-.127,1.307),(.583,.068,.060),"steel",.012)
    for a in (.278,.772):
        signal(m,a,-.157,1.307)
    m.box((.525,-.077,1.967),(.111,.074,.158),"steel",.008)
    previous = set(m.bm.verts)
    crossbuck(m)
    transform(m,previous,(0,0,17),(.525,-.091,1.97))
    # Both left arms are cut by the same wallpaper plane, including their print.
    bm = m.bm
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                           plane_co=(0,.011,0),plane_no=(0,1,0),clear_outer=True,dist=.00001)
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary])


def luminaire(m):
    # Local origin at the socket. A shallow cast-aluminium cobra head with
    # a hinged door, gasket and a ribbed, unlit drop refractor.
    profile = ((-.780,.042),(-.773,.107),(-.73,.162),(-.63,.211),
               (-.49,.231),(-.31,.202),(-.135,.149),(-.060,.101),(.024,.071))
    m.loft([(0,y,.013,w,.026+.41*w) for y,w in profile],"steel",axis="y",n=32)
    for z,key,r in ((-.041,"rubber",.013),(-.058,"gunmetal",.015),(-.068,"steel",.008)):
        m.loft([(0,y,z,w*.975,r) for y,w in profile[:-1]],key,axis="y",n=32)
    m.loft([(0,-.51,z,w,d) for z,w,d in (
        (-.214,.037,.062),(-.208,.071,.11),(-.18,.121,.166),
        (-.143,.156,.207),(-.092,.177,.234),(-.070,.18,.24))],"glass",n=40)
    for i in range(28):
        c,s = cos(i*tau/28),sin(i*tau/28)
        m.tube([(.038*c,-.51+.063*s,-.214),(.072*c,-.51+.111*s,-.208),
                (.122*c,-.51+.167*s,-.18),(.157*c,-.51+.208*s,-.143),
                (.178*c,-.51+.235*s,-.092)],.0021,"neutral_trim",n=5)
    m.rod((0,0,0),(0,.079,0),.069,"gunmetal",.061)
    m.rod((0,.064,0),(0,.091,0),.065,"steel")
    for s in (-1,1):
        for j in range(5):
            y = -.328+.035*j
            m.box((s*.078,y,.084-j*.005),(.078,.013,.014),"gunmetal",.004,(0,s*12,0))
        m.box((s*.215,-.546,-.046),(.018,.061,.064),"steel",.007)
        m.rod((s*.226,-.589,-.036),(s*.226,-.503,-.036),.011,"gunmetal")
        m.rod((s*.079,-.179,-.068),(s*.079,-.179,-.084),.011,"steel",n=6)
    m.box((0,-.773,-.036),(.058,.023,.077),"gunmetal",.007)
    bolt(m,0,-.786,-.027,.008)
    m.rod((0,-.431,.11),(0,-.431,.145),.059,"black",n=24)
    m.rod((0,-.431,.14),(0,-.431,.183),.054,"glass",.047,n=24)
    m.rod((0,-.431,.18),(0,-.431,.192),.053,"steel",n=24)


def lamp(m):
    x,y = .541,-.210
    # Clipped foundation against the wall, four surviving anchor nuts.
    m.loft([(x,y,0,.265,.219),(x,y,.062,.265,.219),(x,y,.077,.25,.208)],
           "neutral",n=12)
    m.box((x,y,.097),(.32,.298,.043),"gunmetal",.016)
    for s in (-1,1):
        for t in (-1,1):
            a,b = x+.127*s,y+.111*t
            m.rod((a,b,.117),(a,b,.125),.025,"rust",n=16)
            m.rod((a,b,.124),(a,b,.147),.021,"steel",n=6)
            m.rod((a,b,.144),(a,b,.161),.011,"gunmetal",n=12)
    m.loft([(x,y,z,r,r) for z,r in ((.110,.133),(.145,.130),(.185,.119),
            (.221,.109),(.475,.103),(.528,.092),(.576,.075))],"gunmetal",n=12)
    for z,r in ((.141,.134),(.207,.118),(.508,.103),(.565,.083)):
        m.rod((x,y,z),(x,y,z+.014),r,"steel",n=24)
    m.box((x,y-.108,.353),(.104,.016,.222),"steel",.008)
    m.box((x,y-.117,.353),(.092,.009,.206),"neutral_trim",.004)
    for z in (.272,.434):
        bolt(m,x,y-.122,z,.008)
    for j in range(3):
        m.box((x,y-.123,.305+j*.012),(.053,.003,.004),"gunmetal")

    # The broken line of the mast goes partly through the wallpaper before
    # the elbow returns into the room, well below the acoustic ceiling grid.
    def center(z):
        f = (z-.54)/1.25
        return x-.148*f, y+.161*f, z

    m.rod(center(.543),center(1.79),.078,"steel",.053,n=16)
    for z,r in ((.59,.084),(1.18,.072),(1.734,.062)):
        m.rod(center(z),center(z+.032),r,"gunmetal",n=24)
    elbow = [Vector(center(1.77)),Vector((.321,-.020,2.278)),
             Vector((-.096,-.484,2.410)),Vector((-.311,-.870,2.370))]
    def bend(t):
        a,b,c,d = elbow
        return a*(1-t)**3 + b*(3*t*(1-t)**2) + c*(3*t*t*(1-t)) + d*t**3

    # Parallel cross sections avoid a visible kink at either end of the curve.
    rings = []
    for i in range(37):
        t = i/36
        tangent = (bend(t+.001)-bend(t-.001)).normalized()
        across = tangent.cross(Vector((1,0,0))).normalized()
        r = .054-.012*t
        rings.append((bend(t),across*r,tangent.cross(across)*r))
    m._sweep(rings,24,"steel")
    for t in (.025,.732,.765,.963):
        m.rod(bend(t),bend(t+.02),.059-.011*t,"gunmetal",n=20)
    previous = set(m.bm.verts)
    luminaire(m)
    transform(m,previous,(5,0,-29),elbow[-1])


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for label, build in (("Crossing",crossing),("Stop",stop),("Lamp",lamp)):
        model = Model()
        build(model)
        bounds = [(min(v.co[i] for v in model.bm.verts),max(v.co[i] for v in model.bm.verts))
                  for i in range(3)]
        print(label, "UE metres:", bounds)
        if any(a < low-.00001 or b > high+.00001 for (a,b),(low,high) in zip(
                bounds, ((-1.15,1.15),(-2.4,.012),(0,2.68)))):
            raise ValueError(f"{label} exceeds the wall envelope")
        model.export("SM_LD_Ingress"+label)

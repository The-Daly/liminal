"""Three-bay switchboard. UE metres, -Y front, pivot at the plinth floor centre.

Place at (7, 8, 0) in the unrotated utility kit. The handles, not the plinth,
set the front extent, so the origin is deliberately not the bounds centre.
"""
from math import cos, pi, sin, tau

from expedition_mesh import Model, bpy


BAYS = (-1.6, 0, 1.6)
BOUNDS = ((-2.5, 2.5), (-1.03, .8), (0, 4.4))


def disc(m, x, y, z, radius, depth, finish, n=16):
    """Round front fitting, measured outwards from its mounting surface."""
    m.rod((x,y,z), (x,y-depth,z), radius, finish, n=n)


def faceplate(m, points, y, depth, finish):
    n = len(points)
    verts = [(x,b,z) for b in (y,y-depth) for x,z in points]
    faces = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    faces.extend([tuple(range(n)),tuple(range(n,2*n))])
    m._surface(finish,verts,faces,smooth=False)


def plinth(m):
    m.box((0,0,.026),(5,1.6,.052),"gunmetal",.009)
    m.box((0,0,.15),(4.94,1.52,.214),"rubber",.012)
    m.box((0,0,.275),(5,1.6,.05),"gunmetal",.008)
    for x in BAYS:
        m.box((x,-.766,.15),(1.47,.022,.143),"gunmetal")
        for s in (-1,1):
            disc(m,x+s*.682,-.774,.15,.024,.013,"steel",6)
            for i in range(3):
                u = x+s*(.457+i*.061)
                faceplate(m,[(u-.047,.098),(u-.014,.098),(u+.047,.202),
                             (u+.014,.202)],-.776,.004,"hazard")
        for y in (-.78,.78):
            for d in (-.61,0,.61):
                m.rod((x+d,y,.299),(x+d,y,.31),.014,"steel",n=6)


def riser(m, x):
    # Four conduits held in a common gland beneath the square ceiling flange.
    m.box((x,0,4.35),(.68,.68,.1),"steel",.014)
    m.box((x,0,3.13),(.57,.57,.074),"gunmetal",.012)
    for s in (-1,1):
        for t in (-1,1):
            u,v = x+s*.099,t*.099
            m.rod((u,v,3.15),(u,v,4.32),.087,"gunmetal",n=16)
            for z in (3.196,4.265):
                m.rod((u,v,z-.036),(u,v,z+.036),.098,"steel",n=8)
            m.rod((x+s*.279,t*.279,4.276),(x+s*.279,t*.279,4.31),
                  .026,"gunmetal",n=6)
    for z in (3.43,4.063):
        m.box((x,0,z),(.392,.392,.046),"steel",.006)
        for d in (-.149,.149):
            disc(m,x+d,-.195,z,.015,.014,"gunmetal",6)
    # Two service leads peel out of the riser and sag into separate roof sockets.
    for s in (-1,1):
        u = x+s*.52
        m.tube([(x+s*.1,-.164,4.295),(x+s*.127,-.214,4.089),
                (x+s*.219,-.241,3.884),(x+s*.397,-.284,3.749),
                (u-s*.054,-.326,3.641),(u,-.361,3.479),(u,-.37,3.155)],
               .027,"rubber",n=10)
        for z,r,h,c in [(3.098,.058,.038,"steel"),(3.134,.046,.048,"gunmetal"),
                        (3.18,.035,.043,"rubber")]:
            m.rod((u,-.37,z),(u,-.37,z+h),r,c,n=10)


def meter(m, x, angle):
    z = 2.493
    disc(m,x,-.886,z,.168,.039,"steel",28)
    disc(m,x,-.924,z,.153,.021,"black",28)
    disc(m,x,-.943,z,.137,.01,"white",28)
    # Graduations are radial around the needle bearing, below the dial centre.
    pivot = z-.061
    for i in range(17):
        a = (i-8)*.102
        length = .031 if i%4 == 0 else .016
        r = .16-length/2
        m.box((x+r*sin(a),-.955,pivot+r*cos(a)),(.006,.005,length),
              "red" if i >= 14 else "black",rot=(0,a*180/pi,0))
    m.rod((x,-.958,pivot),(x+.151*sin(angle),-.958,pivot+.151*cos(angle)),
          .006,"red",r2=.002,n=6)
    disc(m,x,-.952,pivot,.015,.014,"gunmetal",10)


def instruments(m, x, index):
    fault = index == 1
    m.box((x,-.83,2.52),(.88,.12,.52),"black",.019)
    m.box((x,-.895,2.52),(.825,.02,.451),"gunmetal",.007)
    for s in (-1,1):
        meter(m,x+s*.198,(-.39,.735,.09)[index]+s*.096)
        for z in (2.322,2.718):
            disc(m,x+s*.384,-.904,z,.012,.007,"steel",8)
    m.box((x,-.922,2.696),(.642,.04,.049),"glass")
    m.box((x,-.954,2.696),(.613,.032,.029),"red" if fault else "mint",.006)
    for d in (-.208,-.104,0,.104,.208):
        m.box((x+d,-.961,2.696),(.008,.021,.031),"black")


def selector(m, x, z, angle):
    disc(m,x,-.766,z,.108,.021,"steel",24)
    disc(m,x,-.786,z,.095,.018,"black",24)
    for i in range(-4,5):
        a = i*30
        m.box((x+.081*sin(a*pi/180),-.805,z+.081*cos(a*pi/180)),
              (.005,.005,.016),"white",rot=(0,a,0))
    # Alternating ridges cut into the knob silhouette, rather than painted ticks.
    n = 40
    pts, faces = [], []
    for ring,(y,r) in enumerate([(-.802,.049),(-.82,.061),(-.895,.061),(-.904,.05)]):
        for j in range(n):
            a = tau*j/n
            radius = r-.006*(j%2) if ring in (1,2) else r
            pts.append((x+radius*sin(a),y,z+radius*cos(a)))
            if ring:
                p,q = (ring-1)*n+j,(ring-1)*n+(j+1)%n
                faces.append((p,q,q+n,p+n))
    faces.extend([tuple(range(n)),tuple(range(n*3,n*4))])
    m._surface("rubber",pts,faces,smooth=False)
    disc(m,x,-.903,z,.035,.006,"gunmetal",16)
    a = angle*pi/180
    m.box((x+.029*sin(a),-.91,z+.029*cos(a)),(.009,.004,.041),
          "white",rot=(0,angle,0))


def breaker(m, x, fault):
    m.box((x,-.796,1.74),(.268,.056,.544),"gunmetal",.014)
    m.box((x,-.832,1.74),(.14,.021,.44),"black",.009)
    for s in (-1,1):
        for z in (1.505,1.975):
            disc(m,x+s*.103,-.823,z,.012,.009,"steel",6)
        m.box((x+s*.103,-.827,1.74),(.027,.01,.295),"neutral")
    m.rod((x-.125,-.85,1.74),(x+.125,-.85,1.74),.055,"steel",n=16)
    z = 1.567 if fault else 1.913
    for s in (-1,1):
        u = x+s*.075
        m.rod((u,-.85,1.74),(u,-.993,z),.021,"gunmetal",n=8)
        m.rod((u,-.993,z),(u+s*.026,-.993,z),.032,"steel",n=12)
    m.rod((x-.076,-.993,z),(x+.076,-.993,z),.034,"white",n=16)
    for i in range(-2,3):
        u = x+i*.024
        m.rod((u-.003,-.993,z),(u+.003,-.993,z),.037,"rubber",n=16)


def test_leads(m, x, index):
    for j in range(2):
        u,v = x-.375+j*.083,x+.279+j*.083
        z = 1.49+j*.014
        bottom = 1.211+.061*j+.021*index
        for p in (u,v):
            disc(m,p,-.765,z,.039,.034,"steel",10)
            disc(m,p,-.798,z,.025,.065,"red" if j else "black",12)
        m.tube([(u,-.853,z),(u,-.905,z-.015),(u+.014,-.941,z-.074),
                (u+.049,-.96,bottom+.081),(u+.119,-.973,bottom+.031),
                (x-.071,-.974,bottom),(v-.143,-.966,bottom+.023),
                (v-.059,-.95,bottom+.082),(v-.012,-.932,z-.071),
                (v,-.9,z-.017),(v,-.852,z)],.012,"rust" if j else "rubber",n=8)


def vents(m, x):
    m.box((x,-.778,.88),(.964,.023,.518),"gunmetal",.008)
    for s in (-1,1):
        for z in (.646,1.114):
            disc(m,x+s*.456,-.789,z,.012,.009,"steel",8)
    for z in (.7,.88,1.06):
        m.box((x,-.795,z),(.86,.018,.086),"black")
        for d in (-.02,.02):
            m.box((x,-.823,z+d),(.853,.071,.013),"neutral_trim",rot=(24,0,0))
        m.box((x,-.817,z),(.018,.051,.091),"gunmetal")


def markings(m, x, index):
    # Enamel bay number and a raised lightning bolt above the isolator.
    m.box((x,-.777,2.891),(.26,.019,.127),"black",.005)
    for offset,segments in [(-.052,"abcdef"),(.052,("bc","abged","abgcd")[index])]:
        for key,(dx,dz) in zip("abcdefg",[(0,2),(1,1),(1,-1),(0,-2),
                                          (-1,-1),(-1,1),(0,0)]):
            if key in segments:
                size = (.01,.005,.036) if dx else (.042,.005,.009)
                m.box((x+offset+.024*dx,-.788,2.891+.022*dz),size,"white")
    u = x-.345
    for r,y,c in [(.118,-.768,"black"),(.102,-.772,"hazard")]:
        faceplate(m,[(u-r,1.999),(u+r,1.999),(u,1.999+1.66*r)],y,.005,c)
    faceplate(m,[(u+.013,2.13),(u-.039,2.057),(u-.006,2.062),
                 (u-.019,2.013),(u+.04,2.082),(u+.006,2.079)],
              -.776,.004,"black")


def cabinet(m, x, index):
    m.box((x,0,1.699),(1.52,1.3,2.802),"steel",.024)
    m.box((x,-.659,1.7),(1.365,.032,2.627),"rubber",.009)
    m.box((x,-.721,1.7),(1.32,.098,2.58),"neutral_trim",.017)
    for z in (.642,1.737,2.753):
        m.box((x-.672,-.696,z),(.116,.098,.165),"gunmetal",.009)
        for d in (-.051,.051):
            m.rod((x-.665,-.749,z+d-.044),(x-.665,-.749,z+d+.044),
                  .024,"steel",n=10)
    for z in (.733,2.633):
        disc(m,x+.562,-.769,z,.052,.023,"gunmetal",12)
        disc(m,x+.562,-.791,z,.032,.019,"steel",8)
        m.box((x+.562,-.811,z),(.01,.005,.044),"black",rot=(0,28,0))
    m.tube([(x+.559,-.76,1.542),(x+.559,-.861,1.542),(x+.559,-.897,1.562),
            (x+.559,-.909,1.602),(x+.559,-.909,1.878),(x+.559,-.897,1.918),
            (x+.559,-.861,1.938),(x+.559,-.76,1.938)],.018,"steel",n=10)
    for z in (1.542,1.938):
        disc(m,x+.559,-.766,z,.036,.033,"gunmetal",10)
    for i,c in enumerate(("red","amber","mint")):
        u = x+.239+i*.097
        disc(m,u,-.769,2.077,.039,.03,"gunmetal")
        active = i == (0 if index == 1 else 2)
        m.ell((u,-.799,2.077),(.028,.019,.028),c if active else "glass",n=12)
    riser(m,x)
    instruments(m,x,index)
    markings(m,x,index)
    breaker(m,x,index == 1)
    selector(m,x-.336,1.758,(-60,90,0)[index])
    selector(m,x+.336,1.758,(30,-120,60)[index])
    test_leads(m,x,index)
    vents(m,x)


def build(m):
    plinth(m)
    for i,x in enumerate(BAYS):
        cabinet(m,x,i)
    for s in (-1,1):
        m.box((2.365*s,.04,1.71),(.021,.943,2.3),"gunmetal",.005)
        m.box((2.38*s,.04,1.71),(.018,.911,2.265),"neutral_trim")
        for i in range(10):
            z = 2.153+i*.06
            m.box((2.393*s,.04,z),(.012,.68,.039),"black")
            m.box((2.408*s,.04,z+.011),(.043,.699,.013),"steel",rot=(0,s*26,0))


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model()
    build(model)
    for i,(lo,hi) in enumerate(BOUNDS):
        coords = [v.co[i] for v in model.bm.verts]
        if abs(min(coords)-lo) > 1e-6 or abs(max(coords)-hi) > 1e-6:
            raise ValueError(f"Unexpected axis {i} bounds: {min(coords)}, {max(coords)}")
    model.export("SM_LD_Switchboard")

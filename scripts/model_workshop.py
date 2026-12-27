"""Quarters C repair bench, in suite-local UE metres. Front +X, pivot (0,0,0)."""
from math import cos, sin, tau
from random import Random

from expedition_mesh import Model, Vector, bpy


NAME = "SM_LD_LoftWorkshop"
TOP = .81
LIGHT = (-3.893, 8.66, 1.241)
LOGBOOK = (-3.795, 8.39, .84)
# Centre X/Y, width/depth. Do not use one bounding box across the stool.
BLOCKERS = ((-3.935, 8.44, .87, 2.56), (-3.374, 8.09, .43, .43),
            (-3.995, 10.55, .73, 1.56))


def turned(m, x, y, profile, color, n=20):
    m.loft([(x, y, z, r, r) for z, r in profile], color, n=n)


def pull(m, x, y, z):
    m.tube([(x+a, y+b, z) for a,b in (
        (0,-.082),(.024,-.082),(.036,-.073),(.036,.073),(.024,.082),(0,.082)
    )], .008, "steel", n=8)
    for side in (-1, 1):
        m.rod((x-.002,y+side*.082,z),(x+.007,y+side*.082,z),.016,"gunmetal",n=10)


def label(m, x, y, z, width=.122):
    m.box((x,y,z),(.008,width,.05),"gunmetal")
    m.box((x+.005,y,z),(.003,width-.012,.039),"white")
    for i,f in enumerate((.68,.4)):
        m.box((x+.007,y-width*(.38-f/2),z+.008-i*.014),(.0015,width*f,.004),"neutral_trim")


def bench(m):
    rng = Random(241)
    for cy, heights in ((7.54,(.25,.18,.15)), (9.34,(.15,.15,.14,.14))):
        m.box((-3.944,cy,.053),(.661,.508,.106),"gunmetal",.012)
        m.box((-3.945,cy,.421),(.717,.57,.646),"meg",.013)
        m.box((-3.584,cy,.418),(.012,.526,.603),"rubber")
        base = .126
        for i,h in enumerate(heights):
            z = base+h/2
            x = -3.562 + (.016 if i == 1 and cy < 8 else 0)
            m.box((x-.03,cy,z),(.06,.513,h-.009),"meg",.007)
            m.box((x,cy,base+.013),(.006,.484,.009),"trim")
            label(m,x,cy,z+.034)
            pull(m,x,cy,z-.025)
            base += h
        for _ in range(15):
            m.box((-3.585,cy+rng.choice((-1,1))*.274,rng.uniform(.14,.70)),
                  (.003,.006,rng.uniform(.009,.038)),"steel")
    m.box((-4.29,8.44,.482),(.044,1.29,.425),"meg",.009)
    m.box((-3.95,8.44,.704),(.704,1.226,.081),"meg",.008)
    pull(m,-3.595,8.44,.701)
    # Butcher-block strips, iron fasteners and grain broken into short worn streaks.
    m.box((-3.935,8.44,.749),(.817,2.529,.025),"gunmetal",.006)
    for i in range(7):
        x = -4.298+i*.121
        m.box((x,8.44,.784),(.1206,2.557,.052),
              ("leather","khaki","neutral","khaki","khaki","neutral","khaki")[i],.003)
        for y in (7.202,9.678):
            m.rod((x,y,.808),(x,y,.811),.007,"gunmetal",n=10)
        for _ in range(13):
            u = x+rng.uniform(-.051,.051)
            y = rng.uniform(7.36,9.51)
            m.box((u,y,.81017),(rng.uniform(.0009,.0038),rng.uniform(.037,.36),.0006),
                  "neutral" if i in (0,1,3,4,6) else "khaki",rot=(0,0,rng.uniform(-1.3,1.3)))
    for _ in range(43):
        y = rng.uniform(7.22,9.66)
        m.box((-3.5115,y,rng.uniform(.77,.802)),(.0016,rng.uniform(.013,.109),.002),
              rng.choice(("leather","neutral")),rot=(rng.uniform(-6,6),0,0))
    for x,y in ((-3.699,7.946),(-3.59,8.819),(-4.052,9.468)):
        for j,finish in enumerate(("leather","khaki","leather")):
            m.ell((x,y,.8103+j*.0004),(.009-j*.003,.039-j*.012,.0009),finish,n=12)


def stool(m):
    x,y = -3.374,8.09
    def at(a,r,z):
        return x+r*cos(a), y+r*sin(a), z
    for i in range(4):
        a = i*tau/4+.46
        m.rod(at(a,.205,.013),at(a,.127,.45),.014,"steel",r2=.017)
        m.rod(at(a,.205,0),at(a,.205,.031),.021,"rubber",r2=.018)
        m.rod(at(a,.129,.419),at(a,.129,.453),.028,"gunmetal")
    m.tube([(x+.177*cos(i*tau/36),y+.177*sin(i*tau/36),.17) for i in range(37)],
           .012,"gunmetal",n=10)
    turned(m,x,y,[(.438,.154),(.45,.188),(.465,.188)],"gunmetal",40)
    turned(m,x,y,[(.462,.166),(.473,.19),(.503,.188),(.519,.17),(.523,.107),
                  (.519,.048)],"leather",48)
    turned(m,x,y,[(.484,.19),(.49,.191),(.493,.19)],"khaki",40)
    for i in range(18):
        a = i*tau/18
        m.ell(at(a,.189,.477),(.0045,)*3,"brass",n=8)


def log(m):
    x,y,_ = LOGBOOK
    m.box((x,y,.82),(.353,.485,.019),"leather",.008)
    # Build the two page blocks from curved cross sections, including the gutter.
    for s in (-1,1):
        profile = [(0,.832),(.021,.846),(.047,.851),(.128,.850),(.226,.843)]
        for i,finish in enumerate(("khaki","white","khaki","white")):
            dz = (3-i)*.0027
            rings = [(x,y+s*v,z-dz) for v,z in profile]
            points = [(u+a,v,w+b) for u,v,w in rings for a,b in
                      ((-.164,0),(.164,0),(.164,-.0035),(-.164,-.0035))]
            faces = [(0,1,2,3),(19,18,17,16)]
            for j in range(0,16,4):
                for k in range(4):
                    p,q = j+k,j+(k+1)%4
                    faces.append((p,q,q+4,p+4))
            m._surface(finish,points,faces,smooth=False)
        for j in range(12):
            u = x-.133+j*.022
            m.box((u,y+s*.086,.8508),(.001,.081,.0009),"neutral")
            if j not in (3,9):
                w = .043+(.032*sin(j*5+s))
                m.box((u-.004,y+s*.086,.8516),(.004,w,.001),"neutral_trim")
        m.box((x-.136,y+s*.17,.8479),(.018,.068,.001),"rust",rot=(-s*4,0,0))
    m.box((x+.088,y-.055,.824),(.258,.014,.004),"rust")
    a,b = Vector((x-.08,y+.216,.8498)), Vector((x+.086,y+.155,.854))
    d = (b-a).normalized()
    m.rod(a,b,.006,"patch",n=6)
    m.rod(a-d*.012,a,.0063,"brass",n=10)
    m.rod(a-d*.021,a-d*.012,.0057,"rust")
    m.rod(b,b+d*.019,.006,"khaki",r2=.0015,n=6)
    m.rod(b+d*.019,b+d*.024,.0015,"black",r2=.0003,n=6)


def lamp(m):
    x,y = -4.161,8.945
    turned(m,x,y,[(.811,.112),(.82,.125),(.84,.121),(.858,.073),(.864,.041)],"meg",36)
    turned(m,x,y,[(.86,.034),(.896,.034),(.908,.023)],"brass")
    a,b,c = (x,y,.903),(-4.236,8.885,1.324),(-4.016,8.728,1.521)
    for p,q in ((a,b),(b,c)):
        for side in (-1,1):
            dy = side*.022
            m.rod((p[0],p[1]+dy,p[2]),(q[0],q[1]+dy,q[2]),.009,"gunmetal",n=10)
    for u,v,z in (a,b,c):
        m.rod((u,v-.034,z),(u,v+.034,z),.025,"meg")
        m.rod((u,v-.036,z),(u,v+.036,z),.011,"brass",n=8)
    m.tube([(x-.019+.009*cos(i*tau/7),y+.009*sin(i*tau/7),.941+i*.00195)
            for i in range(99)],.0019,"steel",n=6)
    m.tube([(x-.019,y,.937),(x-.019,y,.917),a],.002,"steel")
    m.rod((x-.019,y,1.13),(-4.205,8.91,1.17),.003,"steel")
    d = (Vector(LIGHT)-Vector(c)).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    def hood(profile, color):
        m._sweep([(Vector(c)+d*t,u*r,v*r) for t,r in profile],32,color)
    hood([(.005,.027),(.065,.037),(.071,.045),(.118,.047),(.157,.099),
          (.196,.125),(.205,.127),(.206,.12),(.197,.118),(.155,.092),(.116,.036)],"meg")
    hood([(.055,.04),(.068,.041)],"brass")
    hood([(.113,.029),(.153,.041),(.183,.044),(.201,.031),(.21,.013)],"white")
    m.tube([(x,y,.835),(-4.298,8.968,.822),(-4.355,9.08,.83),
            (-4.364,9.13,.79),(-4.363,9.16,.61),(-4.283,9.19,.47)],.005,"rubber")


def tools(m):
    # Rolled edge, stitched pockets, gripped drivers, leather keeper straps.
    x,y = -3.877,7.582
    m.box((x,y,.817),(.438,.576,.012),"canvas",.005)
    m.rod((x-.224,y-.266,.861),(x+.215,y-.266,.861),.048,"canvas",n=28)
    for u in (-.157,.147):
        m.rod((x+u,y-.266,.861),(x+u+.029,y-.266,.861),.051,"leather",n=18)
        m.box((x+u+.012,y-.246,.906),(.037,.037,.01),"brass",.003)
    for i,color in enumerate(("rust","rubber","patch","meg","rust","rubber")):
        v = y-.173+.08*i
        m.rod((x-.155,v,.843),(x+.153,v,.843),.007,"steel",n=8)
        m.loft([(x+u,v,.843,r,r) for u,r in (
            (-.197,.01),(-.189,.021),(-.115,.022),(-.084,.016),(-.072,.02),(-.065,.019))],
            color,axis="x",n=12)
        m.rod((x-.068,v,.843),(x-.047,v,.843),.013,"steel",n=10)
        m.box((x+.091,v,.84),(.186,.078,.034),"trim",.008)
        for j in range(9):
            m.box((x+.014+j*.019,v-.036,.856),(.011,.002,.002),"khaki")
    x,y = -3.83,8.865
    turned(m,x,y,[(.811,.042),(.816,.046),(.92,.05),(.924,.048),(.92,.044),
                  (.826,.041)],"white",32)
    turned(m,x,y,[(.916,.0504),(.923,.051),(.925,.049),(.923,.044),(.917,.043)],"neutral_trim",32)
    turned(m,x,y,[(.878,.043),(.88,.044)],"leather",24)
    m.tube([(x,y+.044+.047*sin(i*tau/24),.868+.036*cos(i*tau/24))
            for i in range(13)],.008,"white")
    # Enamel sorting tray: two sizes of loose fastener, not a closed loot box.
    x,y = -4.044,9.407
    m.box((x,y,.818),(.329,.407,.014),"neutral_trim",.006)
    for s in (-1,1):
        m.box((x+s*.16,y,.844),(.009,.404,.05),"neutral_trim",.004)
        m.box((x,y+s*.199,.844),(.315,.009,.05),"neutral_trim",.004)
    m.box((x,y+.025,.841),(.312,.007,.039),"neutral_trim",.003)
    for j in range(6):
        v = y-.15+j*.028
        u = x+.027*sin(j*4)
        m.rod((u-.075,v,.836),(u+.071,v,.836),.006,"steel",n=10)
        m.rod((u+.069,v,.836),(u+.083,v,.836),.012,"gunmetal",n=6)
        for k in range(7):
            t = u-.073+.004*k
            m.rod((t,v,.836),(t+.002,v,.836),.007,"gunmetal",n=8)
    for j in range(9):
        u,v = x-.111+(j%4)*.072+.013*cos(j), y+.059+(j//4)*.052
        turned(m,u,v,[(.825,.018),(.827,.021),(.844,.021),(.846,.018),
                      (.8463,.009),(.845,.008),(.827,.008)],"brass",6)


def shelves(m):
    for x in (-4.32,-3.67):
        for y in (9.816,11.284):
            m.box((x,y,.019),(.078,.078,.038),"rubber",.007)
            m.box((x,y,.981),(.048,.048,1.938),"gunmetal",.004)
            for i in range(23):
                m.box((x+.024,y,.093+i*.08),(.002,.012,.027),"black")
    for y1,y2 in ((9.82,11.28),(11.28,9.82)):
        m.rod((-4.34,y1,.19),(-4.34,y2,1.826),.009,"steel",n=8)
    for z in (.164,.615,1.066,1.517,1.946):
        m.box((-3.995,10.55,z-.025),(.71,1.538,.05),"neutral_trim",.006)
        m.box((-3.637,10.55,z-.026),(.007,1.364,.019),"steel")
        for y in (9.82,11.28):
            m.rod((-3.645,y,z-.025),(-3.63,y,z-.025),.013,"steel",n=6)
    for y,z,w,h,c in ((10.182,.164,.61,.357,"meg"),(10.88,.164,.627,.307,"neutral"),
                      (10.09,.615,.426,.29,"khaki"),(11.,1.066,.395,.237,"meg"),
                      (10.78,1.517,.492,.264,"khaki")):
        m.box((-3.997,y,z+h/2),(.555,w,h),c,.01)
        m.box((-3.997,y,z+h-.022),(.577,w+.02,.055),c,.006)
        m.box((-3.716,y,z+h*.58),(.012,.16,.041),"rubber",.005)
        label(m,-3.714,y,z+.062)
    rng = Random(8)
    for y,z,count in ((10.37,.615,9),(9.92,1.066,6),(9.903,1.517,7)):
        for i in range(count):
            w,h = rng.uniform(.044,.083),rng.uniform(.215,.35)
            x = rng.uniform(-3.82,-3.727)
            v = y+w/2
            c = rng.choice(("rust","meg","leather","neutral_trim","canvas"))
            m.box((x-.141,v,z+h/2),(.272,w-.009,h-.004),"khaki")
            m.box((x,v,z+h/2),(.017,w,h),c,.006)
            for s in (-1,1):
                m.box((x-.14,v+s*(w/2-.002),z+h/2),(.28,.004,h),c)
            m.box((x+.009,v,z+h*.737),(.002,w-.011,.045),"white")
            m.box((x+.009,v,z+.037),(.002,w-.008,.007),"brass")
            y += w+.003
    # A battered portable radio and two repair-wire spools.
    m.box((-3.927,10.538,1.184),(.225,.381,.236),"leather",.019)
    m.box((-3.811,10.538,1.184),(.014,.355,.206),"gunmetal",.006)
    for i in range(11):
        m.box((-3.802,10.457,1.104+i*.016),(.009,.155,.007),"steel")
    m.box((-3.799,10.627,1.229),(.018,.131,.062),"khaki")
    for y in (10.59,10.663):
        m.rod((-3.81,y,1.135),(-3.77,y,1.135),.028,"rubber")
    m.tube([(-3.93,10.41,1.29),(-3.93,10.41,1.353),(-3.93,10.67,1.353),
            (-3.93,10.67,1.29)],.012,"gunmetal")
    for y,c in ((11.109,"rust"),(11.096,"brass")):
        z = .615 if c=="rust" else 1.517
        turned(m,-3.876,y,[(z,.086),(z+.014,.086),(z+.015,.045),
                           (z+.166,.045),(z+.167,.086),(z+.182,.086)],"leather")
        for i in range(10):
            turned(m,-3.876,y,[(z+.015+i*.015,.071),(z+.022+i*.015,.074),
                               (z+.03+i*.015,.071)],c,16)


def build():
    m = Model()
    for part in (bench, stool, log, lamp, tools, shelves):
        part(m)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = build()
    bounds = [(min(v.co[i] for v in mesh.bm.verts),max(v.co[i] for v in mesh.bm.verts))
              for i in range(3)]
    print("Suite metres:", bounds)
    for (lo,hi),(a,b) in zip(bounds, ((-4.37,-3.14),(7.15,11.34),(0,2.08))):
        if lo < a or hi > b:
            raise ValueError(bounds)
    for vertex in mesh.bm.verts:
        x,y,_ = vertex.co
        if not any(abs(x-a)<=w/2 and abs(y-b)<=d/2 for a,b,w,d in BLOCKERS):
            raise ValueError(f"Outside workshop footprints: {vertex.co}")
    mesh.export(NAME)

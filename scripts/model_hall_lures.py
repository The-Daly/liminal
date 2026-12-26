"""Optional hall encounters. Metres, +X forward; Weaver hangs from its origin."""
from math import cos, exp, pi, sin, tau

from expedition_mesh import Model, Vector, bpy


def taper(m, path, color, n=10, flat=1.0):
    """Transport an oval section along a bent spine of (x, y, z, radius)."""
    pts = [Vector(row[:3]) for row in path]
    rings = []
    a = None
    for i, (pt, row) in enumerate(zip(pts, path)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized()
        a = (d.orthogonal() if a is None else a - d * a.dot(d)).normalized()
        rings.append((pt, a * row[3], d.cross(a) * (row[3] * flat)))
    m._sweep(rings, n, color)


def shin(m, start, end, width, bow):
    """Ridged chitin, pinched at the hinge and flared over the next joint."""
    start, end, bow = Vector(start), Vector(end), Vector(bow)

    def at(t):
        return start.lerp(end, t) + bow * (4 * t * (1 - t))

    taper(m, [(*at(t), width * r) for t, r in
              [(0,.58),(.09,1),(.22,.97),(.55,.65),(.83,.49),(.93,.64),(1,.38)]],
          "shell", flat=.82)
    m.rod(at(.77), at(.84), width*.60, "tendon", r2=width*.55, n=10)
    m.rod(at(.14), at(.14) + (start-end)*.13 + bow*1.3, width*.41,
          "black", r2=.002, n=7)
    axis = (end-start).normalized()
    lateral = axis.cross(Vector((0,0,1))).normalized()
    for j in range(14):
        t = .13 + j*.054
        normal = (lateral*(-1)**j + axis.cross(lateral)*sin(j*2.7)).normalized()
        length = width*(1.15 + .36*cos(5*j+start.y))
        root = at(t) + normal*width*(.53-.39*t)
        m.rod(root, root+normal*length+axis*width*.73, width*.067,
              "strand", r2=.0005, n=4)


def lure(m, anchor, x, y, low, r):
    # Lay oblique, slipping loops over the same asymmetric profile as the core.
    neck = (x, y, low + 2.55*r)
    knot = (x-.035, y*.92, neck[2]+.23)
    m.tube([anchor, knot, neck], .006, "silk", n=6)
    m.tube([(0,0,-.46), (x*.55, y*.5, knot[2]*.72-.19), knot], .0035, "silk", n=5)

    def core(h):
        return (x+.095*r*sin(h*3), y+.064*r*cos(5*h), low+r*(1+h+.51*max(h,0)**3))

    rings = []
    for i in range(17):
        h = -cos(pi*i/16)
        w = r*max(.085, sin(pi*i/16))*(1-.15*h)
        rings.append((*core(h),w,.94*w))
    m.loft(rings, "silk", n=20)
    m.rod(core(.96), neck, .21*r, "silk", r2=.075*r, n=9)
    for j in range(13):
        path = []
        for i in range(25):
            a = tau*i/24 + j*1.33
            h = (.22+.72*abs(sin(j*1.61)))*sin(a+j*2.4) + .022*cos(3*a)
            angle = a + .23*sin(2*a+j) + y*3
            w = r*(1-h*h)**.5*(1-.15*h)*(1.02+.023*sin(j+5*a))
            u,v,z = core(h)
            path.append((u+w*cos(angle), v+.94*w*sin(angle), z))
        m.tube(path, r*(.019+.015*(j%3)), "silk" if j%4 else "white", n=4)


def weaver(m):
    # Four pairs of folded outriggers; their adhesive pads share the ceiling plane.
    for s in (-1, 1):
        for i, (x, y, z, u, v) in enumerate([
                (.69,.39,-.71,1.12,.56), (.41,.69,-.59,.69,1.11),
                (-.24,.73,-.54,-.49,1.17), (-.66,.43,-.62,-1.09,.65)]):
            root = (.265-.167*i, s*.12, -.33)
            knee = (x, s*y, z+.033*s)
            ankle = (u*.94, s*v*.94, -.156)
            shin(m, root, knee, .061, (0,.025*s,-.058))
            shin(m, knee, ankle, .044, (x*.075,.055*s,-.026))
            m.ell(knee, (.041,.043,.052), "tendon", n=12)
            taper(m, [(*ankle,.021),(u,s*v,-.084,.014),
                      (u*.995,s*v*.995,-.034,.027),(u*.995,s*v*.995,-.018,.031)],
                  "black")
            m.loft([(u*.98,s*v*.98,-.035,.035,.031),
                    (u*.98,s*v*.98,-.009,.073,.056),
                    (u*.98,s*v*.98,0,.077,.061)], "rubber", n=12)
            if i in (0, 2, 3):
                m.tube([ankle, (x*.62,s*y*.71,-.59), (0,0,-.46)], .004, "silk", n=5)

    m.loft([(-.64,0,-.18,.045,.042),(-.59,0,-.21,.147,.12),
            (-.49,0,-.26,.219,.187),(-.35,0,-.30,.26,.218),
            (-.19,0,-.32,.232,.20),(-.07,0,-.31,.133,.14),
            (.08,0,-.32,.083,.088)], "black", axis="x")
    for i, (x, w, h) in enumerate([(-.51,.217,.18),(-.40,.261,.219),
                                    (-.28,.266,.222),(-.165,.235,.20)]):
        z = -.26-.019*i
        m.loft([(x+dx,0,z,w*f,h*f) for dx,f in
                [(-.067,.89),(-.051,1.04),(-.011,1.03),(.069,.92)]],
               "shell", axis="x", n=20)
        m.tube([(x-.05+.054*cos(a), w*1.04*sin(a), z-h*1.03*cos(a))
                for a in [j*.2 for j in range(-8,9)]], .007, "tendon", n=6)
    m.loft([(-.06,0,-.31,.106,.095),(.04,0,-.32,.20,.16),
            (.17,0,-.345,.248,.186),(.29,0,-.385,.218,.181),
            (.384,0,-.407,.134,.121),(.415,0,-.419,.063,.064)], "shell", axis="x")
    for s in (-1, 1):
        for x,y,z,r in [(.394,.036,-.494,.017),(.386,.073,-.493,.021),
                        (.371,.107,-.491,.013),(.36,.049,-.524,.014),
                        (.348,.088,-.517,.012),(.396,.104,-.465,.011)]:
            m.ell((x,s*y,z), (1.35*r,1.26*r,1.29*r), "black", n=10)
            m.ell((x+.59*r,s*(y+.3*r),z-.65*r), (r,r,r), "glass", n=10)
            m.ell((x+1.13*r,s*(y+.47*r),z-1.38*r), (.21*r,)*3, "enamel", n=8)
        taper(m, [(.24,s*.084,-.47,.043),(.29,s*.105,-.55,.054),
                  (.324,s*.102,-.614,.047),(.35,s*.079,-.663,.026),
                  (.387,s*.029,-.691,.004)], "shell", n=14)
        for i in range(7):
            t = i/6
            m.rod((.314+.033*t,s*.083,-.561-.09*t),
                  (.39+.023*t,s*(.058-.039*t),-.59-.081*t),.005,"enamel",r2=.0008,n=5)
        taper(m, [(.163,s*.148,-.432,.032),(.16,s*.163,-.567,.025),
                  (.198,s*.175,-.694,.018),(.23,s*.132,-.773,.012),
                  (.257,s*.069,-.794,.002)], "tendon")
        m.tube([(.23,s*.132,-.773),(.077,s*.21,-.93),(-.055,s*.40,-1.06),
                (-.19,s*.70,-.82),(-.226,s*.73,-.55)], .004, "silk", n=5)

    lure(m, (.23,.132,-.773), .29, .052, -2.20, .139)
    lure(m, (-.19,-.70,-.82), -.06, -.49, -1.77, .109)
    lure(m, (-.19,.70,-.82), -.15, .58, -1.53, .089)


def leg(m, s):
    x, y = s*.088, s*.143
    # Creased trouser legs over a pair of long, turned-up work boots.
    m.loft([(x,y,.116,.055,.051),(x,y,.164,.069,.062),
            (x-.01,y,.183,.075,.066),(x,y,.191,.063,.058),
            (x-.019,y,.227,.068,.059),(x-.016,y,.331,.059,.058),
            (x*.65,y,.426,.067,.065),(x*.64+.044,y,.516,.052,.056),
            (x*.63+.052,y,.538,.069,.062),(x*.62+.043,y,.565,.059,.056),
            (x*.65+.066,y,.603,.069,.065),(.022+x*.48,y*.91,.722,.079,.071),
            (-.039,y*.68,.914,.092,.083),(-.04,y*.61,1.02,.076,.074)], "fabric", n=18)
    m.loft([(x+.044,y,0,.146,.061),(x+.047,y,.018,.155,.069),
            (x+.048,y,.035,.154,.069),(x+.047,y,.043,.149,.065)], "sole", n=20)
    m.loft([(x+.045,y,.036,.148,.064),(x+.046,y,.062,.144,.065),
            (x+.052,y,.079,.135,.064),(x+.053,y,.091,.127,.06),
            (x+.022,y,.102,.096,.058),(x+.005,y,.132,.073,.056),
            (x-.004,y,.167,.065,.056)], "leather", n=20)
    for i in range(4):
        u, z = x+.133-i*.017, .092+i*.012
        m.tube([(u-.012,y-.038,z-.009),(u,y,z+.004),
                (u-.012,y+.038,z-.009)], .004, "canvas", n=6)
    m.tube([(x,y+s*.063,.18),(x-.018,y+s*.056,.33),
            (x*.64+.04,y+s*.055,.52),(x*.65+.05,y+s*.060,.61),
            (-.022,y+s*.063,.86)], .004, "trim", n=6)


def coat_tails(m):
    # Closed cloth shell, not a solid skirt. A torn placket splits over the knees.
    n = 60
    points, faces = [], []
    for k in range(n):
        a = tau*k/n
        tear = (.065 if k%7 == 0 else .018)*cos(3.4*k)
        hem = .762 + .15*max(cos(a),0)**4 + .041*sin(a*3) + tear
        for t, inset in [(0,0),(.36,0),(.82,0),(1,0),(1,.006),(.82,.006),(.36,.006),(0,.006)]:
            fold = .014*t*sin(11*a+t) - inset
            points.append((-.045+(.115+.038*t+fold)*cos(a),
                           (.149+.079*t+fold)*sin(a), 1.09+(hem-1.09)*t))
        for j in range(8):
            p, q = k*8, (k+1)%n*8
            h = (j+1)%8
            faces.append((p+j,q+j,q+h,p+h))
        if k%3 == 0:
            x,y,z = points[k*8+3]
            taper(m, [(x,y,z+.004,.003),(x+.004,y,z-.009,.002),
                      (x-.005,y+.006,z-.023-.013*sin(k),.0007)], "strand", n=5)
    m._surface("cloth", points, faces)


def arm(m, s):
    # One elbow thrusts forward as if inviting the observer to come closer.
    x, y, z = .102+s*.118, s*.302, .678+s*.078
    taper(m, [(-.01,.125*s,1.492,.067),(-.022,.186*s,1.504,.087),
              (-.037,.231*s,1.463,.087),(-.052,.245*s,1.389,.071),
              (-.078,.268*s,1.22,.055),(-.08,.265*s,1.18,.069),
              (-.085,.27*s,1.151,.057),(-.077,.267*s,1.124,.064),
              (-.071,.272*s,1.095,.055),(-.045,.284*s,1.052,.06),
              (x*.61-.022,y,z+.163,.049),(x-.019,y,z+.066,.039),
              (x-.012,y,z+.052,.046),(x,y,z,.038)], "cloth", n=16)
    m.rod((x-.014,y,z+.053),(x,y,z-.009),.044,"trim",r2=.039,n=14)
    m.tube([(-.031,.308*s,1.44),(-.06,.318*s,1.37),(-.085,.326*s,1.15),
            (-.043,.337*s,1.06),(x*.61-.022,y+s*.047,z+.163),
            (x-.014,y+s*.041,z+.05)], .005, "khaki", n=7)
    reach = .78 if s > 0 else .14
    taper(m, [(x,y,z+.015,.032),(x+.02*reach,y,z-.035,.039),
              (x+.06*reach,y,z-.074,.054),(x+.09*reach,y,z-.107,.047)],
          "glove", n=14, flat=.63)
    for i, length in enumerate((.124,.155,.174,.142)):
        d = (i-1.5)*.021
        u, v, h = x+.085*reach+d*.67, y+d*.75, z-.093
        taper(m, [(u,v,h,.014),(u+.04*reach,v+d*.17,h-.043,.012),
                  (u+reach*length*.73,v+d*.2,h-length*.68,.010),
                  (u+reach*length-.023,v-s*.016,h-length*.91,.009),
                  (u+reach*length-.048,v-s*.03,h-length,.003)], "rubber", n=8)
    taper(m, [(x+.028,y-s*.014,z-.047,.019),(x+.067,y-s*.045,z-.08,.015),
              (x+.082,y-s*.065,z-.115,.012),(x+.069,y-s*.069,z-.14,.004)], "glove")


def borrowed_face(m):
    # The head tilts with the hood, but the two halves of the expression disagree.
    m.loft([(.015,0,1.526,.103,.131),(.035,.008,1.585,.119,.12),
            (.061,.022,1.651,.103,.093),(.084,.04,1.728,.114,.109),
            (.09,.055,1.815,.119,.117),(.089,.061,1.868,.093,.088),
            (.087,.066,1.895,.052,.049),(.086,.069,1.9,.021,.018)], "fabric")
    def face(u, v, depth=0):
        # Facial landmarks in metres from the cheek line; u follows the local tilt.
        h = v/.117
        w = (.09+.014*h)*(1-h*h)**.5
        def bulge(a,b,rx,rz):
            return exp(-((u-a)/rx)**2-((v-b)/rz)**2)
        relief = .022*bulge(-.004,-.022,.013,.012) + .014*bulge(0,.002,.009,.037)
        relief += .008*bulge(-.008,-.085,.032,.017)
        for s in (-1,1):
            relief -= .012*bulge(.036*s,.014+s*.006,.021,.013)
            relief += .012*bulge(.036*s,.033+s*.006,.028,.011)
            relief += .011*bulge(.049*s,-.008,.02,.014)
            relief -= .011*bulge(.046*s,-.034,.017,.017)
            relief += .007*bulge(.012*s,-.023,.007,.007)
        x = .165-.006*h + (.082*(1-h*h)**.5+relief)*max(0,1-(u/w)**2)**.5
        return (x+depth,.043+.18*v+u,1.754+v)

    # Dense front half for the recessed sockets and nose; close behind the hood.
    n = 60
    pts, polys = [], []
    for i in range(55):
        h = (i-27)/27.2
        for j in range(n):
            a = pi*(j/(n-1)-.5)
            pts.append(face((.09+.014*h)*(1-h*h)**.5*sin(a),h*.117))
            if i:
                p,q = (i-1)*n+j, (i-1)*n+(j+1)%n
                polys.append((p,q,q+n,p+n))
    polys.extend([tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))])
    m._surface("hide",pts,polys)
    for s in (-1, 1):
        m.tube([(.146,.058+s*.063,1.865),(.144,.05+s*.104,1.804),
                (.149,.04+s*.099,1.734),(.139,.027+s*.078,1.655),
                (.12,.01+s*.087,1.604)], .012, "trim")
        u,v = .036*s,.014+s*.006
        eye = Vector(face(u,v,.003))
        m.ell(eye,(.009,.018,.007+s*.002),"enamel",rot=(0,0,-s*26),n=16)
        m.ell(eye+Vector((.009,.003*s,.001)),(.003,.005,.005),"black",n=12)
        for side in (-1,1):
            lid = []
            for i in range(-6,7):
                t = i/6
                b = v+.001*t+side*(.006+s*.002)*(1-t*t)
                lid.append((*face(u+.019*t,b,.006*(1-t*t)),.0029-.001*t*t))
            taper(m,lid,"hide" if side==1 else "tendon",n=7)
        taper(m,[(*face(u+s*.006*i,v+.021-.00039*i*i,.001),.0036-.00011*i*i)
                 for i in range(-4,6)],"strand",n=7)
        m.ell(face(-.003+.009*s,-.026),(.002,.004,.002),"strand",n=10)
        for i in range(9):
            d = i*.004
            taper(m,[(.146+d,.06+s*.069,1.839,.006),
                     (.175+d,.052+s*(.078-d*.36),1.812,.005),
                     (.162+d,.045+s*(.09-d*.52),1.769,.003),
                     (.166+d,.028+s*.084,1.716+.022*cos(i),.002),
                     (.18+d,.022+s*.068,1.655+.053*sin(i),.0006)],"strand",n=6)
    for side in (-1,0,1):
        lip = []
        for i in range(-12,13):
            t = i/12
            v = -.05+.01*t+.009*t*t+.001*sin(8*t)+side*.004*(1-t*t)
            lip.append((*face(.039*t-.004,v,.002),.001+.0026*(1-t*t)))
        taper(m,lip,"tendon" if side else "black",n=8)


def jacket(m):
    # Rolled placket, individual zip teeth and a pull frozen partway up the chest.
    seam = [(.079,1.07),(.059,1.12),(.057,1.22),(.074,1.337),(.103,1.434),(.119,1.51)]
    for s in (-1,1):
        m.tube([(x,.012*s,z) for x,z in seam],.007,"trim",n=8)
    for (x,z),(u,h) in zip(seam,seam[1:]):
        for i in range(7):
            t = i/7
            p = (x+(u-x)*t+.002,0,z+(h-z)*t)
            m.rod((p[0],-.009,p[2]),(p[0],.009,p[2]+.001),.0024,"brass",n=6)
    m.tube([(.105,0,1.432),(.117,-.005,1.419),(.119,-.007,1.396),
            (.118,.005,1.396),(.105,.005,1.432)],.003,"brass",n=7)
    # Sagging pocket with a repaired corner, bent flap and oxidised snap.
    m.loft([(.041,-.087,1.264,.014,.031),(.05,-.088,1.28,.024,.05),
            (.063,-.095,1.365,.026,.054),(.066,-.096,1.389,.021,.05)],"canvas",n=16)
    m.loft([(.089,-.09,1.34,.009,.017),(.081,-.096,1.361,.014,.055),
            (.069,-.095,1.394,.019,.055)],"trim",n=16)
    m.ell((.098,-.09,1.354),(.005,.009,.009),"brass",n=10)
    for i in range(6):
        p = (.056+.002*i,-.124,1.291+.008*i)
        m.tube([p,(p[0]+.018,-.118,p[2]+.002),
                (p[0]+.014,-.111,p[2]+.005)],.00165,"khaki",n=5)


def mimic(m):
    for s in (-1, 1):
        leg(m, s)
        arm(m, s)
    coat_tails(m)
    m.loft([(-.044,0,.927,.133,.185),(-.043,0,1.027,.128,.168),
            (-.042,0,1.052,.126,.153),(-.047,0,1.12,.105,.124),
            (-.045,0,1.22,.101,.122),(-.045,0,1.337,.118,.155),
            (-.036,0,1.434,.138,.198),(-.02,0,1.511,.135,.221),
            (-.018,0,1.546,.111,.189),(.003,0,1.582,.092,.092)], "cloth")
    m.loft([(-.042,0,1.037,.131,.17),(-.042,0,1.057,.129,.164),
            (-.043,0,1.088,.12,.149)], "leather")
    m.loft([(.007,0,1.485,.129,.158),(.025,.007,1.514,.142,.161),
            (.01,.011,1.54,.135,.158),(.029,.017,1.57,.142,.148),
            (.033,.01,1.614,.122,.128),(.031,.015,1.635,.116,.12)], "trim")
    # Scavenged courier bag, thick cross-body webbing and dangling loose end.
    m.loft([(-.215,0,1.056,.053,.093),(-.219,0,1.086,.083,.13),
            (-.229,0,1.34,.091,.15),(-.222,0,1.421,.087,.135),
            (-.207,0,1.457,.062,.096)], "glove", n=18)
    strap = [(-.22,.077,1.33),(-.154,.128,1.49),(-.034,.146,1.553),
             (.073,.131,1.503),(.094,.082,1.416),(.083,.021,1.337),
             (.064,-.046,1.244),(.053,-.114,1.153),(.009,-.16,1.101),
             (-.15,-.141,1.09),(-.235,-.072,1.135)]
    rings = []
    for i, p in enumerate(strap):
        d = (Vector(strap[min(i+1, len(strap)-1)]) - Vector(strap[max(0, i-1)])).normalized()
        normal = Vector((-d.z, 0, d.x)).normalized()
        rings.append((p, normal.cross(d)*.024, normal*.011))
    m._sweep(rings, 10, "leather")
    m.loft([(.043,-.157,.806,.042,.055),(.052,-.16,.825,.071,.091),
            (.049,-.167,.96,.067,.101),(.033,-.158,1.039,.063,.084),
            (.009,-.143,1.067,.042,.067)], "trim", n=16)
    m.loft([(.114,-.164,.922,.011,.052),(.108,-.166,.954,.021,.087),
            (.078,-.162,1.028,.041,.09),(.046,-.149,1.049,.043,.074)], "khaki", n=16)
    m.ell((.129,-.166,.951),(.009,.016,.016),"brass",n=12)
    taper(m, [(.03,.139,1.078,.023),(.006,.179,1.004,.021),
              (.037,.216,.88,.018),(.068,.225,.751,.017),
              (.052,.236,.679,.012)], "leather", n=8, flat=.29)
    jacket(m)
    borrowed_face(m)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build in (("Weaver", weaver), ("Mimic", mimic)):
        model = Model()
        build(model)
        model.export("SM_LD_" + name)

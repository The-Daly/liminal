"""Clippers' salvaged route bench. Metres, floor origin, view from -Y.

Run py -3.13 -B scripts/model_hub_route.py to export the one static prop.
"""
from math import cos, pi, sin, tau

from expedition_mesh import Model, ROOT, Vector, bpy, rotate


NAME = "SM_LD_HubRoute"
TEAL = "clippers_trim"
WOOD = "clippers"
SLATE = "neutral_trim"
TOP = .96


def _sheet(m, sample, nx, ny, thickness, key):
    """A thin closed skin, including the four cut edges, not a two-sided card."""
    front = [sample(i/nx, j/ny) for j in range(ny+1) for i in range(nx+1)]
    n, stride = len(front), nx+1
    faces = []
    for j in range(ny):
        for i in range(nx):
            q = i + stride*j
            face = (q, q+1, q+1+stride, q+stride)
            faces.extend((face, tuple(k+n for k in reversed(face))))
    rim = [*range(nx), *(nx+j*stride for j in range(ny)),
           *(n-1-i for i in range(nx)), *(stride*j for j in range(ny, 0, -1))]
    for a, b in zip(rim, rim[1:]+rim[:1]):
        faces.append((a, a+n, b+n, b))
    m._surface(key, front + [(x, y+thickness, z) for x, y, z in front], faces)


def _stud(m, x, y, z, r=.009, key="steel"):
    m.rod((x, y+.005, z), (x, y-.005, z), r, key, n=8)


def _number(m, x, y, z, text, h, key):
    # Hand-painted stencil numerals. From -Y, screen right in UE is -X.
    points = ((-.28,.5),(.28,.5),(.28,0),(.28,-.5),(-.28,-.5),(-.28,0))
    for i, digit in enumerate(text):
        cx = x - (i-(len(text)-1)*.5)*h*.88
        for k in {"0":"012345", "1":"12", "2":"01346", "3":"01236", "7":"012"}[digit]:
            a, b = ((5, 2) if k == "6" else (int(k), (int(k)+1) % 6))
            u, v = points[a]
            s, t = points[b]
            m.box((cx-h*(u+s)/2, y, z+h*(v+t)/2),
                  (h*max(.105,abs(u-s)-.12), .003, h*max(.105,abs(v-t)-.12)), key)


def _bench(m):
    # A dented index cabinet and two road trunks support a spliced worktop.
    m.box((0, 0, .054), (3.31, .937, .108), "rubber", .015)
    m.box((0, 0, .475), (3.305, .902, .776), "gunmetal", .018)
    for x in (-1.63, -.737, .691, 1.63):
        m.box((x, 0, .476), (.084, .937, .845), WOOD, .007)
        m.box((x, -.47, .473), (.062, .012, .823), "steel", .004)
        for z in (.133, .785):
            _stud(m, x, -.479, z, .011, "gunmetal")
    for i, (z, key) in enumerate(((.222,"neutral"),(.47,TEAL),(.716,"neutral"))):
        m.box((-1.184, -.459, z), (.798, .046, .236), key, .012)
        m.box((-1.184, -.484, z+.022), (.232, .009, .067), "gunmetal", .004)
        m.box((-1.184, -.489, z+.023), (.206, .005, .044), "khaki")
        _number(m, -1.184, -.492, z+.023, ("07","12","13")[i], .026, "black")
        for x in (-1.39, -.978):
            m.rod((x, -.48, z), (x, -.523, z), .015, "steel", n=10)
        m.rod((-1.405, -.52, z), (-.963, -.52, z), .013, "steel", n=12)
        for k in range(3):
            m.box((-1.494, -.483, z+.046-.025*k), (.089,.005,.009), "rubber")
    for z, key in ((.291, WOOD),(.67, SLATE)):
        m.box((1.16, -.452, z), (.842, .054, .365), key, .014)
        for dz in (-.153, .064, .153):
            m.box((1.16, -.479, z+dz), (.836,.017,.025), "neutral", .004)
        for x in (.823, 1.497):
            m.box((x, -.487, z), (.062, .017, .36), "rubber", .004)
            m.box((x, -.499, z+.031), (.083,.012,.149), "steel", .005)
            m.box((x, -.508, z+.022), (.035,.012,.091), "gunmetal", .003)
            m.box((x, -.517, z+.013), (.023,.011,.044), "brass", .003)
            for dz in (-.135,.143):
                _stud(m, x, -.497, z+dz)
        m.box((1.16, -.482, z-.041), (.23,.014,.11), "black", .006)
        m.tube([(1.07,-.483,z-.02),(1.07,-.512,z-.063),(1.086,-.519,z-.076),
                (1.234,-.519,z-.076),(1.25,-.512,z-.063),(1.25,-.483,z-.02)],
               .011, "steel", n=8)
    m.box((0, 0, .869), (3.39,.98,.054), "gunmetal", .007)
    for i in range(4):
        m.box((0, (i-1.5)*.25, TOP-.034), (3.4,.249,.068),
              "khaki" if i != 2 else "neutral", .006)
    for x in (-1.6, -.72, .68, 1.6):
        m.box((x, -.499, .897), (.108,.01,.087), "gunmetal", .003)
        for dx in (-.032,.032):
            _stud(m, x+dx, -.505, .9, .007)


def _curtain(m):
    # Two lengths of canvas hung on a pipe, recut and mended in place.
    m.rod((-.763,-.491,.822),(.712,-.491,.822),.014,"steel")
    for side, (x0, width) in enumerate(((-.715, .756), (.016, .659))):
        def cloth(u, v):
            a = u*5*tau + v*.36 + side
            fold = sin(a) + .28*sin(2*a+.5)
            y = -.484-.021*fold-.008*(1-v)-.019*side
            x = x0+width*u + (1-v)*(.021*sin(7*u+side)-.018*side)
            z = .808*v + (1-v)*(.09+.016*fold+.063*side+.031*u)
            return x, y, z

        _sheet(m, cloth, 55, 8, .006, TEAL)
        for i in range(6):
            x, y, z = cloth(.026+i*.19, 1.)
            m.tube([(x,y,.78),(x,-.519,.807),(x,-.512,.836),
                    (x,-.488,.844),(x,-.473,.831),(x,-.475,.79)], .006, "brass", n=7)
        for u0, v0, du, dv, key in ((.03,.052,.94,.027,"khaki"),
                                    (.61 if side else .12, .46 if side else .22,
                                     .255,.204,SLATE if side else "neutral")):
            def patch(u, v):
                x, y, z = cloth(u0+u*du,v0+v*dv)
                return x, y-.008, z

            _sheet(m, patch, 53 if du>.5 else 17, 4, .011, key)
            if du < .5:
                for i in range(7):
                    for v in (.08, .91):
                        m.rod(patch((i+.08)/7,v),patch((i+.68)/7,v),.0022,"khaki",n=5)


def _mast(m):
    x, y = -1.37, .31
    for px, top in ((x,2.67),(1.491,2.714)):
        m.box((px, y, .986), (.226,.227,.055), "gunmetal", .01)
        for dx in (-.085, .085):
            m.rod((px+dx,y-.082,1.01),(px+dx,y-.082,1.03),.015,"steel",n=6)
        m.rod((px,y,.998),(px,y,top),.051 if px==x else .035,"steel",n=16)
        m.rod((px,y,1.15),(px,y,1.012),.056,"gunmetal",.085,n=12)
        m.rod((px,y,1.54),(px,-.048,.951),.018,"gunmetal",n=10)
        m.box((px,-.036,.976), (.092,.102,.038), "steel", .006)
        for z in (1.52,2.056,2.58):
            m.rod((px,y,z-.033),(px,y,z+.033),.063,"gunmetal",n=12)
            _stud(m,px,y-.062,z,.012,"brass")
    for lo, hi, r, key in ((2.41,3.22,.036,"neutral"), (2.644,2.723,.061,"gunmetal"),
                            (2.839,2.963,.041,TEAL), (3.17,3.239,.049,"brass"),
                            (3.21,3.617,.019,"steel"), (3.59,3.65,.027,"rubber")):
        m.rod((x,y,lo),(x,y,hi),r,key,n=14)
    # Cannibalised aerial with staggered elements, ceramic insulators and a
    # looped feed. Keep clear wall visible through the head of the mast.
    for z, dx, reach, rise in ((3.094,.186,.551,-.022),(3.392,.013,.365,.084)):
        m.rod((x,y,z-.058),(x,y,z+.058),.047,"gunmetal",n=12)
        m.box((x, y-.05, z),(.118,.055,.109),"steel",.009)
        for s in (-1,1):
            end = (x+dx+s*reach, y-.063, z+s*rise)
            m.rod((x,y-.063,z), end, .014, "steel", .01, n=10)
            for r in (.36,.41,.46):
                a = x+s*.221*r
                b = z+rise*.221*r/(dx+s*reach)
                m.rod((a,y-.063,b),(a+.006,y-.063,b),.028,"khaki",n=10)
            m.ell(end,(.017,.017,.018),"rubber",n=8)
        _stud(m,x,y-.079,z,.012,"brass")
    m.tube([(x,.218,3.4),(-1.495,.21,3.25),(-1.516,.21,3.14),
            (-1.472,.208,3.08),(x,.211,3.08),(-1.26,.25,2.886),(-1.309,.26,2.57),
            (-1.275,.24,1.63),(-1.36,.209,1.145),(-1.28,.18,.963)], .009,"rubber",n=8)
    for x, z in ((-1.37,2.89),(1.491,2.662)):
        m.rod((x,.322,z),(x,.098,z),.014,"steel",n=10)
        m.rod((x,.127,z),(x,.092,z),.024,"brass",n=10)


def _board(m):
    # Old sliding door with one mismatched end, strapped across the uprights.
    for z in (1.417, 2.063):
        m.box((.06,.364,z),(3.053,.064,.074),WOOD,.008)
        for x in (-1.37, 1.491):
            m.box((x,.31,z),(.118,.16,.043),"neutral",.005)
            _stud(m,x,.227,z,.011,"gunmetal")
    m.box((.05,.312,1.803),(2.466,.055,1.083),WOOD,.012)
    m.box((.05,.277,1.805),(2.381,.027,1.001),SLATE,.009)
    for x in (-1.16,1.26):
        m.box((x,.266,1.797),(.047,.04,1.078),"neutral" if x>0 else TEAL,.005)
        for z in (1.296,1.782,2.282):
            _stud(m,x,.244,z)
    m.box((.05,.236,1.293),(2.364,.131,.038),"khaki",.005)
    m.box((.05,.173,1.304),(2.36,.011,.04),"steel",.003)
    for i in range(4):
        x = .02+.118*i
        m.rod((x,.194,1.321),(x+.07+.01*i,.2,1.321),.01,
              "patch" if i==2 else "white",n=9)

    def stroke(points, key="white", r=.006, y=.261):
        m.tube([(x,y,z) for x,z in points], r, key, n=6)

    # Several abandoned passages, drawn in different hands. The light thread
    # links just one path. Its little labels correspond to the tape drawers.
    for path in (
        [(-1.08,1.63),(-.89,1.635),(-.892,1.88),(-.714,1.87),(-.715,2.09),(-.523,2.10)],
        [(-1.05,1.45),(-.759,1.456),(-.752,1.716),(-.569,1.712),(-.562,1.91),
         (-.164,1.92),(-.169,2.115),(.23,2.126)],
        [(-.715,1.467),(-.534,1.47),(-.527,1.581),(-.284,1.576),(-.28,1.77),
         (-.396,1.772),(-.391,1.859)],
        [(-.23,1.404),(-.232,1.709),(.078,1.712),(.076,1.956),(.389,1.953),
         (.395,2.083),(.644,2.079)],
        [(.016,1.406),(.321,1.418),(.315,1.638),(.539,1.645),(.533,1.864),
         (.735,1.86),(.727,2.109),(.902,2.112),(.9,2.02)],
        [(.01,1.495),(.188,1.501),(.193,1.811),(.409,1.809),(.406,1.9)],
        [(.581,1.495),(.695,1.488),(.689,1.713),(.894,1.708),(.885,1.918),(1.138,1.92)],
    ):
        stroke(path, "neutral", .008)
    for x, z, dx, dz in ((-.814,1.69,.01,.109),(-.423,1.519,.115,.004),
                         (-.034,1.74,-.004,.114),(.283,2.015,.118,.001),
                         (.586,1.738,.001,-.13)):
        stroke([(x,z),(x+dx,z+dz)],r=.0095)
        stroke([(x+.68*dx-.31*dz,z+.68*dz+.31*dx),(x+dx,z+dz),
                (x+.67*dx+.29*dz,z+.67*dz-.29*dx)],r=.009)
    for x, z, text in ((-1.011,1.946,"07"),(-.428,2.063,"12"),(1.027,2.044,"13")):
        _number(m,x,.2627,z,text,.084,"white")
    # A thumb-worn group snapshot wedged underneath the map thread.
    m.box((.884,.261,1.504),(.235,.007,.171),"khaki",.002)
    m.box((.884,.256,1.514),(.209,.005,.124),WOOD)
    for px, d in ((.817,.0),(.884,.018),(.95,-.005)):
        m.ell((px,.252,1.529+d),(.02,.004,.023),"neutral",n=10)
        m.box((px,.252,1.477+d*.5),(.059,.006,.048+d),"neutral",.002)
    for s in (-1,1):
        m.box((.884+s*.11,.255,1.574),(.078,.007,.023),"patch",rot=(0,s*36,0))
    for i in range(5):
        stroke([(-.59+i*.046,1.37),(-.573+i*.046,1.43)],r=.005)
    stroke([(-.61,1.384),(-.355,1.408)],r=.006)
    knots = [(-1.024,1.556),(-.817,1.83),(-.485,1.823),(-.107,2.03),
             (.012,1.586),(.457,1.743),(.795,1.992),(1.039,1.699)]
    for i, (x,z) in enumerate(knots):
        m.rod((x,.269,z),(x,.217,z),.006,"steel",n=7)
        m.ell((x,.217,z),(.022,.016,.022),"red" if i%3 else "patch",n=10)
        if i:
            px,pz = knots[i-1]
            m.tube([(px,.233,pz),((px+x)/2,.226,(pz+z)/2-.018),(x,.233,z)],
                   .005,"patch",n=6)


def _prints(m):
    # Each print hangs from a single clip and turns slightly about its pin.
    def wire(t):
        return (-1.37+2.861*t, .108, 2.89-.228*t-.738*t*(1-t))

    m.tube([wire(i/60) for i in range(61)],.0065,"black",n=7)
    for i, (t,w,h,angle) in enumerate(((.091,.29,.37,-8),(.225,.372,.30,4),
                                        (.39,.324,.403,-5),(.533,.267,.325,9),
                                        (.735,.375,.321,-3),(.882,.26,.389,7))):
        x, y, z = wire(t)
        a = angle*pi/180

        def place(u, v, depth):
            return x+u*cos(a)+v*sin(a), y-depth, z+v*cos(a)-u*sin(a)

        def print_box(u,v,sw,sh,depth,key):
            m.box(place(u,v,depth),(sw,.0036,sh),key,rot=(0,angle,0))

        print_box(0,-h/2-.016,w,h,.003,"khaki" if i==2 else "white")
        print_box(0,-h*.47,w-.033,h-.088,.006,"neutral" if i%2 else SLATE)
        # Original contact prints: receding bays, clerestories, a stairwell.
        if i in (0,2,4):
            for j in range(4):
                s = .79**j
                for sign in (-1,1):
                    print_box(sign*w*.376*s,-h*.47,.011,(h-.13)*s,.009,"black")
                print_box(0,-h*.47+(h-.13)*s*.478,w*.745*s,.01,.009,"black")
                print_box(0,-h*.47-(h-.13)*s*.47,w*.69*s,.007,.009,"khaki")
            print_box(.011,-h*.47,.044,.058,.009,"white" if i==2 else "neutral")
        elif i==3:
            for j in range(7):
                print_box(0,-h*.736+j*.027,.186-j*.014,.018,.009,"rubber")
        else:
            for j in range(4):
                for k in range(3):
                    print_box((j-1.5)*w*.201,(k-1)*.059-h*.47,w*.148,.042,
                              .009,"khaki" if k==1 and j==i%4 else "gunmetal")
        for j in range(2):
            print_box(-.184*w,-h+.022+.012*j,w*(.461-.156*j),.005,.006,"gunmetal")
        print_box(.332*w,-h+.027,w*.193,.026,.006,TEAL if i%2 else "red")
        # Spring jaws enclose the wire and the top edge of the paper.
        for s in (-1,1):
            m.box((x,y+.012*s,z-.004),(.028,.015,.083),"patch",.002,(s*6,0,0))
        m.rod((x-.019,y,z-.004),(x+.019,y,z-.004),.009,"steel",n=10)


def _lamp(m):
    # Articulated task light. The reflector is an open double-wall bell;
    # its white ceramic bulb is not a game light or emissive marker.
    x, y = 1.355, -.174
    m.loft([(x,y,z,r,r) for z,r in ((TOP,.116),(.974,.128),(.994,.125),
                                     (1.012,.096),(1.015,.05),(1.052,.043))],TEAL,n=20)
    joints = [(x,1.04),(1.566,1.455),(1.132,1.817)]
    for (a,b),(c,d) in zip(joints,joints[1:]):
        for dx in (-.025,.025):
            m.rod((a+dx,y,b),(c+dx,y,d),.012,TEAL,n=10)
        m.rod((a,y,b),(c,y,d),.007,"steel",n=8)
    for a,b in joints:
        m.rod((a,y+.029,b),(a,y-.029,b),.044,"gunmetal",n=14)
        m.rod((a,y-.027,b),(a,y-.041,b),.023,"brass",n=6)
    m.tube([(1.316,y,1.),(1.409,-.121,1.08),(1.607,-.144,1.37),
            (1.621,y,1.483),(1.343,y,1.734),(1.147,y,1.865),
            (1.093,y,1.873),(1.052,y,1.808)],.006,"rubber",n=7)
    origin = Vector((1.038,y,1.774))
    down = Vector((-.45,.08,-.89)).normalized()
    a = down.orthogonal().normalized()
    b = down.cross(a)
    m.rod((1.132,y,1.817),origin,.024,"steel",n=10)
    m._sweep([(origin+down*t, a*r, b*r) for t,r in (
        (-.054,.043),(-.046,.053),(.012,.055),(.024,.072),(.04,.1),
        (.074,.128),(.143,.168),(.155,.174),(.161,.174),(.162,.166),
        (.15,.162),(.068,.114),(.045,.078),(.041,.025))],22,TEAL)
    m.rod(origin+down*.038,origin+down*.105,.039,"khaki",n=12)
    m.ell(origin+down*.122,(.059,.059,.067),"white",n=16)
    m.tube([(x,y,.975),(1.48,-.05,.971),(1.538,.096,.968),
            (1.641,.21,.968),(1.668,.39,.969),(1.659,.511,.933),
            (1.614,.517,.559),(1.53,.443,.429)],.007,"rubber",n=7)


def _camera(m, base, yaw, scale, case):
    # Assemble in camera-local space. The hinged cheek, finder and ribbed
    # zoom barrel should still separate when seen in silhouette.
    # Bevel reuses vertex indices, so a numeric start offset is not stable.
    existing = set(m.bm.verts)
    m.box((0,0,.018),(.177,.271,.036),"rubber",.009)
    m.box((0,.01,.112),(.213,.315,.19),case,.028)
    m.box((0,.182,.108),(.177,.08,.163),"rubber",.012)
    for i in range(4):
        m.box((.087,.163+i*.015,.103),(.006,.006,.109),"gunmetal")
    m.box((.113,.004,.116),(.034,.218,.132),"rubber",.011)
    m.box((.132,.004,.116),(.006,.185,.108),SLATE,.002)
    m.box((-.108,.034,.11),(.033,.112,.155),"rubber",.008)
    m.tube([(-.105,-.095,.108),(-.148,-.059,.09),(-.151,.084,.096),
            (-.103,.137,.129)],.018,WOOD,n=8)
    m.box((-.069,-.151,.166),(.052,.015,.043),"black",.004)
    m.box((-.069,-.161,.166),(.034,.008,.022),"red",.003)
    for i in range(6):
        m.box((-.061+i*.022,-.149,.048),(.009,.007,.014),"black")
    for y0,y1,r,tip,key in (
            (-.129,-.177,.073,.071,"black"),(-.174,-.211,.062,.065,"steel"),
            (-.206,-.267,.068,.068,"rubber"),(-.266,-.276,.067,.073,case),
            (-.274,-.313,.072,.086,"gunmetal"),(-.312,-.32,.085,.085,"black"),
            (-.319,-.324,.061,.061,"neutral"),(-.323,-.326,.056,.056,"black")):
        m.rod((.012,y0,.116),(.012,y1,.116),r,key,tip,n=24)
    for i in range(7):
        y = -.212-i*.008
        m.rod((.012,y,.116),(.012,y-.004,.116),.070,"gunmetal",n=20)
    m.ell((.012,-.323,.116),(.047,.014,.047),"glass",n=20)
    m.tube([(0,-.095,.188),(0,-.095,.252),(0,-.073,.272),
            (0,.098,.272),(0,.115,.25),(0,.115,.19)],.019,case,n=10)
    m.rod((0,-.057,.272),(0,.083,.272),.025,"rubber",n=12)
    m.box((-.074,.116,.212),(.045,.105,.064),"black",.009)
    m.rod((-.074,.08,.229),(-.074,.204,.229),.035,case,n=12)
    m.rod((-.074,.198,.229),(-.074,.239,.229),.036,"rubber",.054,n=14)
    m.rod((0,-.081,.249),(0,-.207,.249),.014,"steel",n=10)
    m.ell((0,-.19,.249),(.034,.071,.035),"rubber",n=12)
    m.rod((.066,-.084,.199),(.066,-.084,.219),.022,"steel",n=10)
    m.rod((.066,-.084,.215),(.066,-.084,.227),.016,"black",n=10)
    matrix = rotate((0,0,yaw))
    for v in set(m.bm.verts) - existing:
        v.co = Vector(base) + matrix @ (scale*v.co)


def _tapes(m):
    # A loose cassette lies above two still in their sleeves.
    for i in range(3):
        x,y,z = -.409+i*.007,-.286+i*.004,TOP+i*.0405
        m.box((x,y,z+.0205),(.271,.157,.041),"black",.005)
        m.box((x,y-.078,z+.021),(.211,.004,.028),"khaki" if i==1 else "white")
        _number(m,x+.069,y-.081,z+.021,("07","12","13")[i],.018,"black")
        for j in range(2):
            m.box((x-.019,y-.081,z+.016+j*.01),(.106-j*.027,.003,.003),"gunmetal")
    for dx in (-.078,.078):
        m.rod((x+dx,y,z+.039),(x+dx,y,z+.044),.045,"neutral",n=20)
        m.rod((x+dx,y,z+.043),(x+dx,y,z+.046),.036,"rubber",n=18)
        m.rod((x+dx,y,z+.045),(x+dx,y,z+.048),.018,"white",n=14)
        m.rod((x+dx,y,z+.047),(x+dx,y,z+.05),.008,"black",n=6)
    m.box((x,y,z+.043),(.054,.109,.006),TEAL)
    # Backstop and row of mismatched vertical tape spines.
    m.box((-.444,.102,TOP+.018),(.457,.178,.036),WOOD,.005)
    for s in (-1,1):
        m.box((-.444+.222*s,.102,1.076),(.015,.169,.23),"neutral",.004)
    for i in range(10):
        x = -.628+.041*i
        h = .266 if i not in (1,3,9) else .212
        m.box((x,.103,.996+h/2),(.039,.148,h),"rubber" if i!=4 else SLATE,.003)
        m.box((x,.028,.979+h*.6),(.031,.004,h*.66),"khaki" if i%4 else "white")
        m.box((x,.025,.968+h),(.032,.003,.018),(TEAL,"red","patch")[i%3])
        for j in range(3+i%4):
            m.box((x,.025,.944+h-.013*j),(.016+j%2*.008,.003,.004),"black")


def _spool(m, x, y, height, r, thread):
    def ring(lo, hi, radius, key):
        m.rod((x,y,TOP+lo),(x,y,TOP+hi),radius,key,n=20)

    ring(.008,height-.008,r,thread)
    for lo in (0,height-.016):
        ring(lo,lo+.016,r+.022,WOOD)
        ring(lo+.004,lo+.011,r+.024,"neutral")
    ring(height-.001,height+.006,r*.48,"khaki")
    ring(height+.005,height+.007,r*.234,"black")
    turns = 12
    path = []
    for i in range(turns*16+1):
        t = i*tau/16
        a = r+.0005
        path.append((x+a*cos(t),y+a*sin(t),TOP+.016+(height-.032)*i/(turns*16)))
    m.tube(path,.004,thread,n=5)


def _personal(m):
    # Notebook, taped spine, carpenter pencil, enamel mug and a chalk stub.
    m.box((.031,-.219,TOP+.008),(.316,.404,.016),WOOD,.006)
    m.box((.039,-.215,TOP+.029),(.29,.389,.027),"khaki",.005)
    m.box((.032,-.22,TOP+.049),(.315,.401,.014),TEAL,.004)
    m.box((-.107,-.218,TOP+.033),(.043,.404,.057),"rubber",.005)
    m.box((.059,-.096,1.017),(.17,.091,.004),"white")
    for i in range(3):
        m.box((.048,-.071-i*.021,1.02),(.117-.014*i,.005,.003),"neutral")
    m.rod((-.06,-.314,1.023),(.125,-.248,1.023),.009,"patch",n=6)
    m.rod((.125,-.248,1.023),(.143,-.241,1.023),.009,"khaki",.002,n=6)
    x,y = .943,-.307
    m.loft([(x,y,TOP+z,r,r) for z,r in (
        (0,.061),(.006,.073),(.021,.076),(.139,.077),(.146,.08),
        (.15,.078),(.15,.071),(.143,.07),(.012,.068))],"white",n=20)
    m.rod((x,y,1.066),(x,y,1.072),.071,WOOD,n=20)
    m.tube([(x+.07,y,1.086),(x+.119,y,1.091),(x+.141,y,1.075),
            (x+.138,y,1.026),(x+.114,y,1.007),(x+.068,y,1.001)],.01,"white",n=10)
    m.rod((x,y,1.041),(x,y,1.048),.0774,TEAL,n=20)
    m.rod((.657,-.368,.971),(.74,-.403,.971),.012,"white",n=9)
    _spool(m,.442,-.224,.224,.114,"patch")
    _spool(m,.708,.02,.154,.089,"red")
    m.tube([(.553,-.225,1.058),(.571,-.3,.997),(.546,-.374,.965),
            (.421,-.414,.966),(.317,-.363,.965),(.266,-.237,.965),
            (.287,-.089,.965),(.369,.008,.965),(.46,.029,.965)],
           .005,"patch",n=6)
    for i in range(3):
        m.box((-1.419-.009*i,-.244,TOP+.016+.032*i),(.371,.411,.032),
              (WOOD,"neutral",TEAL)[i],.006)
    _camera(m,(-1.427,-.233,1.056),18,.621,"neutral")
    _camera(m,(-.92,-.085,TOP),-18,1.05,"gunmetal")
    _tapes(m)


def build():
    m = Model()
    for part in (_bench, _curtain, _mast, _board, _prints, _lamp, _personal):
        part(m)
    bounds = [(min(v.co[i] for v in m.bm.verts), max(v.co[i] for v in m.bm.verts))
              for i in range(3)]
    print("HubRoute UE bounds (metres)",bounds)
    (x0,x1),(y0,y1),(z0,z1) = bounds
    if not (-1.8 <= x0 < x1 <= 1.8 and -.56 <= y0 < y1 <= .56
            and z0 == 0 and 3.64 < z1 < 3.75):
        raise ValueError(bounds)
    for slot in m.slots:
        path = ROOT / "Content/Expedition/Models" / f"M_Field_{slot}.uasset"
        if not path.is_file():
            raise FileNotFoundError(path)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build().export(NAME)

"""Personal room fixtures. Wall prints and lights face +X; lamp stands on Z=0."""
from math import cos, hypot, pi, sin, tau

from expedition_mesh import Model, Vector, bpy


def fairy(m):
    """Three slightly unequal scallops of twisted flex with pressed glass lamps."""
    hooks = ((-1.98, .23), (-.73, .205), (.61, .23), (1.98, .214))
    for y, z in hooks:
        m.rod((0,y,z), (.009,y,z), .02, "rubber", n=16)
        m.rod((.008,y,z), (.039,y,z), .006, "brass", n=10)
        m.rod((.038,y,z), (.046,y,z), .013, "brass", r2=.009, n=12)
    colors = ("mint", "amber", "red", "white")
    for span, sag in enumerate((.296, .37679, .321)):
        y0, z0 = hooks[span]
        y1, z1 = hooks[span+1]

        def cord(t):
            return Vector((.03+.007*sin(pi*t), y0+t*(y1-y0),
                           z0+t*(z1-z0)-4*sag*t*(1-t)))

        for side in (-1, 1):
            wire = []
            for j in range(145):
                a = j*tau/12
                wire.append(cord(j/144)+Vector((cos(a),0,sin(a)))*(.0026*side))
            m.tube(wire, .0028, "rubber", n=6)
        for j in range(8):
            idx = span*8+j
            top = cord((j+.5)/8)
            axis = Vector((.12+.06*sin(idx), .22*sin(2.42*idx), -1)).normalized()
            u = axis.cross(Vector((0,1,0))).normalized()
            v = axis.cross(u)

            def profile(rings, material, n):
                m._sweep([(top+axis*h, u*r, v*r) for h,r in rings], n, material)

            profile([(-.004,.006), (.006,.007), (.013,.012), (.027,.012),
                     (.028,.014), (.033,.014)], "rubber", 12)
            profile([(.018,.0124), (.022,.0124)], "brass", 12)
            profile([(.031,.01), (.038,.014), (.048,.0185), (.058,.019),
                     (.069,.016), (.081,.011), (.093,.005), (.097,.002)],
                    colors[idx%4], 16)


def _lathe(m, rings, material, n=40):
    m.loft([(0,0,z,r,r) for z,r in rings], material, n=n)


def _shade(m):
    # A continuous folded linen shell, including the inner face and both turned hems.
    n = 192
    points, faces = [], []
    section = ((1.241,.246), (1.254,.246), (1.412,.206), (1.559,.173),
               (1.571,.173), (1.571,.170), (1.559,.170), (1.412,.203),
               (1.254,.243), (1.241,.243))
    for i, (z, radius) in enumerate(section):
        for j in range(n):
            angle = tau*j/n
            fold = (.0, .002, .008, .003)[j%4]
            r = radius-fold
            points.append((r*cos(angle), r*sin(angle), z))
            a, b = i*n+j, i*n+(j+1)%n
            faces.append((a,b,(b+n)%(n*len(section)),(a+n)%(n*len(section))))
    m._surface("white", points, faces, smooth=False)
    for z, radius in ((1.248,.246), (1.564,.173)):
        # Rolled binding conceals the pleat ends without capping the shade.
        for dz, r in ((0,.0035), (.006,.0025), (-.006,.0025)):
            ring = [(radius*cos(tau*i/96),radius*sin(tau*i/96),z+dz) for i in range(97)]
            m.tube(ring,r,"khaki",n=6)


def lamp(m):
    _lathe(m, [(0,.151), (.006,.156), (.012,.156)], "rubber")
    _lathe(m, [(.009,.155), (.016,.17), (.024,.175), (.038,.175), (.046,.17),
               (.051,.146), (.065,.139), (.076,.109), (.083,.085),
               (.102,.059), (.124,.044), (.142,.039)], "gunmetal", 56)
    _lathe(m, [(.034,.176), (.037,.177), (.042,.175)], "brass", 56)
    _lathe(m, [(.111,.048), (.128,.052), (.137,.051), (.146,.042), (.157,.031),
               (.169,.029), (.176,.033), (.183,.029), (.194,.017), (1.123,.017),
               (1.14,.031), (1.148,.032), (1.155,.028), (1.178,.019)], "brass")
    for i in range(12):
        a = tau*i/12
        x,y = .017*cos(a),.017*sin(a)
        m.rod((x,y,.191),(x,y,1.127),.0023,"brass",n=6)
    for z in (.19,1.123):
        _lathe(m, [(z-.009,.022),(z,.024),(z+.009,.022)],"gunmetal")
    _lathe(m, [(1.155,.021),(1.189,.034),(1.216,.038),(1.232,.029),
               (1.251,.022),(1.271,.021),(1.281,.033),(1.295,.033)],"leather")
    _lathe(m, [(1.29,.029),(1.31,.024),(1.331,.023),(1.338,.026)],"brass")
    _lathe(m, [(1.334,.019),(1.365,.026),(1.401,.043),(1.42,.044),
               (1.441,.036),(1.453,.016),(1.456,.004)],"amber",24)
    for s in (-1,1):
        m.tube([(0,0,1.283),(0,s*.049,1.291),(0,s*.079,1.331),
                (0,s*.09,1.453),(0,s*.078,1.498),(0,s*.035,1.534),
                (0,0,1.537)],.004,"brass")
    for i in range(3):
        a = tau*i/3
        m.rod((0,0,1.543),(.172*cos(a),.172*sin(a),1.564),.0028,"brass",n=8)
    _lathe(m, [(1.527,.008),(1.573,.008),(1.581,.016),(1.588,.016),
               (1.593,.009),(1.605,.017),(1.618,.014),(1.63,.004)],"brass",24)
    m.tube([(.012,0,1.308),(.067,0,1.297),(.072,0,1.27),(.072,0,1.095)],
           .0016,"brass",n=6)
    for i in range(19):
        m.ell((.072,0,1.268-i*.009),(.0033,)*3,"brass",n=8)
    m.rod((.072,0,1.074),(.072,0,1.105),.008,"leather",r2=.004)
    _shade(m)


class _Print:
    """Millimetre relief layers. Viewer right is UE -Y when facing a +X wall."""
    def __init__(self, model):
        self.m = model

    def cut(self, layer, color, *points):
        x = .021+layer*.0016
        verts = [(d,-u,v) for d in (.018,x) for u,v in points]
        n = len(points)
        faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
        for i in range(n):
            j = (i+1)%n
            faces.append((i,j,j+n,i+n))
        self.m._surface(color, verts, faces, smooth=False)

    def rect(self, layer, color, x0, y0, x1, y1):
        self.cut(layer,color,(x0,y0),(x1,y0),(x1,y1),(x0,y1))

    def disc(self, layer, color, x, y, radius):
        self.cut(layer,color,*[(x+radius*cos(i*tau/56), y+radius*sin(i*tau/56))
                                for i in range(56)])

    def line(self, layer, color, a, b, width):
        x,y = a
        u,v = b
        r = .5*width/hypot(u-x,v-y)
        dx,dy = (y-v)*r,(u-x)*r
        self.cut(layer,color,(x-dx,y-dy),(x+dx,y+dy),(u+dx,v+dy),(u-dx,v-dy))


def _reservoir(p):
    # The reflected sun belongs to a different horizon.
    p.rect(0,"khaki",-.66,-.39,.66,.39)
    p.disc(1,"patch",.226,.144,.19)
    for i in range(4):
        y = .18+i*.019
        p.rect(2,"white",-.6+.024*i,y,-.12-.073*i,y+.005)
    p.cut(3,"canvas",(-.66,-.17),(-.66,.134),(-.482,.087),(-.262,.222),
          (-.098,.138),(.042,.171),(.312,.005),(.59,.145),(.66,.122),(.66,-.17))
    p.cut(4,"neutral",(-.66,-.13),(-.66,-.064),(-.36,.108),(-.192,.032),
          (-.09,.066),(.131,-.03),(.352,.066),(.66,.171),(.66,-.13))
    p.cut(5,"meg",(-.66,-.12),(-.66,.088),(-.39,.012),(-.19,-.002),
          (.072,-.085),(.381,.011),(.66,.051),(.66,-.12))
    p.rect(6,"bntg",-.66,-.39,.66,-.106)
    p.rect(7,"white",-.66,-.117,.66,-.108)
    for i in range(16):
        u = -.12+.027*sin(i*1.59)
        y = -.133-i*.015
        w = .11-.0046*i+.019*cos(2.3*i)
        p.rect(8,"patch",u-w,y,u+w,y+.008)
    for i in range(21):
        x = .17+.34*(.5+.5*sin(i*2.45))
        y = -.144-i*.01
        p.rect(8,"neutral",x,y,x+.076+.04*cos(i),y+.003)
    p.cut(9,"gunmetal",(-.66,-.39),(-.66,-.065),(-.311,-.177),
          (-.23,-.245),(-.017,-.319),(.28,-.39))
    for i in range(12):
        x = -.615+i*.032
        y = -.101-.011*i
        h = (.285+.135*sin(2.6*i))*(1-.05*i)
        p.cut(10+i%3,"gunmetal",(x-.045,y),(x,y+h),(x+.044,y))
    # Power lines disappear into open water without a second pole.
    for i,x in enumerate((.546,.42,.334)):
        y = -.35+.066*i
        h = .433*(.73**i)
        p.rect(10,"gunmetal",x-.016*h,y,x+.016*h,y+h)
        p.rect(11,"gunmetal",x-.14*h,y+.88*h,x+.14*h,y+.907*h)
        if i:
            p.line(12,"gunmetal",last,(x,y+.9*h),.003)
        last = (x,y+.9*h)


def _overtime(p):
    p.rect(0,"gunmetal",-.66,-.39,.66,.39)
    focus = (.112,-.041)

    def point(x,y,t):
        return (focus[0]+t*(x-focus[0]),focus[1]+t*(y-focus[1]))

    def plane(layer,color,edge0,edge1,start,end):
        p.cut(layer,color,point(*edge0,start),point(*edge1,start),
              point(*edge1,end),point(*edge0,end))

    # Four planes recede to an off-centre lift. The fluorescent rows stop early.
    plane(1,"neutral",(-.66,.39),(.66,.39),1,.127)
    plane(1,"bntg",(-.66,-.39),(.66,-.39),1,.127)
    for s,color in ((-1,"canvas"),(1,"khaki")):
        x = .66*s
        plane(1,color,(x,-.39),(x,.39),1,.127)
        for a,b in ((-.39,-.356),(.343,.36),(-.061,-.038)):
            plane(2,"gunmetal",(x,a),(x,b),1,.127)
        for j,t in enumerate((1,.595,.363,.226)):
            plane(3,"gunmetal",(x,-.39),(x,.244),t,t*.718)
            plane(4,"patch" if (s > 0) == (j%2 == 0) else "bntg",
                  (x,-.371),(x,.218),t*.973,t*.748)
            plane(5,"black",(x,.01),(x,.146),t*.942,t*.781)
            plane(5,"white",(x,-.166),(x,-.145),t*.828,t*.783)
            plane(4,"white",(x,-.016),(x,.048),t*.69,t*.64)
    for j in range(7):
        t = .99*(.741**j)
        plane(2,"gunmetal",(-.66,.39),(.66,.39),t,t*.981)
        plane(2,"neutral",(-.66,-.39),(.66,-.39),t,t*.985)
        if j < 5:
            plane(3,"white",(-.147,.39),(.293,.39),t*.924,t*.794)
    for x in (-.49,-.18,.32,.53):
        for y in (-.39,.39):
            p.line(4,"gunmetal",point(x,y,.995),point(x,y,.13),.003)
    p.rect(5,"patch",.073,-.087,.151,.014)
    p.rect(6,"black",.088,-.087,.106,-.003)
    p.rect(7,"white",.101,.026,.123,.035)
    # A shard of light at the threshold, pointing away from the door.
    p.cut(8,"patch",(.073,-.087),(.151,-.087),(-.17,-.39),(-.515,-.39))
    for i in range(5):
        x,y = -.447+i*.085,-.348+i*.05
        p.line(9,"bntg",(x,y),(x+.103,y+.008),.004)


def _tide(p):
    p.rect(0,"bntg",-.66,-.39,.66,.39)
    p.disc(1,"patch",-.225,.099,.244)
    p.disc(2,"bntg",-.279,.159,.202)
    for i in range(18):
        x = .092+.527*(.5+.5*sin(8.2*i))
        y = .108+.229*(.5+.5*cos(5.12*i))
        p.rect(2,"white",x,y,x+.005,y+.005)
    p.rect(3,"neutral",-.66,-.39,.66,-.071)
    p.rect(4,"khaki",-.66,-.081,.66,-.073)
    for i in range(29):
        x = -.53+.41*sin(i*3.62)
        y = -.103-i*.0096
        p.rect(5,"bntg",max(x,-.66),y,min(.66,x+.33+.138*sin(i)),y+.004)
    # A string of open doors. Only the nearest casts a reflection.
    for i in reversed(range(5)):
        t = .596**i
        x, y = -.512+.766*t, -.079-.113*t
        w,h = .119*t,.463*t
        p.rect(6,"black",x-w,y,x+w,y+h)
        p.rect(7,"patch",x-.84*w,y,x+.84*w,y+.935*h)
        p.cut(8,"gunmetal",(x+.14*w,y-.053*h),(x+w,y),
              (x+w,y+.94*h),(x+.14*w,y+.983*h))
        p.rect(9,"white",x+.256*w,y+.45*h,x+.35*w,y+.473*h)
    for i in range(11):
        x,y = .211+.013*sin(i*2.4),-.212-.016*i
        w = .057+.017*sin(4.08*i)
        p.rect(8,"patch",x-w,y,x+w,y+.009)
        p.rect(8,"gunmetal",x+w,y,x+w+.089,y+.009)
    for i in range(3):
        x = .54-.204*i
        p.line(10,"khaki",(x,-.383),(x+.072,-.343),.003)


def _night_shift(p):
    p.rect(0,"bntg",-.66,-.39,.66,.39)
    p.rect(1,"gunmetal",-.526,-.147,.56,.37)
    p.rect(2,"patch",-.494,-.133,.524,.344)
    p.disc(3,"white",.238,.176,.106)
    for i in range(16):
        x = -.494+.063*i
        h = .024+.052*sin(4.1*i)+.065*cos(i*2.8)
        p.rect(4,"canvas",x,-.126,x+.063,h)
        if i%3 == 0:
            p.rect(5,"khaki",x+.017,h-.025,x+.026,h-.011)
    for j in range(6):
        y = .311-.043*j
        p.rect(6,"gunmetal",-.505,y,.535,y+.014)
    for x in (-.243,.02,.284):
        p.rect(7,"gunmetal",x,-.132,x+.011,.35)
    p.rect(8,"khaki",-.555,-.155,.588,-.133)
    # A CRT displays the very window behind it, with the sun on the other side.
    p.rect(9,"black",-.66,-.39,.66,-.24)
    p.rect(10,"neutral",-.466,-.242,-.151,-.218)
    p.cut(11,"gunmetal",(-.52,-.222),(-.52,.077),(-.49,.11),(-.097,.11),
          (-.072,.08),(-.072,-.222))
    p.rect(12,"neutral",-.494,-.163,-.106,.084)
    p.rect(13,"patch",-.477,-.147,-.124,.068)
    p.disc(14,"white",-.382,-.003,.044)
    for i in range(4):
        p.rect(15,"bntg",-.476,.045-i*.021,-.124,.051-i*.021)
    p.rect(12,"white",-.156,-.198,-.131,-.19)
    p.cut(11,"neutral",(-.437,-.32),(-.394,-.259),(-.041,-.259),(.018,-.32))
    for i in range(4):
        p.rect(12,"black",-.392,-.312+i*.013,-.06,-.306+i*.013)
    p.cut(10,"gunmetal",(.212,-.12),(.439,-.12),(.411,-.24),(.238,-.24))
    for i in range(9):
        a = .26+i*.335
        u,v = .273*cos(a),.32*sin(a)
        x,y = .324,-.124
        p.line(11,"black",(x,y),(x+.82*u,y+.82*v),.005)
        p.cut(12+i%2,"black" if i%2 else "meg",(x+.36*u,y+.36*v),
              (x+.53*u-.105*v,y+.53*v+.105*u),(x+u,y+v),
              (x+.64*u+.085*v,y+.64*v-.085*u))


def frame(m, index):
    # Closed mitred profiles: separate stain, brass slip, ivory mat and ink plates.
    def rim(section, color):
        pts = [(d,sy*(.75-inset),sz*(.475-inset)) for d,inset in section
               for sy,sz in ((1,1),(-1,1),(-1,-1),(1,-1))]
        faces = []
        for a in range(len(pts)):
            b = a-3 if a%4 == 3 else a+1
            faces.append((a,b,(b+4)%len(pts),(a+4)%len(pts)))
        m._surface(color,pts,faces,smooth=False)

    m.box((.01,0,0),(.02,1.48,.93),"gunmetal")
    rim([(.003,0),(.078,0),(.086,.008),(.086,.023),(.079,.03),
         (.067,.034),(.053,.044),(.003,.044)], ("leather","gunmetal","black","canvas")[index])
    rim([(.075,.026),(.083,.026),(.08,.032),(.072,.032)], "brass")
    rim([(.019,.039),(.058,.039),(.058,.092),(.054,.096),(.019,.096)], "white")
    (_reservoir, _overtime, _tide, _night_shift)[index](_Print(m))


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build in (("Fairy",fairy), ("Lamp",lamp)):
        model = Model()
        build(model)
        model.export("SM_LD_"+name)
    for index in range(4):
        model = Model()
        frame(model,index)
        model.export(f"SM_LD_Frame{index}")

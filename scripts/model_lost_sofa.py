"""Level 0 settee. Pivot on the wallpaper at floor level, +X into the room."""
from math import cos, exp, sin, sqrt

from expedition_mesh import Model, bpy


def padded(m, dims, radius, place, finish="canvas", steps=(24, 36, 8)):
    """Sew the six gridded panels together before shaping the upholstery."""
    half = [d/2 for d in dims]
    core = [h-radius for h in half]

    def surface(*uvw):
        p = [a*b for a,b in zip(uvw,half)]
        q = [max(-r,min(r,x)) for x,r in zip(p,core)]
        delta = [x-y for x,y in zip(p,q)]
        length = sqrt(sum(x*x for x in delta))
        return place(*(x+radius*d/length for x,d in zip(q,delta)))

    points, faces, shared = [], [], {}
    for axis in range(3):
        u, v = (axis+1)%3, (axis+2)%3
        for side in (0, steps[axis]):
            for i in range(steps[u]):
                for j in range(steps[v]):
                    face = []
                    for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)):
                        key = [0,0,0]
                        key[axis],key[u],key[v] = side,a,b
                        key = tuple(key)
                        if key not in shared:
                            shared[key] = len(points)
                            points.append(surface(*(2*k/n-1 for k,n in zip(key,steps))))
                        face.append(shared[key])
                    faces.append(face)
    m._surface(finish,points,faces)
    return surface


def welt(m, sample, axis, depth, radius=.0032):
    # Keep the piping on the same distorted panel as the seams it binds.
    loop = []
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        for j in range(48):
            p = [u,v]
            p[int(u!=v)] *= 1-j/24
            p.insert(axis,depth)
            loop.append(sample(*p))
    m.tube(loop+[loop[0]],radius,"khaki",n=7)


def seat(m, side):
    def cover(x,y,z):
        u,v = x/.348,y/.443
        t = max(0,z/.094)
        sink = exp(-5*(u+.12)**2-4*(v-.13*side)**2)
        folds = 0
        for a,slope in ((-.69,.32),(-.47,.19),(.51,-.35),(.72,-.18)):
            d = v-a-slope*(1-u)-.023*sin(7*u+side)
            folds += exp(-6*(u-.74)**2-440*d*d)
        lip = .006*sin(19*v+side+z*16)*exp(-16*(u-1)**2)
        return (.642+x+lip+.029*side*y, side*.449+y-.038*side*x,
                .371+z+t*(.017*(1-u*u)*(1-v*v)
                -(.067 if side<0 else .046)*sink-.015*folds)+.018*side*y)

    pad = padded(m,(.696,.886,.188),.054,cover,steps=(38,58,10))
    for h in (-.69,.69):
        welt(m,pad,2,h)


def back(m, side):
    def cover(x,y,z):
        u,v = y/.447,z/.265
        pull = 0
        for center in (-.245,0,.245):
            a,b = y-center,z-.043
            r = a*a+b*b
            pull += .043*exp(-r/.0019)+.011*exp(-r/.013-1900*(abs(a)-abs(b))**2)
        puff = .038*(1-u*u)*(1-v*v)
        wrinkles = .007*sin(41*u+7*v+side)*exp(-10*(v+.81)**2)
        return (.271+x-.226*z+max(0,x/.103)*(puff-pull+wrinkles),
                side*.448+y+.035*z*side,.656+z-.024*u*side+.008*sin(6*u+side))

    panel = padded(m,(.206,.894,.53),.069,cover,steps=(10,68,40))
    welt(m,panel,0,.62)
    for y in (-.245,0,.245):
        x,b,z = cover(.103,y,.043)
        m.ell((x+.005,b,z),(.011,.018,.018),"trim",rot=(0,12,0),n=16)


def arm(m, side):
    def cover(x,y,z):
        roll = exp(-((z-.15)/.086)**2)
        tuck = .011*cos(72*x+24*z)*exp(-((x-.25)/.13)**2)
        return (.554+x-.063*z,side*.992+y*(1+.19*roll)+side*(.061*z+tuck),
                .449+z-.075*x+.015*cos(8*x)+.006*sin(24*x+side)*roll)

    pad = padded(m,(.89,.209,.47),.078,cover,steps=(44,12,22))
    welt(m,pad,1,.47*side)
    welt(m,pad,0,.88,.0026)


def frame(m):
    padded(m,(.986,2.168,.156),.034,
           lambda x,y,z:(.54+x,y,.221+z+.004*sin(13*y)),steps=(24,80,8))
    padded(m,(.168,2.11,.605),.042,
           lambda x,y,z:(.151+x-.14*z,y,.539+z),steps=(8,74,18))
    # Continuous walnut reveal beneath the boxing, with a narrow recessed bead.
    for z,h,w,d,finish in ((.135,.042,.936,2.122,"leather"),
                           (.15,.009,.949,2.128,"sole")):
        padded(m,(w,d,h),h*.29,lambda x,y,a:(.541+x,y,z+a),finish,(10,80,4))
    for front in (-1,1):
        for side in (-1,1):
            def leg(z,r):
                return (.54+front*(.427-.34*z),side*(1.022-.33*z),z,r,r)
            m.loft([leg(.022,.021),leg(.039,.022),leg(.107,.037),
                    leg(.115,.04),leg(.13,.04)],"leather")
            m.loft([leg(.004,.018),leg(.009,.021),leg(.029,.023),
                    leg(.032,.022)],"brass")
            m.loft([leg(0,.016),leg(.006,.018)],"sole")


def melt(x,y,z):
    # Bend the whole assembly, including threads and ferrules. The last arm
    # collapses to less than the wall thickness instead of exiting the back.
    t = min(1,max(0,(y+.08)/1.15 + .105*(z-.5)))
    t = t*t*(3-2*t)
    twist = sin(12*y+4*z+2*x)
    return (x*(1-.87*t)-.151*t+.094*t*(1-t)*twist,
            y+.068*t*(z-.45)+.022*t*sin(7*x+4*z),
            z*(1-t*(.18+.25*x)+.076*t*sin(11*y+3*x)))


def build(m):
    frame(m)
    for side in (-1,1):
        seat(m,side)
        back(m,side)
        arm(m,side)
    for v in m.bm.verts:
        v.co = melt(*v.co)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sofa = Model()
    build(sofa)
    bounds = [(min(v.co[i] for v in sofa.bm.verts),max(v.co[i] for v in sofa.bm.verts))
              for i in range(3)]
    print("Sofa UE XYZ bounds (m)",bounds)
    assert -.18 < bounds[0][0] < 0 < bounds[0][1] <= 1.06
    assert max(map(abs,bounds[1])) <= 1.23 and bounds[2][0] == 0
    sofa.export("SM_LD_Sofa")

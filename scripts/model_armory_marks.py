"""Nine original, sealed armory display studies. No mechanisms or gameplay assets.

Run py -3.13 -B scripts/model_armory_marks.py. Like DisplayCarbine, the
illustration grid is converted to metres on export. +X nose, +Z up.
"""
from math import cos, pi, sin
from random import Random

from armory_parts import Assembly
from expedition_mesh import Model, OUT, ROOT, bmesh, bpy
from model_display_carbine import _cut_shell, _profile, _round, _skin, _stud
from mathutils.bvhtree import BVHTree


SIDES = (-1, 1)


def _panel(m, points, width, color, bevel=2):
    _profile(m, points, 0, width, color, bevel)


def _curve(points):
    """Ease the upper and lower contours independently, with level extrema."""
    def slope(a, b, c):
        u, v = b-a, c-b
        return 2*u*v/(u+v) if u*v > 0 else 0.

    for i, (p, q) in enumerate(zip(points, points[1:])):
        prev, following = points[max(i-1, 0)], points[min(i+2, len(points)-1)]
        steps = max(3, round((q[0]-p[0])/9))
        for k in range(steps):
            t = k/steps
            out = [p[0]+(q[0]-p[0])*t]
            for j in range(1, 4):
                a, b = p[j], q[j]
                out.append(a + (b-a)*t*t*(3-2*t) + t*(1-t)*(
                    (1-t)*slope(prev[j], a, b) - t*slope(a, b, following[j])))
            yield out
    yield points[-1]


def _carve(m, points, color, *, power=.71):
    """Rounded volume. Wood grain comes from the shared stain material."""
    sections = list(_curve(points))
    _skin(m, [(x, 0, (a+b)/2, r, (a-b)/2) for x,a,b,r in sections],
          color, power=power, n=32)


def _depot_stamp(m, x, z, code, size, ink, border=False):
    """Project worn station ink onto the curved wood or cloth on both sides."""
    from model_archive import _type
    surface = BVHTree.FromBMesh(m.bm)
    verts, faces = _type(code)
    width = max(u for u, _, _ in verts)*size + 4
    for side in SIDES:
        def project(u, v, depth=0):
            hit = surface.ray_cast((x+side*u, side*50, z+v-.055*u),(0,-side,0))[0]
            if hit is None or hit.y*side < 10:
                raise ValueError(f"Stamp {code} outside stock")
            return (hit.x, hit.y+side*depth, hit.z)

        points = [project(u*size,v*size,.32+d*size) for u,v,d in verts]
        m._surface(ink, points, faces, smooth=False)
        if border:
            for sign in (-1,1):
                for start,end in ((-1,-.45),(-.39,.78),(.83,1)):
                    m.tube([project(width*(start+(end-start)*i/6),sign*size*.55)
                            for i in range(7)],.62,ink,n=5)
                m.tube([project(sign*width,i*size*.11) for i in range(-5,6)],.62,ink,n=5)


def _heel(m, back, high, low, accent):
    _carve(m, [(back,high-5,low+6,16), (back+5,high,low,20),
               (back+17,high,low,21), (back+22,high-3,low+3,19)], "rubber", power=.56)
    _carve(m, [(back+14,high+.5,low-.5,21.4), (back+17,high+.5,low-.5,21.4)],
           accent, power=.56)
    for i in range(10):
        z = low + (high-low)*(i+1)/11
        m.box((back,0,z), (2, 27, 3), "black", .86)


def _strap(m, x, top, bottom, width, color):
    """Stitched saddle with one folded tab on the display side."""
    _carve(m, [(x-14,top-3,bottom+3,width-2), (x-12,top,bottom,width),
               (x+12,top,bottom,width), (x+14,top-2,bottom+2,width-2)],
           color, power=.43)
    z = (top+bottom)/2
    for side in SIDES:
        for j in (-1, 1):
            for i in range(-3, 4):
                m.box((x+9*j,side*(width-.17),z+i*5), (1,1.1,3), "khaki")
    m.box((x,-width,z-3), (15,3,21), "leather", 1.4, (0,6,0))
    _stud(m,x,-width-1,z,3.6)


def _spine(m, outline, accent, motif):
    """Dark rolled back with a laminated, asymmetric inspection plate."""
    _panel(m, outline, 42, "gunmetal", 3)
    for s in SIDES:
        edge = 21*s
        if motif in ("crest","reed","disc"):
            m.box((-64,edge,4), (124,3,10), "black", 1.44)
            m.box((-75,22.5*s,6), (90,1.4,2.5), "gunmetal", .65)
            _stud(m,-116,s*22,4,4.3)
            _stud(m,-14,s*22,4,3.1)
            if motif == "disc":
                m.rod((26,20*s,1),(26,23*s,1),11,"rubber",n=24)
                m.rod((26,22*s,1),(26,24*s,1),8,accent,n=24)
                _stud(m,26,24*s,1,4.8)
            else:
                for i in range(5 if motif == "reed" else 3):
                    m.box((10+8*i,edge,3), (3,3,12),accent,1,(0,-24,0))
        elif motif in ("facet","badge","ladder"):
            _profile(m,[(-149,5),(-125,18),(-36,18),(-19,6),(-31,-10),(-141,-10)],
                     edge, 4, accent, 1.85)
            for x in (-136,-36):
                _stud(m,x,23*s,4,3.6)
            if motif == "ladder":
                for k in range(7):
                    m.box((-118+11*k,23*s,4),(5,2,15),"black",.9,(0,-19,0))
            elif motif == "facet":
                _profile(m,[(-125,8),(-102,12),(-52,12),(-63,3),(-110,1)],
                         23*s,2,"canvas",.9)
                for k in range(3):
                    m.box((-94+k*7,24*s,7),(3,1,8),"rubber",.45,(0,28,0))
            else:
                m.box((-88,23*s,5),(60,1.8,13),"khaki",.8)
                for k in (0,2,3,4,7,9,10,13,14,17,19,20):
                    m.box((-113+2.4*k,24*s,5),(1 if k%3 else 2,.45,9),"black")
            for i in range(3):
                m.box((20,edge,12-i*7),(58-i*9,3,4),"black",1.43)
        else:
            _profile(m, [(-147,6),(-130,13),(-51,13),(-42,6),(-50,-8),(-139,-8)],
                     edge, 3, "black", 1)
            m.box((-96,22.6*s,2), (84,2,13), accent if s < 0 else "rubber", .9)
            for x in (-140,-52,57):
                _stud(m,x,edge,1,3.9)
            for k in range(5 if motif == "bridge" else 3):
                m.box((-121+k*5,23.6*s,2), (2.6,1,8), "black", .4, (0,19,0))
            m.box((6,edge,5), (77,3,13), "rubber", 1.35)
            m.box((4,22.5*s,8), (66,1,2.5), "gunmetal", .47)
            m.box((17,23*s,9), (31,.52,.72), "steel")
            for x in (-31,39):
                _stud(m,x,22*s,4,2.4)
            for k in range(3):
                m.box((-74+5*k,23.65*s,2+k*.65), (3,.6,7-k), "khaki", rot=(0,22,0))
    if motif == "bridge":
        for x in (-115, -12):
            m.box((x,0,27), (26,30,24), "black", 3)
            _stud(m,x,-15,31,3)
        _panel(m, [(-147,38),(8,38),(24,45),(-128,45),(-143,43)], 31, "gunmetal", 1.4)
        m.box((-68,-15.3,42), (87,1,1.5), "steel", .35)


def _arc(m, z):
    m.tube([(-118,0,z+8),(-113,0,z-11),(-103,0,z-25),(-92,0,z-29),
            (-61,0,z-29),(-47,0,z-26),(-39,0,z-18),(-33,0,z+6)],
           4.6, "gunmetal", n=14)
    _panel(m, [(-91,z+5),(-79,z+5),(-80,z-9),(-73,z-18),(-81,z-16),
               (-87,z-9)], 8, "black", 1.1)


def _skirt(m, depth, shift, color, lines, curved=False):
    """Graphic lower silhouette with rolled lip and embossed relief."""
    m = m.magazine
    def path(t, offset):
        sweep = t*t if curved else t
        return (8+shift*sweep+offset, -33-depth*t+offset*shift*sweep/depth)

    def layer(a,b,left,right,y,w,mat,r):
        steps = 6 if curved and b-a>.2 else 1
        ts = [a+(b-a)*i/steps for i in range(steps+1)]
        _profile(m, [path(t,left) for t in ts]+[path(t,right) for t in reversed(ts)],
                 y,w,mat,r)

    layer(0,1,-38,38,0,34,color,2.6)
    layer(.91,1.02,-40,40,0,37,"black",1.3)
    layer(.91,.933,-40,40,0,37.6,"gunmetal",.45)
    for side in SIDES:
        for i in range(lines):
            x = (i-(lines-1)*.5)*53/max(1,lines-1)
            layer(.30,.86,x-4,x+4,17*side,2.2,"black",.95)
            layer(.32,.84,x-3,x+1,18*side,1.3,color,.55)
        layer(.24,.27,-32,32,17.3*side,1.3,"rubber",.44)


def _crown(m, start, end, color, step=14):
    m.box(((start+end)/2,0,26), (end-start,23,9), "black", 1.4)
    for x in range(start+6,end-3,step):
        m.box((x,0,32), (step*.66,28,6), color, 1.3)


def _tip(m, start, end, hood=0, broad=False):
    """Solid display nose; dark end paint and shallow exterior fluting only."""
    r = 17 if broad else 12
    lip = 61 if broad else 33
    _round(m, [(start,19),(start+8,19),(start+13,r-1),
               (end-lip-8,r-2),(end-lip,r),(end-3,r),(end,r-2)], "gunmetal")
    for x, a in ((start+9,r+3),(end-lip,r+1.5),(end-9,r+1)):
        _round(m, [(x-3,a-1.5),(x-2,a),(x+1,a),(x+2,a-1)], "black")
    _round(m, [(end-1,r-4),(end+.25,r-4)], "black")
    if broad:
        for i in range(8):
            t = i*pi/4
            m.box((end-33,r*cos(t),r*sin(t)), (28,2,4), "rubber", .85, (45*i,0,0))
    if hood:
        x = end-lip-26
        _round(m, [(x-11,12),(x-9,16),(x+9,16),(x+11,12)], "black")
        _panel(m, [(x-16,8),(x-5,hood),(x+5,hood),(x+11,7)], 16, "gunmetal", 1.7)
        for side in SIDES:
            m.box((x,side*8,hood-3), (12,4,14), "black", 1.5)
            _stud(m,x,side*8,17,2.7)


def _flute(m, x, y, z, length, color, fall=0):
    """Long thumb-worn inset painted into the curved front."""
    for s in SIDES:
        a, b = x-length/2, x+length/2
        _profile(m, [(a,z-2),(a+7,z+5),(b-8,z+5+fall),(b,z+fall),
                     (b-7,z-6+fall),(a+6,z-6)],s*y,3.5,color,1.5)
        m.tube([(a+6,s*(y+1.7),z-3), (a+17,s*(y+1.7),z-4),
                (b-11,s*(y+1.7),z-4+fall)], .58, "khaki", n=6)


def _sks(m):
    _heel(m,-496,-6,-113,"gunmetal")
    _carve(m,[(-479,-7,-111,19),(-436,-5,-105,23),(-324,-4,-75,23),
              (-256,-9,-55,21),(-228,-20,-51,20),(-189,-19,-67,21),
              (-143,-9,-60,24),(-86,-7,-50,24),(14,-6,-47,24),
              (96,-5,-43,25),(220,-4,-39,24),(309,-6,-29,19)],
           "rust")
    _depot_stamp(m,-403,-51,"L-07",20,"rubber",border=True)
    _spine(m,[(-159,-19),(-154,5),(-116,18),(48,18),(83,12),(92,-17)],"leather","reed")
    _carve(m,[(70,9,-12,18),(90,17,-14,21),(191,14,-13,20),(260,9,-12,17)],
           "rust")
    _flute(m,137,23,-20,141,"leather",3)
    _panel(m,[(-28,-38),(59,-35),(52,-56),(18,-75),(-21,-74)], 32, "gunmetal", 3)
    for s in SIDES:
        _profile(m,[(-15,-49),(41,-45),(11,-65),(-15,-67)],s*16,2,"rubber",.9)
        _stud(m,-5,17*s,-57,3)
        _stud(m,-159,23*s,-33,5)
    _arc(m,-50)
    _round(m,[(242,11),(266,14),(323,14),(329,11)],"gunmetal")
    _strap(m,277,15,-37,24,"gunmetal")
    _tip(m,322,496,34)


def _checked_wood(m, corners):
    """Drape the border and intersecting grain cuts over the stock's curved face."""
    skin = BVHTree.FromBMesh(m.bm)
    a,b,c,d = corners
    for side in SIDES:
        def sample(u,v):
            x,z = ((1-v)*((1-u)*p+u*q)+v*((1-u)*s+u*r)
                   for p,q,r,s in zip(a,b,c,d))
            hit = skin.ray_cast((x,side*50,z),(0,-side,0))[0]
            if hit is None or hit.y*side < 10:
                raise ValueError(f"Checkering off wood: {x}, {z}")
            return hit

        for edge in (0,1):
            m.tube([sample(i/16,edge) for i in range(17)],.74,"rubber",n=5)
            m.tube([sample(edge,i/6) for i in range(7)],.74,"rubber",n=5)
        for slope in (-.24,.24):
            for i in range(-4,25):
                start = i/20
                lo,hi = sorted((-start/slope,(1-start)/slope))
                lo,hi = max(0,lo),min(1,hi)
                if hi-lo < .08:
                    continue
                offsets = [lo+(hi-lo)*j/5 for j in range(6)]
                m.tube([sample(start+slope*v,v) for v in offsets],.43,"rubber",n=4)


def _op_sks(m):
    _heel(m,-486,-10,-115,"steel")
    _carve(m,[(-471,-10,-112,20),(-380,-11,-93,24),(-291,-16,-62,22),
              (-252,-26,-63,18),(-212,-23,-85,19),(-168,-10,-78,22),
              (-126,-6,-55,24),(-69,-5,-54,25),(52,-5,-54,25),
              (171,-4,-48,24),(241,-5,-39,22)],"leather")
    _carve(m,[(-456,-6,-36,23),(-424,10,-35,27),(-325,13,-24,26),
              (-301,-6,-20,21)],"fabric",power=.53)
    _strap(m,-394,13,-101,28,"trim")
    _depot_stamp(m,-429,-16,"19",18,"white")
    _checked_wood(m,[(-234,-39),(-180,-27),(-192,-63),(-224,-53)])
    for side in SIDES:
        for z in (-9,-15):
            for x in range(-379,-334,6):
                m.box((x,side*26.6,z),(3.7,1.1,1.1),"khaki",.32)
        m.box((-394,side*28,-69),(24,3,15),"gunmetal",1.4)
        m.box((-394,side*29,-69),(18,3,10),"trim",1.1)
        m.box((-394,side*31,-69),(2,2,13),"steel",.5)
    _spine(m,[(-176,-13),(-151,10),(-124,24),(35,24),(78,15),(88,-20)],"trim","bridge")
    _carve(m,[(67,14,-19,19),(87,19,-19,22),(192,15,-18,21),(244,9,-13,18)],
           "gunmetal",power=.58)
    for s in SIDES:
        for i in range(6):
            m.box((97+20*i,s*20,-1), (10,4,11), "black", 1.8, (0,25,0))
        _stud(m,66,24*s,-27,4.6)
    _flute(m,133,23,-26,119,"rubber",2)
    _skirt(m,76,16,"gunmetal",3)
    _arc(m,-54)
    _round(m,[(226,16),(243,20),(251,20),(261,13)],"black")
    _tip(m,251,486,38,True)


def _vepr_hunter(m):
    _heel(m,-457,-14,-138,"leather")
    _carve(m,[(-441,-14,-137,19),(-406,-9,-134,25),(-341,-3,-111,28),
              (-290,-9,-82,24),(-253,-29,-72,19),(-217,-21,-104,20),
              (-192,-13,-109,21),(-171,-10,-84,23),(-123,-7,-53,24),
              (-47,-6,-48,25),(57,-5,-49,26),(147,-3,-56,27),
              (229,-1,-46,24),(262,-5,-24,16)],
           "clippers",power=.85)
    _carve(m,[(-431,-13,-55,19),(-401,-2,-76,27),(-352,2,-62,30),
              (-314,-2,-40,26),(-285,-19,-30,15)],"leather")
    _depot_stamp(m,-363,-29,"B-6",16,"white",border=True)
    _spine(m,[(-162,-15),(-136,9),(-99,21),(-41,24),(52,17),(78,10),
              (89,-16)], "clippers","disc")
    _round(m,[(62,13),(88,16),(191,15),(250,14),(270,13)], "gunmetal")
    _checked_wood(m,[(-230,-35),(-162,-24),(-184,-78),(-210,-61)])
    _checked_wood(m,[(73,-20),(203,-16),(176,-40),(91,-37)])
    _skirt(m,58,4,"rubber",2)
    _arc(m,-49)
    for s in SIDES:
        _stud(m,-124,s*23,-27,5)
        _stud(m,222,s*24,-20,4)
    _tip(m,261,457,24)


def _station_mark(m, side, x, y, z, code, size, ink):
    from model_archive import _type
    verts, faces = _type(code)
    points = [(x+side*u*size, side*(y+d*size), z+v*size) for u,v,d in verts]
    m._surface(ink, points, faces, smooth=False)


def _canvas_saddle(m):
    """Pinched seams between the two bands, with a faded field inventory tag."""
    surface = BVHTree.FromBMesh(m.bm)
    for side in SIDES:
        for z in (8, -34):
            seam = []
            for i in range(23):
                x = -465+4*i
                height = z+1.4*sin(i*.3)+(.06*i if z > 0 else .32*i)
                hit = surface.ray_cast((x,50*side,height),(0,-side,0))[0]
                seam.append(hit)
            m.tube(seam,1.25,"canvas",n=7)
            for i in range(1,21,2):
                m.tube(seam[i:i+2],1.39,"khaki",n=5)
        m.box((-421,side*28,-11),(56,3,22),"canvas",1.1)
        m.box((-421,side*29.5,-11),(52,1,18),"white",.4)
        _station_mark(m,side,-421,30.1,-11,"C-21",13,"black")
        for x in (-477,-366):
            z = -31 if x == -477 else -20
            loop = [(-11,8),(11,8),(13,6),(13,-6),(11,-8),
                    (-11,-8),(-13,-6),(-13,6),(-11,8)]
            m.tube([(x+u,side*31,z+v) for u,v in loop],1.6,"steel",n=8)
            m.box((x,side*31,z+6),(18,3,15),"leather",1.2)
            _stud(m,x,side*32,z+5,2.6)


def _m21_sws(m):
    _heel(m,-551,-1,-120,"trim")
    _carve(m,[(-535,-3,-117,20),(-450,-1,-105,26),(-349,-3,-72,26),
              (-286,-8,-55,22),(-243,-17,-64,20),(-199,-10,-86,21),
              (-165,-5,-69,24),(-105,-3,-55,24),(27,-3,-58,25),
              (113,-4,-54,26),(288,-4,-48,25),(327,-4,-32,21)],
           "trim",power=.57)
    _carve(m,[(-507,2,-40,22),(-491,20,-53,28),(-357,20,-42,28),
              (-335,15,-27,25),(-324,-6,-20,19)],"fabric",power=.58)
    for x, base in ((-477,-115),(-366,-84)):
        _strap(m,x,22,base,30,"leather")
    _canvas_saddle(m)
    _spine(m,[(-169,-9),(-151,25),(51,25),(74,19),(85,-13)],"trim","badge")
    _crown(m,-161,71,"gunmetal",18)
    _carve(m,[(69,12,-16,21),(78,19,-18,25),(313,19,-16,24),(340,9,-13,17)],
           "gunmetal",power=.52)
    for s in SIDES:
        for i in range(11):
            m.box((97+i*20,24*s,3), (13,3.6,6),"black",1.7)
        m.box((186,25.8*s,-24), (193,2,6),"fabric",.9)
        _stud(m,74,24*s,-25,4.5)
        _stud(m,294,23*s,-24,4.5)
    _strap(m,304,21,-49,27,"fabric")
    _skirt(m,98,3,"gunmetal",4)
    _arc(m,-56)
    _round(m,[(320,14),(330,20),(341,19),(355,13)],"black")
    _tip(m,346,551,36,True)


def _m1a(m):
    _heel(m,-520,-17,-129,"gunmetal")
    _carve(m,[(-505,-17,-128,20),(-460,-14,-116,23),(-375,-7,-94,26),
              (-320,-1,-72,25),(-297,-5,-60,23),(-262,-21,-54,20),
              (-200,-15,-69,21),(-147,-7,-61,23),(-100,-5,-51,24),
              (48,-4,-55,25),(96,-4,-46,25),(253,-4,-40,23),
              (330,-2,-28,19)],"leather")
    _checked_wood(m, [(-392,-27),(-300,-16),(-328,-54),(-409,-72)])
    for side in SIDES:
        # A recessed-looking enamel number inset with a rubbed metal rim.
        for depth, radius, finish in ((24,17,"rubber"),(25,15,"steel"),(25.6,13,"black")):
            m.rod((-456,side*(depth-3),-64),(-456,side*depth,-64),radius,finish,n=32)
        _station_mark(m,side,-456,25.7,-64,"04",12,"khaki")
    _spine(m,[(-168,-17),(-140,10),(-108,23),(-14,20),(49,17),(76,11),
              (93,-15)],"leather","plate")
    _carve(m,[(59,7,-17,16),(81,18,-17,21),(124,19,-18,22),
              (289,13,-13,19),(326,6,-10,15)],"leather")
    _flute(m,140,22,-23,161,"clippers",5)
    for x in (86,263):
        _carve(m,[(x-4,21 if x<100 else 17,-14,23),(x+4,21 if x<100 else 17,-14,23)],
               "gunmetal",power=.66)
    _skirt(m,108,10,"rubber",5)
    _arc(m,-52)
    _panel(m,[(-157,1),(-152,27),(-130,34),(-108,29),(-94,18)],31,"gunmetal")
    for s in SIDES:
        _stud(m,-137,s*16,22,6)
        _stud(m,-182,21*s,-34,4.5)
    _round(m,[(310,14),(326,17),(345,17),(349,14)],"black")
    _tip(m,339,520,32)


def _palm(m, sweep, color):
    """A soft flared lower silhouette with inset ridges."""
    cx = -143
    _skin(m,[(cx-sweep,0,-170,22,15),(cx-sweep,0,-164,26,19),
             (cx-sweep+3,0,-153,25,20),(cx-sweep*.48,0,-112,23,19),
             (cx,0,-83,21,18),(cx+2,0,-71,25,19),(cx,0,-51,30,20)],
          color,True,.71)
    _skin(m,[(cx-sweep,0,-174,21,15),(cx-sweep,0,-171,24,17),
             (cx-sweep,0,-166,25,19)],"black",True)
    for s in SIDES:
        for k in range(10):
            x = cx-sweep*(.08+.077*k)
            m.box((x,s*18.7,-89-k*6.55), (26,2.1,2.6), "rubber", .92,(0,-8,0))
        _stud(m,cx-sweep+2,19*s,-157,3.5)


def _stepped(m, color, end, deep=False):
    low = -39 if deep else -27
    top = 23
    _carve(m,[(72,top,-33,23),(84,top,low-3,28),(end-32,top,low,28),
              (end-9,top-2,low+4,26),(end,top-6,low+9,20)],color,power=.46)
    for s in SIDES:
        m.box(((end+61)/2,28*s,-1), (end-128,2.8,18), "rubber",1.25)
        for i in range(103,end-38,28):
            m.box((i,29.3*s,-1), (21,2.4,10),"black",1.14)
            m.box((i-1,30.5*s,2), (15,.6,1),"gunmetal",.24)
            m.box((i,26.6*s,14), (15,3.7,7),"gunmetal" if deep else "black",1.75,
                  rot=(0,24 if deep else 0,0))
            if deep:
                m.box((i,26.7*s,-23), (10,5,18),"canvas",1.8,(0,-29,0))
        for x in (84,end-26):
            _stud(m,x,27*s,-1,4)
    m.box(((end+71)/2,0,low), (end-108,26,8),"black",2)
    for i in range(108,end-43,15):
        m.box((i,0,low-4), (8,29,5), "rubber",1.4)


def _apron(m, color):
    _panel(m,[(-175,3),(78,3),(57,-78),(-30,-83),(-45,-58),
              (-109,-58),(-132,-72),(-168,-68)],41,color,3.3)
    for s in SIDES:
        _profile(m,[(-159,-25),(-131,-24),(-98,-44),(-121,-59),(-157,-55)],
                 20*s,5,"rubber",2)
        _profile(m,[(-30,-22),(56,-20),(48,-65),(-19,-68)],
                 21*s,5,"gunmetal",2)
        for x in (-145,-117):
            _stud(m,x,22*s,-42,4.4)
        for x in (-14,39):
            _stud(m,x,23*s,-34,3.1)
        for k in range(3):
            m.box((10,23.6*s,-45-5*k),(32-5*k,1.5,2), "black", .56)
    _arc(m,-58)


def _sr25(m):
    _heel(m,-526,22,-101,"gunmetal")
    _panel(m,[(-511,12),(-461,15),(-429,-26),(-472,-85),(-423,-90),
              (-420,-103),(-510,-101)],40,"rubber",4)
    _panel(m,[(-496,-89),(-337,-73),(-284,-11),(-254,-12),
              (-318,-90),(-478,-101)],26,"gunmetal",3)
    _round(m,[(-475,16),(-445,22),(-361,21),(-343,17),(-165,17),(-155,21)],"gunmetal")
    _carve(m,[(-503,20,-27,19),(-480,26,-32,28),(-344,26,-29,27),
              (-291,12,-18,22)],"rubber",power=.44)
    for s in SIDES:
        m.box((-399,s*27,4),(144,3,12),"black",1.4)
        m.box((-397,s*28.5,8),(112,1.1,1.5),"steel",.5)
        _stud(m,-475,20*s,-48,6)
        _stud(m,-333,13*s,-79,4)
    _palm(m,26,"glove")
    _apron(m,"gunmetal")
    _spine(m,[(-185,11),(-172,24),(87,24),(87,-18),(-163,-23),(-186,-9)],"rubber","ladder")
    _skirt(m,130,6,"gunmetal",4)
    _stepped(m,"gunmetal",337)
    _crown(m,-164,325,"gunmetal")
    _tip(m,331,526,broad=True)


def _rsass(m):
    _heel(m,-506,25,-121,"canvas")
    _panel(m,[(-492,20),(-329,21),(-301,14),(-228,14),(-190,6),(-165,8),
              (-161,-34),(-262,-29),(-314,-66),(-357,-66),(-343,-31),
              (-409,-31),(-443,-77),(-392,-88),(-391,-109),(-490,-116)],
           43,"khaki",4)
    _carve(m,[(-483,10,-15,21),(-472,37,-18,28),(-367,37,-16,28),
              (-327,28,-12,24),(-316,11,-9,21)],"canvas",power=.52)
    for s in SIDES:
        _profile(m,[(-487,-32),(-459,-24),(-451,-32),(-474,-80),(-486,-79)],
                 21*s,4,"rubber",1.8)
        for i in range(4):
            m.box((-424+i*14,28*s,8),(8,2.7,18),"khaki",1.26,(0,28,0))
        _stud(m,-468,23*s,-38,5.8)
        _stud(m,-321,21*s,-44,4.2)
        m.box((-254,21*s,-7),(111,4,15),"canvas",1.6)
        for x in (-298,-275,-252,-229,-206):
            m.rod((x,22*s,-7),(x,24*s,-7),4,"black",n=12)
    _palm(m,15,"canvas")
    _apron(m,"khaki")
    _spine(m,[(-187,3),(-163,25),(78,25),(95,15),(90,-24),
              (-127,-28),(-152,-22)],"khaki","facet")
    _skirt(m,113,12,"canvas",3)
    _stepped(m,"khaki",295,True)
    _crown(m,-152,282,"canvas",16)
    _tip(m,289,506,broad=True)
    _round(m,[(358,15),(362,20),(431,20),(437,17),(449,17)],"canvas")
    for x in (364,376,422):
        _round(m,[(x,20),(x+1,21),(x+4,21),(x+5,20)],"rubber")


def _sa58(m):
    _heel(m,-538,3,-123,"gunmetal")
    _carve(m,[(-522,1,-119,20),(-512,4,-120,22),(-473,6,-109,24),
              (-330,12,-76,23),(-267,11,-60,21),(-226,-2,-51,19),
              (-184,-2,-53,20),(-158,-6,-48,17)],"rubber",power=.76)
    _carve(m,[(-205,-1,-51,20),(-200,0,-53,21),(-176,2,-54,22),
              (-164,-4,-52,20)],"gunmetal",power=.68)
    for s in SIDES:
        m.tube([(-512,21*s,-56),(-474,24*s,-51),(-330,23*s,-32),
                (-266,21*s,-25),(-222,19*s,-26)],.63,"black",n=6)
        _stud(m,-191,21*s,-25,4)
    m.tube([(-492,0,-109),(-492,0,-125),(-488,0,-128),(-465,0,-122),
            (-461,0,-118),(-461,0,-103)],2.3,"gunmetal",n=10)
    _palm(m,45,"rubber")
    _apron(m,"gunmetal")
    _spine(m,[(-193,-9),(-176,15),(-130,23),(16,23),(97,15),
              (91,-17),(-188,-17)],"gunmetal","crest")
    _round(m,[(-161,10),(-134,14),(41,14),(76,11)],"gunmetal",z=9)
    for s in SIDES:
        _profile(m,[(-155,-9),(-60,-9),(-69,-27),(-148,-30)],21*s,3,"black",1)
        _profile(m,[(-150,-11),(-66,-11),(-72,-24),(-144,-27)],23*s,2,"gunmetal",.8)
        _stud(m,-141,24*s,-18,5)
    m.rod((25,-20,1),(25,-31,1),7,"gunmetal",n=20)
    m.rod((25,-28,1),(25,-36,1),11,"rubber",n=24)
    _stud(m,25,-36,1,4)
    _skirt(m,143,23,"rubber",2)
    shell, vents = Model(), Model()
    _carve(shell,[(70,14,-39,18),(85,21,-46,28),(177,17,-40,27),
                  (327,12,-26,21),(356,10,-17,17)],"rubber",power=.62)
    for k in range(3):
        vents.box((183+47*k,0,1),(32,85,10),"black",3.9,(0,3,0))
    _cut_shell(m,shell,vents,"rubber",3,"SA58")
    for s in SIDES:
        m.tube([(88,s*27,-21),(174,s*27,-19),(316,s*21,-14),
                (334,s*19,-13)],1.5,"black",n=8)
        _stud(m,104,s*28,-9,4.6)
        _stud(m,322,s*21,-5,4.6)
    _panel(m,[(-192,6),(-191,24),(-180,31),(-155,22),(-139,14)],26,"gunmetal")
    _panel(m,[(-190,22),(-190,42),(-184,46),(-179,42),(-177,22)],12,"black")
    for x, radius, finish in ((-188,2,"gunmetal"),(-185,2.3,"black")):
        m.tube([(x,10*cos(j*pi/20),51.5+10*sin(j*pi/20)) for j in range(41)],
               radius,finish,n=12)
    for side in SIDES:
        _stud(m,-182,side*13,21,5)
        m.rod((479,side*8,34),(479,side*11,54),1.9,"gunmetal",n=10)
    m.rod((479,0,41),(479,0,49),2,"black",r2=1.3,n=12)
    _round(m,[(344,15),(351,23),(369,20),(388,12)],"gunmetal")
    _tip(m,376,538,42)


def _vz58(m):
    _heel(m,-429,-11,-108,"leather")
    _carve(m,[(-414,-11,-106,20),(-364,-9,-96,24),(-282,-10,-63,24),
              (-233,-15,-51,22),(-170,-9,-43,20)],"rust",power=.79)
    _carve(m,[(-193,-9,-47,21),(-187,-7,-48,22),(-169,-7,-43,21)],"gunmetal")
    m.tube([(-392,0,-97),(-392,0,-110),(-389,0,-114),(-366,0,-109),
            (-364,0,-105),(-364,0,-91)],2,"gunmetal",n=10)
    _palm(m,32,"rust")
    _panel(m,[(-189,-12),(-171,5),(75,5),(80,-30),(60,-70),(55,-79),
              (-27,-81),(-41,-56),(-123,-56),(-142,-65),(-175,-55)],41,"gunmetal",2)
    _arc(m,-56)
    for s in SIDES:
        _profile(m,[(-174,-19),(-161,-5),(68,-5),(65,-20)],20*s,3,"black",1)
        _profile(m,[(-171,-17),(-160,-8),(67,-8),(65,-18)],21*s,3,"gunmetal",1)
        _profile(m,[(-28,-55),(58,-54),(53,-76),(-21,-77)],20*s,3,"black",1)
        for x,z,r in ((-158,-35,5),(-118,-36,3),(-77,-36,4),(46,-36,5)):
            _stud(m,x,20*s,z,r)
        m.box((-54,s*21,-29),(32,2,2),"rubber",.45)
        for i in range(8):
            m.box((-66+i*3,s*21,-34),(1,1.2,3+i%3),"steel")
    _round(m,[(-169,12),(-148,19),(-61,19),(7,18),(23,11)],"gunmetal",z=8)
    _round(m,[(-188,6),(-186,8),(-177,8),(-174,6),(-158,6)],"black",z=4)
    for i in range(4):
        m.box((-178+i*3,0,7),(1,18,3),"gunmetal",.4)
    _panel(m,[(-15,13),(10,32),(66,26),(79,12)],28,"black")
    for s in SIDES:
        m.box((13,s*9,34),(10,11,15),"gunmetal",1.2)
        m.rod((370,s*8,30),(370,s*7,40),1.7,"black",n=10)
    m.rod((370,0,34),(370,0,43),1.8,"gunmetal",r2=1.1,n=12)
    _skirt(m,156,60,"gunmetal",4,True)
    _carve(m,[(66,2,-25,18),(97,-1,-38,24),(199,-2,-35,26),
              (237,-1,-30,24),(261,2,-23,18)],"rust",power=.68)
    _carve(m,[(69,10,2,14),(88,21,4,20),(162,21,5,21),
              (240,15,4,16)],"rust",power=.65)
    _round(m,[(76,10),(241,12),(261,17),(280,11)],"gunmetal")
    for s in SIDES:
        for x in (88,225):
            _stud(m,x,s*23,-16,3.2)
    _carve(m,[(239,13,-29,23),(244,14,-29,24),(249,12,-26,21)],"gunmetal")
    _tip(m,272,429,35)


STUDIES = {
    "sks": _sks, "op_sks": _op_sks, "vepr_hunter": _vepr_hunter,
    "m21_sws": _m21_sws, "m1a": _m1a, "sr25": _sr25, "rsass": _rsass,
    "sa58": _sa58, "vz58": _vz58,
}


def _wear(m, seed):
    # Use the finished shell as a stencil. Leave the broad faces quiet.
    rng = Random(seed)
    surface = BVHTree.FromBMesh(m.bm)
    colors = list(m.slots)
    finishes = [colors[f.material_index] for f in m.bm.faces]
    for side in SIDES:
        for left, right, z in ((-143,-57,12),(-25,42,11),(60,179,-11),
                               (-21,39,-54),(158,292,-25)):
            for _ in range(11):
                origin = (rng.uniform(left,right), side*55, z+rng.uniform(-3,3))
                hit, normal, face, _ = surface.ray_cast(origin,(0,-side,0))
                if hit is None or hit.y*side < 11 or abs(normal.y) < .72:
                    continue
                finish = finishes[face]
                if finish in ("rust","leather","clippers","canvas","khaki"):
                    color = "khaki" if finish != "khaki" else "canvas"
                elif finish in ("rubber","black","gunmetal"):
                    color = "steel"
                else:
                    continue
                m.box(hit,(rng.uniform(.8,5.2),.58,rng.uniform(.3,.9)),color,
                      rot=(0,rng.uniform(-36,25),0))


def build(suffix):
    m = Assembly()
    STUDIES[suffix](m)
    _wear(m, suffix)
    return m.finish(center=False)


def export(m, suffix):
    name = "SM_LD_Study_" + suffix
    for key in m.slots:
        if not (ROOT / "Content/Expedition/Models" / f"M_Field_{key}.uasset").is_file():
            raise ValueError(f"{name}: missing field finish {key}")
    obj = m.to_object(name)
    # FBX's automatic triangulation exports a temporary mesh named *.001.
    # Triangulate in place instead so both Geometry and Model keep the ID.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = OUT / (name + ".fbx")
    result = bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True,
        object_types={"MESH"}, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
        bake_anim=False, mesh_smooth_type="FACE", use_triangles=False)
    if "FINISHED" not in result:
        raise RuntimeError(f"Failed display export: {name}")
    data = path.read_bytes()
    if not all(name.encode()+b"\x00\x01"+kind in data for kind in (b"Geometry", b"Model")):
        raise ValueError(f"Bad embedded name: {name}")
    print(path.name, len(data), "bytes", len(obj.data.loop_triangles), "tris", list(m.slots))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT.mkdir(exist_ok=True, parents=True)
    for suffix in STUDIES:
        for part, name in build(suffix).parts(suffix):
            export(part, name)


if __name__ == "__main__":
    main()

"""Original sealed display studies. +X nose, +Z up, side portraits from -Y.

Run py -3.13 -B scripts/model_armory_long.py. The register keys are catalogue
labels only. All contour coordinates are illustration units, not plans.
"""
from math import cos, sin, tau
from random import Random

from armory_catalog import CLASSIC_ACTION, LONG_GRIPS, MODERN_ACTION
from armory_parts import Assembly
from armory_cloth import cloth_wrap
from expedition_mesh import Model, OUT, ROOT, bmesh, bpy
from model_display_carbine import _cut_shell, _profile, _round, _skin, _stud


STUDIES = ("mosin", "m700", "sv98", "dvl10", "t5000", "vpo215", "axmc",
           "ak50", "svd", "svds")
SIDES = (-1, 1)


def _shell(m, sections, color, power=.60):
    """Continuous cast surface and a local coordinate frame for inlaid wear."""
    _skin(m, [(x, 0, z, a, b) for x,z,a,b in sections], color, power=power, n=36)

    def point(x, h, side, offset=0.):
        for left, right in zip(sections, sections[1:]):
            if left[0] <= x <= right[0]:
                t = (x-left[0])/(right[0]-left[0])
                z, a, b = (p+(q-p)*t for p,q in zip(left[1:],right[1:]))
                width = a*(1-abs(h)**(2/power))**(power/2)
                return x, side*(width+offset), z+b*h
        raise ValueError(f"Decoration outside panel: {x}")

    return point


def _grain(m, point, left, right, seed, count, palette, thickness=1.):
    """Short adjoining streaks follow the convex wood or cast surface."""
    rng = Random(seed)
    for side in SIDES:
        for _ in range(count):
            start = rng.uniform(left, right-15)
            span = min(right-start, rng.uniform(18, (right-left)*.48))
            h = rng.uniform(-.77,.77)
            slope = rng.uniform(-.09,.09)
            path = [point(start+span*t, h+slope*t+.034*sin(5*t+h), side, -.14)
                    for t in (0,.16,.33,.50,.67,.84,1)]
            m.tube(path, thickness*rng.uniform(.40,.87), rng.choice(palette), n=6)


def _mottle(m, point, left, right, seed):
    rng = Random(seed)
    for side in SIDES:
        for i in range(52):
            x = rng.uniform(left+16, right-16)
            h = rng.uniform(-.68,.68)
            w, d = rng.uniform(3,15), rng.uniform(.05,.20)
            ring = []
            for j in range(10):
                a, r = tau*j/10, rng.uniform(.51,1.)
                ring.append((x+w*r*cos(a), h+d*r*sin(a)))
            # Tuck the skirt of each irregular fleck inside the parent shell.
            pts = [point(u,v,side,k) for k in (-1.4,.30+i*.006) for u,v in ring]
            pts.extend([point(x,h,side,-1.5), point(x,h,side,.40+i*.006)])
            faces = []
            for j in range(10):
                k = (j+1)%10
                faces.extend([(20,k,j), (21,j+10,k+10), (j,k,k+10,j+10)])
            m._surface(rng.choice(("glove","trim","canvas","leather")), pts, faces)


def _pin(m, x, y, z, r=4, color="steel"):
    s = 1 if y>0 else -1
    m.rod((x,y-1.8*s,z), (x,y+1.1*s,z), r, "black", n=16)
    m.rod((x,y+s,z), (x,y+1.9*s,z), .81*r, color, r2=.69*r, n=16)
    m.box((x,y+s*1.93,z), (1.08*r,.42,.25*r), "black", rot=(0,(x%43)-25,0))


def _wear(m, x, y, z, length, seed, color="steel"):
    """A few broken edge glints, not uniform bright outlines."""
    rng = Random(seed)
    for s in SIDES:
        for _ in range(9):
            u = rng.uniform(0, length-7)
            v = z+rng.uniform(-1.2,1.2)
            m.rod((x+u,y*s,v), (x+u+rng.uniform(2,7),y*s,v+rng.uniform(-1,1)),
                  rng.uniform(.45,.89), color, r2=.18, n=6)


def _guard(m, deep):
    y = -54 if deep else -47
    _profile(m, [(-121,y+9),(-111,y-17),(-100,y-26),(-88,y-29),(-53,y-29),
                 (-41,y-24),(-31,y+8),(-22,y+10),(-32,y-25),(-48,y-35),
                 (-93,y-35),(-111,y-30),(-119,y-21),(-130,y+6)], 0, 15, "gunmetal", 2)
    _profile(m, [(-91,y+12),(-79,y-2),(-80,y-12),(-72,y-21),(-81,y-19),
                 (-88,y-10),(-89,y-3),(-101,y+10)], 0, 8, "black", 1.4)


def _edging(m, x, r, color, width=6):
    _round(m, [(x,r-2),(x+1,r),(x+width-1,r),(x+width,r-2)],color)


def _nose(m, end, r, style):
    # A solid stepped spindle with an enamel dot on its closed end.
    wide = style in ("drum","heavy","flake")
    tip = r+(10 if wide else 4)
    neck = end-{"drum":242, "heavy":78, "flake":64, "plain":18, "hood":28}[style]
    _round(m, [(70,r+8),(124,r+8),(145,r+3),(neck-34,r),(neck+4,r)],"gunmetal")
    _round(m, [(neck,r+.3),(neck+4,tip-1),(neck+6,tip),
               (end-4,tip),(end-1,tip-1),(end,tip-3)],"rubber" if style=="drum" else "black")
    _edging(m,neck-7,r+2.7,"steel",4)
    if wide:
        for j in range(3):
            _edging(m,neck+9+j*5,tip+1.2,"gunmetal",3)
        _edging(m,end-11,tip+1,"gunmetal")
        if style=="drum":
            _round(m,[(neck+35,tip),(neck+37,tip+1),(end-39,tip+1),(end-36,tip)],
                   "fabric")
            _edging(m,end-47,tip+2.3,"trim",8)
            _edging(m,end-49,tip+2.3,"khaki",3)
        else:
            for i in range(3):
                x = neck+29+i*10
                for s in SIDES:
                    m.box((x,s*(tip-.25),0),(6,2,tip*.99),"gunmetal",.85,rot=(0,-14,0))
    if style=="hood":
        _edging(m, end-43, r+4, "black", 15)
        _profile(m, [(end-59,5),(end-48,15),(end-44,36),(end-33,37),
                     (end-29,9)], 0, 13, "gunmetal", 1.8)
        m.rod((end-46,0,36),(end-33,0,36),8,"black")
    _round(m, [(end-.7,tip-4),(end+.3,tip-5)],"steel")
    _round(m, [(end,.64*tip),(end+.65,.58*tip)],"black")


def _side_finish(m, key):
    """Exterior relief shared by the static portrait and the animated body."""
    for s in SIDES:
        if key == "sv98":
            _profile(m,[(-147,-15),(-134,3),(-39,3),(-28,-5),(-40,-23),(-137,-23)],
                     s*24,4,"black",1.6)
            _profile(m,[(-141,-14),(-131,0),(-43,0),(-34,-6),(-44,-20),(-133,-20)],
                     s*26,2,"meg",.9)
            for x in (-126,-49):
                _pin(m,x,s*27,-10)
            for i in range(3):
                m.box((-15+i*26,s*24,-11),(20,3,6),"black",1.4)
            m.box((19,s*25,-46),(42,2,15),"canvas",.85,rot=(0,4,0))
            for x in (5,8,14,19,22,30,34):
                m.box((x,s*26,-46),(1.4,1,8),"black",rot=(0,4,0))
        elif key == "dvl10":
            for start,end in ((-132,-54),(-43,57)):
                m.rod((start,s*23,-10),(end,s*23,-10),8,"black",n=20)
                m.rod((start+3,s*25,-9),(end-3,s*25,-9),6,"gunmetal",n=20)
            for x in (-148,-49,67):
                _pin(m,x,s*24,-10,3.4)
            for x in (7,18,29):
                m.box((x,s*25,-44),(5,2,14),"black",.8,rot=(0,24,0))
        elif key == "t5000":
            _profile(m,[(-150,-6),(-129,12),(-75,12),(-55,3),(60,3),(74,-10),
                        (58,-21),(-130,-21)],s*24,5,"black",1.6)
            _profile(m,[(-143,-6),(-127,8),(-76,8),(-55,-1),(58,-1),(68,-10),
                        (56,-17),(-128,-17)],s*26.5,2,"gunmetal",.8)
            for x in range(-114,-72,7):
                m.box((x,s*27.5,-4),(3,1.8,13),"black",.55,rot=(0,-27,0))
            for x in (-129,52):
                _pin(m,x,s*27.5,-8)
            m.box((21,s*25,-45),(51,3,12),"black",1.8)
            m.box((21,s*26.5,-45),(43,1.5,4),"steel",.7)
        elif key == "axmc":
            _profile(m,[(-145,2),(-130,10),(-71,10),(-58,-1),(-65,-20),(-139,-20)],
                     s*24,6,"khaki",2)
            for x in (-132,-75):
                _pin(m,x,s*27,-6,5,"gunmetal")
            for z in (-14,-3,8):
                m.box((5,s*24,z),(105,3,6),"black",1.3)
                m.box((1,s*25.5,z+1),(93,1.2,2),"gunmetal",.45)
            _profile(m,[(-6,-35),(44,-35),(49,-46),(37,-56),(-3,-56)],
                     s*25,3,"glove",.9)
            for x in (5,35):
                _pin(m,x,s*26.5,-46,3)
    x, y, z, length = {
        "sv98":(-119,27,-18,61), "dvl10":(-124,30,-12,60),
        "t5000":(-112,27.5,-15,138), "axmc":(-123,27,-17,43),
    }[key]
    _wear(m,x,y,z,length,key)


def _classic_finish(m, key):
    """Keep the wood line continuous below the exposed metal."""
    for s in SIDES:
        if key == "mosin":
            _profile(m,[(-152,-8),(-132,5),(49,5),(85,-6),(67,-15),
                        (-104,-18),(-141,-15)],s*22,5,"gunmetal",1.6)
            m.rod((-122,s*24,-12),(54,s*24,-10),1.35,"black",n=12)
            for x in (-130,61):
                _pin(m,x,s*24.5,-6,3.6,"brass")
            for i in range(3):
                m.box((-95+i*4,s*24.6,-5),(1.3,.6,6-i),"steel",rot=(0,15,0))
        elif key == "m700":
            _profile(m,[(-139,-8),(-119,3),(44,3),(73,-7),(54,-20),
                        (-116,-20)],s*22,5,"black",1.6)
            m.rod((-123,s*21,-8),(57,s*21,-8),8,"gunmetal",n=24)
            for x in (-116,48):
                _pin(m,x,s*29,-8,3.8,"gunmetal")
            m.box((-79,s*28.8,-8),(27,1,8),"black",.4)
            for i in range(5):
                m.box((-88+i*4,s*29.4,-8),(1.5,.6,4+i%2),"neutral")
        elif key == "vpo215":
            _profile(m,[(-143,-7),(-122,3),(-51,3),(-38,-6),(-52,-21),
                        (-129,-21)],s*22,6,"black",1.5)
            _profile(m,[(-136,-8),(-120,0),(-54,0),(-44,-6),(-54,-18),
                        (-126,-18)],s*25,2,"glove",.7)
            for x in (-122,-58):
                _pin(m,x,s*26,-9,3.5,"brass")
            for x in (-19,5,29,53):
                m.box((x,s*23,-8),(17,3,6),"black",1.2,rot=(0,-6,0))
    if key == "mosin":
        _wear(m,-118,24.5,3,151,key)
    elif key == "m700":
        _wear(m,-52,29,-7,84,key)
    else:
        _wear(m,-112,26,-14,48,key,"khaki")


def _spine(m, tall=0, ornate=False, finish=None):
    crown = 22+tall
    _shell(m,[(-171,-7,12,12),(-161,-4,22,20),(-130,-2,24,crown-2),
              (-94,0,24,crown),(52,0,23,crown),(91,-2,22,22),(116,-4,18,18)],
           "gunmetal", .48 if tall else .77)
    # The classic stock curves inward below the metal; a full-width slab
    # breaks through the timber as the view rotates.
    classic = finish in CLASSIC_ACTION
    _profile(m,[(-160,-9),(-136,8),(73,8),(99,-9),(84,-35),
                (-24,-42),(-135,-39)],0,36 if classic else 48,"gunmetal",3)
    if classic:
        _classic_finish(m,finish)
    elif finish:
        _side_finish(m,finish)
    else:
        _standard_inset(m,tall,ornate)
    if tall:
        _profile(m,[(-117,crown-6),(-93,crown+5),(42,crown+5),(65,crown-6)],
                 0,31,"black",1.8)
        for i in range(17):
            m.box((-87+i*8,0,crown+5),(5.6,33,4.6),"gunmetal",.85)
    else:
        for x in (-117, 37):
            m.box((x,0,19),(30,27,8),"black",2)
            m.box((x,0,23),(25,31,3),"steel",1)


def _standard_inset(m,tall,ornate):
    for s in SIDES:
        _profile(m,[(-145,-11),(-128,1),(53,1),(79,-8),(65,-24),
                    (-120,-25)],s*24,3,"black",1.2)
        _profile(m,[(-134,-11),(-124,-5),(43,-5),(32,-18),(-125,-19)],
                 s*25.5,2,"gunmetal",.65)
        for x in (-122,54):
            _stud(m,x,s*25.4,-12,4.5)
        for i in range(4):
            m.box((-88+i*5,s*26.5,-12),(2,.65,6 if i!=2 else 4),"steel",rot=(0,17,0))
        if ornate:
            for i in range(6):
                m.box((8-i*9,s*24,13),(4,2.5,12),"black",.9,rot=(0,25,0))
    _wear(m,-119,26.45,-17,137,8+tall)


def _insert(m, length, sweep, color):
    """Blind fluted drop shape with an overhanging shoe."""
    m = m.magazine
    def slab(t, w, d):
        return (16+sweep*t*t,0,-47-length*t,w,d)
    _skin(m, [slab(t,40-5*t,18) for t in (1,.84,.67,.50,.33,.16,0)] +
          [(16,0,-29,43,18)],color,True,.34)
    _skin(m, [slab(1.05,36,18),slab(1.025,39,20),slab(.96,39,20),slab(.94,36,18)],
          "black",True,.42)
    for s in SIDES:
        for offset in (-19,0,19):
            path = [(16+offset+sweep*t*t,s*17.8,-47-length*t)
                    for t in (.16,.25,.38,.51,.64,.77,.86)]
            m.tube(path,1.9,"rubber" if color=="black" else "black")
        _pin(m,16+sweep,s*19.8,-47-length,2.6)


def _heavy_insert(m):
    """Broad, flat-sided prop with stamped panels and a separate rolled shoe."""
    x = 27.2
    _skin(m, [(x,0,z,w,d) for z,w,d in (
        (-207,59,22),(-203,63,24),(-194,64,24),(-82,64,24),
        (-68,63,24),(-54,58,21),(-28.6,52,19))],"gunmetal",True,.23)
    _skin(m, [(x,0,z,w,d) for z,w,d in (
        (-211,62,23),(-209,67,26),(-202,67,26),(-200,64,24))],"black",True,.32)
    for s in SIDES:
        for offset in (-42,-14,14,42):
            u = x+offset
            _profile(m,[(u-9,-91),(u-6,-84),(u+7,-84),(u+9,-90),
                        (u+9,-184),(u+6,-188),(u-7,-188),(u-9,-183)],
                     s*24,3,"black",1.3)
            m.box((u,s*25.4,-136),(13,1.5,95),"gunmetal",.66)
        for offset in (-49,49):
            _pin(m,x+offset,s*24,-76,3.1,"gunmetal")
    _wear(m,x-57,24,-197,114,501)


def _heel(m, x, top, low, width, angle=9):
    _profile(m, [(x,top-8),(x+6,top),(x+22,top-2),(x+angle+22,low+2),
                 (x+angle+7,low),(x+angle,low+7)],0,width,"black",3)
    for s in SIDES:
        for i in range(10):
            t = .1+i*.085
            m.box((x+10+angle*t,s*width*.5,top+(low-top)*t),
                  (13,1.8,3.5),"rubber",.7,rot=(0,10,0))


def _saddle(m, x, z, span, color, supports=()):
    surface = _shell(m,[(x,z-3,17,6),(x+7,z,26,13),(x+25,z+2,27,15),
              (x+span-23,z,27,14),(x+span-6,z-4,26,12),(x+span,z-7,19,6)],
           color,.65)
    if supports:
        # Overlap both the chassis and cushion; leave daylight between brackets.
        for center, base in supports:
            height = z - base
            m.box((center,0,base+height/2),(20,38,height),"steel",2)
            m.box((center,0,base+3),(26,42,7),"gunmetal",1.5)
            for side in SIDES:
                _pin(m,center,side*19,base+height*.48,3.5,"gunmetal")
        for side in SIDES:
            def seam(at, h):
                return surface(x+at,h,side,.25)
            m.tube([seam(i,-.52) for i in range(8,span-6,3)],1.2,"black",n=8)
            for i in range(12,span-14,7):
                m.rod(seam(i,-.31),seam(i+4,-.31),.62,"canvas",n=6)
        return surface
    for s in SIDES:
        m.tube([(x+10,s*25,z-6),(x+28,s*26,z-4),(x+span-28,s*26,z-6),
                (x+span-7,s*24,z-9)],1.15,"black")
        for i in range(5):
            m.rod((x+19+i*6,s*26.5,z-4),(x+22+i*6,s*26.5,z-4),.68,"canvas",n=6)
    return surface


def _survey_wrap(m):
    """Faded canvas slipcover; stitch paths follow the taper on both faces."""
    cloth = _shell(m,[(-431,-49,29,57),(-426,-49,32,60),(-372,-43,32,57),
                      (-322,-40,29,48),(-312,-40,27,45),(-309,-40,24,42)],
                   "canvas",.74)
    for x,z,width,height in ((-410,-48,33,61),(-341,-41,32,54)):
        _shell(m,[(x+d,z,width+pad,height+pad) for d,pad in
                  ((-10,-2),(-9,1),(9,1),(10,-2))],"glove",.72)
        for s in SIDES:
            m.box((x,s*(width+1),z-4),(23,3,18),"gunmetal",2)
            m.box((x,s*(width+2.5),z-4),(16,2,11),"glove",1)
            m.box((x,s*(width+4),z-4),(20,2,3),"steel",.6)
    for s in SIDES:
        for h in (-.71,.71):
            for start,end in ((-427,-420),(-400,-351),(-331,-314)):
                m.tube([cloth(x,h,s,.35) for x in range(start,end+1,2)],1.35,"glove",n=8)
                for x in range(start,end-3,6):
                    m.rod(cloth(x,h,s,1.45),cloth(x+3,h,s,1.45),.72,"khaki",n=6)
        # Turned canvas hem and the short tail threaded back through each buckle.
        m.tube([cloth(-315,i/20,s,.4) for i in range(-14,15)],1.4,"leather")
        for x,width,z in ((-410,33,-48),(-341,32,-41)):
            m.box((x,s*(width+2),z-24),(17,3,22),"canvas",1.2)
            for dy in (-31,-27):
                m.box((x,s*(width+3.6),z+dy),(14,1,1.2),"khaki",.35)
        m.box((-378,s*32,-44),(37,3,18),"glove",1.5,rot=(0,-5,0))
        m.box((-378,s*33.6,-44),(32,1,14),"khaki",.5,rot=(0,-5,0))
        for i,width in enumerate((2,1,3,1,2,1)):
            m.box((-389+i*4,s*34.2,-45+i*.35),(width,.5,8),"black")


def _moulded_pad(m, surface, start, end, rake, ribs):
    """Closed, bevelled overmould following the stock's curved cross sections."""
    for side in SIDES:
        def point(u, v, lift):
            taper = 1 - .42 * abs(2*u-1)**4
            return surface(start+(end-start)*u+rake*v, v*taper, side, lift)

        # Each ring runs from the buried backing, across the lip and back.
        steps = 24
        rim = [(-.68,-2),(-.68,.25),(-.61,1.5),(-.34,1.75),
               (0,1.8),(.34,1.75),(.61,1.5),(.68,.25),(.68,-2),(0,-2)]
        n = len(rim)
        vertices = [point(i/steps,v,lift) for i in range(steps+1) for v,lift in rim]
        faces = [tuple(range(n)),tuple(range(steps*n,(steps+1)*n))]
        for i in range(steps):
            for j in range(n):
                a,b = i*n+j,i*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        m._surface("neutral_trim",vertices,faces)
        for i in range(1,ribs):
            for sign in SIDES:
                path = [point((i+.58*t)/ribs,sign*(.07+.46*t),1.65)
                        for t in (0,.25,.5,.75,1)]
                m.tube(path,1.18,"rubber",n=6)


def _classic(m, key, split=False):
    if key=="mosin":
        color, back, front, end = "leather", -519, 443, 661
        silhouette = [(-492,-79,27,59),(-415,-72,26,53),(-332,-64,23,43),
                      (-248,-59,20,25),(-216,-56,20,23),(-187,-47,22,28)]
        _nose(m,end,11,"hood")
    elif key=="m700":
        color, back, front, end = "rubber", -478, 302, 596
        silhouette = [(-457,-60,29,61),(-435,-51,29,56),(-371,-44,29,53),
                      (-313,-41,25,42),(-278,-47,21,27),(-234,-62,20,19),
                      (-212,-75,21,24),(-195,-78,25,30),(-179,-57,26,43)]
        _nose(m,end,14,"plain")
    else:
        color, back, front, end = "glove", -452, 244, 491
        silhouette = [(-433,-70,26,55),(-393,-65,29,54),(-334,-61,28,52),
                      (-296,-63,25,47),(-258,-66,21,32),(-220,-62,21,22),
                      (-190,-60,22,27),(-169,-55,24,35)]
        _nose(m,end,15,"plain")
    _spine(m,finish=key)
    _guard(m,False)
    wrist = {"mosin": -2, "m700": -3, "vpo215": -3}[key]
    m.grip_center = silhouette[wrist][:2]
    _heel(m,back,silhouette[0][1]+silhouette[0][3],silhouette[0][1]-silhouette[0][3],49)
    rings = [(back+14,*silhouette[0][1:]),*silhouette,(-146,-36,25,34),
             (-124,-30,26,27),(-71,-29,25,24),(18,-30,24,26),
             (83,-26,25,24),(146,-20,24,23),(front-42,-16,20,19),
             (front-10,-14,19,18),(front,-12,14,13)]
    side = _shell(m,rings,color,.76)
    if key=="mosin":
        # The walnut shader supplies grain at inspection scale on both pieces.
        _shell(m,[(102,5,15,8),(138,9,22,12),(255,8,21,11),(402,6,17,9),
                  (434,5,15,7)],color)
        for x in (157,323,420):
            _shell(m,[(x,-8,24,27),(x+3,-8,26,29),(x+11,-8,26,29),
                      (x+13,-8,24,27)],"gunmetal",.49)
            for s in SIDES:
                _pin(m,x+7,s*26,-9,3,"brass")
        _profile(m,[(-41,-37),(46,-37),(42,-64),(21,-69),(-38,-68)],0,32,"gunmetal",2)
        for s in SIDES:
            m.box((-404,26*s,-72),(50,3,12),"brass",1.4,rot=(0,-6,0))
            m.box((-404,27.6*s,-72),(41,1.2,7),"black",.5,rot=(0,-6,0))
            for x in (-203,-178):
                _pin(m,x,side(x,0,s)[1],side(x,0,s)[2],4,"brass")
        _profile(m,[(94,8),(107,26),(137,27),(149,14)],0,19,"black",1.8)
    elif key=="m700":
        _survey_wrap(m)
        _saddle(m,-436,12,142,"glove")
        _shell(m,[(front-18,-13,20,19),(front+3,-13,19,16),(front+12,-11,14,12)],"black")
        _moulded_pad(m,side,103,272,9,25)
        _moulded_pad(m,side,-230,-183,-6,9)
    else:
        _mottle(m,side,-426,-252,217)
        _mottle(m,side,85,231,749)
        _grain(m,side,-425,-254,813,9,("trim","canvas"))
        _shell(m,[(-249,-64,24,32),(-241,-64,24,31),(-215,-60,23,26),
                  (-207,-59,22,26)], "leather")
        for s in SIDES:
            _pin(m,-240,24*s,-64,4,"brass")
            m.rod((-236,23.8*s,-59),(-214,22.6*s,-55),.85,"khaki",n=8)
        _edging(m,427,18,"gunmetal",14)
    for s in SIDES:
        for x in (-144, 73):
            _pin(m, x, side(x,-.30,s)[1], side(x,-.30,s)[2], 4.3)
    if not split:
        _classic_handle(m, side=1)


def _classic_handle(m, *, side):
    _round(m,[(-201,7),(-196,14),(-187,16),(-151,16)],"black",z=-3)
    m.rod((-152,side*18,-6),(-163,side*42,-27),6,"gunmetal",r2=4)
    m.ell((-166,side*44,-29),(13,10,10),"gunmetal",rot=(0,-28,0))


def _palm(m, color, sweep, depth=158):
    def section(t, a, b):
        return (-143-sweep*t,0,-37-(depth-37)*t,a,b)
    m.grip_center = section(.54,0,0)[0:3:2]
    _skin(m, [section(t,a,b) for t,a,b in ((1,22,16),(.97,26,19),(.89,24,20),
           (.65,23,21),(.43,25,20),(.32,24,19),(.19,24,17),(.08,29,19),(0,31,18))],
          color,True,.70)
    _skin(m,[section(1.04,22,16),section(1.02,26,19),section(.96,26,19)],"black",True)
    for s in SIDES:
        for i in range(10):
            x,_,z,_,_ = section(.34+i*.061,0,0)
            m.box((x,s*20,z),(28,3,2.7),"black",.92,rot=(0,-8,0))
        _pin(m,-143-sweep*.21,17*s,-37-(depth-37)*.21,4)


def _frame(m, key, color):
    """Distinct rear outlines, with true open windows between the castings."""
    if key=="sv98":
        _heel(m,-486,12,-147,52)
        stock, cut = Model(), Model()
        _profile(stock,[(-473,10),(-253,6),(-214,-14),(-141,-12),(-146,-69),
                        (-272,-57),(-340,-108),(-419,-109),(-437,-145),(-462,-145)],
                 0,49,color,5)
        _profile(cut,[(-331,-20),(-246,-20),(-232,-29),(-239,-42),(-281,-44),
                      (-338,-81),(-351,-78),(-351,-46)],0,80,"black",5)
        _cut_shell(m,stock,cut,color,1,key)
        for s in SIDES:
            _profile(m,[(-455,-7),(-370,-9),(-364,-47),(-365,-91),(-432,-90)],
                     s*25,4,"trim",1.9)
            for x in range(-424,-378,8):
                m.box((x,s*27,-49),(3,2.8,45),"glove",1.2,rot=(0,12,0))
            for x,z in ((-437,-20),(-384,-20),(-209,-36)):
                _pin(m,x,s*26,z,5)
            _wear(m,-432,24.6,-100,82,key)
        _saddle(m,-444,29,167,"rubber",((-416,5),(-307,3)))
    elif key=="dvl10":
        _heel(m,-448,13,-120,45)
        _profile(m,[(-439,8),(-414,12),(-397,-61),(-406,-114),(-428,-117)],
                 0,32,"gunmetal",4)
        _round(m,[(-424,14),(-378,17),(-357,12),(-206,12),(-184,17),
                  (-161,17)],"gunmetal",z=-14)
        _saddle(m,-424,12,119,"black",((-392,-9),(-330,-11)))
        _profile(m,[(-428,-87),(-354,-24),(-337,-21),(-412,-104)],0,22,"trim",3)
        for s in SIDES:
            _pin(m,-417,s*16,-70,5.2)
            m.box((-221,12*s,-14),(27,2,5),"khaki",.65)
    elif key=="t5000":
        _heel(m,-510,24,-146,45)
        _profile(m,[(-496,16),(-465,12),(-450,-116),(-466,-142),(-486,-144)],
                 0,35,"gunmetal",3)
        _profile(m,[(-481,3),(-374,1),(-324,-8),(-145,-8),(-160,-33),
                    (-369,-25),(-468,-20)],0,32,"gunmetal",3)
        _profile(m,[(-474,-108),(-313,-93),(-203,-24),(-172,-22),(-302,-112),
                    (-476,-129)],0,22,"gunmetal",3.5)
        for x,z,a,b in [(-454,-13,-378,-110),(-372,-108,-329,-24),(-328,-20,-287,-93)]:
            m.rod((x,0,z),(a,0,b),8,"steel",n=8)
        for s in SIDES:
            for x,z,y in [(-470,-15,18),(-460,-111,18),(-317,-102,11),(-330,-15,16)]:
                _pin(m,x,y*s,z,6)
            _wear(m,-456,11,-116,70,7)
        # Leave air under the pad so the worn metal supports catch light.
        for x in (-442,-367):
            for side in SIDES:
                _pin(m,x,side*16,-9,4)
        _saddle(m,-472,26,132,"rubber",((-442,-2),(-367,-5)))
        for side in SIDES:
            m.box((-193,side*16,-21),(37,9,39),"black",4)
            _pin(m,-193,side*21,-21,11,"gunmetal")
            for x in (-205,-181):
                _pin(m,x,side*21,-35,2.6)
            m.rod((-487,side*17,-105),(-487,side*22,-105),9,"black")
            _pin(m,-487,side*22,-105,6)
    elif key=="axmc":
        _heel(m,-503,22,-148,53)
        _profile(m,[(-486,17),(-393,14),(-323,1),(-186,-6),(-154,-50),
                    (-316,-32),(-357,-39),(-394,-85),(-449,-88),(-455,-143),(-482,-144)],
                 0,46,"glove",4)
        _profile(m,[(-475,-139),(-334,-105),(-264,-28),(-237,-31),
                    (-325,-125),(-472,-155)],0,29,color,3)
        for s in SIDES:
            _profile(m,[(-467,10),(-381,4),(-361,-27),(-401,-72),(-466,-69)],
                     s*23,7,color,2)
            _profile(m,[(-458,-13),(-406,-15),(-385,-28),(-406,-60),(-458,-60)],
                     s*27,4,"rubber",1.7)
            for j in range(2):
                x = -443+j*33
                _pin(m,x,s*29,-36,13,"gunmetal")
                _stud(m,x,s*32,-36,5)
            _profile(m,[(-251,-5),(-201,-8),(-188,-40),(-236,-32)],
                     s*23,8,color,2)
            _pin(m,-219,s*27,-20,9)
            m.rod((-460,s*14,-143),(-343,s*14,-115),2.6,"gunmetal",n=12)
            for i in range(3):
                m.box((-479+i*6,s*23,-52),(3,3,107),"black",1)
            for x,z,y in ((-457,-3,26),(-378,-22,26),(-342,-111,15)):
                _pin(m,x,y*s,z,5)
        _saddle(m,-461,24,141,"leather",((-430,10),(-346,0)))
    else:  # ak50
        _heel(m,-571,31,-163,58)
        _profile(m,[(-558,29),(-390,31),(-331,6),(-146,8),(-158,-39),(-270,-47),
                    (-353,-55),(-403,-96),(-498,-113),(-511,-160),(-544,-156)],
                 0,55,color,6)
        _profile(m,[(-522,-156),(-370,-112),(-285,-38),(-240,-42),
                    (-350,-133),(-523,-164)],0,37,"gunmetal",3)
        for s in SIDES:
            _profile(m,[(-535,14),(-413,11),(-352,-32),(-411,-81),(-512,-93)],
                     s*27,7,"rubber",2.5)
            _profile(m,[(-519,-9),(-430,-6),(-391,-34),(-421,-72),(-507,-78)],
                     s*31,4,"gunmetal",1.8)
            _profile(m,[(-507,-16),(-435,-14),(-403,-35),(-426,-63),(-498,-68)],
                     s*33,3,"black",1.2)
            for j in range(4):
                m.box((-485+j*17,s*35,-39),(6,3,39),"rubber",1.4,rot=(0,26,0))
            _pin(m,-509,s*32,-104,11)
            m.rod((-496,s*18,-150),(-371,s*18,-120),3,"black",n=12)
            for i in range(3):
                _pin(m,-294+i*32,s*27,-18,4.3)
            _pin(m,-521,s*30,0,7)
            _pin(m,-378,s*30,-32,7)
        _saddle(m,-524,42,137,"glove")


def _pierced_jacket(m, key, end, color, sections):
    """A single sculpted skin with dark, recessed backing instead of raised slot decals."""
    heavy = key == "ak50"
    shell, cuts = Model(), Model()
    _shell(shell,sections,color,.38)
    count = 6 if heavy else 8 if key=="t5000" else 9
    for i in range(count):
        x = 123+i*(end-177)/(count-1)
        if heavy:
            for z in (-24,9):
                outline = [(x+side*(17+6*cos(j*tau/16)),z+side*6*sin(j*tau/16))
                           for side in SIDES for j in range(-4,5)]
                _profile(cuts,outline,0,98,"black")
        elif key=="t5000":
            # Slanted, round-ended recesses over a dark interior lining.
            for z in (-17,3):
                outline = [(x+side*(7+5*cos(j*tau/16))+dz*.38, z+dz)
                           for side in SIDES for j in range(-4,5)
                           for dz in (side*5*sin(j*tau/16),)]
                _profile(cuts,outline,0,80,"black")
        else:
            for z in (-17,3):
                outline = [(x+side*(5+5*cos(i*tau/16)), z+side*5*sin(i*tau/16))
                           for side in SIDES for i in range(-4,5)]
                _profile(cuts,outline,0,80,"black")
    _cut_shell(m,shell,cuts,color,count*2,key)
    width = 36 if heavy else 28
    m.box(((end+70)/2,0,-7),(end-109,2*width-20,56 if heavy else 37),"black",4)
    for side in SIDES:
        if heavy:
            for z in (-36,-12,-4,21):
                m.rod((100,side*35,z),(end-29,side*33,z),2.3,"steel",n=10)
        for x in (92,end-23):
            m.box((x,side*(width-3),-7),(15,9,57 if heavy else 42),"gunmetal",2)
            for z in (6,-20):
                _pin(m,x,side*(width+2),z,4)
        for z in ((22,-38) if heavy else (12,-27)):
            m.rod((101,side*(width-1),z),(end-34,side*(width-3),z),
                  2.3,"gunmetal" if heavy else "canvas",n=12)
    _wear(m,123,width,-38 if heavy else -27,end-185,key)


def _jacket(m, key, end, color):
    """Faceted long shell with contrasting pressed flutes and rubbed seams."""
    deep = key=="ak50"
    b = 36 if deep else 28
    h = 43 if deep else 31
    sections = [(70,-9,b-5,h-6),(98,-8,b,h),(127,-8,b,h+1),
                (end-44,-8,b-2,h),(end-16,-7,b-2,h),(end,-5,b-6,h-7)]
    pierced = key in ("axmc","ak50","t5000")
    if pierced:
        _pierced_jacket(m,key,end,"steel" if deep else color,sections)
    else:
        _shell(m,sections,"gunmetal",.38)
    if not pierced:
        _survey_panels(m,end,color,b)
        _wear(m,130,b+3.4,-28,end-205,key)
    if key!="sv98":
        m.box(((end+97)/2,0,h-6),(end-109,29,9),"black",1.8)
        for x in range(106,end-13,12):
            m.box((x,0,h),(7,28,5),"gunmetal",.85)
    if deep:
        _shell(m,[(110,-44,22,8),(155,-49,31,13),(end-28,-46,29,11),
                  (end-6,-41,22,8)],"steel",.42)
        _round(m,[(end-12,13),(end+9,16),(end+18,13),(end+114,12),
                  (end+119,15),(end+137,15)],"gunmetal",z=29)
        _profile(m,[(end+112,39),(end+138,43),(end+164,16),
                    (end+164,-20),(end+128,-22)],0,42,"black",3)
        for s in SIDES:
            for j in range(5):
                u = end+26+17*j
                m.rod((u,s*11,29),(u,s*13,29),3.5,"black",n=12)
            _pin(m,end+137,s*21,7,5)


def _survey_panels(m,end,color,b):
    """Single row of recessed slots, with the inner casting visible through them."""
    for s in SIDES:
        shell, cuts = Model(), Model()
        _profile(shell,[(77,6),(end-15,4),(end-49,-51),(192,-54),(166,-67),
                        (85,-61)],s*(b-5),17,color,3)
        for i in range(7):
            x = 119+33*i
            outline = [(x+d*(6+6*cos(j*tau/16)),-16+d*6*sin(j*tau/16))
                       for d in SIDES for j in range(-4,5)]
            _profile(cuts,outline,0,80,"black")
        _cut_shell(m,shell,cuts,color,7,"sv98")
        m.box((217,s*28,-16),(236,2,16),"black",.7)
        for x in (105,208,end-66):
            _pin(m,x,(b+3)*s,-39,4)


def _modern_handle(m, *, side):
    m.rod((-125,side*20,-3),(-127,side*41,-29),6,"black",r2=4)
    m.ell((-128,side*43,-31),(10,10,15),"gunmetal",rot=(-23*side,0,0))


def _modern(m, key, split=False):
    color, end, radius, style, span, drop, rake = {
        "sv98": ("meg",624,16,"plain",366,79,23),
        "dvl10": ("trim",564,16,"drum",0,59,14),
        "t5000": ("gunmetal",659,16,"flake",397,89,22),
        "axmc": ("khaki",688,17,"flake",408,102,26),
        "ak50": ("glove",779,22,"heavy",472,156,46),
    }[key]
    _nose(m,end,radius,style)
    _frame(m,key,color)
    _spine(m,{"dvl10":3,"sv98":7,"t5000":9,"axmc":12,"ak50":21}[key],True,
           finish=key if key in MODERN_ACTION else None)
    _profile(m,[(-185,-11),(-124,-27),(86,-25),(137,-18),(119,-54),
                (60,-62),(-19,-65),(-41,-52),(-144,-56),(-184,-46)],
             0,50,color,3.6)
    _palm(m,"rubber" if key!="ak50" else "glove",rake,183 if key=="ak50" else 158)
    if key=="ak50":
        _heavy_insert(m.magazine)
    else:
        _insert(m,drop,4,"gunmetal" if key=="dvl10" else "black")
    _guard(m,True)
    for s in SIDES:
        for x,z in ((-162,-32),(-122,-44),(-21,-42),(72,-43)):
            _stud(m,x,s*25,z,4.3)
        if key in MODERN_ACTION:
            continue
        m.box((20,s*25,-46),(36,2,16),"black",.9)
        for i in range(5):
            m.box((8+i*6,s*26,-46),(3,1,8 if i else 11),"canvas",.4)
    _wear(m,-137,25,-45,94,key)
    if key=="dvl10":
        _shell(m,[(80,-13,22,18),(115,-9,24,24),(244,-10,21,23),
                  (260,-7,18,18)],color,.5)
        for i in range(3):
            _edging(m,267+i*10,21-i*.6,"black")
        for s in SIDES:
            for i in range(6):
                m.box((121+i*22,s*(23.9-i*.52),-7),(7,3,24),"black",1.2,rot=(0,24,0))
    else:
        _jacket(m,key,span,color)
    if key=="ak50":
        _profile(m,[(-175,-6),(-140,23),(-127,37),(73,39),(110,18),(81,-5)],
                 0,64,"gunmetal",5)
        for s in SIDES:
            _profile(m,[(-139,4),(-118,28),(31,28),(58,5)],s*32,4,"black",1.6)
            for i in range(4):
                m.box((-87+i*13,s*34,15),(7,2,15),"glove",.6,rot=(0,-23,0))
            _pin(m,-112,s*34,15,5)
            _pin(m,40,s*34,12,5)
        _wear(m,-106,34,9,119,900)
    elif key in MODERN_ACTION and not split:
        _modern_handle(m, side=1)


def _field_trim(m, warm, end):
    """Exterior only: tarnished folded bands and contrasting cast trim."""
    start = end - (108 if warm else 82)
    radius = 15 if warm else 18
    _round(m, [(start, radius-2),(start+4,radius),(end-55,radius),
               (end-51,radius-1)],"gunmetal")
    _edging(m,start+6,radius+1,"black",4)
    _edging(m,end-56,radius+1,"steel",3)
    for s in SIDES:
        for i in range(3):
            x = start+14+i*(12 if warm else 5)
            m.box((x,s*radius,0),(8 if warm else 3,1.3,9),"black",.55,rot=(0,-18,0))
        # Inset seam with a folded lip and worn corners on the lower casting.
        _profile(m,[(-119,-42),(-110,-51),(-54,-51),(-48,-43)],
                 s*22,2,"black",.8)
        m.box((-83,s*23,-44),(60,1.2,2.4),"steel",.5)
        for x in (-116,-50):
            _pin(m,x,22*s,-46,2.6)
    if warm:
        for s in SIDES:
            for x in (-437,-374):
                m.box((x,s*26,10),(13,3,27),"leather",1.3)
                _pin(m,x,s*27,5,3.5,"brass")
            for i in range(8):
                x = -428+6*i
                m.rod((x,s*26,18),(x+3.5,s*26,18),.7,"khaki",n=6)
    else:
        for x in (-345,-257):
            m.rod((x,0,-10),(x+14,0,-10),16,"black",n=24)
            m.rod((x+3,0,-10),(x+5,0,-10),16.4,"steel",n=24)
        for s in SIDES:
            m.box((-324,s*26,16),(83,3,12),"black",1.3)
            for i in range(9):
                m.box((-357+8*i,s*27.6,16),(4,1.8,10),"neutral_trim",.7,rot=(0,14,0))


def _pair(m, key):
    warm = key=="svd"
    end = 684 if warm else 552
    _nose(m,end,12 if warm else 14,"hood")
    _field_trim(m,warm,end)
    _spine(m,0 if warm else 11,not warm)
    _guard(m,True)
    _profile(m,[(-214,2),(-164,-11),(76,-16),(113,-26),(86,-61),
                (-26,-58),(-51,-52),(-139,-58),(-206,-38)],0,44,"gunmetal",3)
    _insert(m,111 if warm else 98,21,"gunmetal" if warm else "black")
    _palm(m,"leather" if warm else "rubber",45 if warm else 29)
    if warm:
        _heel(m,-523,6,-147,45)
        _shell(m,[(-511,-61,23,61),(-486,-56,26,63),(-449,-38,24,46),
                         (-414,-21,22,27),(-320,-16,20,21),(-266,-14,20,20),
                         (-214,-22,23,26),(-169,-27,22,20)],"leather")
        _profile(m,[(-510,-75),(-463,-74),(-427,-107),(-229,-139),(-185,-68),
                    (-145,-62),(-183,-158),(-218,-169),(-471,-142),(-499,-144)],
                 0,35,"leather",4)
        pad = _saddle(m,-465,14,121,"glove")
        for s in SIDES:
            # Rolled edge between the two leather straps.
            m.tube([pad(x,.55,s,.25) for x in range(-431,-380,5)],1.25,"leather",n=7)
            m.tube([(-471,s*17.7,-123),(-344,s*17.7,-139),(-224,s*17.7,-153)],
                   1.4,"clippers")
            _pin(m,-470,23*s,-53,5,"brass")
            _pin(m,-228,17.6*s,-154,4,"brass")
        _profile(m,[(66,11),(94,31),(137,31),(153,15)],0,21,"black",2.4)
        fore = _shell(m,[(88,-11,23,23),(118,-8,27,30),(163,-7,26,30),
                         (311,-5,24,27),(344,-5,23,27),(366,-5,20,22)],"leather",.56)
        for s in SIDES:
            for i in range(7):
                x = 150+i*28
                m.box(fore(x,.24,s),(20,4,9),"black",1.8,rot=(0,9,0))
                m.box(fore(x,.14,s,2),(14,1,1.5),"clippers",.4,rot=(0,9,0))
    else:
        _heel(m,-428,18,-124,41)
        _profile(m,[(-416,11),(-385,12),(-369,-89),(-387,-121),(-410,-120)],
                 0,32,"black",3)
        m.rod((-404,0,-11),(-190,0,-7),14,"gunmetal")
        m.rod((-396,0,-102),(-183,0,-21),12,"gunmetal")
        cloth_wrap(m,(-350,-84.5),(-282,-58.65),12,
                   ("canvas","trim","canvas","khaki","canvas","trim"))
        m.rod((-390,0,-100),(-387,0,-13),8,"steel")
        _saddle(m,-410,16,143,"neutral_trim")
        _profile(m,[(-224,7),(-177,8),(-159,-47),(-210,-54),(-231,-28)],
                 0,48,"bntg",4)
        for s in SIDES:
            for x,z,y in ((-400,-18,16),(-392,-94,16),(-206,-14,24),(-194,-37,24)):
                _stud(m,x,s*y,z,6)
        _shell(m,[(95,-6,23,23),(123,-4,29,30),(236,-4,27,27),
                  (295,-2,23,24),(309,-2,18,20)],"neutral_trim",.42)
        for s in SIDES:
            for i in range(10):
                x = 127+i*16
                m.box((x,s*(28.6-4*(i/9)**2),-4),(9,3,37),"black",1.3,rot=(0,-12,0))
            m.box((201,s*29,-3),(103,3,11),"gunmetal",1.2)
            m.box((201,s*30.5,-3),(54,1,5),"black",.4)
            for i in range(6):
                m.box((180+i*8,s*31,-3),(4,1.2,3),"steel",.5)
            _pin(m,164,s*29.6,-3,3)
            _pin(m,238,s*29.6,-3,3)
    edge = 354 if warm else 296
    _shell(m,[(edge,-4,23,25),(edge+3,-4,26,28),(edge+12,-4,26,28),
              (edge+15,-4,21,24)],"black",.48)
    _round(m,[(edge+9,8),(edge+105,8),(edge+121,5)],"gunmetal",z=14)
    _edging(m,edge+91,21,"gunmetal",16)
    for s in SIDES:
        _pin(m,edge+8,26*s,-6,4)
        _pin(m,-143,s*22,-42,5)
        _pin(m,63,s*22,-40,4)
    _wear(m,-109,22,-33,137,102)


def export_modern_views():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for key, origin in MODERN_ACTION.items():
        body = Assembly()
        _modern(body,key,split=True)
        xs = [v.co.x for v in body.bm.verts]
        if abs((-125-(min(xs)+max(xs))*.5)/10-origin) > .01:
            raise ValueError("Stale action origin: "+key)
        _export(body.finish(), "SM_LD_Study_"+key+"_Body")
    handle = Model()
    # The moving view component mirrors its local Y at runtime.
    _modern_handle(handle, side=-1)
    handle.rod((-125,0,-3),(-125,-21,-3),6,"black")
    _round(handle,[(-131,9),(-128,12),(-76,12),(-73,9)],"gunmetal",z=-3)
    for vertex in handle.bm.verts:
        vertex.co.x += 125
        vertex.co *= .001
    _export(handle, "SM_LD_Study_ModernHandle")


def export_classic_views():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for key, origin in CLASSIC_ACTION.items():
        body = Assembly()
        _classic(body,key,split=True)
        xs = [v.co.x for v in body.bm.verts]
        if abs((-152-(min(xs)+max(xs))*.5)/10-origin) > .01:
            raise ValueError("Stale action origin: "+key)
        _export(body.finish(), "SM_LD_Study_"+key+"_Body")
    handle = Model()
    _classic_handle(handle, side=-1)
    # Continue the sealed prop inside the body throughout its animated pull.
    _round(handle,[(-156,12),(-149,13),(-105,13),(-102,11)],"gunmetal",z=-3)
    for vertex in handle.bm.verts:
        vertex.co.x += 152
        vertex.co *= .001
    _export(handle, "SM_LD_Study_ClassicHandle")


def build(key):
    if key not in STUDIES:
        raise ValueError(key)
    m = Assembly()
    if key in ("mosin","m700","vpo215"):
        _classic(m,key)
    elif key in ("svd","svds"):
        _pair(m,key)
    else:
        _modern(m,key)
    # Centre the profile horizontally and retain the common top-line datum.
    xs = [v.co.x for v in m.bm.verts]
    x, z = m.grip_center
    grip = (round((x-(min(xs)+max(xs))*.5)/10, 2), round(z/10, 2))
    if LONG_GRIPS.get(key) != grip:
        raise ValueError(f"Update LONG_GRIPS for {key} to {grip}")
    return m.finish()


def _export(mesh, name):
    # FBX's triangulation option copies the data to a temporary ".001" mesh.
    # Triangulate the finished UV mesh here so both FBX IDs keep the study name.
    obj = mesh.to_object(name)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    OUT.mkdir(exist_ok=True, parents=True)
    path = OUT/(name+".fbx")
    result = bpy.ops.export_scene.fbx(
        filepath=str(path), use_selection=True, object_types={"MESH"},
        axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
        bake_anim=False, mesh_smooth_type="FACE", use_triangles=False)
    if "FINISHED" not in result:
        raise RuntimeError(f"FBX export failed: {name}")
    raw = path.read_bytes()
    for block in (b"Geometry", b"Model"):
        if name.encode("ascii")+b"\x00\x01"+block not in raw:
            raise ValueError(f"Unexpected {block!r} name in {path.name}")
    size = " x ".join(f"{n:.4f}" for n in obj.dimensions)
    print(name, size, "m", len(obj.data.polygons), "triangles", len(raw), "bytes", list(mesh.slots))


def main():
    finishes = ROOT / "Content/Expedition/Models"
    for key in STUDIES:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mesh = build(key)
        for slot in mesh.slots:
            if not (finishes/f"M_Field_{slot}.uasset").is_file():
                raise ValueError(f"{key}: missing finish {slot}")
        for part, name in mesh.parts(key):
            _export(part,"SM_LD_Study_"+name)


if __name__ == "__main__":
    main()

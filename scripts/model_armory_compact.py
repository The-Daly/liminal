"""Four original compact display silhouettes. Static exterior art only.

Run py -3.13 -B scripts/model_armory_compact.py. The profiles use sketch
coordinates. Exported objects share the DisplayCarbine +X / +Z convention.
"""
from math import cos, sin, tau
from random import Random

from armory_catalog import COMPACT_GRIPS
from armory_parts import Assembly
from expedition_mesh import Model, OUT, ROOT, Vector, bmesh, bpy
from model_display_carbine import _cut_shell, _profile, _round, _skin, _stud
from mathutils.bvhtree import BVHTree


SIDES = (-1, 1)


def _ease(points, steps=4):
    """Round the silhouette and its changing cross section together."""
    knots = [points[0], *points, points[-1]]
    for i in range(1,len(knots)-2):
        for j in range(steps):
            t = j/steps
            yield tuple(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
                        for a,b,c,d in zip(*knots[i-1:i+3]))
    yield points[-1]


def _sculpt(m, path, color, power=.61, steps=3):
    _skin(m,[(x,0,z,w,h) for x,z,w,h in _ease(path,steps)],color,power=power,n=28)


def _sweep(m, path, color, power=.62, steps=4, n=20):
    """Closed, tapered ribbon on a curved centreline in the picture plane."""
    curve = list(_ease(path,steps))
    points,faces = [],[]
    for i,(x,z,depth,r) in enumerate(curve):
        a,b = curve[max(i-1,0)],curve[min(i+1,len(curve)-1)]
        normal = Vector((a[1]-b[1],0,b[0]-a[0])).normalized()
        start = len(points)
        for k in range(n):
            u,v = cos(k*tau/n),sin(k*tau/n)
            u = depth*abs(u)**power*(1 if u>=0 else -1)
            v = r*abs(v)**power*(1 if v>=0 else -1)
            points.append((x+normal.x*v,u,z+normal.z*v))
            if i:
                p,q = start+k,start+(k+1)%n
                faces.append((p-n,q-n,q,p))
    faces.extend((tuple(reversed(range(n))),tuple(range(start,start+n))))
    m._surface(color,points,faces)


def _panels(m, path, y, depth, color, roll=1.3):
    for sign in SIDES:
        _profile(m,path,y*sign,depth,color,roll)


def _studs(m, coords):
    for x,y,z,r in coords:
        for sign in SIDES:
            _stud(m,x,y*sign,z,r)


def _pad(m, x, z, height, depth, drift, finish):
    _sweep(m,[(x,z,depth-4,5),(x-1,z-7,depth,10),
              (x+drift*.35,z-height*.5,depth+1,11),
              (x+drift,z-height+9,depth,10),(x+drift+3,z-height,depth-4,6)],
           finish,.46,3)
    for i in range(12):
        t = .08+i*.074
        u = x+drift*(.45*t+.55*t*t)
        for side in SIDES:
            m.box((u-3,side*(depth-.1),z-t*height),(11,3,3),
                  "gunmetal" if i%5==0 else "black",1,rot=(0,12,0))


def _lower(m, path, color, trim, ribs):
    m = m.magazine
    # Solid, fluted silhouette; all the raised channels drape along the bend.
    _sweep(m,path,color,.32,n=24)
    x,z,w,r = path[-1]
    a,b = path[-2][:2]
    tilt = (x-a)/(b-z)
    _sweep(m,[(x-tilt*t,z+t,w+offset,r+offset) for t,offset in
              ((12,0),(9,2),(2,2),(-1,.4))],trim,.31,n=24)
    curve = list(_ease(path,6))
    for side in SIDES:
        for i in range(ribs):
            s = 1.22*(i/(ribs-1)-.5)
            points = [(u+s*radius,side*(width-.8),v)
                      for u,v,width,radius in curve[4:-2]]
            m.tube(points,2.2,"black",n=8)
        tangent = Vector((1,0,tilt)).normalized()
        origin = Vector((x-tilt*6,side*(w+1.6),z+6))
        m.tube([origin+tangent*(r*t) for t in (-.52,.52)],1.05,"steel",n=8)


def _ridge(m,left,right,z,finish,interval=11):
    _profile(m,[(left,z-7),(left+8,z+3),(right-4,z+3),(right,z-7)],
             0,22,finish,1.5)
    for p in range(left+11,right-5,interval):
        m.box((p,0,z+4.5),(interval*.62,26,6.5),"gunmetal",1.2)


def _nose(m, start, end, thickness, cap, color):
    """Sculpted solid end face with painted nested discs."""
    r = thickness
    _round(m,[(start,r+3),(start+12,r+3),(start+21,r),(end-cap+4,r)],"gunmetal")
    c = end-cap
    _round(m,[(c,r+1),(c+4,r+6),(c+9,r+7),(end-8,r+7),(end-3,r+5),
              (end-1,r+2)],color,n=36)
    _round(m,[(c+6,r+7.1),(c+8,r+7.4),(c+11,r+7.1)],"steel")
    _round(m,[(end-2,r+3),(end-.6,r+2)],"gunmetal")
    _round(m,[(end-.7,r),(end,r)],"black")
    for i in range(10):
        a = i*tau/10
        m.box(((end+c)/2+2,(r+6.5)*cos(a),(r+6.5)*sin(a)),
              (cap-24,2.9,4.5),"rubber",1.1,rot=(i*36,0,0))


def _palm(m, x, z, lean, color):
    m.grip_center = (x+lean*.45, z-62)
    _sweep(m,[(x-5,z+8,19,34),(x,z-12,19,29),(x+4,z-31,16,23),
              (x+lean*.45,z-62,20,24),(x+lean,z-105,19,25),
              (x+lean-2,z-116,17,24)],color,.64)
    _sweep(m,[(x+lean,z-111,19,26),(x+lean-2,z-118,19,26),
              (x+lean-3,z-121,15,22)],"black",.48)
    for side in SIDES:
        for i,(u,v,w,r) in enumerate(list(_ease([(x+4,z-31,16,23),
                (x+lean*.45,z-62,20,24),(x+lean,z-105,19,25)],6))):
            m.box((u,side*w,v),(r*1.17,2.3,2.9),"glove" if i%3 else "rubber",
                  .88,rot=(0,-12,0))
        _stud(m,x+lean,side*19,z-108,3)


def _seal(m,x,y,z,accent):
    for side in SIDES:
        m.box((x,side*y,z),(44,2,16),"rubber",.96)
        m.box((x-12,side*(y+1),z),(12,1,11),accent,.42)
        for i,w in enumerate((17,21,12)):
            m.box((x-2+w/2,side*(y+1),z+4-4*i),(w,1,1.9),"reflect")


def _vented_casting(m, path, finish, power, centers, slope):
    """Cut capsule reveals through the isolated casting before adding its liner."""
    shell, cuts = Model(), Model()
    _sculpt(shell,path,finish,power)
    for x in centers:
        outline = []
        for sign in (1,-1):
            for i in range(9):
                angle = tau*(i-4)/16
                dx = sign*(4.8+3.8*cos(angle))
                outline.append((x+dx,7+sign*3.8*sin(angle)+slope*dx))
        _profile(cuts,outline,0,80,"black")
    _cut_shell(m,shell,cuts,finish,len(centers),"compact")
    m.box(((centers[0]+centers[-1])/2,0,7),(centers[-1]-centers[0]+22,21,20),"black",2)
    for side in SIDES:
        m.rod((centers[0]-9,side*10.5,5),(centers[-1]+9,side*10.5,5),1,"gunmetal",n=8)


def _open_sight(m, x, base, front):
    # A visible channel between the ears replaces the old solid silhouette.
    m.box((x,0,(base+45)/2),(26,23,45-base),"gunmetal",1.8)
    for side in SIDES:
        _profile(m,[(x-12,42),(x-7,56),(x+2,56),(x+11,42)],
                 side*(7 if front else 10),3.5,"rubber",.8)
        m.box((x-6,side*(7 if front else 10),51),(1.5,1.9,3),"steel",.45)
    if front:
        m.box((x,0,49),(4,2.8,10),"black",.6)
        m.box((x-2,0,53),(1,2.3,2),"neutral",.35)
    _studs(m,[(x,11.5,41,3.5)])


def mdr(m):
    """Breakwater: overlapping slate shells and a swept, scalloped chin."""
    _pad(m,-330,24,131,24,19,"rubber")
    _vented_casting(m,[(-325,-34,21,51),(-299,-36,27,60),(-258,-33,28,56),
               (-185,-22,27,35),(-143,-19,27,37),(-79,-10,27,41),(28,-12,26,42),
               (107,-10,25,38),(169,-7,24,33),(214,-3,19,23)],
               "neutral_trim",.4,range(101,202,23),.76)
    _sculpt(m,[(-324,12,20,11),(-301,20,26,18),(-223,20,28,20),
               (-200,14,25,14),(-178,9,20,6)],"rubber",.56)
    _profile(m,[(-257,-27),(-170,-11),(-39,-31),(-30,-63),
                (-58,-88),(-155,-83),(-184,-61),(-240,-63)],0,45,"gunmetal",4)
    _panels(m,[(-311,9),(-172,10),(-206,-21),(-247,-48),(-302,-77)],
            26,5,"gunmetal",2)
    _panels(m,[(-215,-20),(-160,12),(-22,19),(38,-21),(-62,-43),(-180,-37)],
            26,5,"neutral_trim",2)
    _panels(m,[(-200,-21),(-159,10),(-73,10),(-83,-8),(-140,-10),(-160,-23)],
            28,3,"black")
    _panels(m,[(-177,-17),(-155,6),(-102,6),(-113,-3),(-148,-3),(-159,-17)],
            29.5,1.8,"gunmetal",.66)
    _panels(m,[(-41,14),(-26,24),(61,17),(94,-4),(72,-24),(23,-27)],
            25.5,5,"gunmetal",2)
    _panels(m,[(-129,-47),(-41,-42),(-50,-75),(-149,-76)],
            22,5,"neutral_trim",2)
    _panels(m,[(28,-31),(64,-29),(42,-40),(-6,-45)],
            24,3,"gunmetal",1)
    _seal(m,-88,25,-60,"patch")
    _studs(m,[(-287,28,-22,5),(-247,28,-12,3),(-151,28,-29,4),
              (-47,28,-8,5),(30,28,-12,4),(130,25,-21,3.5)])
    for side in SIDES:
        for i in range(8):
            m.box((-294+i*7,side*28.5,-41+i*3),(3,1.7,15),"rubber",.72,rot=(0,27,0))
        m.box((-102,side*28.6,-22),(55,2,9),"black",.9)
        for i in range(8):
            m.box((-124+i*6,side*29.6,-22),(3,1.6,7),"gunmetal",.6,rot=(0,16,0))
        m.box((27,side*28,0),(58,2,8),"black",.9)
        m.box((22,side*29,0),(40,2,4),"steel",.85)
    _panels(m,[(101,-9),(185,-8),(174,-23),(115,-26)],24,4,"rubber")
    _studs(m,[(112,26,-16,3),(170,26,-15,3)])
    _sweep(m,[(99,-15,16,9),(120,-32,21,13),(152,-39,22,13),
              (190,-33,21,13),(211,-19,16,9)],"rubber",.54)
    for i in range(6):
        m.box((133+10*i,0,-48),(5,32,7),"glove",1.8)
    _lower(m,[(-108,-64,17,36),(-104,-109,18,35),(-93,-163,18,35),
              (-78,-202,18,34)],"gunmetal","rubber",4)
    _palm(m,8,-47,-22,"rubber")
    _sweep(m,[(21,-64,10,5),(37,-86,10,5),(75,-91,9,5),
              (93,-79,9,5),(102,-33,10,8)],"neutral_trim")
    _profile(m,[(45,-41),(58,-45),(52,-68),(62,-80),(50,-76),(42,-63)],0,10,"black",2)
    _profile(m,[(-149,12),(-146,32),(-71,33),(-45,19)],0,24,"gunmetal",2)
    _ridge(m,-147,64,33,"gunmetal")
    _ridge(m,68,177,30,"gunmetal")
    _open_sight(m,-121,34,False)
    _open_sight(m,157,31,True)
    _nose(m,204,314,12,46,"black")


def _fen_magazine(m):
    path = [(-169,-53,16,31),(-160,-110,18,34),(-145,-163,18,34),
            (-117,-219,18,33)]
    _lower(m,path,"canvas","glove",4)
    # Cross ribs follow the local lean instead of cutting across the curved edges.
    curve = list(_ease(path,8))
    for i in range(4,22,3):
        x,z,width,radius = curve[i]
        dx = curve[i+1][0]-curve[i-1][0]
        dz = curve[i-1][1]-curve[i+1][1]
        for side in SIDES:
            m.magazine.tube([(x+t*radius,side*(width-.4),z+t*radius*dx/dz)
                             for t in (-.84,.84)],1.55,"glove",n=8)


def aug_a3(m):
    """Fen: an organic olive sweep with one deep, uninterrupted opening."""
    _pad(m,-365,20,128,21,28,"glove")
    _sculpt(m,[(-356,-36,17,46),(-327,-36,25,54),(-283,-30,27,49),
               (-220,-20,26,40),(-148,-12,25,34),(-63,-18,27,42),
               (21,-19,25,43),(101,-13,23,36),(149,-6,20,26),
               (176,-3,17,19),(187,-1,14,12)],"meg",.38)
    _sculpt(m,[(-350,9,18,10),(-316,17,24,12),(-230,19,26,11),
               (-186,19,23,11),(-153,16,20,6)],"trim",.41)
    _sweep(m,[(-342,-68,19,24),(-314,-85,19,17),(-267,-80,21,18),
              (-207,-61,21,21),(-144,-56,20,22),(-94,-38,16,16)],"meg",.7)
    _panels(m,[(-321,-5),(-282,4),(-225,6),(-231,-8),(-295,-39),(-320,-36)],
            26,6,"trim",1.6)
    _studs(m,[(-302,29,-21,5.1),(-185,26,-8,4.5),(-38,27,-18,5),(96,23,-17,4)])
    _panels(m,[(-219,8),(-214,13),(-147,13),(-142,7),(-142,-5),(-219,-5)],
            26,4,"black")
    _panels(m,[(-215,8),(-212,10),(-151,10),(-149,7),(-149,-2),(-215,-2)],
            28,1.6,"gunmetal",.55)
    _panels(m,[(-105,-11),(-98,0),(-59,0),(-52,-8),(-57,-22),(-99,-22)],
            26.5,4,"glove")
    _panels(m,[(-99,-11),(-95,-4),(-63,-4),(-59,-9),(-62,-18),(-96,-18)],
            29,2,"gunmetal",.8)
    skin = BVHTree.FromBMesh(m.bm)
    for side in SIDES:
        for i in range(5):
            m.box((-290+i*9,side*29,-20+i*3),(4,2.4,12),"glove",1,rot=(0,27,0))
        seam = [(-161,-13),(-139,-22),(-100,-36),(-59,-39),
                (-20,-34),(10,-30),(69,-22),(103,-15)]
        m.tube([skin.ray_cast((x,side*80,z),(0,-side,0))[0]
                for x,z in _ease(seam)],1.35,"trim")
        for i in range(4):
            m.ell((110+9*i,side*(22-i*.46),-5),(2.6,2,7),"glove",
                  rot=(0,-22,0),n=12)
        for i in range(6):
            m.box((-92+i*5,side*30,-11),(2,1.6,10),"black",.45)
        m.tube([(-317,side*25,12),(-266,side*26,14),(-225,side*26,14)],
               1.1,"glove",n=8)
        for i in range(3):
            m.box((15+i*7,side*25,-20),(3.4,2.3,17),"khaki",.85,rot=(0,24,0))
    _fen_magazine(m)
    _palm(m,-20,-54,-27,"meg")
    _sweep(m,[(-46,-162,15,12),(-10,-158,14,10),(36,-138,12,9),
              (66,-99,12,9),(78,-54,13,11),(97,-27,15,14)],"meg",.78,6)
    _sweep(m,[(19,-53,6,8),(17,-67,6,6),(23,-81,6,5),(32,-86,5,3)],"black")
    _sweep(m,[(121,-29,18,14),(133,-48,19,19),(147,-87,17,17),
              (164,-125,17,18),(170,-130,14,14)],"glove",.77)
    _panels(m,[(100,-25),(130,-20),(153,-31),(152,-44),(141,-55),
               (121,-54),(111,-44)],18,5,"gunmetal",2)
    _studs(m,[(131,21,-38,6)])
    for side in SIDES:
        m.box((131,side*22,-38),(7,1.8,1.6),"black",.45,rot=(0,-28,0))
        m.tube([(118,side*20,-30),(127,side*20,-26),(143,side*20,-32)],
               .9,"steel",n=8)
    for i in range(6):
        m.rod((134+i*5.3,0,-55-i*12),(136+i*5.3,0,-59-i*12),18.5,"rubber",n=18)
    _sculpt(m,[(-115,12,16,8),(-60,23,22,20),(20,28,20,22),
               (115,24,19,17),(187,4,16,16),(212,0,15,15)],"gunmetal",.58)
    _profile(m,[(-66,23),(-38,61),(67,64),(117,27)],0,23,"rubber",4)
    _ridge(m,-51,88,64,"gunmetal",13)
    _seal(m,17,12,52,"khaki")
    for side in SIDES:
        for i in range(7):
            m.ell((-30+i*15,side*20,26),(4.5,2.5,9),"black",rot=(0,17,0),n=12)
    _nose(m,204,387,10,52,"gunmetal")
    for x in (224,238,297):
        _round(m,[(x,10),(x+2,13),(x+9,13),(x+10,10)],"rubber")


def qbz191(m):
    """Lintel: a long charcoal ribbon broken once by pale enamel."""
    _pad(m,-421,17,137,21,18,"black")
    # Separate the cheek cap from the stamped side faces so the ribs stay exposed.
    _profile(m,[(-415,15),(-268,15),(-251,5),(-251,-24),(-277,-36),
                (-352,-36),(-383,-44),(-409,-42)],0,43,"rubber",3)
    _profile(m,[(-412,-21),(-279,-21),(-281,-38),(-348,-69),
                (-372,-111),(-396,-117)],0,34,"gunmetal",3)
    _panels(m,[(-391,-39),(-311,-39),(-360,-62),(-380,-94)],17,3,"black")
    _panels(m,[(-386,-43),(-337,-43),(-365,-57),(-378,-78)],18.5,2,"rubber",.48)
    _profile(m,[(-405,11),(-386,23),(-296,23),(-270,13),(-269,8),
                (-398,6)],0,46,"gunmetal",2)
    _panels(m,[(-384,18),(-301,18),(-290,13),(-390,12)],23,1.4,"neutral_trim",.5)
    _round(m,[(-263,16),(-257,17),(-158,17),(-137,20)],"black")
    _round(m,[(-203,17),(-202,18.5),(-194,18.5),(-193,17)],"reflect")
    _vented_casting(m,[(-167,-6,16,20),(-146,-6,21,30),(-99,-7,23,33),
               (55,-7,23,33),(116,-2,22,28),(253,1,21,24),
               (317,2,20,21)],"gunmetal",.31,range(124,272,21),0)
    _profile(m,[(-141,-13),(98,-14),(83,-75),(23,-78),(-7,-50),
                (-134,-54)],0,40,"rubber",4)
    _panels(m,[(-148,-19),(-127,21),(70,22),(96,4),(84,-24),
               (-126,-29)],22.6,4.9,"gunmetal",1.7)
    _panels(m,[(-115,8),(42,9),(62,-5),(-121,-11)],25.1,2.3,"black",1)
    _panels(m,[(-106,5),(20,6),(26,-3),(-103,-5)],26,1.8,"neutral_trim",.68)
    _panels(m,[(12,-34),(75,-29),(73,-63),(34,-67)],20,4,"gunmetal",1.5)
    _seal(m,48,22.3,-47,"neutral")
    _studs(m,[(-376,18,-52,4),(-131,25,-9,5),(-88,25,-20,3.4),
              (76,25,4,4),(102,22,-9,4.5),(294,20,-7,3.4)])
    _sculpt(m,[(101,-16,21,9),(134,-19,24,12),(227,-18,23,14),
               (288,-17,20,9)],"rubber",.51)
    for side in SIDES:
        m.box((-259,side*21,-9),(5,4,25),"black",1.4)
        m.box((-16,side*25.2,16),(152,1.2,1.3),"steel")
        for i in range(6):
            m.box((-90+5*i,side*27,0),(2,1.2,8),"black",.5,rot=(0,-18,0))
        for i in range(8):
            x = 124+i*21
            m.box((x-1,side*(24-i*.24),-16),(7,3.6,17),"gunmetal",1.5,rot=(0,30,0))
        m.box((-331,side*21.5,-9),(97,3,23),"black",1.8)
        m.box((-331,side*23,-9),(91,2,18),"neutral_trim",1.2)
        for i in range(9):
            m.box((-363+i*8,side*24,-9),(4,2,13),"rubber",.8,rot=(0,-21,0))
        m.box((-356,side*21.6,-25),(62,1,1.3),"steel",.35)
    _studs(m,[(-371,24,-9,3),(-291,24,-9,3)])
    _lower(m,[(52,-62,17,33),(57,-114,17,35),(75,-175,17,34),
              (108,-224,16,33)],"rubber","gunmetal",4)
    _palm(m,-95,-50,-36,"rubber")
    _sweep(m,[(-74,-59,9,5),(-53,-83,10,5),(-10,-85,10,5),
              (10,-75,10,5),(20,-50,10,5)],"gunmetal")
    _profile(m,[(-49,-47),(-36,-53),(-42,-66),(-35,-74),(-47,-71)],0,10,"black",1)
    _ridge(m,-149,82,29,"rubber")
    _ridge(m,87,294,27,"gunmetal",14)
    _open_sight(m,-130,28,False)
    _open_sight(m,281,27,True)
    _nose(m,301,441,11,49,"black")
    _round(m,[(315,15),(319,18),(339,18),(342,13)],"rubber")


def _hauler_crown(m):
    """Keep the sight channel open above the arched carry handle."""
    _profile(m,[(-199,19),(-167,39),(-154,68),(-142,75),(42,75),(61,61),
                (84,18),(53,17),(26,51),(-124,51),(-138,23)],0,38,"rubber",4)
    _panels(m,[(-158,49),(-140,70),(37,70),(57,48),(33,56),(-129,56)],
            19,3,"gunmetal",1)
    _studs(m,[(-141,20,61,3.4),(37,20,61,3.4)])
    for side in SIDES:
        m.box((-52,side*20.5,63),(136,1.8,5),"black",.75)
        m.box((-52,side*21.3,62),(125,1,1),"steel",.4)
    _ridge(m,-155,54,76,"gunmetal",14)
    for x in (-139,74):
        if x > 0:
            _profile(m,[(47,26),(64,81),(80,85),(96,23)],0,16,"gunmetal",2)
            _panels(m,[(58,32),(68,73),(76,74),(87,32)],8,3,"black",1)
        m.box((x,0,84),(24,25,10),"black",2)
        _studs(m,[(x,12.5,84,3)])
        for side in SIDES:
            _profile(m,[(x-10,87),(x-5,104),(x+3,104),(x+9,87)],
                     side*(9 if x < 0 else 7),4,"gunmetal",1.1)
            if x < 0:
                m.box((x-6,side*9,98),(3,2,3),"neutral",.6)
    m.box((74,0,94),(5,3,13),"black",.8)
    m.box((71.5,0,99),(1.5,2,3),"patch",.45)


def ash12(m):
    """Hauler: broad rounded shoulders, a humped crown and a blunt dark end."""
    _pad(m,-389,23,157,28,14,"rubber")
    body, holes = Model(), Model()
    _sculpt(body,[(-385,-40,22,52),(-345,-45,31,74),(-279,-34,32,64),
               (-219,-19,31,52),(-99,-22,30,54),(35,-16,31,47),
               (127,-6,30,39),(173,0,27,34)],"gunmetal",.45)
    _sculpt(m,[(-378,-2,23,15),(-346,14,30,24),(-269,18,29,23),
               (-188,19,28,17),(-134,12,26,15)],"glove",.55)
    for x in (-323,-309):
        _skin(m,[(x,0,16,30,23),(x+1,0,16,31.5,25),
                 (x+10,0,16,31.5,25),(x+11,0,16,30,23)],"leather",power=.54)
    _panels(m,[(-357,-7),(-301,9),(-216,7),(-233,-39),(-302,-66),(-348,-85)],
            29,6,"khaki",2.6)
    _panels(m,[(-333,-19),(-275,-2),(-233,0),(-244,-17),(-323,-46)],32,3,"leather",1.3)
    _profile(m,[(-267,-61),(-155,-23),(-75,-40),(-92,-97),(-119,-102),
                (-231,-91)],0,50,"glove",5)
    for x in (69,85,101,117):
        holes.rod((x,-45,0),(x,45,0),6.2,"black",n=24)
    _cut_shell(m,body,holes,"gunmetal",4,"hauler")
    m.box((93,0,0),(72,24,19),"black",2)
    _panels(m,[(-231,-20),(-185,23),(-93,28),(42,20),(59,5),
               (55,-24),(122,-25),(119,-40),(-30,-51),(-116,-66),(-203,-65)],
            29,5,"rubber",2)
    _panels(m,[(-204,-28),(-169,11),(22,8),(60,-22),(38,-34),
               (-139,-38)],31.5,4,"gunmetal",1.65)
    _panels(m,[(-169,-6),(-141,5),(-28,2),(-11,-21),(-161,-24)],33,3,"black",1.4)
    _seal(m,-167,32,-51,"khaki")
    _studs(m,[(-343,32,-55,5),(-261,34,-12,4),(-186,33,-19,5),
              (-44,33,-30,4),(40,33,-18,5),(111,31,-32,4)])
    for side in SIDES:
        for i in range(10):
            m.box((-140+10*i,side*34.6,-10),(6,2.8,16),"gunmetal",1,rot=(0,20,0))
        m.box((-101,side*32,-48),(76,2,11),"black",.9)
        m.box((-112,side*33,-48),(46,2,6),"steel",.8)
        for i in range(8):
            m.box((-327+9*i,side*33,-40+3*i),(3,2,10),"rubber",.6,rot=(0,17,0))
        m.box((8,side*33.6,-11),(15,2,22),"rust",.9,rot=(0,25,0))
    _lower(m,[(-167,-81,23,46),(-167,-132,23,47),(-162,-197,23,47),
              (-156,-242,23,46)],"gunmetal","black",5)
    for z in (-144,-193):
        u = -166 if z==-144 else -162
        _skin(m.magazine,[(u,0,z-4,48,24),(u,0,z+4,48,24)],"black",True,.32)
    _palm(m,-40,-65,-22,"glove")
    _sweep(m,[(-30,-80,10,7),(0,-106,10,7),(44,-105,11,6),
              (63,-88,12,8),(69,-34,14,11)],"gunmetal",.45)
    _sweep(m,[(3,-49,6,9),(2,-71,6,6),(10,-84,5,4)],"black")
    _hauler_crown(m)
    _sculpt(m,[(123,-4,25,32),(160,-3,32,38),(202,-2,34,37),
               (246,0,29,27)],"glove",.53)
    for i in range(6):
        x = 157+i*12
        _skin(m,[(x,0,-2,33,37),(x+2,0,-2,36,40),
                 (x+7,0,-2,36,40),(x+9,0,-2,33,37)],"rubber",power=.55,n=24)
    _nose(m,226,362,26,82,"rubber")
    for x in (250,263):
        _round(m,[(x,26),(x+2,29),(x+9,29),(x+11,26)],"gunmetal")


STUDIES = (mdr,aug_a3,qbz191,ash12)


def _patina(m,art):
    """Broken glints on lips and seams; leave the broad painted planes quiet."""
    rng = Random(839+STUDIES.index(art))
    skin = BVHTree.FromBMesh(m.bm)
    regions = {
        mdr: ((-316,-247,-46),(-140,-10,19),(-141,-54,-72),(109,168,-23)),
        aug_a3: ((-322,-242,-34),(-208,-91,14),(-191,-135,-116),(19,112,11)),
        qbz191: ((-373,-294,12),(-140,57,-26),(19,71,-63),(114,263,18)),
        ash12: ((-338,-273,-53),(-191,42,8),(-205,-123,-99),(164,242,17)),
    }
    for side in SIDES:
        for a,b,h in regions[art]:
            for _ in range(31):
                x = rng.uniform(a,b)
                z = h+rng.uniform(-8,8)
                dx = rng.uniform(1,13)
                dz = rng.uniform(-3.5,3.5)
                path = []
                for t in (0,.25,.58,1):
                    p,_,_,_ = skin.ray_cast((x+t*dx,side*80,z+t*dz),(0,-side,0))
                    if p is None or abs(p.y)<8 or (path and abs(p.y-path[-1].y)>2):
                        break
                    path.append(p)
                if len(path)>1:
                    m.tube(path,rng.uniform(.18,.51),
                           rng.choice(("neutral","steel","gunmetal","rubber","rust")),n=5)


def build(art):
    m = Assembly()
    art(m)
    _patina(m,art)
    xs = [v.co.x for v in m.bm.verts]
    x, z = m.grip_center
    contact = round((x-(min(xs)+max(xs))*.5)/10, 2), round(z/10, 2)
    if contact != COMPACT_GRIPS[art.__name__]:
        raise ValueError(f"Update COMPACT_GRIPS for {art.__name__} to {contact}")
    # The hanging portion must not lower the illustration's origin.
    return m.finish()


def export_study(mesh, suffix):
    register = (ROOT/"docs/design/GUNS.md").read_text(encoding="utf8")
    available = {p.stem for p in (ROOT/"Content/Expedition/Models").glob("M_Field_*.uasset")}
    if f"`plat_{suffix.removesuffix('_Mag')}`" not in register:
        raise ValueError("Unknown platform: "+suffix)
    name = "SM_LD_Study_"+suffix
    missing = {"M_Field_"+k for k in mesh.slots} - available
    if missing:
        raise ValueError((name, missing))
    # FBX's use_triangles option exports a temporary .001 copy. Triangulate
    # after UVs and normals instead, keeping Model and Geometry names equal.
    obj = mesh.to_object(name)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    if obj.name != name or obj.data.name != name:
        raise ValueError((obj.name,obj.data.name))
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    OUT.mkdir(exist_ok=True, parents=True)
    path = OUT/(name+".fbx")
    result = bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True,
        object_types={"MESH"}, axis_forward="-Y", axis_up="Z", use_mesh_modifiers=False,
        apply_unit_scale=True, bake_anim=False, mesh_smooth_type="FACE", use_triangles=False)
    if "FINISHED" not in result:
        raise RuntimeError(name)
    print(name,len(obj.data.polygons),"triangles",list(mesh.slots))
    print("XYZ metres", [round(v,4) for v in obj.dimensions],path.stat().st_size,"bytes")


def main():
    for art in STUDIES:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for part, name in build(art).parts(art.__name__):
            export_study(part, name)


if __name__ == "__main__":
    main()

"""Fifteen independent search silhouettes. py -3.13 -B scripts/model_loot_arrangements.py

Author in millimetres with the wall behind y=0. Each assembly becomes a single
static mesh at the common floor pivot; it has no gameplay or reward metadata.
"""
from contextlib import contextmanager
from math import cos, sin, pi, tau

from expedition_mesh import Model, Vector, bpy, rotate
from loot_arrangements import FINDS
from model_office_spill import skin


@contextmanager
def place(m, x, y, z=0, yaw=0, tilt=0, roll=0):
    # Bevel can reuse slots in the BMesh vertex table.
    previous = set(m.bm.verts)
    yield
    mat = rotate((tilt, roll, yaw))
    offset = Vector((x, y, z))
    for v in m.bm.verts:
        if v not in previous:
            v.co = offset + mat @ v.co


def loop(m, x, y, z, rx, ry, r, mat, lean=0):
    pts = [(x+rx*cos(a), y+ry*sin(a), z+lean*sin(a)) for a in
           (tau*i/48 for i in range(49))]
    m.tube(pts, r, mat, n=8)


def stud(m, x, y, z, mat="brass", r=5):
    m.rod((x, y+1, z), (x, y-2, z), r, mat, r*.85, n=12)
    m.box((x, y-2, z), (r*1.24, 1, r*.23), "glove", rot=(0, 25, 0))


def handle(m, x, y, z, w, mat="steel"):
    pts = [(x+u*w, y+v, z) for u, v in
           ((-.5, 3), (-.5, -21), (-.47, -28), (-.41, -31),
            (.41, -31), (.47, -28), (.5, -21), (.5, 3))]
    m.tube(pts, 5, mat)
    for side in (-1, 1):
        a = x+side*w*.5
        m.box((a, y, z), (22, 6, 40), mat, 2)
        for dz in (-13, 13):
            stud(m, a, y-3, z+dz, "gunmetal", 3)


def parcel(m, x, y, z, w, d, h, angle, mat="khaki"):
    """A paper overwrap with folded end flaps, cross-twine and a doubled knot."""
    with place(m, x, y, z, angle):
        m.box((0, 0, h/2), (w, d, h), mat, min(7, h*.19))
        for side in (-1, 1):
            for sign in (-1, 1):
                m.rod((sign*(w/2-5), side*(d/2-1), h-4),
                      (sign*(w/2-h*.62), side*d/2, h*.47), 1.35, "canvas", n=6)
        for a in (-.26*w, .26*w):
            m.tube([(a, y1, z1) for y1, z1 in
                    ((-d/2, 2), (-d/2, h-5), (5-d/2, h), (d/2-5, h),
                     (d/2, h-5), (d/2, 2))], 2, "leather", n=7)
        m.tube([(-w/2, 0, 2), (-w/2, 0, h-4), (5-w/2, 0, h+1),
                (w/2-5, 0, h+1), (w/2, 0, h-4), (w/2, 0, 2)], 2, "leather")
        for side in (-1, 1):
            loop(m, -.26*w+side*10, 0, h+3, 10, 4, 1.4, "leather")


def folder(m, x, y, z, w, d, yaw, mat="khaki"):
    with place(m, x, y, z, yaw):
        m.box((0, 0, 1), (w, d, 2), mat, .8)
        for j in range(4):
            m.box((1+j, -2*j, 3+j*1.6), (w-12, d-4, 1.55),
                  "white" if j%2 else "neutral", rot=(0, 0, j*.7))
        m.box((-4, 2, 9), (w-8, d-8, 2), mat, .8)
        m.box((w*.25, d*.5, 8), (w*.32, 20, 3), mat, 1)
        m.box((-w/2+5, 0, 5), (10, d, 10), mat, 4)
        m.box((-w*.24, d*.24, 10), (w*.28, d*.12, .8), "white")


def carpet(m):
    # A lifted seam, with jute backing, crimped row and unravelled pile.
    parcel(m, 60, -272, 0, 239, 194, 46, -14, "neutral")
    m.box((0, -78, 3), (624, 142, 6), "khaki", 2)
    rows = []
    for i in range(51):
        u = i/50
        x = -312+624*u
        depth = 73+53*u+14*sin(9*u)+5*sin(37*u)
        rise = 46+65*sin(u*pi)**2+8*sin(13*u)
        section = []
        for j in range(25):
            t = j/24
            section.append((x, -122-depth*t-15*sin(t*pi), 3+rise*t**1.8))
        rows.append(section+[(a,b,c+8) for a,b,c in reversed(section)])
    skin(m, rows, "khaki")
    m.tube([row[24] for row in rows], 4, "canvas")
    for i, row in enumerate(rows[1:-1]):
        p = Vector(row[24])
        m.tube([p, p+Vector((3,-7,4)), p+Vector((6*sin(i), -10, -7+9*cos(i)))],
               1.25, "neutral" if i%3 else "canvas", n=5)
    for i in range(3):
        m.box((-224+i*13, -284-i*37, 3), (98, 15, 6), "leather", 1, (0,0,16-i*12))


def skirting(m):
    # The front length of moulding pulled away from its raw backing.
    m.box((0, -9, 67), (642, 16, 134), "neutral", 3)
    for z in (24, 105):
        m.box((0, -18, z), (636, 4, 5), "leather", 1)
    for x in (-291, -101, 118, 272):
        stud(m, x, -21, 75, "rust")
    with place(m, -21, -151, 0, -23):
        m.box((0, 0, 65), (607, 21, 130), "leather", 4)
        for z, d, h in ((11, 12, 16), (100, 9, 11), (121, 13, 18)):
            m.box((0, -12, z), (607, d, h), "glove", 4)
        for x in (-267, -83, 127, 269):
            stud(m, x, -11, 67, "rust", 4)
    parcel(m, 113, -103, 0, 230, 91, 146, 3)
    folder(m, -76, -333, 0, 261, 170, -10, "canvas")
    for i in range(3):
        p = Vector((121+34*i, -332-18*i, 5))
        d = Vector((cos(i*2), sin(i*2), 0))
        m.rod(p, p+41*d, 2, "gunmetal", .35)
        m.rod(p, p-3*d, 5, "rust")


def conduit(m):
    for i in range(7):
        loop(m, -70+4*sin(i), -224+6*cos(i), 10+18*i, 206-4*i,
             171+4*sin(i*3), 10, "rubber" if i%3 else "glove", 0 if i==0 else 6*sin(i))
    m.tube([(-70,-395,115), (27,-403,99), (139,-422,36), (219,-397,12),
            (257,-335,11), (275,-301,13)], 10, "rubber")
    m.rod((268,-312,13), (287,-276,13), 13, "steel")
    m.rod((287,-276,13), (293,-264,13), 10, "black")
    for s in (-1, 1):
        m.box((-70+193*s, -224, 70), (56, 32, 131), "neutral_trim", 6)
        m.box((-70+193*s, -224, 137), (56, 32, 8), "neutral_trim", 3)
    parcel(m, -71, -223, 0, 189, 143, 151, -18)
    m.rod((223,-111,0), (223,-111,138), 65, "gunmetal", n=32)
    for z in (1, 125):
        m.rod((223,-111,z), (223,-111,z+10), 70, "steel", n=32)
    m.rod((223,-111,138), (223,-111,140), 58, "sole", n=32)


def tubes(m):
    for i, (x, y, h, r, tilt) in enumerate(((-196,-96,698,61,-2), (-59,-108,557,55,-4),
                                           (-141,-218,472,53,1), (-20,-230,631,49,-2))):
        angle = tilt*pi/180
        a = Vector((x, y, r*abs(sin(angle))))
        axis = Vector((sin(angle), 0, cos(angle)))
        m.rod(a, a+axis*h, r, ("khaki","neutral_trim","canvas","neutral")[i], n=36)
        for z, thickness in ((0,9), (h*.36,34), (h-37,6), (h-27,27)):
            m.rod(a+z*axis, a+(z+thickness)*axis, r+2, "leather" if z==h*.36 else "glove", n=32)
        m.rod(a+h*axis, a+(h+1)*axis, r-4, "rubber", n=32)
    folder(m, 164,-260,0,222,258,8)
    folder(m, 159,-273,10,216,232,3,"trim")
    with place(m, -88,-400,40,-2):
        m.rod((-170,0,0),(170,0,0),38,"white",n=32)
        for x in (-104,84):
            m.rod((x,0,0),(x+17,0,0),40,"leather",n=28)
        for s in (-1,1):
            for i, radius in enumerate((31,26,21,15)):
                m.rod((s*(169+i),0,0),(s*(171+i),0,0),radius,
                      "neutral" if i%2 == 0 else "khaki",n=28)


def grille(m):
    parcel(m, -14,-115,0,321,139,119,-6,"canvas")
    with place(m, 0,-354,9,yaw=-6,tilt=-39):
        for x in (-231, 231):
            m.box((x,0,207), (41,24,414), "neutral", 4)
            for z in (23,391):
                stud(m,x,-12,z,"steel",6)
        for z in (19,395):
            m.box((0,0,z), (431,24,38), "neutral", 3)
        for i in range(11):
            if i not in (2,3):
                m.box((0,0,60+i*29), (427,9,37), "neutral_trim", 2,
                      (55 if i==4 else 31, 0, 0))
        m.box((-103,-9,123), (230,9,34), "neutral_trim", 2,(64,9,0))
        for x in (-158, 40, 161):
            m.box((x,13,207), (8,7,375), "rust", 2)
    m.box((25,-424,5), (462,14,10), "gunmetal", 2, (0,0,-5))
    m.box((-74,-441,12), (368,38,6), "neutral_trim", 2, (0,0,8))
    for x in (-219, 164):
        m.rod((x,-446,0), (x,-446,5), 12, "steel")
        m.rod((x,-446,5), (x,-446,6), 5, "black")


def tray(m):
    # Wire in-tray on its side, correspondence slumped out of the open front.
    for i in range(15):
        x = -231+i*12
        m.tube([(x,-377,8), (x,-63,8), (x,-50,23), (x,-50,257),
                (x,-62,270), (x,-377,270)], 2, "gunmetal", n=6)
    for y in (-376,-219,-60):
        m.tube([(-58,y,6), (-229,y,6), (-239,y,15), (-239,y,261),
                (-230,y,272), (-58,y,272)], 5, "steel", n=8)
    for i in range(13):
        z = 18+i*19
        m.rod((-237,-376,z), (-237,-51,z), 2, "gunmetal", n=6)
    for i in range(12):
        folder(m, -34+i*6, -208-i*6, 10+i*10, 294, 198, i*2-7, ("neutral","khaki","canvas")[i%3])
    folder(m, 114,-390,0,271,147,-6)


def drawer(m):
    m.box((0,-221,13), (511,375,22), "neutral", 4)
    for x in (-247,247):
        m.box((x,-218,98), (18,371,176), "leather", 3)
        m.box((x*1.05,-225,85), (8,322,29), "steel", 3)
        for y in (-78,-362):
            m.rod((x,y,84), (x*1.09,y,84), 17, "rubber")
    m.box((0,-40,96), (489,14,175), "canvas", 2)
    m.box((0,-410,114), (554,25,228), "neutral_trim", 5)
    m.box((0,-424,114), (513,6,190), "bntg", 2)
    handle(m, 0,-429,114,142)
    stud(m, 203,-428,156,"brass",13)
    for j in range(13):
        y = -71-j*23
        h = 149+14*sin(j*7)
        mat = ("khaki","canvas","neutral","trim")[j%4]
        m.box((0,y,h/2+24), (426,19,h), mat, 3)
        m.box((0,y,h+23), (408,13,6), "white", 1)
        m.box((-132+(j%4)*85,y-8,h+28), (71,4,26), mat, 1)


def carton(m):
    m.box((0,-246,4), (437,294,8), "khaki", 1)
    for x in (-215,215):
        m.box((x,-246,133), (8,290,266), "khaki", 2)
        m.box((1.245*x,-246,297), (129,283,7), "khaki", 2,(0,-31 if x>0 else 31,0))
    for y in (-97,-395):
        m.box((0,y,129), (439,8,258), "khaki", 2)
        m.box((0,y,263), (438,12,10), "neutral", 2)
        m.box((0,y,211), (124,12,35), "glove", 5)
    m.box((0,-57,315), (430,6,131), "khaki", 2,(-34,0,0))
    m.box((0,-444,203), (431,7,147), "khaki", 2,(-38,0,0))
    m.box((37,-404,62), (163,3,74), "white", 1)
    for i in range(12):
        m.box((18+i*5,-406,52), (1+i%3,1,26), "glove")
    for i in range(3):
        parcel(m,-124+i*124,-241,8,113,213,213+26*sin(i*4),-3+i*2,"neutral" if i==1 else "canvas")


def roll(m):
    m.box((0,-284,7), (535,351,14), "canvas", 6)
    for z, r, mat in ((87,84,"trim"),(87,66,"canvas"),(87,48,"glove"),(87,31,"khaki")):
        m.rod((-236-(84-r)*.12,-128,z), (236+(84-r)*.12,-128,z), r, mat, n=36)
    for x in (-169,164):
        m.rod((x,-128,87), (x+31,-128,87), 87, "leather", n=36)
        m.box((x+15,-204,119), (43,21,43), "brass", 4,(26,0,0))
        m.box((x+15,-215,123), (28,10,27), "leather", 2,(26,0,0))
    for i in range(7):
        x = -207+69*i
        h = 27+7*sin(2*i)
        rows = []
        for j in range(19):
            t = j/18
            y = -427+t*192
            rows.append([(x+33*cos(a),y,12+(h+3*cos(t*11+i))*sin(a)*(.6+.4*t**.3))
                         for a in (pi*k/14 for k in range(15))])
        skin(m,rows,"glove")
        m.box((x,-280,h+11), (67,112,12), "trim", 5,(4,0,0))
        m.rod((x,-301,h+11), (x,-301,h+18), 6, "brass")
        for j in range(11):
            m.box((x+34,-243-j*17,15), (2,8,2), "khaki")


def lunch(m):
    # Formed sheet-metal dome and the hinge line of an old shift tin.
    m.box((0,-226,79), (379,230,158), "neutral_trim", 20)
    m.box((0,-226,149), (383,234,23), "gunmetal", 9)
    arc = [(116*cos(pi*i/32), 161+116*sin(pi*i/32)) for i in range(33)]
    skin(m, [[(x,y-226,z) for y,z in arc] for x in (-189,-185,185,189)], "bntg")
    for x in (-176,-138,138,176):
        m.tube([(x,y-226,z) for y,z in arc], 4, "gunmetal")
    for x in (-125,125):
        m.box((x,-346,151), (39,13,66), "steel", 5)
        m.box((x,-354,146), (18,8,37), "glove", 3)
        m.rod((x-19,-354,172), (x+19,-354,172), 5, "brass")
    m.tube([(-77,-226,273),(-67,-226,316),(-56,-226,323),
            (56,-226,323),(67,-226,316),(77,-226,273)], 8, "gunmetal")
    m.rod((-54,-226,323), (54,-226,323), 12, "rubber")


def sorter(m):
    m.box((0,-22,271), (359,22,542), "leather", 8)
    m.box((0,-128,12), (376,253,24), "glove", 5)
    for x in (-171,171):
        m.box((x,-114,257), (17,177,485), "neutral", 6)
    for j in range(3):
        z = 38+j*149
        m.box((0,-111,z), (339,174,13), "leather", 3)
        for k in range(3+j):
            folder(m, 0,-117,z+7+k*10,262,131,k-3,"khaki" if k%2 else "canvas")
        m.box((0,-196,z+31), (339,17,72), "neutral", 3)
        m.box((0,-206,z+34), (97,7,40), "brass", 2)
        m.box((0,-210,z+34), (82,3,27), "white", 1)
    parcel(m, 74,-347,0,228,124,63,9)


def pail(m):
    x, y = -39,-210
    profile = ((0,124),(9,129),(314,155),(325,155),(325,151),(307,150),(20,126))
    skin(m,[[(x+r*cos(tau*j/48), y+r*sin(tau*j/48), z)
             for j in range(48)] for z,r in profile],"steel")
    for z,r in ((8,130),(55,133),(279,154),(324,158)):
        loop(m,x,y,z,r,r,5,"gunmetal")
    m.rod((x,y,20),(x,y,26),123,"sole",n=48)
    for i in range(3):
        m.ell((x+12*cos(i), y+8*sin(i), 62+i*74),(117,112,43),
              ("glove","fabric","trim")[i],n=26)
    m.tube([(x+161*cos(a), y-142*sin(a), 253-91*sin(a))
            for a in (pi*i/32 for i in range(33))],4,"gunmetal")
    m.rod((x-41,y-145,164),(x+41,y-145,164),12,"leather")
    for s in (-1,1):
        m.rod((x+142*s,y,253),(x+164*s,y,253),20,"gunmetal")
    rows = []
    for i in range(35):
        u = i/34
        wave = 5*sin(23*u)+8*cos(11*u)
        side = x+190*u-95
        path = [(side, a+wave*.25, b+wave) for a,b in
                ((-125,235),(-221,278),(-295,312),(-350,349),(-374,337),
                 (-382,301),(-389,265),(-387,214+31*u))]
        rows.append(path+[(a,b+4,c-4) for a,b,c in reversed(path)])
    skin(m, rows, "canvas")
    m.tube([r[7] for r in rows],3,"khaki")


def transit(m):
    for z,h,mat in ((95,190,"gunmetal"),(190,18,"black"),(232,71,"neutral_trim")):
        m.box((0,-211,z),(560,337,h),mat,17)
    for x in (-240,-156,156,240):
        m.box((x,-211,266),(35,295,17),"rubber",6)
        for y in (-375,-47):
            m.box((x,y,96),(35,28,173),"rubber",7)
    for x in (-193,193):
        m.box((x,-388,193),(48,20,83),"black",6)
        m.box((x,-401,195),(32,7,58),"steel",3)
        for z in (177,213):
            stud(m,x,-406,z,"black",4)
    handle(m,0,-383,119,161,"rubber")
    for i in range(7):
        m.box((0,-111-i*33,268),(234,12,8),"bntg",3)


def basket(m):
    m.box((0,-231,12),(446,319,24),"neutral_trim",7)
    for y in (-390,-72):
        for i in range(14):
            m.box((-211+32.5*i,y,151),(17,12,276),"bntg",4)
        for z in (33,131,264,287):
            m.box((0,y,z),(463,23,21),"neutral_trim",6)
        m.box((0,y,264),(143,24,36),"glove",5)
    for x in (-219,219):
        for i in range(10):
            m.box((x,-368+30*i,150),(13,17,273),"bntg",5)
        for z in (33,131,264,287):
            m.box((x,-231,z),(23,327,21),"neutral_trim",5)
    for i in range(4):
        z = 24+i*69
        m.box((3*sin(i),-227,z+36),(378,252,73),("trim","leather","khaki","canvas")[i],31,(0,0,i-2))
        for side in (-1,1):
            m.tube([(side*172,-334,z+16),(side*184,-274,z+24),
                    (side*184,-153,z+23),(side*169,-119,z+16)],4,"glove")
    m.rod((-171,-231,350),(173,-231,350),65,"trim",n=32)
    for x in (-140,113):
        m.rod((x,-231,350),(x+26,-231,350),68,"glove",n=32)


def satchel(m):
    from model_office_spill import pocket, shell, web, v
    # The intact companion to the wall spill, without the blue wall cue.
    shell(m)
    pocket(m, 3.69, 5.63, .76, -.009)
    web(m, [v(-.367,-.181,.269),v(-.403,-.237,.529),v(-.118,-.187,.632),
            v(.162,-.157,.397),v(.161,-.182,.132)], .042, v(0,-1,0),
        "leather", "glove", slide=True)
    for vertex in m.bm.verts:
        vertex.co = vertex.co*900 + Vector((78,-86,0))


_BUILDERS = (carpet, skirting, conduit, tubes, grille, tray, drawer, carton,
             roll, lunch, sorter, pail, transit, basket, satchel)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for number, (name, build) in enumerate(zip(FINDS, _BUILDERS, strict=True), 1):
        m = Model()
        build(m)
        low = min(v.co.z for v in m.bm.verts)
        for v in m.bm.verts:
            v.co.z -= low
            v.co *= .001
        bounds = [(round(min(a),5), round(max(a),5)) for a in zip(*(v.co for v in m.bm.verts))]
        print(name, bounds)
        (left,right),(near,far),(_,height) = bounds
        if not (-.36 <= left < right <= .36 and -.51 <= near < far <= 0 and height < .8):
            raise ValueError(f"Outside search envelope: {name} {bounds}")
        m.export(f"SM_LD_Find{number:02}")


if __name__ == "__main__":
    main()

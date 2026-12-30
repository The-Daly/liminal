"""West rack: original, inert silhouette studies for the armory register.

Run py -3.13 -B scripts/model_armory_west.py. Each illustration has a
separate closed magazine shell sharing the body's animation pivot.
The sketches use art-space coordinates; only the final mesh is in metres.
"""
from dataclasses import dataclass
from math import cos, sin, tau
from random import Random

from expedition_mesh import Model, ROOT, bpy
from armory_catalog import MAG_CONTACTS, check_grip
from model_archive import _type
from model_display_carbine import _cut_shell, _profile, _round, _skin, _stud
from mathutils.bvhtree import BVHTree


@dataclass(frozen=True)
class Study:
    key: str
    rear: str
    fore: str
    shell: str
    inset: str
    accent: str
    heel: int
    cuff: int
    nose: int
    drop: int
    sweep: int


STUDIES = (
    Study("m16a2", "solid", "flute", "gunmetal", "rubber", "white", -457, 378, 559, 123, 17),
    Study("727", "cut", "drum", "black", "gunmetal", "patch", -348, 248, 353, 141, 48),
    Study("m4a1", "rake", "step", "gunmetal", "meg", "white", -411, 273, 446, 153, 39),
    Study("416a5", "deep", "square", "neutral_trim", "gunmetal", "reflect", -399, 343, 425, 148, 25),
    Study("mcx", "fork", "slope", "neutral", "rubber", "canvas", -370, 291, 332, 162, 59),
    Study("spear", "web", "keel", "canvas", "khaki", "neutral", -441, 401, 487, 154, 12),
    Study("scar_l", "arch", "scallop", "khaki", "canvas", "reflect", -394, 284, 405, 132, 43),
    Study("scar_h", "deep", "ledge", "gunmetal", "glove", "khaki", -466, 332, 502, 172, 7),
    Study("g36", "loop", "sail", "rubber", "glove", "neutral", -421, 344, 449, 165, 51),
    Study("type20", "cut", "tier", "gunmetal", "neutral_trim", "steel", -385, 322, 429, 136, 24),
    Study("adar", "walnut", "carve", "steel", "leather", "rust", -464, 323, 528, 88, 11),
    Study("tx15", "wire", "lace", "rubber", "neutral_trim", "steel", -430, 411, 472, 141, 32),
)
SIDES = (-1, 1)


def _relief(m, path, y, width, finish, roll):
    for side in SIDES:
        _profile(m, path, y*side, width, finish, roll)


def _studs(m, x, y, z, radius=3.6):
    for side in SIDES:
        _stud(m, x, side*y, z, radius)


def _slab_stock(m, s, low):
    """Broad moulded heel, stepped cheek shell and narrower ribbed neck."""
    a = s.heel
    heavy = s.key == "scar_h"
    shoulder = a + (167 if heavy else 142)
    _skin(m,[(shoulder-25,0,2,19,20),(shoulder,0,2,22,23),
             (-169,0,2,22,23),(-148,0,2,20,21)],s.inset,power=.41)
    _profile(m,[(a+12,16),(a+57,24),(shoulder,21),(shoulder+8,9),
                (shoulder,-27),(a+109,-38),(a+86,-60),(a+70,low+6),
                (a+37,low+5)],0,45,s.shell,5)
    _skin(m,[(a+24,0,12,19,7),(a+45,0,17,24,12),
             (a+64,0,21,25,14),(shoulder-13,0,21,25,14),
             (shoulder+13,0,13,22,8)],s.inset,power=.57)
    _relief(m,[(a+31,-13),(a+95,-17),(a+67,-54),(a+58,low+18),
               (a+45,low+18)],22,3,"rubber",1.3)
    _relief(m,[(a+37,-19),(a+80,-22),(a+61,-47),(a+53,low+29)],
            23.6,2,s.inset,.8)
    # A worn identification tab on the cheek shell, not the moving insert.
    tab = a+85
    _relief(m,[(tab-29,28),(tab+28,28),(tab+26,24),(tab+29,19),
               (tab+24,12),(tab-25,13),(tab-27,18),(tab-25,21)],
            25,1.2,"canvas" if heavy else "meg",.35)
    legend, faces = _type("H / 12" if heavy else "L / 03")
    for side in SIDES:
        points = [(tab+side*u*13,side*(25.7+d*13),20+v*13) for u,v,d in legend]
        m._surface("white",points,faces,smooth=False)
        for j in range(4):
            m.box((a+51+j*5,side*24.6,-31),(2,1.5,11),"rubber",.5,rot=(0,17,0))
        m.box((a+60,side*23,0),(36,4,10),"black",1.6)
        m.box((a+60,side*25,0),(23,2,6),"gunmetal",.9)
        _stud(m,a+103,side*23,-12,5)
        for j in range(4):
            x = shoulder+13+j*(-178-shoulder)/4
            m.box((x,side*22,4),(6,2,14),"rubber",.75)
        m.box((-159,side*21,1),(19,6,42),"black",2)
        for z in (-11,10):
            m.rod((-157,side*22,z-9),(-157,side*22,z+9),6,"gunmetal",n=14)
        m.rod((-157,side*22,-3),(-157,side*22,3),5,"steel",n=12)


def _retro_stock(m, a):
    """Short molded cheek shell, inset triangular web and worn edge beads."""
    _round(m,[(a+96,14),(-173,14),(-165,16),(-148,16)],"gunmetal")
    _skin(m,[(a+11,0,1,15,16),(a+19,0,1,21,20),(a+101,0,1,21,20),
             (a+127,0,1,20,19),(a+132,0,1,17,16)],"rubber",power=.73)
    _profile(m,[(a+14,1),(a+119,-5),(a+114,-30),(a+47,-97),
                (a+32,-100)],0,22,"black",3)
    _relief(m,[(a+33,-24),(a+99,-24),(a+46,-78)],11,2,"glove",.8)
    _profile(m,[(a+35,-87),(a+107,-19),(a+121,-20),(a+117,-31),
                (a+43,-103)],0,32,"rubber",2)
    _profile(m,[(a+56,-29),(a+75,-26),(a+112,-32),(a+110,-39),
                (a+75,-37),(a+58,-41)],0,39,"gunmetal",2)
    for side in SIDES:
        m.box((a+37,side*21,2),(9,3,29),"black",1.3,rot=(0,-9,0))
        m.box((a+37,side*22.5,2),(4,1,22),"glove",.45,rot=(0,-9,0))
        for j in range(6):
            m.box((a+84+4*j,side*19.6,-34),(1.6,1.3,5),"black",.48)
    _studs(m,a+70,20,-33,3.4)
    for x in (-169,-158):
        _round(m,[(x-4,15),(x-3,19),(x+2,19),(x+3,15)],"black")


def _outline(m, s):
    """Three families of heel: continuous, open truss, and cut-back."""
    a = s.heel
    deep = s.rear in ("deep", "web", "solid", "walnut")
    low = -132 if deep else -111
    tilt = 11 if s.rear in ("wire", "loop", "arch") else 26
    _profile(m, [(a,13),(a+6,22),(a+19,20),(a+tilt+17,low+5),
                 (a+tilt+4,low),(a+tilt,low+5)], 0, 41, "rubber", 3)
    for side in SIDES:
        for i in range(9):
            t = (i+.55)/9
            m.box((a+8+t*tilt,side*20.6,16+(low-14)*t),
                  (10,1.4,3.3),"black",.62,rot=(0,8,0))
    if s.key == "727":
        _retro_stock(m, a)
    elif s.key in ("scar_l","scar_h"):
        _slab_stock(m,s,low)
    elif s.rear == "walnut":
        # Leave actual negative space between the comb and the lower sweep.
        _skin(m, [(a+13,0,0,17,18),(a+23,0,-27,21,45),
                  (a+37,0,-51,23,72),(a+49,0,-51,23,73),
                  (a+87,0,-36,24,54),(a+116,0,-20,24,38),
                  (a+152,0,-10,23,27),(-230,0,-7,21,23),
                  (-175,0,-7,19,22),(-140,0,-6,17,22)],s.inset,power=.51)
        _skin(m, [(a+25,0,10,16,10),(a+62,0,17,24,14),(a+130,0,18,25,12),
                  (a+154,0,14,22,12),(a+182,0,6,17,9)],"leather")
        _profile(m,[(a+34,-78),(a+98,-73),(-261,-64),(-194,-61),
                    (-174,-55),(-153,-29),(-123,-28),(-108,-81),
                    (-146,-114),(-166,-96),(-192,-91),(-280,-98),
                    (a+66,-119),(a+34,-120)],0,32,"leather",6)
        _relief(m,[(a+36,-5),(a+102,-5),(a+76,-57),(a+47,-73)],22,3,"rust",1)
        for side in SIDES:
            m.tube([(x,side*16,z) for x,z in ((-389,-93),(-282,-81),(-195,-75),
                    (-165,-76),(-148,-86))],1.35,"rust",n=8)
        _studs(m,a+58,23,-47,5)
    elif s.rear == "solid":
        _skin(m, [(a+13,0,0,17,18),(a+23,0,-27,21,45),
                  (a+37,0,-51,23,72),(a+49,0,-51,23,73),
                  (a+94,0,-39,24,58),(a+152,0,-23,23,40),
                  (-230,0,-14,21,31),(-175,0,-10,19,27),(-140,0,-6,17,22)],
              s.inset,power=.51)
        _skin(m,[(a+95,0,-39,24.3,58.4),(a+98,0,-38,25,58),
                 (a+114,0,-34,24.8,53.2),(a+116,0,-33,24.6,52)],
              "white",power=.51)
        for side in SIDES:
            for j in range(5):
                m.box((a+103+j*1.9,side*24.9,-21-j*5),(10,1.1,1.8),
                      "rubber",rot=(0,13,0))
        _studs(m,a+58,23,-47,5)
    elif s.rear in ("fork", "web", "wire", "loop", "arch"):
        cable = s.rear == "wire"
        thick = 14 if cable else 23
        end = a+tilt+12
        _profile(m,[(a+11,17),(a+53,21),(a+90,16),(-157,18),(-134,9),
                    (-142,-20),(-170,-21),(-206,-9),(a+66,-13),(a+35,-28),
                    (end+15,low+20),(end,low+4)],0,thick*1.7,s.inset,4)
        if cable:
            # Molded cheek carrier over the exposed truss.
            _relief(m,[(a+21,12),(a+47,17),(a+139,12),(a+151,-5),
                       (a+105,-14),(a+61,-33),(a+28,-54)],13,8,"gunmetal",2)
            _relief(m,[(a+34,3),(a+113,1),(a+67,-21),(a+38,-39)],17,3,"rubber",1)
            _studs(m,a+47,19,-13,8)
            _studs(m,a+127,17,2,4)
            for i in range(5):
                m.box((a+78+i*7,0,-15+i*2.8),(4,36,10),"black",1,rot=(0,-23,0))
            m.tube([(end-4,0,low+12),(end+33,0,low+9),(-252,0,-43),
                    (-199,0,-36),(-168,0,-12)],7,"steel",n=14)
            m.tube([(end+10,0,low+32),(-305,0,-35),(-263,0,-3)],6,"gunmetal")
            _relief(m,[(a+41,17),(a+61,28),(a+112,28),(a+132,18),
                       (a+127,8),(a+49,8)],24,4,"neutral_trim",1.8)
            for j in range(8):
                m.box((a+63+j*6,0,17),(2,53,12),"rubber",.7,rot=(0,-25,0))
        else:
            knee = a+114 if s.rear in ("fork","arch") else a+61
            rise = low+38 if s.rear == "arch" else low+22
            _profile(m,[(end-6,low+21),(knee,rise+12),(-184,-23),(-166,-8),
                        (-148,-14),(-169,-44),(knee,rise-7),(end+4,low+1)],
                     0,26,s.inset,3)
        if s.rear == "loop":
            _relief(m,[(a+32,11),(a+63,16),(-198,12),(-191,3),
                       (-208,-4),(a+56,-7)],19,3,"glove",1.2)
            for side in SIDES:
                m.box((-286,side*20,6),(139,1.6,2.4),"gunmetal",.6)
                for j in range(4):
                    m.box((a+47+j*6,side*20,2),(3,2,13),"black",.7,rot=(0,19,0))
        else:
            _skin(m,[(a+34,0,11,16,9),(a+51,0,19,24,13),
                     (a+104,0,20,25,13),(a+136,0,13,22,12),
                     (a+149,0,9,17,8)],s.shell)
        if s.rear in ("web","arch"):
            _profile(m,[(a+18,12),(a+116,7),(a+105,-25),(a+68,-44),
                        (end+9,low+12),(end-3,low+12)],0,39,s.shell,4)
            _relief(m,[(a+33,-4),(a+97,-3),(a+67,-28),(a+42,-36)],19.5,3,
                    s.inset,1)
        _studs(m,a+36,thick*.85,-12,4)
        _studs(m,-171,thick*.85,0,5)
        if s.key in ("mcx","spear"):
            _folding_trim(m,s)
    else:
        stop = a+(189 if deep else 141)
        _round(m,[(stop-28,15),(-168,15),(-155,19),(-138,19)],"gunmetal")
        _skin(m,[(a+14,0,1,17,18),(a+29,0,-1,24,23),(a+74,0,-4,25,26),
                 (stop-36,0,-5,25,25),(stop,0,-7,19,21)],s.inset,power=.47)
        if deep:
            _profile(m,[(a+15,11),(a+133,2),(stop,-4),(stop-19,-47),
                        (a+118,-64),(a+72,-106),(a+69,low+4),(a+38,low+3)],
                     0,38,s.inset,5)
            _relief(m,[(a+40,-30),(a+124,-31),(a+86,-54),(a+53,-103)],
                    19,3,"rubber",1)
            _skin(m,[(a+24,0,13,15,9),(a+40,0,18,23,15),(a+107,0,19,25,14),
                     (a+140,0,10,20,12)],s.shell)
        else:
            _profile(m,[(a+14,8),(a+70,2),(a+79,-29),(a+54,-80),(a+79,-94),
                        (a+71,low+5),(a+35,low+4)],0,34,s.inset,4)
            _profile(m,[(a+53,-94),(stop-39,-34),(stop-26,-16),(stop,-17),
                        (stop-13,-42),(a+68,low+5),(a+43,low+6)],0,25,s.inset,3)
            if s.rear=="rake":
                _relief(m,[(a+28,10),(a+101,11),(a+118,6),(a+98,-14),(a+32,-15)],
                        24,3.8,"black",1.2)
                _relief(m,[(a+30,8),(a+102,9),(a+114,5),(a+97,-12),(a+34,-13)],
                        25.9,2.2,"glove",.9)
                _relief(m,[(a+34,-30),(a+68,-30),(a+55,-51),(a+38,-51)],
                        17,2.6,"black",1)
                for side in SIDES:
                    for i in range(6):
                        m.box((a+42+i*10,side*27,0),(5,1.7,12),"rubber",.7,rot=(0,-22,0))
                    m.box((a+50,side*18.5,-40),(19,2,5),"gunmetal",.85)
                _studs(m,a+89,13,-63,3.7)
                if s.key == "m4a1":
                    _field_stock(m,a,stop)
            elif s.key=="type20":
                _profile(m,[(a+25,16),(a+72,31),(a+143,31),(stop+7,14),
                            (a+92,6),(a+26,8)],0,38,"neutral_trim",4)
                _relief(m,[(a+28,9),(a+62,18),(a+123,17),(a+134,7),
                           (a+117,-10),(a+39,-12)],24,4,"rubber",1.5)
                _relief(m,[(a+32,8),(a+64,15),(a+121,14),(a+129,7),
                           (a+115,-7),(a+41,-9)],26,2,"gunmetal",.8)
                for side in SIDES:
                    for j in range(7):
                        m.box((a+56+j*9,side*27,3),(4,2,13),"black",.9,rot=(0,24,0))
                    m.rod((a+71,side*19,28),(a+132,side*19,28),1.1,"steel",n=10)
                _studs(m,a+44,27,0,3)
                _studs(m,a+116,27,4,3)
        _studs(m,a+49,19 if deep else 17,-57,4.6)
        for side in SIDES:
            if s.rear!="rake":
                for i in range(4):
                    m.box((a+46+i*20,side*25,-6),(13,2,4),"black",.92)
        for x in (-169,-158):
            _round(m,[(x-4,15),(x-3,19),(x+2,19),(x+3,15)],"black")


def _folding_trim(m,s):
    """Keep the compact open frame light; deepen the cheek on the long study."""
    a = s.heel
    heavy = s.key == "spear"
    if heavy:
        _profile(m,[(a+19,15),(a+150,20),(a+202,11),(a+191,-38),
                    (a+146,-45),(a+78,-104),(a+47,-119)],0,45,"canvas",5)
        _relief(m,[(a+34,2),(a+172,3),(a+155,-25),(a+60,-35)],
                23,3,"rubber",1.3)
        _relief(m,[(a+43,-3),(a+163,-3),(a+151,-21),(a+61,-30)],
                24,3,"glove",1.2)
        _studs(m,a+73,25,-17,7)
        for i in range(5):
            _studs(m,-246+i*14,20,1,3.2)
        _relief(m,[(-384,-44),(-331,-45),(-379,-89)],22,3,"glove",1.3)
    else:
        _relief(m,[(a+22,9),(-202,9),(-215,-4),(a+49,-9)],20,3,"gunmetal",1.2)
        _relief(m,[(a+40,6),(-213,6),(-222,1),(a+48,-5)],21.5,2,"black",.7)
        for side in SIDES:
            m.tube([(-321,side*13,-96),(-258,side*13,-85),(-176,side*13,-31)],
                   2.1,"gunmetal",n=10)
    for z,length in ((-17,17),(2,19),(22,16)):
        m.rod((-164,0,z-length/2),(-164,0,z+length/2),24,
              "gunmetal" if z==2 else "black",n=24)
    _studs(m,-164,24,2,5)


def _field_stock(m,a,stop):
    """Layer the cheek pad, sling eye and cast brace on the open frame."""
    _round(m,[(stop-5,17),(stop,20),(stop+6,19),(stop+9,16)],"black")
    _round(m,[(stop+4,19.2),(stop+6,19.2)],"steel")
    for side in SIDES:
        m.tube([(a+x,side*19,z) for x,z in
                ((29,-18),(32,-54),(47,-99),(63,-101),(74,-92))],2.8,"gunmetal")
        m.tube([(a+x,side*13,z) for x,z in
                ((70,-94),(118,-42),(126,-25))],2.4,"gunmetal")
        _profile(m,[(a+83,-25),(a+136,-22),(a+127,-39),(a+94,-42)],
                 side*17,8,"gunmetal",2)
        for i in range(6):
            m.box((a+98+i*5,side*21,-34+i*.28),(2,2,9),"black",.7,rot=(0,-18,0))
        m.tube([(a+x,side*22,z) for x,z in
                ((40,-58),(55,-57),(58,-61),(56,-65),(43,-66),(40,-58))],2,"steel")
        _stud(m,a+52,side*18,-82,5)


def _magazine(m, s):
    heavy = s.key in ("spear","scar_h")
    radius = 43 if heavy else 36
    wide = 21 if heavy else 18
    edge = "neutral_trim" if s.key=="type20" else "rubber"
    shade = s.inset if s.key in ("g36","scar_l","416a5") else "gunmetal"

    def curve(t):
        return 32+s.sweep*(.22*t+.78*t*t), -63-s.drop*t

    def ribbon(ts, w, h, color):
        rings = []
        for t in reversed(ts):
            x,z = curve(t)
            rings.append((x,0,z,w,h))
        _skin(m,rings,color,True,power=.34,n=24)

    ribbon([i/12 for i in range(13)],radius,wide,shade)
    ribbon([.934,.945,.995,1.006],radius+3,wide+2,"black")
    ribbon([.963,.974],radius+3.5,wide+2.4,"steel" if heavy else "gunmetal")
    if s.key in ("mcx", "g36", "scar_h"):
        for t in (.24,.49,.74):
            ribbon([t,t+.045],radius+1,wide+1,edge)
    for side in SIDES:
        for offset in (-.64,-.23,.27,.64):
            path = []
            for i in range(11):
                x,z = curve(.18+i*.071)
                path.append((x+radius*offset,side*(wide-.5),z))
            m.tube(path,2.15,"black" if heavy else edge,n=8)
        x,z = curve(.25)
        if s.key=="g36":
            # Raised moulding pads travel with the removable magazine.
            for t in (.35,.62):
                x,z = curve(t)
                m.box((x,side*18,z),(42,4,17),"rubber",1.8,rot=(0,12,0))
                for dx in (-13,13):
                    m.rod((x+dx,side*19,z-dx*.21),(x+dx,side*22,z-dx*.21),5,"gunmetal",n=14)
                    m.rod((x+dx,side*22,z-dx*.21),(x+dx,side*22.5,z-dx*.21),3,"black",n=12)
        elif s.key=="m4a1":
            m.box((x,side*(wide+1.9),z),(42,1.2,9),"canvas",.48,rot=(0,-6,0))
            for j in range(4):
                m.box((x-13+j*4,side*(wide+2.55),z-1+j*.45),(2,.42,5),"black",rot=(0,-7,0))
        elif s.key in ("727","type20","tx15"):
            m.box((x,side*(wide+1.7),z),(48,1.8,12),s.accent,.53,rot=(0,-6,0))


def _lower(m, s):
    rake = 38 if s.key in ("adar","tx15","m16a2") else 23
    palm = -108-rake
    leather = "leather" if s.key=="adar" else "rubber"
    _skin(m,[(palm,0,-181,22,14),(palm,0,-176,26,18),(palm+3,0,-163,25,19),
             (-107-rake*.64,0,-133,23,20),(-111,0,-98,24,19),(-110,0,-81,26,17),
             (-119,0,-66,35,18),(-117,0,-48,32,18)],leather,True,.65)
    _skin(m,[(palm,0,-185,22,16),(palm,0,-181,27,19),(palm,0,-176,27,18)],
          "black",True)
    _relief(m,[(palm-12,-168),(-123,-94),(-99,-96),(palm+14,-169)],19,2.8,
            "rust" if s.key=="adar" else "glove",1)
    for side in SIDES:
        if s.key in ("m16a2", "727", "416a5"):
            # Keep the raised texture inside the tapered grip insert.
            for i in range(11):
                t = i/10
                x, z = -111+(palm+114)*t, -102-58*t
                if s.key == "416a5":
                    for dx in (-5,5):
                        m.box((x+dx,side*20.6,z),(8,2,3.6),"black",.85,rot=(0,12,0))
                elif s.key == "727":
                    m.box((x,side*20.5,z),(18,1.7,2.5),"rubber",.7,rot=(0,-9,0))
                else:
                    for dx in (-7,-2.3,2.3,7):
                        m.box((x+dx,side*20.5,z),(3,1.7,3),"rubber",.52,rot=(0,45,0))
            continue
        if s.key in ("mcx", "spear"):
            # Follow the taper of the palm pad rather than the shared chevrons.
            heavy = s.key == "spear"
            for i in range(8 if heavy else 11):
                t = i / (7 if heavy else 10)
                x, z = -111-17*t, -101-54*t
                if heavy:
                    m.box((x,side*20.5,z),(18,2.4,4),leather,1,rot=(0,14,0))
                else:
                    for dx in (-6,0,6):
                        m.box((x+dx,side*20.5,z),(4,1.6,3.6),leather,.7,rot=(0,-18,0))
            continue
        for i in range(13):
            x = -111+(palm+111)*i/13
            for direction in (-1,1):
                m.box((x+direction*4.5,side*20.5,-102-i*4.65),
                      (9.8,1.6,1.95),leather,.63,rot=(0,direction*17,0))
    _studs(m,palm,20,-162,3.5)
    _profile(m,[(-107,-53),(-83,-75),(-72,-79),(-31,-79),(-18,-72),(-11,-51),
                (-2,-56),(-9,-77),(-26,-87),(-76,-87),(-96,-78)],0,15,s.shell,2)
    _profile(m,[(-67,-44),(-48,-51),(-53,-65),(-48,-72),(-58,-69),(-64,-60)],
             0,9,"rubber",1.5)


def _slab_detail(m, s, side):
    """Layered anodized panels. All shadows are sealed cosmetic insets."""
    heavy = s.key == "scar_h"
    y = side*26
    _profile(m,[(-148,23),(-137,32),(84,32),(97,19),(87,-9),
                (55,-20),(-117,-20),(-148,-10)],side*24,5,s.shell,2)
    for z in (24,28):
        m.box((-24,y,z),(213,2.8,2.3),s.shell,.65)
    # Interrupt the broad highlight with a dark channel and brushed lower edge.
    end = 46 if heavy else 25
    _profile(m,[(-115,12),(-108,18),(end,18),(end+6,13),(end,6),(-108,6)],
             side*26.6,1.7,"black",.7)
    m.box(((end-108)/2,side*27.5,7),(end+108,.65,1.2),"steel",.27)
    if side > 0:
        _profile(m,[(-87,5),(end,5),(end,-9),(-80,-9),(-87,-4)],
                 side*26.7,2,"gunmetal",.9)
        m.box((-37,y+side*2,-2),(69,1.4,7),"black",.65)
    else:
        for i in range(3 if heavy else 2):
            m.box((-86+i*14,y+side,0),(9,1.5,2.5),"neutral",.48)
        # Split the broad flat flank with a recessed, stamped inspection plate.
        _profile(m,[(-42,3),(34,3),(38,-1),(38,-13),(-42,-13)],
                 side*27,1.5,"black",.55)
        m.box((-2,side*28,-5),(74,1.2,13),"neutral_trim" if heavy else "canvas",.65)
        for x in (-35,31):
            _stud(m,x,side*28.6,-5,2.2)
        for i, width in enumerate((1,2,1,1,2,1,2)):
            m.box((-27+i*3,side*28.7,-5),(width,.45,8),"black")
        serial, faces = _type("B-18" if heavy else "A-04")
        points = [(12+side*u*11,side*(28.8+d*11),-5+v*11) for u,v,d in serial]
        m._surface("white",points,faces,smooth=False)
    for x in (-128,68):
        m.box((x,y,2),(19,5,36),s.inset,2.2)
        for z in (-8,12):
            _stud(m,x,side*28.5,z,4.4)
    for x in (-147,-141):
        m.box((x,y,2),(5,5,36),"rubber",1.1)
    m.box((-26,y,-16),(158,3.7,3.2),s.shell,.95)
    for i in range(4):
        m.box((3+i*13,side*23,-55),(6,2,11 if heavy else 6),s.inset,.8)


def _cast_detail(m, side):
    """Rounded forged silhouette with distinct near and far side relief."""
    _profile(m,[(-139,-20),(-122,-10),(66,-10),(79,-19),(66,-25),(-129,-25)],
             side*22.5,6,"gunmetal",2)
    if side > 0:
        _profile(m,[(-99,9),(-86,16),(-70,9),(-66,-10),(-82,-16),(-96,-9)],
                 27,12,"gunmetal",2.9)
        m.box((-14,27,1),(104,4,21),"black",1.8)
        m.box((-14,29,-1),(99,3,14),"gunmetal",1.1)
        for x in (-51,-15,21):
            m.rod((x-14,30,-9),(x+14,30,-9),2.1,"steel",n=12)
    else:
        _profile(m,[(-54,8),(-35,12),(-29,6),(-32,-20),(-50,-21)],
                 -26,6,"gunmetal",1.7)
        m.box((-42,-30,3),(17,5,15),"rubber",1.5)
        for z in range(-2,10,3):
            m.box((-42,-32.5,z),(14,1.4,1.5),"gunmetal",.44)
        m.box((-32,-23,-28),(42,5,8),"gunmetal",1.6)
    for x in (-138,69):
        _stud(m,x,side*25,-18,5.6)
    for i in range(3):
        m.box((-107+i*9,side*24,-26),(5,1.1,2),"neutral",.32)


def _carry_cast(m, side, finish):
    """Cast shoulders under the handle and a shallow raised inspection panel."""
    _cast_detail(m, side)
    _profile(m,[(-148,8),(-134,20),(-115,18),(-106,4),(-119,-10),(-142,-9)],
             side*24,8,finish,2)
    m.rod((-115,side*23,13),(58,side*23,13),2.5,"gunmetal",n=12)
    m.box((32,side*22,-61),(68,3,4),finish,1.1)
    for x in (0,62):
        m.box((x,side*22,-43),(5,4,39),finish,1.7,rot=(0,-6,0))
    _profile(m,[(-88,-28),(-69,-24),(-58,-27),(-58,-44),(-83,-47)],
             side*21,5,finish,1.6)
    _stud(m,-68,side*24,-35,4.6)
    if side < 0:
        m.box((16,-24,1),(73,4,12),"black",1.6)
        m.box((16,-26,2),(68,2,7),finish,.8)
        m.rod((-13,-27,4),(44,-27,4),.72,"steel",n=8)


def _patrol_cast(m, side):
    """Separate the high flat crown from the rounded casting below it."""
    _cast_detail(m, side)
    _profile(m,[(-144,9),(-131,26),(67,26),(75,16),(65,11),(-104,11),(-125,6)],
             side*23,5,"neutral_trim",2)
    m.rod((-124,side*25,23),(60,side*25,23),1.25,"gunmetal",n=10)
    _profile(m,[(-148,6),(-134,14),(-123,8),(-126,-9),(-143,-11)],
             side*25,8,"gunmetal",2)
    for x in (-141,-137,-133,-129):
        m.box((x,side*29,1),(2,1.5,11),"black",.5,rot=(0,16,0))
    _profile(m,[(-81,-26),(-54,-25),(-45,-38),(-57,-44),(-78,-41)],
             side*21,5,"gunmetal",2)
    _stud(m,-64,side*24,-33,5)
    _profile(m,[(-13,-25),(68,-25),(74,-54),(61,-71),(-1,-72),(-12,-60)],
             side*21,5,"gunmetal",1.6)
    _profile(m,[(-7,-29),(58,-29),(65,-50),(54,-65),(4,-65),(-6,-54)],
             side*23.5,2.2,"black",1)
    _profile(m,[(-4,-31),(55,-31),(62,-49),(52,-62),(6,-62),(-3,-53)],
             side*24.6,2.4,"neutral_trim",1)
    for x in (4,51):
        _stud(m,x,side*26,-37,2.7)
    for i in range(3):
        m.box((20+i*8,side*26,-47),(4,1.4,14),"rubber",.6,rot=(0,-21,0))
    m.box((28,side*26,-58),(27,1,1.6),"steel",.4)


def _folding_inset(m, s, side):
    """Different relief and station markings on the two folding silhouettes."""
    if s.key == "spear":
        _profile(m,[(-13,-25),(70,-21),(76,-60),(65,-77),(-3,-76),(-14,-62)],
                 side*21,5,s.inset,2)
        _profile(m,[(-6,-29),(63,-26),(68,-58),(57,-69),(4,-69),(-6,-59)],
                 side*23.5,2.6,"black",1.2)
        _profile(m,[(-3,-31),(60,-29),(65,-56),(55,-66),(7,-66),(-3,-57)],
                 side*25,2.4,s.shell,1)
        for x in (10,21,32):
            m.box((x,side*26.2,-46),(6,2,22),s.inset,.9,rot=(0,16,0))
        for x,z in ((3,-36),(55,-35),(54,-59),(10,-61)):
            _stud(m,x,side*26,z,2.5)
        m.box((30,side*24,-73),(57,3,3),"gunmetal",.8)
    else:
        _profile(m,[(-15,-28),(68,-22),(74,-53),(63,-66),(1,-71),(-11,-57)],
                 side*21,5,"gunmetal",1.6)
        _profile(m,[(-8,-32),(61,-27),(65,-49),(56,-60),(7,-64),(-6,-54)],
                 side*23.5,2.6,"black",1.2)
        _profile(m,[(-5,-34),(58,-30),(62,-48),(54,-57),(9,-61),(-3,-53)],
                 side*25,2,s.inset,.9)
        for i in range(5):
            m.box((35+i*4,side*26,-44),(2,1,15-i),s.shell,.45,rot=(0,-16,0))
        for x,z in ((3,-40),(55,-51)):
            _stud(m,x,side*26,z,3.3)
        m.box((18,side*26,-46),(16,1,6),"black",.55)
        m.box((18,side*26.6,-46),(10,.7,2),"steel",.25)


def _folding_panels(m,s,side):
    heavy = s.key == "spear"
    upper = 32 if heavy else 21
    _profile(m,[(-146,upper-8),(-128,upper),(74,upper),(86,upper-11),
                (76,-13),(-40,-16),(-76,-24),(-134,-21)],side*24,5,s.shell,2)
    m.box((-31,side*26,upper-4),(196,3,3),s.inset,.9)
    if heavy and side < 0:
        _profile(m,[(-121,10),(-114,19),(67,19),(70,12),(61,6),(-115,6)],
                 -27,3,"black",1.3)
        m.box((-16,-29,9),(153,2,2),"gunmetal",.55)
        m.rod((-82,-26,12),(-82,-40,12),5,"gunmetal",n=16)
        m.box((-90,-39,12),(27,7,11),"rubber",2.3)
        for i in range(5):
            m.box((-99+i*4,-42.5,12),(1.6,1,7),"gunmetal",.4)
    elif side > 0:
        m.box((-17,27,1),(114,4,19),"black",1.9)
        m.box((-17,29,0),(106,3,14),"gunmetal",1.4)
        m.rod((-70,30,-8),(34,30,-8),2,"steel",n=10)
    else:
        _profile(m,[(-95,6),(-87,12),(58,12),(46,3),(-87,0)],-27,2,"gunmetal",.9)
        for i in range(6):
            m.box((-73+i*7,-28,6),(4,1,2),"neutral",.35)
    _profile(m,[(-61,2),(-51,5),(-43,-1),(-41,-34),(-58,-30)],
             side*27,5,"gunmetal",1.4)
    for i in range(4):
        m.box((-52,side*30,-3-i*3),(13,2,1.6),"rubber",.55)
    for x in (-134,66):
        _stud(m,x,side*27,-7,5)
    _folding_inset(m,s,side)
    for i in range(3):
        m.box((-105+i*10,side*21,-29),(5,1,2),"white" if i<2 else "rust",.4)


def _loop_cast(m, side):
    # The polymer shell is continuous up to the spine, with a separate hinge collar.
    _profile(m,[(-148,12),(-130,21),(78,21),(89,10),(83,-14),(13,-17),
                (-12,-26),(-122,-24),(-144,-16)],side*23,5,"glove",2)
    m.box((-24,side*25,17),(205,3,4),"rubber",1)
    for z in (-14, 8):
        m.rod((-153,side*19,z-9),(-153,side*19,z+9),7,"gunmetal",n=16)
    m.rod((-153,side*19,-6),(-153,side*19,0),6,"steel",n=14)
    _profile(m,[(-134,10),(-123,13),(-96,10),(-102,-11),(-127,-13)],
             side*26,4,"rubber",1.6)
    for j in range(4):
        m.box((-126+6*j,side*28,0),(2,1.2,13),"black",.5,rot=(0,16,0))
    if side < 0:
        _profile(m,[(-76,9),(43,9),(51,4),(47,-10),(-71,-10),(-80,-4)],
                 -26,2,"black",.9)
        m.box((-10,-27,0),(103,2,14),"gunmetal",.9)
        m.box((-7,-28,5),(94,.7,1.2),"steel",.29)
        m.box((-75,-28,-1),(12,7,27),"rubber",2,rot=(0,13,0))
    else:
        m.box((-17,26,0),(124,2,12),"rubber",.9)
        for j in range(8):
            m.box((-59+j*5,27,0),(2,1,5-j%3),"neutral",.4)
    _stud(m,69,side*26,0,4.5)
    _stud(m,-97,side*22,-39,9)
    m.box((-109,side*25,-43),(27,5,8),"gunmetal",2,rot=(0,-17,0))
    for j in range(3):
        m.box((-113+j*8,side*21,-27),(4,2,2),"red" if j else "neutral",.55)
    for x in (1,56):
        m.box((x,side*23,-46),(5,4,37),"rubber",1.6,rot=(0,-7,0))
    m.box((29,side*23,-64),(59,3,4),"rubber",1)


def _main_shell(m, s):
    high = s.key in ("scar_l","scar_h","416a5","spear")
    top = 35 if high else 24
    h = (top+30)/2
    _skin(m,[(-159,0,-3,16,19),(-151,0,h-30,22,h-4),(-139,0,h-30,24,h),
             (64,0,h-30,24,h),(87,0,h-30,23,h-2),(99,0,0,20,21)],s.shell,power=.33)
    _profile(m,[(-149,-13),(79,-13),(82,-64),(72,-73),(-8,-79),(-18,-57),
                (-104,-53),(-122,-65),(-139,-54)],0,41,s.inset,4)
    if s.key == "spear":
        _profile(m,[(-11,-68),(79,-68),(85,-78),(83,-86),(-12,-86),(-15,-79)],
                 0,48,"gunmetal",2)
    elif s.key == "mcx":
        _profile(m,[(-10,-68),(79,-65),(77,-75),(69,-78),(-9,-81)],0,44,"black",1.5)
    elif s.key == "416a5":
        _profile(m,[(-10,-66),(75,-66),(85,-78),(82,-85),(-12,-85),(-15,-78)],
                 0,49,"gunmetal",2)
        m.box((35,0,-80),(94,50,3),"black",1)
    elif s.key == "m16a2":
        _profile(m,[(-9,-69),(79,-66),(80,-78),(72,-81),(-10,-81)],0,43,"gunmetal",1.5)
    else:
        _profile(m,[(-12,-66),(80,-73),(82,-83),(-12,-81)],0,45,"rubber",2)
    long = s.key in ("type20","mcx","scar_h","g36")
    carry = s.key in ("727","m16a2")
    if s.key in ("m4a1","tx15") or carry:
        _skin(m,[(-144,0,-1,20,16),(-135,0,-1,26,20),(-100,0,-1,27,22),
                 (58,0,-1,27,22),(73,0,-1,25,20),(89,0,-1,19,18)],"gunmetal",power=.79)
    for side in SIDES:
        if not carry and s.key not in ("m4a1","tx15","416a5","mcx","spear","g36"):
            _profile(m,[(-142,-10),(-135,top-10),(-102,top-4),(57,top-4),
                        (72,top-13),(64,-12),(-74,-17),(-93,-27),(-134,-27)],
                     side*23.5,4,s.shell,1.6)
        if s.key not in ("mcx","spear","416a5"):
            _profile(m,[(-16,-27),(65,-21),(72,-62),(-4,-68)],side*20.8,4,
                     s.inset,1.4)
        if s.key == "g36":
            _loop_cast(m,side)
            continue
        if carry:
            _carry_cast(m,side,s.shell)
        elif s.key in ("scar_l","scar_h"):
            _slab_detail(m,s,side)
        elif s.key == "416a5":
            _patrol_cast(m,side)
        elif s.key in ("mcx","spear"):
            _folding_panels(m,s,side)
        elif s.key in ("m4a1","tx15"):
            _cast_detail(m,side)
            # Raised casting ribs and a narrow shadow seam below the rounded crown.
            m.box((-33,side*24,-15),(208,3,3),"black",.85)
            m.rod((-126,side*25,13),(61,side*25,13),1.6,"gunmetal",n=12)
            _profile(m,[(-145,8),(-129,16),(-114,12),(-104,-9),(-118,-14),(-138,-12)],
                     side*26,8,"gunmetal",2)
            for i in range(5):
                m.box((-132+i*4,side*30,1),(2,1.5,13),"black",.48,rot=(0,19,0))
            _profile(m,[(-82,-27),(-73,-23),(-57,-26),(-52,-46),(-78,-47)],
                     side*21,5,"gunmetal",1.7)
            _stud(m,-68,side*24,-35,4.1)
            for x in (0,60):
                m.box((x,side*23,-47),(4,4,39),"gunmetal",1.5,rot=(0,-6,0))
            m.box((33,side*23,-64),(62,3,3),"gunmetal",1)
            if side < 0:
                _profile(m,[(-22,6),(-15,9),(45,9),(52,5),(47,-5),(-20,-5)],
                         -27,2,"black",.9)
                m.box((15,-28,2),(57,2,9),"gunmetal",.85)
                m.box((22,-29,4),(40,.7,1),"steel",.27)
                _stud(m,40,-29,1,3)
                for j in range(3):
                    m.box((-101+j*7,-24,-31),(4,.8,2),"neutral",.32)
        if carry or s.key in ("m4a1","tx15","416a5","scar_l","scar_h","mcx","spear"):
            _stud(m,-95,side*22,-39,8)
            m.box((-105,side*24,-42),(25,5,7),"black",1.7,rot=(0,-15,0))
            continue
        m.box((-38,side*25.6,top-8),(146,1.3,1.9),"steel",.4)
        # Stamped metal surround with a dark reveal and a rolled lower lip.
        left = -93 if long else -76
        right = 38 if long else 29
        _profile(m,[(left,-7),(left-4,6),(left+2,13),(right-5,13),
                    (right,9),(right,-6),(right-5,-10),(left+6,-10)],
                 side*26,3.4,"black",1.3)
        _profile(m,[(left+5,-4),(left+3,6),(left+8,10),(right-9,10),
                    (right-4,6),(right-5,-5),(left+12,-6)],
                 side*27.8,2.4,"gunmetal" if side<0 else s.shell,1.05)
        mid = (left+right)/2
        m.box((mid,side*29,7),(right-left-22,1.1,1.4),"black",.5)
        for start,end in ((left+8,mid-9),(mid-7,mid+7),(mid+9,right-6)):
            m.rod((start,side*28,-8),(end,side*28,-8),2.3,"gunmetal",n=12)
        _stud(m,left+10,side*29,1,2.6)
        _stud(m,right-11,side*29,1,2.6)
        for j in range(5):
            m.box((-130+j*5,side*26,-1),(2.7,2.5,14-j),"black",.9,rot=(0,22,0))
        m.box((-57,side*21,-38),(24,2,10),"black",.9)
        for j in range(8):
            m.box((-66+j*2.5,side*22.1,-38),(1.2,.5,3+(j%3)),"neutral",.2)
        m.box((-102,side*20.6,-34),(32,6,13),"rubber",2.2,rot=(0,-12,0))
        for i in range(5):
            m.box((-114+i*5,side*24,-36+i),(2,1.2,8),"gunmetal",.46)
    for x,y,z,r in ((-134,25.5,-16,4),(-79,21,-35,4.8),(-27,21,-32,3.2),
                    (56,25.5,4,4.8),(58,23,-58,3.8),(-3,23,-61,3.7)):
        # The carry-handle cast already has a larger rear pin at this shoulder.
        if s.key in ("mcx","spear","416a5") and z < -50:
            continue
        if not (carry and x == -134):
            _studs(m,x,y,z,r)
    _lower(m,s)
    return top


# Painted contours for the long side. Each key pose is fraction, half breadth,
# lower edge and crown; the intermediate ridges follow the same changing skin.
CONTOURS = {
    "flute": ((0,24,-25,23),(.08,29,-32,28),(.88,21,-22,19),(1,18,-18,17)),
    "drum": ((0,21,-23,20),(.10,30,-30,27),(.90,27,-27,24),(1,20,-21,19)),
    "step": ((0,21,-26,23),(.1,26,-30,24),(.70,27,-30,24),(.77,21,-24,19),(1,21,-24,19)),
    "square": ((0,23,-30,34),(.08,26,-34,35),(.94,26,-34,35),(1,24,-32,32)),
    "slope": ((0,25,-40,24),(.18,28,-44,24),(.68,27,-38,24),(.95,21,-17,24),(1,19,-11,20)),
    "keel": ((0,27,-36,35),(.21,29,-41,35),(.84,29,-37,35),(.96,26,-30,31),(1,20,-21,22)),
    "scallop": ((0,21,-28,35),(.08,24,-32,35),(.64,24,-25,35),(.82,22,-17,29),(1,20,-19,26)),
    "ledge": ((0,24,-39,35),(.14,28,-45,35),(.78,28,-45,35),(.83,25,-29,35),(1,25,-29,35)),
    "sail": ((0,22,-33,22),(.14,26,-44,22),(.85,27,-54,17),(.96,24,-18,15),(1,18,-13,13)),
    "tier": ((0,22,-28,24),(.1,24,-34,24),(.36,24,-34,24),(.42,26,-26,24),
             (.76,26,-26,24),(.81,21,-18,24),(1,21,-18,24)),
    "carve": ((0,20,-24,15),(.09,26,-37,18),(.23,27,-41,16),(.76,23,-33,13),
              (.94,21,-25,9),(1,16,-13,8)),
    "lace": ((0,21,-23,24),(.08,21,-21,24),(.97,18,-17,24),(1,16,-15,20)),
}


def _folding_shell(m, sections, finish, power, section, shape):
    """Recess the two rows into the tapered skin rather than floating dark tiles."""
    short = shape == "slope"
    shell, cuts = Model(), Model()
    _skin(shell, sections, finish, power=power, n=36)
    columns = 7 if short else 9
    openings = 0
    for upper in (True, False):
        row = (10 if upper else -14) if short else (15 if upper else -8)
        for j in range(columns):
            if short and not upper and j == columns-1:
                continue  # Leave the tapered end solid.
            x = section(.13+.745*j/(columns-1))[0]
            outline = []
            for sign in (1,-1):
                for i in range(9):
                    angle = tau*(i-4)/16
                    dx = sign*((5.7 if short else 8.2)+4.5*cos(angle))
                    dz = sign*4.5*sin(angle)
                    outline.append((x+dx,row+dz+(.17*dx if short else 0)))
            _profile(cuts,outline,0,80,"black")
            openings += 1
        # Keep backing inside the silhouette at the narrow nose.
        end = section(.8 if short and not upper else .92)[0]
        m.box(((end+87)/2,0,row),(end-87,23,16),"black",1.8)
    _cut_shell(m,shell,cuts,finish,openings,shape)


def _vented_shell(m, sections, finish, power, section, shape):
    """Cut only the isolated outer skin, before adding ribs or weathering."""
    shell, vents = Model(), Model()
    _skin(shell, sections, finish, power=power, n=36)
    count = {"sail":6, "ledge":7, "scallop":5, "lace":17, "tier":7, "square":20}[shape]
    for j in range(count):
        x = section(.18+.62*j/(count-1))[0]
        if shape == "square":
            x = 117+(j%10)*22
            vents.box((x,0,19 if j<10 else -19),(16,80,9),"black",2.8)
        elif shape == "tier":
            x = section(.13+.745*j/(count-1))[0]
            outline = []
            for sign in (1,-1):
                for i in range(9):
                    angle = tau*(i-4)/16
                    dx = sign*(7+4.5*cos(angle))
                    outline.append((x+dx,7+sign*4.5*sin(angle)-.28*dx))
            _profile(vents,outline,0,80,"black")
        elif shape == "lace":
            # Stagger the highlights on the two rows of rounded reveals.
            upper = j >= 9
            x = section(.14+.09*(j-8.5 if upper else j))[0]
            center = 11 if upper else -3
            radius = 3.8
            outline = []
            for sign in (1,-1):
                for i in range(9):
                    angle = tau*(i-4)/16
                    dx = sign*((5.5 if upper else 8)+radius*cos(angle))
                    dz = sign*radius*sin(angle)
                    outline.append((x+dx,center+dz+(.16*dx if upper else 0)))
            _profile(vents,outline,0,80,"black")
        elif shape == "sail":
            vents.rod((x,-40,-1),(x,40,-1),9.8,"black",n=24)
        else:
            vents.box((x,0,15),(19,80,8),"black",2.8)

    _cut_shell(m, shell, vents, finish, count, shape)
    # Shadowed inset, well behind both lips.
    if shape == "square":
        for z in (-19,19):
            m.box((216,0,z),(225,24,14),"black",2)
            for side in SIDES:
                m.rod((106,side*12,z-3),(326,side*12,z-3),1,"gunmetal",n=8)
    elif shape == "sail":
        m.box((206,0,-1),(205,17,24),"black",2)
    elif shape == "tier":
        m.box((198,0,7),(218,22,19),"black",2)
        for side in SIDES:
            m.rod((92,side*11,5),(305,side*11,5),1.1,"gunmetal",n=10)
    elif shape == "lace":
        m.box((section(.5)[0],0,4),(280,23,26),"black",3)
        for side in SIDES:
            m.rod((105,side*11,-6),(380,side*11,-6),1.5,"steel",n=10)
    else:
        m.box((section(.5)[0],0,15),(section(.87)[0]-section(.13)[0],27,15),"black",2)


def _fore(m,s):
    shape = CONTOURS[s.fore]
    soft = s.fore in ("flute","drum","carve")
    power = .81 if soft else .41

    def section(t, swell=0):
        for (a,*p),(b,*q) in zip(shape,shape[1:]):
            if t <= b:
                w,lo,hi = [u+(v-u)*(t-a)/(b-a) for u,v in zip(p,q)]
                return 75+t*(s.cuff-75),0,(lo+hi)/2,w+swell,(hi-lo)/2+swell
        raise ValueError(t)

    def rib(t, step, lift, color):
        _skin(m,[section(t,-.6),section(t+step*.18,lift),section(t+step*.82,lift),
                 section(t+step,-.6)],color,power=power,n=20)

    body = s.inset if soft or s.fore in ("sail","step") else s.shell
    sections = [section(row[0]) for row in shape]
    if s.fore in ("slope","keel"):
        _folding_shell(m,sections,body,power,section,s.fore)
    elif s.fore in ("sail","scallop","ledge","lace","tier","square"):
        _vented_shell(m,sections,body,power,section,s.fore)
    else:
        _skin(m,sections,body,power=power,n=36)
    rib(.008,.049,1.8,"black")
    rib(.943,.049,1.9,"gunmetal")
    if s.fore == "lace":
        rib(.083,.013,1.2,"steel")
        for t in (.065,.92):
            x,_,_,w,_ = section(t)
            _studs(m,x,w,1,4)
        for j in range(18):
            x,_,z,w,h = section(.118+.043*j)
            m.box((x,0,z-h),(4,22,4),"gunmetal",1.4)
    elif s.fore == "tier":
        _relief(m,[(98,-6),(246,-6),(239,-20),(167,-21),(154,-29),(108,-29)],
                25,5,"neutral_trim",2)
        for x in (112,154,197,231):
            _studs(m,x,27,-13,3)
        for side in SIDES:
            for x in (133,176,214):
                m.box((x,side*27.5,-13),(21,2,6),"black",.9)
            for j in range(5):
                m.box((278+j*6,side*21,-9),(3,2,9),"rubber",.7,rot=(0,18,0))
        for j in range(9):
            m.box((98+j*7,0,-34),(4,23,5),"gunmetal",1.1)
    elif s.fore in ("flute","drum","step"):
        count = {"flute":20,"drum":16,"step":8}[s.fore]
        limit = .57 if s.fore=="step" else .85
        for j in range(count):
            rib(.077+limit*j/count,limit*.57/count,2.5,
                "glove" if s.fore=="step" else "rubber")
        if s.fore == "drum":
            rib(.04,.029,2.8,"black")
            rib(.93,.032,2.8,"black")
            for side in SIDES:
                m.tube([(x,side*(w+2.25),z) for x,_,z,w,_ in
                        (section(t) for t in (.08,.1,.9,.92))],1.1,"black",n=8)
        elif s.fore=="step":
            # Recessed olive cover with a separate gasket and worn end tabs.
            _relief(m,[(96,-8),(106,10),(190,10),(206,-6),(199,-15),(106,-15)],
                    28,3,"black",1.1)
            _relief(m,[(99,-8),(109,8),(188,8),(203,-6),(198,-13),(109,-13)],
                    29,4,"meg",1.7)
            _studs(m,114,31,-2,3)
            _studs(m,188,31,-2,3)
            for side in SIDES:
                m.rod((112,side*30.6,6),(184,side*30.6,6),.65,"neutral_trim",n=8)
                for j in range(7):
                    x = 126+8*j
                    m.box((x,side*31,-3),(5,1.8,14),"black",.7,rot=(0,19,0))
                    m.box((x,side*32,-3),(3,1.8,11),"neutral_trim",.7,rot=(0,19,0))
                for j in range(4):
                    x = 227+9*j
                    m.box((x,side*21,-3),(6,2,16),"black",.8,rot=(0,12,0))
                    m.box((x,side*22,-3),(3.7,1,12),"gunmetal",.4,rot=(0,12,0))
        else:
            for side in SIDES:
                for j in range(10):
                    x,_,z,w,h = section(.1025+j*.085)
                    m.ell((x,side*w*.81,z+h*.64),(6.1,3.2,3.9),"black",n=10)
    elif s.fore == "square":
        # The grooves between the teeth stay visible in the small inventory render.
        for side in SIDES:
            m.box((213,side*26,0),(222,6,16),"black",2)
            for j in range(20):
                m.box((109+j*11,side*30,0),(7,6,20),"gunmetal",1.45)
            for x in (93,330):
                _stud(m,x,side*27,0,6)
        m.box((213,0,-34),(222,16,4),"black",1)
        for j in range(20):
            m.box((109+j*11,0,-37),(7,20,5),"gunmetal",1.25)
    elif s.fore == "carve":
        for t in (.096,.882):
            rib(t,.041,2.1,"gunmetal")
        for side in SIDES:
            m.tube([(x,side*(w-.7),z-3) for x,_,z,w,h in
                    (section(t) for t in (.144,.23,.76,.875))],1.9,"rust")
            for j in range(9):
                x,_,z,w,h = section(.254+j*.052)
                m.ell((x,side*w*.79,z+h*.64),(4.7,3.8,5.8),"rubber",n=12)
    elif s.fore == "sail":
        _relief(m,[(103,-12),(296,-21),(286,-46),(116,-36)],
                26.1,2.8,"rubber",1.1)
        for side in SIDES:
            for j in range(3):
                m.box((202,side*27.4,-20-j*6),(166,2.5,2.6),"glove",.85,rot=(0,3,0))
            _stud(m,109,side*27,-23,5)
        for j in range(13):
            x,_,z,w,h = section(.183+j*.047)
            m.box((x,0,z-h),(5,25,4),"rubber",1.6,rot=(0,3,0))
    elif s.fore in ("scallop","ledge"):
        heavy = s.fore == "ledge"
        end = 273 if heavy else 231
        y = 28 if heavy else 24
        z = -12 if heavy else -6
        for side in SIDES:
            m.box(((end+99)/2,side*y,z),(end-99,7,19),"rubber",2)
            for x in range(113,end-9,10):
                m.box((x,side*(y+4),z),(6,5,16),"gunmetal",1.3)
            for x in (104,end-5):
                _stud(m,x,side*(y+4),z,4)
        floor = -45 if heavy else -29
        m.box(((end+96)/2,0,floor),(end-96,22,10),"black",2)
        for x in range(103,end-4,10):
            m.box((x,0,floor-6),(6,25,6),"gunmetal",1.3)
    else:
        if s.fore=="slope":
            _relief(m,[(91,-28),(213,-25),(198,-36),(110,-43)],24,6,"rubber",2)
            for x in (106,193):
                _studs(m,x,27,-32,3.2)
            for j in range(8):
                m.box((121+j*8,0,-3),(4,58,11),"gunmetal",1,rot=(0,18,0))
            _studs(m,245,26,-4,4.2)
        if s.fore=="keel":
            _relief(m,[(100,-25),(376,-24),(350,-31),(121,-35)],27,4,"glove",1.1)
            for i in range(14):
                m.box((123+i*16,0,-39),(9,22,6),"gunmetal",1.6)
            for x in (103,374):
                _studs(m,x,29,0,5.4)


def _carry_sights(m, crest, x):
    """Keep the centre open on the first-person camera axis."""
    eye = crest + 10.5
    for depth, radius, finish in ((-132,1.65,"gunmetal"),(-129,2,"black")):
        m.tube([(depth,6.5*cos(i*tau/32),eye+6.5*sin(i*tau/32))
                for i in range(33)],radius,finish,n=10)
    for side in SIDES:
        _profile(m,[(-141,crest-5),(-140,eye+3),(-134,eye+6),
                    (-122,eye+2),(-111,crest+1),(-116,crest-6)],
                 side*12,4,"gunmetal",1)
        m.rod((-129,side*14,crest-12),(-129,side*19,crest-12),9,"black",n=24)
        for i in range(18):
            a = i*tau/18
            px, pz = -129+9*cos(a), crest-12+9*sin(a)
            m.rod((px,side*15,pz),(px,side*19,pz),.8,"gunmetal",n=6)
        _stud(m,-129,side*19,crest-12,4)
        m.rod((x,side*7,63),(x,side*10,eye+4),2.3,"gunmetal",n=12)
    m.rod((x,0,62),(x,0,eye-2),2.1,"black",r2=1.45,n=12)
    m.rod((x,0,eye-3),(x,0,eye-2),1.5,"neutral",n=12)


def _crown(m,s,top):
    if s.key in ("g36","727","m16a2"):
        long = s.key=="g36"
        right = {"g36":265, "727":24, "m16a2":62}[s.key]
        crest = {"g36":88, "727":66, "m16a2":75}[s.key]
        r = right
        _profile(m,[(-141,16),(-139,crest-13),(-128,crest), (r-41,crest),
                    (r-31,crest-5),(r,23),(r-5,15),(r-21,15),(r-48,crest-17),
                    (-107,crest-17),(-115,crest-26),(-117,16)],0,28,s.shell,3)
        _profile(m,[(-135,crest-8),(r-34,crest-8),(r-45,crest+5),
                    (-131,crest+5)],0,31,"rubber" if long else "gunmetal",2.5)
        for side in SIDES:
            m.box(((r-170)/2,side*15.3,crest-2),(r+72,1.3,3.1),s.inset,.55)
        _studs(m,-129,14,crest-19,4)
        if long:
            _relief(m,[(-137,29),(-133,74),(-120,81),(-106,81),(-117,67),(-119,29)],
                    14,4,"glove",1.5)
            for side in SIDES:
                m.box((40,side*15,77),(267,3,4),"gunmetal",1.2)
                for x in (-87,167):
                    _stud(m,x,side*16,83,3.3)
                m.box((-113,side*12,99),(31,3,6),"rubber",1.2)
                m.rod((-108,side*13,99),(-108,side*17,99),5,"gunmetal",n=16)
            _profile(m,[(-142,crest+3),(-126,crest+18),(-90,crest+18),
                        (-82,crest+2)],0,23,"gunmetal",2)
            m.box((r-64,0,crest+11),(18,22,13),"rubber",2)
        else:
            x = s.cuff+12
            _profile(m,[(x-27,8),(x-9,56),(x+2,64),(x+10,63),(x+32,10),
                        (x+18,5),(x+2,43),(x-13,7)],0,16,"gunmetal",2)
            m.box((x+1,0,61),(12,21,16),"black",2)
            _carry_sights(m,crest,x+1)
            _round(m,[(x-20,14),(x-16,17),(x+33,17),(x+36,13)],"black")
        return
    if s.key=="adar":
        _profile(m,[(-141,13),(-126,34),(-47,34),(37,23),(55,14)],0,24,"gunmetal",3)
        _profile(m,[(298,7),(310,42),(323,48),(344,4)],0,16,"gunmetal",3)
        return
    end = {"m4a1":71,"mcx":266,"spear":350,"scar_h":309,"type20":257}.get(s.key,s.cuff-30)
    start = -139
    m.box(((start+end)/2,0,top+.6),(end-start,24,7),"gunmetal",1.6)
    for j in range(start+6, end-3, 11):
        if s.key=="type20" and 25<j<106:
            continue
        m.box((j,0,top+6),(7,26,6),"gunmetal",1.25)
    for x in (-108,s.cuff-29):
        z = top if x<0 else CONTOURS[s.fore][-2][-1]
        if s.key=="m4a1" and x>0:
            _profile(m,[(x-6,10),(x+16,52),(x+31,56),(x+41,5),
                        (x+27,4),(x+22,33),(x+8,6)],0,20,"gunmetal",2)
            continue
        m.box((x,0,z+8),(29,28,19),"black",3)
        for side in SIDES:
            m.box((x-6,side*9,z+20),(10,5,16),"gunmetal",1.9,rot=(0,12,0))
        _studs(m,x+3,14,z+10,3.1)


def _cap(m,s):
    """A solid nose with nested, flat discs, never a through-opening."""
    r = 14 if s.key in ("scar_h","spear") else 10
    a,b = s.cuff-9,s.nose
    _round(m,[(a,r+4),(a+16,r+4),(a+20,r),(b-37,r),(b-34,r+2)],"gunmetal")
    for x in (a+13,b-44):
        _round(m,[(x,r+.9),(x+3,r+1.1)],"steel",n=24)
    _round(m,[(b-42,r),(b-38,r+4),(b-32,r+6),(b-6,r+6),
              (b-3,r+5),(b-1,r+3)],"black")
    _round(m,[(b-6,r+6.2),(b-4,r+6.2),(b-1,r+4)],"gunmetal")
    _round(m,[(b-1.1,r+1),(b-.5,r+1)],"steel")
    _round(m,[(b-.6,r*.81),(b,r*.81)],"black")
    for i in range(8):
        a = tau*i/8
        m.box((b-20,(r+5.8)*cos(a),(r+5.8)*sin(a)),(16,2.2,4),"gunmetal",.9,
              rot=(i*45,0,0))


def _field_issue(m, code="C-07"):
    """Faded unit print above a torn, separately applied inventory strip."""
    _relief(m, [(8,-46),(49,-46),(48,-50),(50,-52),(47,-59),(11,-59),
                (8,-55),(10,-52)], 23, 1.1, "leather", .22)
    _relief(m, [(9,-47),(48,-47),(45,-50),(48,-52),(46,-57),(16,-58),
                (14,-56),(12,-57),(10,-55),(12,-52)], 23.43, .44, "white", .08)
    for side in SIDES:
        # The FBX conversion reverses screen right on the near face.
        for legend, x, y, z, size, ink in (
                ("M.E.G.", 28, 22.91, -39, 13, "patch"),
                (code, 29+side*7, 23.72, -52, 8, "black")):
            verts, faces = _type(legend)
            points = [(x+side*u*size, side*(y+d*size), z+v*size) for u,v,d in verts]
            m._surface(ink, points, faces, smooth=False)
        for i, width in enumerate((1.4,.6,1.1,.5,1.6,.7)):
            m.box((29+side*(i*1.9-14), side*23.72,-52), (width,.42,6), "black")


def _carry_marks(m, compact):
    """A torn quartermaster tag on the short model; ink directly on the long one."""
    if compact:
        _relief(m,[(8,-37),(50,-34),(51,-46),(48,-49),(51,-52),(15,-55),
                   (10,-53),(12,-49),(8,-46)],23,.65,"canvas",.18)
        _relief(m,[(9,-38),(49,-35),(50,-46),(46,-49),(48,-51),(16,-54),
                   (12,-52),(14,-49),(10,-46)],23.4,.36,"white",.1)
    for side in SIDES:
        lines = (("C-27", -43, 10),) if compact else (("M.E.G.", -38, 10),("L0  162", -50, 7))
        for text, z, scale in lines:
            verts, faces = _type(text)
            y = 23.65 if compact else 22.86
            points = [(29+side*u*scale,side*(y+d*scale),z+(v+.075*side*u if compact else v)*scale)
                      for u,v,d in verts]
            m._surface("black" if compact else "neutral",points,faces,smooth=False)
        if compact:
            for x in (18,22,24,29,32,34,38,40):
                m.box((x,side*23.67,-50+(x-29)*.075),(1,.48,2.6),"black")
        else:
            for x in (11,46):
                m.box((x,side*22.9,-44),(1,.6,17),"black",.2)


def _mark(m,s,index):
    """Worn paper and abstract station tally marks, never manufacturer's marks."""
    if s.key in ("mcx","spear","416a5"):
        return  # Sculpted insets replace the flat tally plate.
    if s.key in ("727","m16a2"):
        return _carry_marks(m,s.key=="727")
    if s.key=="m4a1":
        _field_issue(m)
    elif s.key in ("g36","adar","tx15"):
        _field_issue(m, {"g36":"D-12","adar":"A-03","tx15":"B-19"}[s.key])
    else:
        for side in SIDES:
            m.box((23,side*23,-45),(41,1.2,16),"rubber",.5)
            for i in range(5):
                tall = (index+1) & (1 << i)
                m.box((10+6*i,side*23.8,-45),(3.3,.9,11 if tall else 4),
                      s.accent if tall else "neutral",rot=(0,8,0))


def _edge_wear(m, surface, faces, side, rng):
    """Sample exposed bevels, not fixed coordinates shared by every model."""
    def sample(x,z):
        p,n,i,_ = surface.ray_cast((x,side*66,z),(0,-side,0))
        if p is None or side*p.y < 6:
            return None
        return p,n,faces[i]

    for _ in range(1400):
        x,z = rng.uniform(-355,330), rng.uniform(-76,27)
        hit = sample(x,z)
        if not hit:
            continue
        p,n,base = hit
        if not .38 < abs(n.y) < .95 or base not in ("black","steel","gunmetal"):
            continue
        # Follow the projected tangent and reject edges that cross a seam.
        length = rng.uniform(1.1,5.2)
        scale = length/(n.x*n.x+n.z*n.z)**.5
        dx,dz = -n.z*scale,n.x*scale
        width = rng.uniform(.19,.55)/length
        outline = []
        for t,w in ((-.6,0),(-.18,1),(.4,.32),(.6,0),(.1,-.73),(-.31,-.39)):
            corner = sample(x+t*dx-w*width*dz,z+t*dz+w*width*dx)
            if not corner or corner[2]!=base or abs(corner[0].y-p.y) > 1.1:
                break
            outline.append(corner[0])
        else:
            # Shallow closed flakes avoid the specular ridges of round tubes.
            points = [(v.x,v.y+side*offset,v.z) for offset in (-.2,.12) for v in outline]
            polygons = [tuple(range(6)),tuple(range(11,5,-1))]
            for i in range(6):
                j = (i+1)%6
                polygons.append((i,i+6,j+6,j))
            m._surface("gunmetal" if base=="steel" else "steel",points,polygons,smooth=False)


def _weather(m,s,index):
    """Keep timber grain separate from chipped metal."""
    rng = Random(s.key)
    surface = BVHTree.FromBMesh(m.bm)
    finishes = tuple(m.slots)
    faces = [finishes[f.material_index] for f in m.bm.faces]
    for side in SIDES:
        _edge_wear(m,surface,faces,side,rng)
    if s.key != "adar":
        return
    rng = Random(317+index)

    def stroke(x,z,run,rise,radius,finish,side,wave=0):
        points = []
        for i in range(6):
            t = i/5
            p,_,_,_ = surface.ray_cast((x+run*t,side*66,z+rise*t+wave*sin(t*tau)),(0,-side,0))
            if p is None or side*p.y < 5 or (points and abs(p.y-points[-1].y)>3):
                return
            points.append(p)
        m.tube(points,radius,finish,n=5)

    for side in SIDES:
        for a,b,lo,hi in ((s.heel+40,-183,-67,10),(96,294,-32,8)):
            for _ in range(86):
                x = rng.uniform(a,b-25)
                stroke(x,rng.uniform(lo,hi),min(b-x,rng.uniform(24,116)),
                       rng.uniform(-6,7),rng.uniform(.24,.76),
                       rng.choice(("rust","glove","leather","khaki")),side,rng.uniform(.4,2.8))


def build(s):
    index = STUDIES.index(s)
    m = Model()
    _outline(m,s)
    top = _main_shell(m,s)
    _fore(m,s)
    _crown(m,s,top)
    _cap(m,s)
    _mark(m,s,index)
    _weather(m,s,index)
    # Match DisplayCarbine's illustration datum: mid-span, centre plane,
    # height of the nose. Do not centre vertically on the hanging silhouette.
    x0 = min(v.co.x for v in m.bm.verts)
    x1 = max(v.co.x for v in m.bm.verts)
    if abs(x1-s.nose) > .01:
        raise ValueError((s.key,"nose",x1))
    magazine = Model()
    _magazine(magazine, s)
    for part in (m, magazine):
        for v in part.bm.verts:
            v.co.x -= (x1+x0)*.5
            v.co *= .001
    palm = (round((32+s.sweep*.414-(x1+x0)*.5)/10,2), round((-63-s.drop*.6)/10,2))
    check_grip(s.key, -111, (x1+x0)*.5)
    if palm != MAG_CONTACTS[s.key]:
        raise ValueError(f"Update MAG_CONTACTS for {s.key} to {palm}")
    return m, magazine


def main():
    register = (ROOT/"docs/design/GUNS.md").read_text(encoding="utf8")
    available = {p.stem for p in (ROOT/"Content/Expedition/Models").glob("M_Field_*.uasset")}
    for study in STUDIES:
        if f"`plat_{study.key}`" not in register:
            raise ValueError(f"Unregistered study: {study.key}")
        bpy.ops.wm.read_factory_settings(use_empty=True)
        name = "SM_LD_Study_"+study.key
        for mesh, suffix in zip(build(study), ("", "_Mag")):
            missing = {"M_Field_"+key for key in mesh.slots} - available
            if missing:
                raise ValueError((name,missing))
            mesh.export(name+suffix)


if __name__ == "__main__":
    main()

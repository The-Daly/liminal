"""Sealed support studies for the armory register. +X nose, -Y hero side.

The outlines are drawn in arbitrary illustration units and fitted to the
display at export. Portable models have a separate exterior ammo prop.
"""
from math import cos, sin, tau
from random import Random

from armory_parts import Assembly
from expedition_mesh import Model, OUT, ROOT, bmesh, bpy
from model_armory_east import export_study
from model_display_carbine import _cut_shell, _profile, _round, _skin, _stud
from mathutils.bvhtree import BVHTree


SIDES = (-1, 1)


def _badge(m, x, y, z, index):
    """Torn stockroom sticker with an abstract ink comb, not a logo."""
    patch = [(-24,-8), (-21,-12), (13,-12), (13,-9), (20,-11), (24,-5),
             (21,-2), (24,2), (24,10), (-19,10), (-24,6)]
    _profile(m, [(x+a,z+b) for a,b in patch], y, 1.1, "white")
    m.box((x-16,y-.6,z), (7,.4,13), "rust" if index%2 else "black")
    for i in range(10):
        w = 1.8 if (i+1)*(index+2)%7 < 3 else .8
        m.box((x-9+i*2.8,y-.6,z+1), (w,.4,7+2*(i%3)), "black")
    m.box((x+1,y-.6,z-6), (20,.4,1.1), "gunmetal")


def _cast(m, left, right, depth, bottom, top, tint, index):
    """Rolled spine, offset cheek panels, pressed seams and inset fasteners."""
    outline = [(left,top-14), (left+15,top), (right-13,top), (right,top-18),
               (right,bottom+24), (right-19,bottom+8), (right-53,bottom+8),
               (right-66,bottom), (left+35,bottom), (left,bottom+18)]
    _profile(m, outline, 0, 2*depth, "gunmetal", 5)
    _skin(m, [(left+5,0,top-5,depth-6,10), (left+18,0,top,depth+1,16),
              (left+45,0,top,depth+1,19), (right-48,0,top,depth,16),
              (right-29,0,top-3,depth-3,12), (right-9,0,top-9,depth-6,8)],
          tint, power=.53)
    length = right-left
    mid = (left+right)/2
    panel = [(left+8,top-18), (right-13,top-18), (right-13,bottom+34),
             (right-32,bottom+19), (left+49,bottom+19), (left+39,bottom+28),
             (left+8,bottom+28)]
    for s in SIDES:
        _profile(m, panel, s*(depth+1), 4, tint, 1.6)
        m.box((mid,s*(depth+2),top-10), (length-10,7,8), "black", 1.8)
        m.box((mid-2,s*(depth+4),top-7), (length-20,3.5,3.4), "gunmetal", 1)
        m.box((mid+3,s*depth,bottom+12), (length-114,5,6), "black", 1.4)
        for i in range(5):
            _stud(m, left+18+(length-40)*i/4, s*(depth+3), top-26, 3.4)
        for x in (left+58, right-46):
            _stud(m, x, s*(depth+3), bottom+28, 5.5)
        _stud(m, left+23, s*(depth+3), top-46, 8)
        # Dark inset with a narrow highlight on its lower return.
        x = right-48-length*.134
        z = (top+bottom)/2-2
        m.box((x,s*(depth+3),z), (length*.29,4,16), "black", 1.8)
        m.box((x-1,s*(depth+5),z-4), (length*.25,2,3.8), "gunmetal", .8)
        m.box((x+length*.09,s*(depth+6),z-3), (18,1.8,3), "steel", .55)
        for j in range(3):
            m.box((right-30+5*j,s*(depth+3),top-42), (2.8,2,14), "rubber", .7,
                  rot=(0,19,0))
    _badge(m, left+67, -depth-3.35, (top+bottom)/2-4, index)
    _relief(m, left, right, depth+3, top, bottom, index)
    for x in (left+30, right-46):
        m.box((x,0,top+7), (14,depth*2+5,22), "black", 3)
        m.box((x,0,top+16), (9,depth*2+2,6), "gunmetal", 1.8)


def _relief(m, a, b, y, top, bottom, index):
    """Different folded covers, corner guards and raised witness lines on both sides."""
    x = a+(b-a)*.40
    z = (bottom+top)*.5-2
    for s in SIDES:
        # The reverse carries a fluted panel instead of the painted ticket.
        if s > 0:
            m.box((a+66,y,z),(63,5,26),"gunmetal",2)
            for i in range(6):
                m.box((a+44+9*i,y+3,z),(5,3,20),"black",1,rot=(0,18,0))
        if index in (1,3,6,7,8):
            _profile(m, [(x-4,z+13),(x+25,z+10),(x+37,z+2),(x+64,z-7),
                         (x+62,z-13),(x+13,z-4),(x-6,z-4)],s*(y+2),6,"gunmetal",1.6)
            _stud(m,x+4,s*(y+5),z+4,6)
            m.box((x+57,s*(y+5),z-9),(16,4,7),"black",1.5,rot=(0,12,0))
        elif index in (2,4,5,12,15):
            m.box((x+12,s*y,z),(41,6,35),"rubber",2.5)
            for j in range(4):
                m.box((x+3+j*6,s*(y+3),z),(4,3,22),"gunmetal",1,rot=(0,-18,0))
            m.box((b-45,s*y,bottom+8),(52,9,11),"black",2)
        else:
            _profile(m,[(x-34,top-34),(x+47,top-34),(x+76,z-5),(x+63,bottom+24),
                        (x-8,bottom+24),(x-34,z-14)],s*(y+1),6,"gunmetal",2)
            for i in range(4):
                m.box((x+9*i,s*(y+4),z),(5,3,39),"black",1.2,rot=(0,21,0))
            _stud(m,x-20,s*(y+4),z+8,5)
            _stud(m,x+54,s*(y+4),z-10,5)
        for u in (a+33,b-40):
            m.box((u,s*(y-2),top+1),(15,9,35),"gunmetal",2)
            _stud(m,u,s*(y+2.5),top-6,4)
        m.box((x-7,s*y,top-19),(74,4,3),"black",.8)
        m.box((x-16,s*(y+2),top-20),(45,1.5,1.8),"steel",.5)
        if index in (2,4,8,9,11,13):
            for k in range(3):
                m.box((b-125+k*7,s*y,bottom+21),(4,2,13-k*2),"khaki",.5,rot=(0,24,0))


def _tail(m, start, tint, drop, padded=False):
    """A flowing, dipped heel. Raised end grain and broken polish at the seams."""
    neck = -150
    span = neck-start
    stations = [(0,-drop,17,47), (.026,-drop,22,55), (.12,-drop+3,23,55),
                (.32,-drop+12,22,45), (.54,-drop+19,20,31), (.70,-32,17,25),
                (.83,-29,16,23), (.94,-21,21,30), (1.02,-18,23,35)]
    _skin(m, [(start+span*t,0,z,a,b) for t,z,a,b in stations], tint, power=.66)
    _skin(m, [(start-15,0,-drop,16,46), (start-12,0,-drop,22,54),
              (start-6,0,-drop,23,56), (start+6,0,-drop,22,54)], "sole", power=.58)
    m.box((-165,0,-17), (24,50,69), "gunmetal", 6)
    if padded:
        _skin(m, [(start+9,0,3,12,9), (start+28,0,6,24,17),
                  (start+span*.54,0,8,23,19), (start+span*.64,0,4,16,14)],
              "rubber", power=.57)
    for s in SIDES:
        for j in range(8):
            m.box((start-5,s*21,-drop-33+9*j), (9,3,3), "rubber", .8)
        for j in range(4):
            path = [(start+span*t,s*y,-drop+v+6*j)
                    for t,y,v in ((.04,21,-3),(.15,23,2),(.3,21,6),(.48,19,11),(.55,18,14))]
            m.tube(path, .8, "glove" if padded else "leather", n=7)
        _stud(m, start+span*.14, s*22, -drop-21, 4)
        _stud(m, -167,s*25,-23, 5)


def _open_tail(m, start, tint, gap, wire=False):
    # Leave real negative space between the sweep and the lower brace.
    _profile(m, [(start-9,15),(start+17,17),(start+34,-gap+9),
                 (start+25,-gap-14),(start+3,-gap-13)], 0,40,"rubber",4)
    _profile(m, [(start-16,10),(start-8,16),(start+8,-gap-12),
                 (start-4,-gap-12)],0,43,"sole",2)
    m.box((-164,0,-16), (39,49,67), "gunmetal", 7)
    if wire:
        for s in SIDES:
            m.tube([(start+13,s*13,4),(-157,s*13,4),(-154,s*13,-29),
                    (-186,s*13,-39),(start+16,s*13,-gap)], 8, "gunmetal")
    else:
        _skin(m, [(start,0,0,17,17), (start+26,0,1,22,23),
                  (start+96,0,2,21,20), (-218,0,1,15,14), (-154,0,-1,18,19)], tint)
        _profile(m, [(start+8,-gap+16), (start+76,-gap+25), (-216,-38),
                     (-181,-7),(-151,-9),(-177,-55),(start+66,-gap-4),
                     (start+17,-gap-8)], 0,27,tint,4)
        for s in SIDES:
            _stud(m,start+58,s*13.5,-gap+9, 4)
            _stud(m,-205,s*13.5,-42, 5)
    for s in SIDES:
        _stud(m,start+7,s*20,-4, 5)
        _stud(m,start+14,s*20,-gap+7, 5)
        _stud(m,-170,s*24.5,-12, 6)


def _palm(m, x, z, tint):
    m.grip_center = (x-16, z-57)
    _skin(m, [(x+dx,0,z+h,a,b) for h,dx,a,b in (
        (-120,-36,22,14),(-115,-35,27,19),(-105,-33,27,20),
        (-87,-28,24,19),(-57,-16,24,20),(-34,-7,22,18),
        (-23,-6,24,19),(-12,-3,31,19),(12,0,33,20))], tint, True, .62)
    _skin(m, [(x-37,0,z-124,22,15),(x-36,0,z-121,28,19),
              (x-35,0,z-114,28,20)], "black", True)
    for s in SIDES:
        for i in range(9):
            m.box((x-9-i*3.3,s*18.6,z-35-8.1*i), (32,3,3), "rubber", 1,
                  rot=(0,-20,0))
        _stud(m,x-31,s*19,z-106, 4)
    m.tube([(x+9,0,z+11),(x+13,0,z-24),(x+21,0,z-33),
            (x+61,0,z-33),(x+72,0,z-26),(x+80,0,z+12)], 5, "gunmetal")


def _arch(m, x, z, span, rise, tint, slant=0, *, stowed=False):
    a, b = x-span/2, x+span/2
    # Continue the front foot down to the lower silhouette beyond the spine.
    m.box((b,0,z*.5), (21,24,z+4), "gunmetal",4)
    first = len(m.bm.verts)
    m.tube([(a,0,z-8),(a+slant,0,z+rise-11),(a+slant+11,0,z+rise),
            (b+slant-10,0,z+rise),(b+slant,0,z+rise-10),(b,0,z-8)], 7, "gunmetal")
    _round(m, [(a+slant+11,10),(a+slant+16,15),(b+slant-16,15),
               (b+slant-11,10)], tint, z=z+rise, n=18)
    for j in range(7):
        u = x+slant+(j-3)*(span-50)/7
        _round(m,[(u-2,14),(u,16),(u+2,14)], "leather" if tint=="rust" else "rubber",
               z=z+rise,n=14)
    if stowed:
        # Rotate only the grip, leaving its two feet on the receiver.
        for v in list(m.bm.verts)[first:]:
            y, dz = v.co.y, v.co.z-z
            v.co.y = .28*y+.96*dz
            v.co.z = z+.28*dz-.96*y
    for u in (a,b):
        m.box((u,0,z), (24,31,24), "black", 5)
        for s in SIDES:
            _stud(m,u,s*15.5,z+2,5)


def _disc(m, x, z, radius, tint, rim):
    # Rolled lip, radial pressed flutes and a blank medallion on each cheek.
    r = radius
    m.loft([(x,y,z,r*f,r*f) for y,f in (
        (-46,.84),(-43,.94),(-37,1.),(37,1.),(43,.94),(46,.84))], tint, axis="y", n=44)
    for s in SIDES:
        for a,b,q,key in ((34,39,1.016,"black"),(38,41,1.,rim),(44,48,.91,"gunmetal"),
                          (47,49,.86,tint),(48,51,.36,"black"),(50,55,.30,tint)):
            m.rod((x,s*a,z),(x,s*b,z),r*q,key,n=36)
        for i in range(12):
            t = tau*i/12
            u,v = cos(t),sin(t)
            m.ell((x+.61*r*u,s*48,z+.61*r*v), (r*.193,4,r*.074),
                  "gunmetal",rot=(0,-30*i,0),n=12)
        _stud(m,x,55*s,z,10)
        for j in range(3):
            m.box((x-8+j*8,s*55,z+14),(5,1,5),rim)


def _crescent(m, x, tint):
    def curve(t, a):
        return x+87*t*t+a*cos(.69*t), -55-197*t+a*sin(.69*t)

    def ribbon(lo, hi, left, right, y, width, key):
        # Sampling short cross-bands as densely as the arc collapses their bevel.
        n = max(1, round((hi-lo)*10))
        poly = [curve(lo+(hi-lo)*i/n, a) for a,steps in
                ((left,range(n+1)), (right,range(n,-1,-1))) for i in steps]
        _profile(m,poly,y,width,key, min(width*.32,2))

    ribbon(0,1,-36,36,0,36,tint)
    ribbon(.93,1.025,-39,39,0,41,"black")
    for s in SIDES:
        for u in (-27,-14,-1,12,25):
            ribbon(.15,.87,u-3,u+3,s*18,4,"gunmetal")
        for t in (.13,.49,.88):
            ribbon(t,t+.023,-34,34,s*19,4,"black")


def _satchel(m, x, z, w, h, tint, *, field_patch=False):
    """Waxed fabric silhouette, slightly sagging, with folded binding."""
    _skin(m, [(x+dx,0,z+t*h,w*f,b) for dx,t,f,b in (
        (3,-1,.39,45),(5,-.97,.47,51),(2,-.90,.50,52),(0,-.62,.48,54),
        (-2,-.46,.49,51),(0,-.37,.48,53),(0,-.18,.49,49),(0,-.05,.44,43),
        (0,.04,.41,41))], tint, True, .36)
    m.box((x,0,z-8), (w*.96,103,32), "rubber", 8)
    m.box((x,0,z-4), (w,108,9), "gunmetal", 3)
    for s in SIDES:
        _profile(m, [(x-w*.46,z-17),(x+w*.46,z-17),(x+w*.425,z-47),
                     (x+21,z-61),(x-27,z-60),(x-w*.43,z-47)],s*50,8,"glove",2)
        m.tube([(x-w*.4,s*53,z-43),(x-25,s*54,z-54),(x+18,s*54,z-55),
                (x+w*.39,s*53,z-43)],1.8,"canvas")
        for t in SIDES:
            u=x+t*w*.294
            m.box((u,s*51,z-h*.527),(15,10,h*.89),"leather",3)
            m.box((u,s*56,z-50),(22,5,19),"steel",2)
            m.box((u,s*59,z-50),(14,4,12),"rubber",1)
            for edge in SIDES:
                for i in range(23,int(h*.91),7):
                    if not 39 <= i <= 61:
                        m.box((u+edge*4,s*56,z-i),(1.2,.7,4),"khaki")
            m.rod((u-8,s*61,z-49),(u+8,s*61,z-49),1.35,"steel",n=10)
            m.box((u,s*61,z-46),(2,2,10),"gunmetal",.7)
        # Keep the seams and cloth trim on the moving prop, not the weapon.
        m.tube([(x-w*.38,s*50,z-h+8),(x-w*.24,s*52,z-h+5),
                (x+w*.24,s*52,z-h+5),(x+w*.38,s*50,z-h+9)],1.8,"leather",n=8)
        if field_patch:
            _profile(m,[(x-31,z-73),(x+28,z-70),(x+31,z-118),(x-29,z-121)],
                     s*54,4,"meg",1.6)
            for j in range(4):
                m.box((x,s*56,z-79-j*11),(55,3,7),"canvas",1,rot=(0,-3,0))
            m.box((x,s*58,z-95),(34,2,19),"khaki",.8,rot=(0,-3,0))
            for i in range(5):
                m.box((x-10+i*5,s*59,z-95),(2,1,11),"glove",rot=(0,-49 if i==4 else 0,0))
            continue
        _profile(m, [(x-24,z-73),(x+24,z-71),(x+24,z-94),(x-24,z-98)],
                 s*53,4,"canvas",1)
        for i in range(3):
            m.box((x-4,s*55,z-78-5*i),(30-i*5,1,2),"glove")


def _nose(m, base, end, r, style):
    """Solid, deliberately capped silhouette with stepped or flared highlights."""
    _round(m,[(base,1.34*r),(base+38,1.36*r),(base+60,r),
              (end-29,r*.88),(end-9,r*.88)],"gunmetal")
    if style == "bell":
        shape = [(-91,1.),(-86,1.26),(-56,1.24),(-12,1.97),(-4,2.),(0,1.84)]
    elif style == "tier":
        shape = [(-133,1.),(-128,1.34),(-92,1.34),(-88,1.77),(-64,1.77),
                 (-59,1.43),(-38,1.42),(-34,1.88),(-6,1.88),(0,1.68)]
    else:
        shape = [(-56,1.),(-52,1.19),(-40,1.19),(-36,1.35),(-3,1.35),(0,1.2)]
    _round(m,[(end+dx,k*r) for dx,k in shape],"black")
    for x,k in ((end+shape[0][0]+8,shape[1][1]), (end-7,shape[-2][1])):
        _round(m,[(x-2,k*r-.5),(x-1,k*r+1),(x+2,k*r+1),(x+3,k*r-.5)],"steel")
    _round(m,[(end-1,r*.85),(end+1,r*.84),(end+2,r*.70)], "rubber")
    _round(m,[(end+1,r*.56),(end+2.5,r*.51)], "black")


def _sleeve(m, a, b, r, tint, rows=1, *, pierced=False):
    count = max(3, round((b-a-42)/35))
    contour = [(a,r*.89),(a+5,r),(b-8,r),(b,r*.89)]
    if pierced:
        shell, cuts = Model(), Model()
        _round(shell,contour,tint,n=40)
        for i in range(rows):
            z = 3 + (i-(rows-1)/2)*16
            for j in range(count):
                x = a+21+(j+.5)*(b-a-42)/count
                outline = [(x+12*cos(k*tau/20),z+5.4*sin(k*tau/20)) for k in range(20)]
                _profile(cuts,outline,0,3*r,"black")
        _cut_shell(m,shell,cuts,tint,count*rows,"support sleeve")
        _round(m,[(a+8,r*.64),(b-9,r*.64)],"black")
    else:
        _round(m,contour,tint)
    for u in (a+7,b-12):
        _round(m,[(u-5,r-.5),(u-4,r+2),(u+4,r+2),(u+5,r-.5)],"black")
    for j in range(0 if pierced else count):
        x=a+21+(j+.5)*(b-a-42)/count
        for s in SIDES:
            for i in range(rows):
                angle = (i-(rows-1)/2)*.57
                u,v = s*cos(angle),sin(angle)
                m.ell((x,r*u,r*v), (12,2,6), "black",rot=(s*angle*360/tau,0,0),n=12)
    for j in range(3):
        m.box((a+20+j*7,0,r), (4,12,2), "steel" if j==0 else "rubber",.6)


def _wrap(m, a, b, tint, depth=34, low=-46, ribbed=True):
    span = b-a
    _skin(m, [(a+t*span,0,low+offset,depth*f,h) for t,offset,f,h in (
        (0,0,.79,24),(.04,-2,.95,30),(.16,-5,1.,30),(.45,-4,.965,27),
        (.72,1,.95,26),(.85,2,1.,30),(.94,4,1.,27),(1.,9,.73,20))],
        tint, power=.48)
    for u in (a+9,b-13):
        m.box((u,0,low+4), (13,depth*2+4,64), "gunmetal", 5)
        for s in SIDES:
            _stud(m,u,s*(depth+2),low+6,4)
    for s in SIDES:
        if ribbed:
            count = max(5,round(span/17))
            for i in range(count):
                t = (i+.5)/count
                m.box((a+23+t*(span-50), s*(depth-1), low-6+9*t), (6,5,38),
                      "black" if tint=="rubber" else "leather",2,rot=(0,12,0))
        else:
            for i in range(3):
                m.tube([(a+t*span,s*(depth-1),low-14+6*i+8*t)
                        for t in (.14,.23,.64,.84)],2.2,"leather",n=8)


def _fold(m, x, span, z=-37):
    """Paired stowed struts. Their silhouette stays close to the long axis."""
    m.box((x,0,z+13),(25,53,51),"gunmetal",6)
    for s in SIDES:
        m.rod((x,0,z),(x,s*36,z),14,"black")
        _stud(m,x,s*36,z,7)
        a,b=(x,s*29,z),(x-span,s*43,z-31)
        m.rod(a,b,8,"gunmetal",r2=6)
        m.rod((x-.54*span,s*36,z-16),b,8.8,"black")
        for i in range(3):
            u=x-span+15+7*i
            m.rod((u,s*42,z-30),(u+3,s*42,z-30),9.4,"steel" if i==1 else "gunmetal")
        m.box(b,(31,16,19),"rubber",4,rot=(0,-14,0))


def _crest(m, x, z, length):
    m.box((x,0,z),(length,34,12),"rubber",3)
    for i in range(int(length/12)):
        m.box((x-length/2+7+i*12,0,z+8),(8,38,8),"gunmetal",1.5)
    for s in SIDES:
        m.box((x,s*17,z-2),(length-12,3,3),"steel",.7)


def _support_sights(m, front, base, rear, deck, eye):
    """Leave the centre clear for the projected dot, including the rear notch."""
    m.box((rear,0,(deck+eye-7)/2),(18,26,eye-deck-5),"gunmetal",1.4)
    for s in SIDES:
        m.box((rear,9*s,eye-4),(13,8,11),"black",1.2)
        m.box((rear-6.5,8*s,eye-2),(1.2,4,1.6),"steel",.35)
        m.tube([(front,s*y,z) for y,z in ((10,base),(11,eye-4),(10,eye+2),(8,eye+6))],
               1.9,"gunmetal",n=10)
    m.rod((front,0,base),(front,0,eye-2),2.3,"black",r2=1.4,n=12)
    m.rod((front,0,eye-3),(front,0,eye-2),1.5,"steel",n=12)


def _fin(m, x, h, r):
    _round(m,[(x-16,r),(x-13,r+5),(x+10,r+5),(x+13,r)],"black")
    _profile(m, [(x-24,r-4),(x-10,h-7),(x+2,h),(x+11,h-4),(x+9,r-5)],
             0,19,"gunmetal",2)
    m.box((x,0,h-3),(23,28,12),"black",3)
    for s in SIDES:
        _stud(m,x,s*10,r+8,4)


def _rail(m, a, b, z, radius):
    _round(m,[(a,radius),(a+18,radius+2),(b-22,radius),(b-9,radius*.8),
              (b,radius*.7)], "black", z=z)
    for x in (a+18,b-21):
        m.box((x,0,z/2),(23,2*radius+8,abs(z)+radius), "gunmetal",4)
        _round(m,[(x-12,radius+1),(x-10,radius+3),(x+10,radius+3),
                  (x+12,radius+1)],"gunmetal",z=z)


def _step(m, a, b, z, width, tint):
    # Undercut side apron punctuated by contrasting pressed lozenges.
    _profile(m, [(a,z+56),(b,z+57),(b-21,z+17),(b-59,z),
                 (a+38,z),(a+8,z+16)],0,width,tint,5)
    n = max(3,round((b-a-85)/33))
    for s in SIDES:
        for j in range(n):
            x = a+45+(j+.5)*(b-a-100)/n
            m.box((x,s*width/2,z+25),(13,4,27),"black",1.6,rot=(0,22,0))
        for x in (a+26,b-33):
            _stud(m,x,s*width/2,z+32,5)


def _fork(m, x, z, reach, high):
    """Open butterfly profile seen on the wall and from the end of the rack."""
    y = 74
    for s in SIDES:
        for sign in SIDES:
            end = z+sign*high
            m.tube([(x,0,z+sign*28),(x-reach*.4,s*44,z+sign*34),
                    (x-reach+12,s*y,end),(x-reach,s*y,end)],10,"gunmetal")
            m.rod((x-reach,s*y,end-7),(x-reach,s*y,end+7),19,"black")
            _stud(m,x-reach,s*(y+18),end,5)
        m.loft([(x-reach,s*y,z+t*high,r,r) for t,r in (
            (-1,12),(-.87,17),(-.55,15),(-.22,16),(.57,14),(.9,17),(1,13))],
            "rubber",n=20)
        for i in range(-3,4):
            v=z+i*high*.21
            m.rod((x-reach,s*y,v),(x-reach,s*y,v+3),16.6,"black",n=16)
    m.box((x,0,z),(49,113,100),"gunmetal",9)
    for s in SIDES:
        _stud(m,x,s*56,z+12,9)


def _case(m, x, top, width, height, finish, ribs):
    """Weathered field tin with pressed cheeks and a stencilled inventory strip."""
    z = top-height*.5
    m.box((x,0,z),(width,94,height),finish,7)
    m.box((x,0,top-9),(width+5,100,18),finish,4)
    for edge in (top-18, top-height+6):
        m.box((x,0,edge),(width+2,98,4),"gunmetal",1.4)
    for side in SIDES:
        for i in range(ribs):
            u = x+width*((i+.5)/ribs-.5)*.83
            m.box((u,side*47,z-8),(10,6,height-51),finish,2.6)
        m.box((x,side*51,z-4),(68,4,27),"black",1.8)
        m.box((x,side*53,z-4),(62,1,22),"canvas",.42)
        for j in range(14):
            m.box((x-26+j*4,side*53.6,z-4),(1+j%3,.4,13-j%4),"glove")
        rng = Random(f"{finish}/{side}")
        for _ in range(22):
            u = x+rng.uniform(-.44,.44)*width
            m.box((u,side*50,top-rng.uniform(4,14)),
                  (rng.uniform(1,7),.4,.7),"steel",rot=(0,rng.uniform(-20,20),0))


def _stock_grain(m):
    """Follow the actual heel curvature, breaking off at metal and deep grooves."""
    tree = BVHTree.FromBMesh(m.bm)
    m.bm.faces.ensure_lookup_table()
    slots = tuple(m.slots)
    rng = Random(74)
    curves = []
    for side in SIDES:
        for _ in range(24):
            start = rng.uniform(-455,-268)
            end = min(-180,start+rng.uniform(32,140))
            offset = rng.uniform(-35,34)
            path = []
            for i in range(13):
                x = start+(end-start)*i/12
                t = (x+460)/310
                z = -57+39*t+offset*(1-.6*t)+2.1*sin(i*.53+offset)
                hit,normal,face,_ = tree.ray_cast((x,100*side,z),(0,-side,0))
                if hit is None or abs(normal.y)<.6 or slots[m.bm.faces[face].material_index]!="rust":
                    break
                path.append((x,hit.y-.10*side,z))
            if len(path)>2:
                curves.append((path,rng.uniform(.25,.53),rng.choice(("leather","canvas"))))
    for path,radius,finish in curves:
        m.tube(path,radius,finish,n=3)


def _rpk74(m):
    _cast(m,-156,128,24,-62,22,"gunmetal",1)
    _tail(m,-460,"rust",57)
    _stock_grain(m)
    _palm(m,-101,-54,"leather")
    _crescent(m.magazine,45,"leather")
    _nose(m,101,622,14,"flat")
    _rail(m,110,394,25,12)
    _wrap(m,128,314,"rust",28,-31,False)
    _sleeve(m,138,305,24,"leather",pierced=True)
    _fold(m,522,196,-27)
    _fin(m,513,66,14)
    m.box((-62,0,44),(105,26,13),"black",3)
    _support_sights(m,513,66,-98,49,75)


def _rpk16(m):
    _cast(m,-168,145,31,-70,34,"bntg",2)
    _open_tail(m,-405,"bntg",94)
    _palm(m,-106,-61,"rubber")
    _disc(m.magazine,49,-142,88,"black","steel")
    _nose(m,124,496,18,"tier")
    _sleeve(m,135,334,39,"bntg",3,pierced=True)
    _crest(m,90,54,449)
    m.box((227,0,37),(190,37,25),"bntg",5)
    _step(m,124,336,-72,77,"bntg")
    _fin(m,343,69,18)
    _support_sights(m,343,69,-118,65,82)


def _pkm(m):
    _case(m.magazine,47,-72,152,139,"meg",4)
    _cast(m,-165,171,36,-77,33,"meg",3)
    _open_tail(m,-463,"leather",112)
    _palm(m,-104,-73,"rust")
    _nose(m,142,686,16,"bell")
    _rail(m,128,427,-39,15)
    _arch(m,144,31,134,82,"rust",-27,stowed=True)
    _sleeve(m,185,269,28,"gunmetal")
    _fin(m,554,68,16)
    _fold(m,418,214,-56)
    _crest(m,-38,52,156)
    _support_sights(m,554,68,-131,44,80)
    for side in SIDES:
        m.box((31,side*39,-56),(78,6,9),"steel",2)


def _m249(m):
    _cast(m,-156,159,36,-82,40,"gunmetal",4)
    _open_tail(m,-391,"rubber",84,True)
    _palm(m,-110,-75,"rubber")
    _satchel(m.magazine,69,-72,164,162,"canvas",field_patch=True)
    _nose(m,118,534,18,"flat")
    _sleeve(m,147,320,30,"gunmetal",2,pierced=True)
    _wrap(m,154,308,"meg",39,-44)
    _arch(m,110,47,119,70,"rubber",29,stowed=True)
    _crest(m,-44,60,144)
    _fin(m,383,73,18)
    _support_sights(m,383,73,-126,55,88)
    _fold(m,372,176,-41)


def _m60(m):
    _satchel(m.magazine,107,-74,121,133,"glove")
    _cast(m,-179,174,40,-78,34,"black",5)
    _tail(m,-437,"rubber",37,True)
    _palm(m,-23,-70,"rubber")
    _nose(m,141,638,18,"flat")
    _rail(m,139,474,-42,16)
    _wrap(m,140,392,"rubber",43,-34)
    _sleeve(m,158,376,30,"gunmetal",pierced=True)
    _arch(m,61,42,162,54,"rubber",-12,stowed=True)
    _crest(m,-93,53,108)
    _support_sights(m,498,66,-155,46,79)
    _fold(m,486,271,-53)
    _fin(m,498,66,18)
    for s in SIDES:
        m.box((-115,s*42,-17),(86,10,71),"rubber",4)
        for i in range(6):
            m.box((-147+i*13,s*47,-14),(5,4,49),"black",1.5,rot=(0,-9,0))


def _uk59l(m):
    _cast(m,-149,140,34,-86,39,"black",6)
    _tail(m,-452,"leather",65)
    _palm(m,-89,-76,"rust")
    _nose(m,116,626,16,"bell")
    _rail(m,127,381,-43,14)
    _wrap(m,139,238,"rust",34,-36,False)
    _wrap(m,260,369,"leather",31,-31,False)
    _arch(m,90,42,147,91,"rust",52,stowed=True)
    _fin(m,460,76,16)
    _support_sights(m,460,76,-117,49,88)
    _sleeve(m,378,424,24,"black")
    _case(m.magazine,72,-82,132,126,"bntg",3)


def _field_can(m, x, z, tint):
    """One continuous stamped cheek per side, with a folded wire pull on the edge."""
    m.rod((x,-39,z),(x,39,z),94,"black",n=64)
    for s in SIDES:
        # Trace the rolled outer edge, sunken field and shallow centre emboss.
        section = [(35,95),(36,97.3),(39,97.3),(41,95),(42,92),(46,91),
                   (48,88),(48,82),(47,80),(45,78),(45,69),(46,67),
                   (47,65),(47,62),(45,59),(45,31),(46,29),(48,27),
                   (48,24),(46,21),(46,17)]
        m.loft([(x,s*y,z,r,r) for y,r in section],tint,axis="y",n=56)
        m.rod((x,s*45,z),(x,s*49,z),11,"black",n=24)
        _stud(m,x,s*49,z,7)
        # Small interrupted highlight where the finish has worn off the seam.
        for start, count in ((.2,7),(2.1,4),(4.2,9)):
            angles = [start+i*.042 for i in range(count)]
            m.tube([(x+88*cos(t),s*48,z+88*sin(t)) for t in angles],.48,"steel",n=4)
    m.box((x-94,0,z+5),(8,63,32),"gunmetal",3)
    for s in SIDES:
        m.rod((x-99,s*18,z),(x-99,s*33,z),4,"black",n=12)
    m.tube([(x-99,y,z-h) for y,h in (
        (-26,0),(-28,-9),(-27,-29),(-24,-34),(-18,-36),
        (18,-36),(24,-34),(27,-29),(28,-9),(26,0))],2,"gunmetal",n=10)


def _field_stock(m, raised):
    tint = "leather" if raised else "rust"
    _skin(m, [(x,0,z,w,h) for x,z,w,h in (
        (-451,-66,20,60),(-446,-66,24,64),(-427,-65,26,65),
        (-377,-62,26,64),(-349,-60,25,62),(-339,-57,24,57),
        (-333,-48,23,46),(-323,-40,22,37),(-304,-34,21,30),
        (-271,-29,19,24),(-225,-25,17,21),(-193,-21,19,25),
        (-167,-18,23,33),(-146,-18,23,35))],tint,power=.62)
    _skin(m,[(x,0,-66,w,h) for x,w,h in (
        (-463,16,56),(-461,21,61),(-455,23,64),(-446,24,64))],"sole")
    m.box((-165,0,-17),(24,50,69),"gunmetal",6)
    if raised:
        _skin(m,[(-439,0,0,17,8),(-426,0,5,25,17),
                 (-316,0,6,24,17),(-292,0,2,16,10)],"rubber")
    for s in SIDES:
        _stud(m,-167,s*25,-23,5)
        _stud(m,-420,s*26,-69,4)


def _round_pair(m, raised):
    _cast(m,-158,138,30,-71,28,"gunmetal",8 if raised else 7)
    _field_stock(m,raised)
    _palm(m,-99,-63,"leather")
    _nose(m,112,599,15,"flat")
    _rail(m,114,393,-37,15)
    _wrap(m,121,307,"leather" if raised else "rust",32,-29,raised)
    _field_can(m.magazine,61,-146,"meg" if raised else "gunmetal")
    _fold(m,480,218,-49)
    _fin(m,506,68,15)
    if raised:
        # Keep the mount below the iron sight line, including when no scope is fitted.
        _profile(m,[(-146,38),(-123,54),(-11,54),(22,39)],0,42,"black",3)
        _crest(m,-44,54,192)
        _sleeve(m,138,283,27,"gunmetal",pierced=True)
        _support_sights(m,506,68,-126,65,82)
        for s in SIDES:
            m.box((-68,s*21,45),(100,4,10),"bntg",1.5)
            for x in (-113,-26):
                _stud(m,x,23*s,45,3)
    else:
        _stock_grain(m)
        _support_sights(m,506,68,-103,45,79)
        _skin(m, [(124,0,10,17,11),(141,0,12,28,20),(232,0,13,25,18),
                  (257,0,9,18,13)],"rust")
        for s in SIDES:
            m.box((83,30*s,-41),(45,5,7),"brass",1)


def _nsv(m):
    _cast(m,-243,196,50,-91,54,"meg",9)
    _palm(m,-160,-81,"rubber")
    _nose(m,143,787,23,"bell")
    _sleeve(m,175,414,40,"black",2)
    _rail(m,148,493,-49,18)
    _arch(m,62,59,191,84,"rubber",63)
    _fin(m,604,84,23)
    # A high swept back with a triangular window and a scalloped end.
    _profile(m,[(-235,29),(-443,144),(-495,147),(-480,107),
                (-260,-12),(-232,-9)],0,53,"gunmetal",6)
    _profile(m,[(-476,119),(-446,65),(-272,-54),(-227,-58),
                (-253,-81),(-293,-76),(-466,45),(-495,99)],0,30,"black",4)
    m.box((-488,0,100),(37,75,149),"rubber",13,rot=(0,-12,0))
    for s in SIDES:
        m.box((-353,s*27,68),(166,6,13),"black",2,rot=(0,29,0))
        _stud(m,-293,s*27,31,6)
        _stud(m,-435,s*27,111,6)
    _step(m,-71,204,-121,89,"gunmetal")


def _m2hb(m):
    _cast(m,-353,109,60,-102,49,"gunmetal",10)
    _fork(m,-355,-22,82,94)
    _nose(m,80,904,25,"flat")
    _sleeve(m,100,352,49,"gunmetal",4)
    m.box((-124,0,58),(461,97,22),"black",5)
    m.box((-123,0,67),(433,78,11),"gunmetal",4)
    for s in SIDES:
        m.box((-124,s*61,-48),(394,9,14),"black",2)
        for i in range(9):
            _stud(m,-294+42*i,s*65,-48,4.5)
    for x in (400,785):
        _round(m,[(x-8,21),(x-5,27),(x+6,27),(x+9,21)],"black")


def _slotted_shroud(m):
    """Closed prop: pierced outer skin over a dark core, with a shallow lower cradle."""
    shell, cuts = Model(), Model()
    _round(shell,[(124,38),(148,41),(715,38),(739,35)],"gunmetal",n=40)
    windows = (189,259,329,423,493,563,633,703)
    for x in windows:
        for z in (-6,19):
            outline = [(x+side*(17+8*cos(i*tau/16)), z+side*8*sin(i*tau/16))
                       for side in SIDES for i in range(-4,5)]
            _profile(cuts,outline,0,104,"black")
    _cut_shell(m,shell,cuts,"gunmetal",2*len(windows),"mounted slotted skin")
    _round(m,[(130,27),(733,24)],"black")
    for x in (149,376,598):
        _round(m,[(x-9,38),(x-6,46),(x+6,46),(x+9,39)],"black")
    for s in SIDES:
        _profile(m,[(121,-17),(605,-17),(606,-40),(574,-53),
                    (199,-64),(146,-57)],s*36,12,"meg",3)
        m.rod((146,s*42,-19),(599,s*42,-19),3,"gunmetal",n=10)
        for x in (162,211,563,593):
            _stud(m,x,s*42,-32,6)


def _kpvt(m):
    _cast(m,-342,142,50,-72,45,"bntg",11)
    _slotted_shroud(m)
    _round(m,[(728,37),(766,37),(772,40),(809,40),(817,45),
              (858,45),(862,42),(864,28)],"gunmetal")
    _round(m,[(859,26),(885,26),(1009,39),(1023,39),(1027,36)],"black")
    for x,r in ((745,38),(776,42),(852,47),(1019,40)):
        _round(m,[(x-4,r-2),(x-2,r),(x+2,r),(x+4,r-2)],"gunmetal")
    _round(m,[(-496,36),(-482,48),(-461,48),(-452,42),
              (-407,43),(-387,53),(-321,54)],"gunmetal")
    _step(m,-341,125,-108,84,"black")
    for x in (-433,-389):
        _round(m,[(x-8,42),(x-5,52),(x+5,52),(x+9,42)],"black")
    for s in SIDES:
        _round(m,[(-302,14),(-293,19),(-119,19),(-102,12)],"rubber",y=s*50,z=-32)
        for u in (-270,-150):
            m.box((u,s*55,-32),(15,34,46),"gunmetal",4)
            _stud(m,u,s*72,-32,5)


def _m240(m):
    _cast(m,-175,210,39,-91,46,"gunmetal",12)
    _open_tail(m,-442,"rubber",94)
    _palm(m,-110,-82,"rubber")
    _nose(m,177,720,17,"bell")
    _rail(m,168,479,-51,17)
    _arch(m,205,49,136,87,"rubber",-41)
    _crest(m,-21,65,256)
    _wrap(m,208,364,"meg",39,-44)
    _step(m,-41,185,-148,80,"black")
    _step(m,27,164,-187,71,"meg")
    _fin(m,515,89,17)
    _fold(m,459,231,-65)
    for s in SIDES:
        for i in range(3):
            m.box((34,s*43,-44-12*i),(188-14*i,8,7),"rubber",2)


def _m242(m):
    _cast(m,-323,162,76,-102,81,"bntg",13)
    _nose(m,108,968,32,"tier")
    _sleeve(m,141,393,65,"gunmetal",3)
    _round(m,[(383,56),(413,58),(428,47),(480,37),(565,32)],"black")
    _step(m,-334,86,-143,150,"gunmetal")
    _step(m,-287,44,-182,124,"black")
    m.box((-329,0,5),(104,180,206),"black",17)
    _round(m,[(-447,57),(-437,73),(-366,73)],"gunmetal")
    _round(m,[(-441,13),(-429,20),(-297,20)], "rubber", z=-59)
    _arch(m,-111,88,177,77,"black")
    # Broad off-centre blister, enamel tally strip and a sheathed cable loop.
    _round(m,[(-341,47),(-322,57),(-214,57),(-197,42)],"gunmetal",y=88,z=-50)
    for x in (-312,-295,-233):
        _round(m,[(x-4,54),(x-2,60),(x+5,60),(x+7,54)],"black",y=88,z=-50)
    m.tube([(-323,-64,54),(-324,-106,57),(-250,-112,70),(-164,-103,64),
            (-101,-92,18),(-40,-78,-47)],8,"rubber",n=14)
    m.box((-50,-79,-56),(304,13,28),"black",4)
    for j in range(18):
        height = 18 if j%4==0 else 9
        m.box((-184+j*16,-86,-49-height/2),(6,2,height),"khaki")
    for i in range(8):
        x = -168+i*34
        m.box((x,0,94),(18,119,34),"gunmetal",5)
    for s in SIDES:
        _stud(m,-333,s*90,57,10)
        _stud(m,-333,s*90,-61,10)


def _pkmt(m):
    _cast(m,-197,179,40,-82,34,"gunmetal",14)
    _nose(m,131,709,14,"bell")
    _rail(m,160,462,-38,11)
    _round(m,[(153,31),(180,32),(215,25),(416,22),(422,26),
              (451,26),(462,22),(468,16)],"gunmetal")
    for x,r in ((206,29),(219,26),(414,24),(449,28),(599,16)):
        _round(m,[(x-4,r-2),(x-3,r),(x+3,r),(x+4,r-2)],"black")
    # A high curved grip leaves daylight above the plain sleeve.
    m.tube([(201,0,20),(227,0,42),(237,0,58),(237,0,65),
            (231,0,72),(221,0,75),(158,0,75)],7,"gunmetal",n=14)
    _round(m,[(150,10),(154,14),(214,14),(220,11)],"rubber",z=75)
    for x in range(159,213,8):
        _round(m,[(x-2,14),(x,15),(x+2,14)],"black",z=75)
    # Two isolated feet rather than the shared solid apron.
    for x in (-109,134):
        m.box((x,0,-86),(42,57,42),"gunmetal",5)
        m.box((x,0,-108),(71,74,11),"black",3)
        for side in SIDES:
            _stud(m,x,side*29,-90,8)
    _skin(m,[(-299,0,-27,27,26),(-280,0,-27,47,50),
             (-217,0,-21,45,56),(-181,0,-20,32,48)],"gunmetal")
    for s in SIDES:
        m.loft([(-255,s*y,-29,r,r) for y,r in
                ((37,32),(49,32),(52,28),(53,23))],"black",axis="y")
        _stud(m,-255,s*53,-29,16)
        m.rod((166,s*24,-103),(263,s*12,-46),5,"gunmetal",n=12)
    m.tube([(-273,0,-53),(-286,0,-74),(-291,-1,-92),(-288,-3,-111),
            (-276,-6,-126),(-246,-9,-136),(-198,-11,-141),(-162,-10,-140)],
           5,"rubber",n=12)
    _round(m,[(-177,7),(-169,11),(-138,11),(-136,9)],"steel",y=-10,z=-140)
    for x in (-166,-159,-142):
        _round(m,[(x-1,12),(x+2,12)],"black",y=-10,z=-140)


def _m60d(m):
    _cast(m,-188,167,39,-78,34,"black",15)
    _fork(m,-194,-17,129,74)
    _nose(m,126,630,18,"flat")
    _rail(m,135,411,-42,16)
    _sleeve(m,152,331,39,"gunmetal",2,pierced=True)
    _wrap(m,151,321,"rubber",38,-51)
    _satchel(m,-42,-77,138,128,"fabric")
    _fin(m,467,63,18)
    _arch(m,119,37,119,71,"rubber",16,stowed=True)
    # Transverse spider sight: circular from the station, thin edge from the floor.
    m.box((-139,0,38),(52,49,14),"black",4)
    m.box((-139,0,51),(21,24,22),"gunmetal",3)
    for s in SIDES:
        _stud(m,-139,s*13,52,5)
        m.rod((-139,s*7,50),(-139,s*26,65),3,"black")
    def rim(radius, gauge):
        m.tube([(-139,radius*cos(i*tau/40),89+radius*sin(i*tau/40))
                for i in range(41)],gauge,"gunmetal",n=10)
    rim(37,3)
    rim(20,1.4)
    rim(5,1.2)
    for i in range(8):
        y,z = cos(i*tau/8),sin(i*tau/8)
        m.rod((-139,5*y,89+5*z),(-139,37*y,89+37*z),1,"black",n=8)


# Fictional display spans, not reference dimensions. Paired studies share a scale.
STUDIES = {
    "rpk74": (_rpk74, 1.04),
    "rpk16": (_rpk16, .90),
    "pkm": (_pkm, 1.13),
    "m249": (_m249, .96),
    "m60": (_m60, 1.10),
    "uk59l": (_uk59l, 1.08),
    "rpd": (lambda m: _round_pair(m, False), 1.01),
    "rpdn": (lambda m: _round_pair(m, True), 1.01),
    "nsv": (_nsv, 1.32),
    "m2hb": (_m2hb, 1.48),
    "kpvt": (_kpvt, 1.67),
    "m240": (_m240, 1.17),
    "m242": (_m242, 1.83),
    "pkmt": (_pkmt, 1.00),
    "m60d": (_m60d, .99),
}


def _wear(m, label):
    """Scatter short rubs on raised edges; keep broad flat faces quiet."""
    rng = Random(label)
    tree = BVHTree.FromBMesh(m.bm)
    m.bm.faces.ensure_lookup_table()
    slots = tuple(m.slots)
    chips = []
    for side in SIDES:
        for _ in range(400):
            x = rng.uniform(-390, 450)
            z = rng.uniform(-134, 94)
            hit, normal, face, _ = tree.ray_cast((x,side*230,z), (0,-side,0))
            if hit is None or abs(normal.y) < .64:
                continue
            base = slots[m.bm.faces[face].material_index]
            if base not in ("gunmetal","black","meg","bntg","leather","rust"):
                continue
            # A visible change in depth nearby indicates a lip or panel edge.
            other, _, _, _ = tree.ray_cast((x,side*230,z+rng.choice((-4,4))), (0,-side,0))
            if other is not None and abs(hit.y-other.y) < 1.6:
                continue
            key = "khaki" if base in ("leather","rust") else "steel"
            chips.append((hit,key))
    for p,key in chips:
        m.box(p,(rng.uniform(1.2,6),.62,rng.uniform(.4,1.25)),key,
              rot=(0,rng.uniform(-27,27),0))


def build(label):
    draw, span = STUDIES[label]
    m = Assembly()
    draw(m)
    _wear(m,label)
    lo, hi = min(v.co.x for v in m.bm.verts), max(v.co.x for v in m.bm.verts)
    if m.magazine.bm.verts:
        from long_gun_view import PROFILES
        x, z = m.grip_center
        scale = 100*span/(hi-lo)
        grip = PROFILES["weapon_ld_"+label].grip
        if abs(grip[0]-(x-(lo+hi)/2)*scale) > .03 or abs(grip[2]-z*scale) > .03:
            raise ValueError(f"{label}: first-person grip no longer matches Blender")
    # Same longitudinal centre and Z=0 display axis as the carbine.
    for part in (m, m.magazine):
        if part is m.magazine and part.bm.verts:
            _wear(part,label+"_Mag")
        for v in part.bm.verts:
            v.co.x -= (lo+hi)/2
            v.co *= span/(hi-lo)
    return m


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT.mkdir(exist_ok=True, parents=True)
    for label in STUDIES:
        model = build(label)
        if model.magazine.bm.verts:
            for part, suffix in model.parts(label):
                export_study(part, suffix)
            continue
        name = "SM_LD_Study_" + label
        for key in model.slots:
            if not (ROOT/"Content/Expedition/Models"/f"M_Field_{key}.uasset").is_file():
                raise ValueError(f"{name}: missing finish {key}")
        # Blender's export-time triangulator names its temporary mesh ".001".
        # Triangulate in place so the FBX geometry and model names match.
        obj = model.to_object(name)
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bm.to_mesh(obj.data)
        bm.free()
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        path = OUT/(name+".fbx")
        bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True,
                                 object_types={"MESH"}, axis_forward="-Y", axis_up="Z",
                                 apply_unit_scale=True, bake_anim=False, mesh_smooth_type="FACE")
        data = path.read_bytes()
        if not all(data.count(name.encode()+b"\x00\x01"+kind) == 1 for kind in (b"Geometry", b"Model")):
            raise ValueError(f"Bad export: {name}")
        print(name, len(obj.data.polygons), "triangles", list(model.slots),
              tuple(round(d,4) for d in obj.dimensions), len(data), "bytes")


if __name__ == "__main__":
    main()

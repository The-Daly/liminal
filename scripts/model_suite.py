"""Quarters C: a heating riser and the sleeping shelf. Suite-local UE metres.

Run py -3.13 -B scripts/model_suite.py. Place the single movable mesh at the
suite origin without rotation. Use separate footprints, not the combined bounds.
"""
from math import cos, pi, sin, tau

from expedition_mesh import Model, Vector, bpy


NAME = "SM_LD_LoftServices"
BLUE = "refill_blue"
X = -4.26
DECK = 2.56
NIGHTSTAND = (-2.41, 10.98, .72, .62)
BOOKCASE = (-1.43, 11.24, 1.00, .34)
BULB = (-2.54, 11.01, 3.53)
VALVES = ((-4.052, 8.28, 2.12), (-4.052, 7.61, 3.14))


def _run(m, bend, radius):
    """Concentric quarter bends. The narrow pipe just clears the deck underside."""
    rings = []

    def ring(y, z, a):
        rings.append(((X,y,z), Vector((radius,0,0)),
                      Vector((0,radius*sin(a),radius*cos(a)))))

    ring(11.454, 2.58-bend, 0)
    for i in range(11):
        a = pi*i/20
        ring(7.85-bend*sin(a), 2.58-bend*cos(a), a)
    for i in range(11):
        a = pi/2+pi*i/20
        ring(7.85-bend*sin(a), 3.93-bend*cos(a), a)
    ring(11.454, 3.93+bend, pi)
    m._sweep(rings, 20, BLUE)


def _band(m, y, z, r, width, key, up=False, n=18):
    axis = Vector((0,0,1) if up else (0,1,0))
    p = Vector((X,y,z))
    m.rod(p-axis*width/2, p+axis*width/2, r, key, n=n)


def _flange(m, y, z, r, up=False):
    # Two separate cast faces with a compressed black seam and hex fasteners.
    _band(m,y,z,r+.014,.127,"gunmetal",up)
    _band(m,y,z,r+.031,.013,"rubber",up)
    for side in (-1,1):
        d = side*.017
        _band(m, y if up else y+d, z+d if up else z, r+.039,.022,"steel",up,24)
    for i in range(6):
        a = tau*(i+.5)/6
        x, b = X+(r+.026)*cos(a), (r+.026)*sin(a)

        def stud(t):
            return (x,y+b,z+t) if up else (x,y+t,z+b)

        for side in (-1,1):
            m.rod(stud(side*.026),stud(side*.039),.0105,"gunmetal",n=6)
        m.rod(stud(-.044),stud(.044),.0058,"steel",n=8)


def _strap(m, y, z, r, up=False):
    def shape(w, d, h):
        return (w,h,d) if up else (w,d,h)

    # The upper supply hugs the underside of the deck. Offset the fixing
    # plate downwards so both anchors remain exposed below the soffit.
    offset = -.033 if not up and 2.33 < z < 2.35 else 0.
    m.box((-4.417,y,z+offset),shape(.032,.066,.167),"gunmetal")
    m.box((-4.351,y,z),shape(.133,.041,.028),"steel")
    _band(m,y,z,r+.005,.054,"rubber",up)
    _band(m,y,z,r+.011,.038,"steel",up)
    for s in (-1,1):
        dy,dz = (s*.063,0) if up else (0,s*.063)
        m.rod((-4.405,y+dy,z+dz+offset),(-4.39,y+dy,z+dz+offset),.009,"brass",n=6)


def _wheel(m, at, up):
    x,y,z = at
    _band(m,y,z,.068,.184,"gunmetal",up)
    for s in (-1,1):
        _band(m,y if up else y+s*.077,z+s*.077 if up else z,.075,.015,"brass",up)
    m.loft([(X+d,y,z,r,r) for d,r in ((0,.057),(.071,.055),(.09,.041),
            (.096,.042),(.11,.026),(.126,.026))],"brass",axis="x",n=16)
    m.rod((X+.106,y,z),(x+.012,y,z),.014,"steel",n=12)
    m.rod((X+.103,y,z),(X+.119,y,z),.036,"gunmetal",n=6)
    m.rod((x-.033,y,z),(x+.011,y,z),.03,"red",n=14)
    m.rod((x+.009,y,z),(x+.021,y,z),.016,"steel",n=6)
    for i in range(5):
        a = i*tau/5+.28
        m.rod((x-.018,y,z),(x,y+.131*cos(a),z+.131*sin(a)),.013,"red",.008,8)
    # Small scallops in the rim catch light from the doorway.
    rim = []
    for i in range(49):
        a = i*tau/48
        r = .133+.003*cos(12*a)
        rim.append((x,y+r*cos(a),z+r*sin(a)))
    m.tube(rim,.013,"red",n=8)


def _pipework(m):
    for bend,r in ((.46,.054),(.24,.039)):
        _run(m,bend,r)
        y = 7.85-bend
        _flange(m,y,3.59,r,True)
        _flange(m,9.64,3.93+bend,r)
        for z in (2.77,3.81):
            _strap(m,y,z,r,True)
        for b in (8.72,10.94):
            _strap(m,b,3.93+bend,r)
        for b in (8.04,10.42,11.21):
            _strap(m,b,2.58-bend,r)
        for z in (2.58-bend,3.93+bend):
            _band(m,11.422,z,r+.017,.058,"gunmetal")
            _band(m,11.392,z,r+.01,.02,"brass")
            for i in range(2):
                _band(m,10.69+.043*i,z,r+.0018,.02,"white" if bend>.3 else "brass")
    _flange(m,8.83,2.12,.054)
    for i,at in enumerate(VALVES):
        _wheel(m,at,bool(i))

    # Galvanised surface conduit, two couplings and an inspection cover.
    m.box((-4.38,7.97,2.97),(.106,.229,.276),"gunmetal",.014)
    m.box((-4.319,7.97,2.97),(.021,.204,.253),"steel",.006)
    m.box((-4.305,7.97,2.982),(.009,.115,.051),"black")
    for i in range(5):
        m.box((-4.299,7.931+i*.017,2.982),(.004,.009,.024 if i%2 else .013),"white")
    for dy in (-.082,.082):
        for dz in (-.102,.102):
            m.rod((-4.31,7.97+dy,2.97+dz),(-4.301,7.97+dy,2.97+dz),.007,"gunmetal",n=8)
    for i in range(2):
        y = 7.938+.064*i
        r = 8.15-y
        z = 3.73+r
        elbow = [(-4.37,8.15-r*cos(j*pi/16),3.73+r*sin(j*pi/16)) for j in range(9)]
        m.tube([(-4.37,y,3.09), *elbow, (-4.37,11.454,z)], .015,"steel",n=10)
        m.rod((-4.37,y,3.104),(-4.37,y,3.156),.024,"brass",n=6)
        for b in (8.44,9.85,11.08):
            m.rod((-4.37,b-.034,z),(-4.37,b+.034,z),.021,"gunmetal",n=10)
            m.box((-4.407,b,z),(.051,.041,.032),"steel")


def _crate(m):
    x,y,w,d = NIGHTSTAND
    # Reclaimed shipping crate, still bearing steel corner straps and nail heads.
    for s in (-1,1):
        m.box((x+s*.268,y,DECK+.038),(.076,.546,.076),"leather",.006)
        for side in (-1,1):
            m.box((x+s*.318,y+side*.262,DECK+.285),(.051,.055,.47),"clippers")
    m.box((x,y,DECK+.291),(.628,.511,.415),"gunmetal")
    for i in range(4):
        z = DECK+.129+i*.111
        for side in (-1,1):
            m.box((x,y+side*.279,z),(.692,.031,.105),"khaki" if i==2 else "leather")
            m.box((x+side*.333,y,z),(.027,.52,.105),"clippers")
        for s in (-1,1):
            m.rod((x+s*.317,y-.291,z),(x+s*.317,y-.302,z),.006,"steel",n=7)
    for s in (-1,1):
        m.box((x+s*.231,y-.299,DECK+.297),(.042,.012,.448),"gunmetal")
        for dz in (.107,.486):
            m.rod((x+s*.231,y-.30,DECK+dz),(x+s*.231,y-.309,DECK+dz),.009,"steel",n=8)
    for i in range(3):
        m.box((x,y+(i-1)*.203,DECK+.544),(w,.201,.048),"khaki",.003)
    m.box((x,y-.298,DECK+.366),(.18,.016,.075),"steel",.004)
    m.tube([(x-.067,y-.305,2.94),(x-.067,y-.327,2.894),
            (x-.05,y-.328,2.88),(x+.05,y-.328,2.88),(x+.067,y-.327,2.894),
            (x+.067,y-.305,2.94)],.007,"brass",n=8)
    m.box((x+.081,y-.296,2.759),(.166,.006,.071),"white")
    for j in range(10):
        m.box((x+.018+j*.011,y-.3,2.76),(.002+.002*(j%3),.003,.043),"black")


def _lamp(m):
    x,y,z = BULB
    def turn(profile, key, n=24):
        m.loft([(x,y,z+h,r,r) for h,r in profile],key,n=n)

    turn(((-.402,.101),(-.397,.116),(-.377,.116),(-.363,.101),(-.352,.061),
          (-.323,.035),(-.316,.024)), "gunmetal")
    turn(((-.32,.023),(-.31,.022),(-.303,.014),(-.171,.014),(-.155,.026),
          (-.146,.035),(-.134,.035)),"brass",16)
    turn(((-.14,.042),(-.126,.048),(-.115,.044),(-.096,.032),(-.072,.032)),"leather")
    for i in range(3):
        m.rod((x,y,z-.105+.011*i),(x,y,z-.099+.011*i),.037,"brass",n=18)
    turn(((-.078,.024),(-.05,.027),(-.03,.043),(-.008,.052),(.013,.054),
          (.034,.047),(.052,.031),(.06,.012),(.061,.004)),"amber")
    for i in range(6):
        a = i*tau/6
        m.tube([(x+r*cos(a),y+r*sin(a),z+h) for r,h in
                ((.04,-.13),(.082,-.089),(.09,-.054),(.09,.031),(.065,.086),(.011,.1))],
               .0037,"gunmetal",n=6)
    for h in (-.06,.025):
        m.tube([(x+.09*cos(i*tau/28),y+.09*sin(i*tau/28),z+h)
                for i in range(29)],.0032,"brass",n=6)
    turn(((.093,.02),(.104,.02),(.11,.011)),"brass",12)
    m.rod((x,y,z-.122),(x+.087,y,z-.122),.006,"brass",n=8)
    m.rod((x+.085,y,z-.122),(x+.085,y,z-.269),.002,"gunmetal",n=6)
    for i in range(10):
        m.rod((x+.085,y,z-.131-i*.013),(x+.085,y,z-.124-i*.013),.004,"brass",n=7)
    m.ell((x+.085,y,z-.268),(.011,.011,.019),"red",n=10)
    m.tube([(x,y+.09,z-.388),(x+.014,11.232,3.137),(x+.1,11.265,3.137),
            (x+.143,11.301,3.136),(x+.15,11.327,3.11),(x+.156,11.36,2.602),
            (x+.145,11.41,2.58),(x+.42,11.453,2.58)],.006,"rubber",n=7)


def _journal(m):
    # A ribbon marks the page; folded wire spectacles sit on the cover.
    x,y,z = -2.238,10.9,DECK+.568
    for h in (.004,.037):
        m.box((x,y,z+h),(.184,.266,.008),"meg",.002)
    m.box((x,y,z+.02),(.176,.254,.027),"white",.002)
    m.box((x-.088,y,z+.02),(.016,.266,.041),"leather",.005)
    m.box((x+.028,y-.144,z+.021),(.011,.04,.002),"red")
    m.box((x,y+.077,z+.042),(.093,.048,.003),"khaki")
    for i in range(3):
        m.box((x-.009,y+.065+.011*i,z+.044),(.056-i*.01,.003,.002),"gunmetal")
    y -= .028
    for side in (-1,1):
        xx = x+side*.034
        m.tube([(xx+.026*cos(tau*j/24),y+.022*sin(tau*j/24),z+.052)
                for j in range(25)],.002,"brass",n=6)
        m.tube([(x+side*.061,y,z+.052),(x+side*.064,y+.003,z+.044),
                (x-side*.031,y+.009*side,z+.044),(x-side*.057,y+.018*side,z+.044)],
               .002,"gunmetal",n=6)
    m.tube([(x-.01,y,z+.052),(x,y+.003,z+.054),(x+.01,y,z+.052)],.002,"brass",n=6)


def _library(m):
    x,y,w,d = BOOKCASE
    m.box((x,y+.15,3.045),(w-.033,.029,.945),"leather")
    for s in (-1,1):
        m.box((x+s*.482,y,3.042),(.036,d,.964),"clippers",.005)
    for z in (2.63,3.066,3.521):
        m.box((x,y,z),(.936,d-.01,.035),"khaki",.004)
        m.box((x,y-.168,z),(.94,.009,.032),"leather")
    ink = ("meg","leather","bntg","khaki","rust","gunmetal")
    for row,z in enumerate((2.648,3.084)):
        edge = x-.438
        for i in range(9-row*2):
            a = i+row*3
            width = .043+.009*(a%4)
            h = .247+.026*((a*7)%6)
            front = y-.128+.01*((a*5)%4)
            xx = edge+width/2
            m.box((xx,front+.108,z+h/2),(width,.216,h),ink[a%6])
            m.box((xx,front+.109,z+h-.002),(width-.009,.191,.006),"white")
            for offset in (.035,h-.043):
                m.box((xx,front-.002,z+offset),(width-.006,.005,.009),"brass")
            if a%3:
                m.box((xx,front-.002,z+.141),(width*.72,.005,.047),"white")
            edge += width+.004
        for j in range(2+row):
            m.box((x+.29-j*.023,y,z+.027+j*.056),(.27,.228,.055),ink[j+row+1])
            m.box((x+.29-j*.023,y-.115,z+.027+j*.056),(.249,.006,.041),"white")


def _photographs(m):
    # Three little relief prints: a distant town, a sun over water, an empty hall.
    for i,(x,z,w,h) in enumerate(((-3.79,4.09,.51,.38),(-3.29,4.22,.343,.439),
                                   (-2.86,4.073,.41,.307))):
        m.box((x,11.428,z),(w,.046,h),"leather",.004)
        m.box((x,11.404,z),(w-.036,.009,h-.036),"white")
        m.box((x,11.398,z+.008),(w-.078,.005,h-.092),"neutral_trim" if i==2 else "khaki")
        m.rod((x,11.449,z+h/2+.05),(x,11.415,z+h/2+.05),.009,"brass",n=10)
        m.tube([(x-w*.34,11.426,z+h*.48),(x,11.423,z+h/2+.05),
                (x+w*.34,11.426,z+h*.48)],.002,"gunmetal",n=6)
        if i < 2:
            m.rod((x+.062,11.396,z+.071),(x+.062,11.392,z+.071),.034,"white",n=18)
            m.box((x,11.393,z-h*.15),(w-.078,.006,h*.34),"bntg")
            if i == 0:
                for j in range(9):
                    height = .054+.027*((j*7)%5)
                    m.box((x-.181+j*.043,11.389,z-.086+height/2),
                          (.041,.006,height),"gunmetal" if j%2 else "meg")
            else:
                for j in range(4):
                    m.box((x+.06,11.388,z-.018-j*.018),(.033+j*.012,.004,.005),"brass")
        else:
            for s in (-1,1):
                for t in (-1,1):
                    m.rod((x+s*.146,11.393,z+t*.083),(x+s*.022,11.393,z+t*.028),
                          .003,"khaki",n=6)
            m.box((x,11.393,z),(.048,.006,.061),"black")
            m.box((x,11.391,z+.052),(.044,.005,.009),"white")


def build():
    m = Model()
    _pipework(m)
    _crate(m)
    _lamp(m)
    _journal(m)
    _library(m)
    _photographs(m)
    axes = tuple(zip(*(v.co for v in m.bm.verts)))
    print(NAME, "UE bounds (m)", [(round(min(a),4),round(max(a),4)) for a in axes])
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build().export(NAME)

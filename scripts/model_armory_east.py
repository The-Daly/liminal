"""Original, sealed exterior studies for the armory register.

Side illustrations use the display carbine's drawing grid. Each study exports
as a body and curved magazine sharing one pivot, +X towards the nose, +Z up.
"""

from dataclasses import dataclass
from math import atan, cos, degrees, sin, tau
from random import Random

from expedition_mesh import Model, OUT, bmesh, bpy
from armory_catalog import MAG_CONTACTS, PORTABLE, check_grip
from model_archive import _type
from model_display_carbine import _cut_shell, _profile, _round, _skin, _stud


@dataclass(frozen=True)
class Study:
    back: str
    front: str
    panel: str
    accent: str
    span: int
    reach: int
    tip: int
    curl: int
    drop: int


# Original art proportions, not measurements or functional layouts.
STUDIES = {
    "ak74":  Study("comb", "reed", "rust", "leather", 451, 254, 487, 36, 163),
    "ak74u": Study("wire", "stub", "neutral_trim", "khaki", 393, 202, 314, 41, 139),
    "akm":   Study("swan", "grain", "leather", "rust", 469, 243, 455, 63, 165),
    "ak101": Study("slab", "inlay", "khaki", "canvas", 445, 279, 468, 25, 151),
    "ak102": Study("square", "block", "bntg", "khaki", 383, 224, 364, 24, 127),
    "ak103": Study("saddle", "grain", "rust", "leather", 430, 271, 479, 86, 174),
    "ak104": Study("wedge", "fin", "meg", "trim", 400, 217, 371, 63, 152),
    "ak105": Study("oval", "round", "neutral_trim", "neutral", 421, 251, 386, 40, 149),
    "ak12":  Study("split", "shelf", "rubber", "bntg", 458, 306, 476, 39, 166),
    "mk47":  Study("bridge", "long", "canvas", "rubber", 446, 342, 449, 78, 164),
    "rd704": Study("step", "low", "bntg", "steel", 425, 293, 428, 73, 155),
    "nl545": Study("facet", "facet", "rubber", "gunmetal", 466, 328, 494, 30, 160),
}

SIDES = (-1, 1)
TIMBER = ("comb", "swan", "saddle")
LAYERED = ("split", "bridge", "step", "facet")
FIELD_MARKS = {"slab":"R-02", "square":"C-17", "saddle":"W-08", "wedge":"K-33", "oval":"E-15"}


def _chip(m, x, y, z, width, height, color, slope=0.):
    # A broken flake catches the light without a uniform silver outline.
    outline = [(-.5, 0), (-.18, .52), (.02, .22), (.34, .42),
               (.5, -.14), (.15, -.18), (-.12, -.5)]
    _profile(m, [(x+a*width, z+b*height+a*width*slope) for a, b in outline],
             y, .45, color)


def _grain(m, rng, x, end, y, z, height, dark, light):
    """Long tapered grain lines part around an eccentric knot on the flat cheeks."""
    for i in range(9):
        a, b = rng.uniform(.02, .24), rng.uniform(.71, .98)
        def line(t, edge):
            u = a+(b-a)*t
            knot = 1/(1+125*(u-.41)**2)
            wave = sin(9*u+.23*i)*.06 + sin(19*u+i)*.016
            v = (i-4)*.092 + wave + (.105 if i >= 4 else -.10)*knot
            return x+(end-x)*u, z+v*height+edge*sin(t*3.12+.01)*(.48 if i%3 else .84)
        points = [line(k/16, 1) for k in range(17)]
        points += [line(k/16, -1) for k in range(16, -1, -1)]
        _profile(m, points, y, .46, dark if i%4 else light)
    knot_x = x+.41*(end-x)
    m.ell((knot_x, y, z-.074*height), ((end-x)*.047, .55, .074*height), dark, n=12)


def _heel(m, back, top, bottom, skew, face):
    _profile(m, [(back, top-7), (back+6, top), (back+18, top-2),
                 (back+skew+18, bottom+2), (back+skew+6, bottom),
                 (back+skew, bottom+8)], 0, 43, "rubber", 3.2)
    for i in range(11):
        t = (i+1)/12
        x, z = back+t*skew, top+(bottom-top)*t
        m.box((x, 0, z), (3.4, 36, 3.2), "black", .72, (0, -6, 0))
        for s in SIDES:
            m.box((x+6, s*21.4, z), (7, 1.15, 2.4), face, rot=(0, -6, 0))


def _solid(m, d, rng):
    x = -d.span
    swan = d.back == "swan"
    top = -8 if swan else (14 if d.back == "slab" else 3)
    bottom = -119 if swan else (-88 if d.back == "saddle" else -104)
    shell = d.panel if d.back in TIMBER else "rubber"
    _profile(m, [(x+10, top-1), (x+64, top+4), (x+138, top+6),
                 (-253, 7), (-223, -3 if swan else 5), (-188, 8), (-137, 9),
                 (-139, -43), (-180, -46), (-211, -43), (-237, -48),
                 (x+148, bottom+37), (x+78, bottom+12), (x+24, bottom+3)],
             0, 40, shell, 6)
    _heel(m, x, top, bottom, 13, "sole")
    if d.back in ("saddle", "slab"):
        _skin(m, [(x+35, 0, top-3, 17, 7), (x+51, 0, top+3, 23, 13),
                  (x+126, 0, top+4, 24, 14), (-252, 0, 7, 18, 8)],
              d.accent, power=.48)
    for s in SIDES:
        if d.back in TIMBER:
            if d.back == "saddle":
                _grain(m, rng, x+24, -243, s*20, -35, 45, d.accent, "clippers")
            else:
                # The stained material now supplies these nine lines. Preserve
                # the random sequence used by the independently exported magazine.
                for _ in range(18):
                    rng.random()
            for i in range(4):
                _chip(m, x+26+i*5, s*20, bottom+25+i*2, 7, 1.8, "khaki", .3)
        else:
            _profile(m, [(x+35, -2), (-201, -8), (-227, -35),
                         (x+78, -74), (x+44, -75)], s*20, 4, d.panel, 1.6)
            for i in range(3):
                m.box((x+75+26*i, s*22, -27), (14, 1.6, 33-i*6),
                      d.accent, .65, (0, 26, 0))
        _stud(m, x+40, s*20, bottom+37, 4)
        _stud(m, -194, s*20, -21, 4)
        if d.back == "comb":
            # A dark lip and a narrow highlight read as a shallow inset.
            for offset, depth, finish in ((0,20.6,"rubber"),(2,21.1,"leather")):
                _profile(m, [(x+58+offset,-29),(x+69,-21-offset),(-248,-21-offset),
                             (-238-offset,-25),(-250,-31+offset),(x+69,-38+offset)],
                         s*depth,.8,finish,.32)
            m.box((x+113,s*21.55,-31),(64,.35,1),"clippers",rot=(0,-3,0))
        elif not swan:
            m.box((x+87, s*20, bottom+32), (26, 2, 7), "black", .9, (0, -16, 0))
    if swan:
        # One worn, hanging loop against the sloped heel.
        m.box((x+75,0,-105),(34,21,6),"gunmetal",1.6,(0,-16,0))
        m.rod((x+75,-14,-107),(x+75,14,-107),4,"black",n=18)
        m.tube([(x+75,-13,-107),(x+69,-17,-119),(x+68,-15,-124),
                (x+68,-11,-126),(x+68,11,-126),(x+68,15,-124),
                (x+69,17,-119),(x+75,13,-107)],2.1,"steel",n=12)
        _stud(m,x+75,-14,-107,3.2)


def _field_cover(m, x, side, bridge):
    """Differentiate the two open stocks even at inventory scale."""
    if bridge:
        # Double welt around a patched canvas panel, with two missing stitches.
        outline = [(48,6),(62,22),(163,22),(177,12),(167,-18),(54,-18)]
        _profile(m, [(x+u,z) for u,z in outline], side*24, 3, "glove", 1.3)
        _profile(m, [(x+54,5),(x+65,18),(x+162,18),(x+172,10),
                     (x+164,-14),(x+58,-14)], side*25.5, 2, "canvas", .9)
        for u in range(65,160,6):
            for z in (-11,15):
                if (u,z) not in ((89,15),(95,15)):
                    m.rod((x+u,side*26.5,z),(x+u+3,side*26.5,z),.7,"khaki",n=6)
        for u in (77,137):
            m.box((x+u,side*26,2),(12,3,37),"leather",1.3,rot=(0,9,0))
            _stud(m,x+u+2,side*27.5,-9,2.7)
        return

    # Moulded inset with a stepped lower edge and rubbed corners.
    _profile(m, [(x+49,9),(x+57,14),(x+154,14),(x+175,0),
                 (x+165,-17),(x+88,-17),(x+81,-10),(x+52,-10)],
             side*23.5, 3, "gunmetal", 1.4)
    for j in range(9):
        u = x+91+j*8
        m.box((u,side*25,0),(4.6,3.4,22),"rubber",1.5,rot=(0,-14,0))
    _stud(m,x+66,side*25,2,7)
    _stud(m,x+66,side*26,2,3.8)
    _chip(m,x+70,side*25,12,17,1.4,"steel")
    _chip(m,x+136,side*25,-15,31,1.2,"steel",.02)


def _open(m, d):
    x = -d.span
    if d.back == "wire":
        # Open teardrop with an enamelled spine and a cracked cloth wrap.
        for s in SIDES:
            m.tube([(-147, 11*s, -11), (x+30, 11*s, -6), (x+17, 11*s, -11),
                    (x+12, 11*s, -23), (x+22, 11*s, -91), (x+31, 11*s, -99),
                    (x+45, 11*s, -98), (-146, 11*s, -28)], 6, "gunmetal", 14)
        _skin(m, [(x+30, 0, -6, 17, 7), (x+35, 0, -6, 21, 11),
                  (x+127, 0, -8, 21, 11), (x+136, 0, -8, 17, 7)], d.panel)
        for j in range(5):
            px = x+51+7*j
            _skin(m, [(px, 0, -7, 21.7, 12), (px+6, 0, -7, 21.7, 12)],
                  "canvas" if j != 3 else "glove")
        _heel(m, x, -3, -106, 12, "sole")
        return
    rounded = d.back == "oval"
    square = d.back in ("square", "bridge")
    low = d.back == "step"
    wedge = d.back == "wedge"
    high = 22 if square else (2 if low else 14)
    bottom = -82 if low else (-117 if wedge else -100)
    _heel(m, x, high, bottom, 10, "sole")
    _profile(m, [(x+10, high-1), (x+49, high), (x+67, high-16),
                 (x+54, -37), (x+49, bottom+26), (x+71, bottom+11),
                 (x+61, bottom+2), (x+22, bottom+3)], 0, 37, d.panel, 4)
    _skin(m, [(x+25, 0, -6, 17, 17), (x+46, 0, -4, 22, 21),
              (-249, 0, -7, 20, 19), (-207, 0, -10, 17, 16),
              (-139, 0, -10, 17, 18)], "gunmetal", power=.89 if rounded else .41)
    if rounded:
        m.tube([(x+40, 0, -29), (x+44, 0, -66), (x+50, 0, -77),
                (x+68, 0, -85), (x+84, 0, -84), (-223, 0, -45),
                (-208, 0, -34), (-200, 0, -17)], 14, d.panel, 20)
        m.ell((x+97, 0, -1), (88, 27, 27), d.panel, n=32)
    else:
        elbow = x+139 if square else x+68
        stop = -246 if d.back == "split" else -176
        _profile(m, [(x+28, bottom+9), (x+53, bottom+23),
                     (elbow, bottom+24), (stop-29, -15), (stop+16, -15),
                     (stop+14, -38), (elbow+9, bottom+3), (x+37, bottom+1)],
                 0, 29, d.panel, 3.2)
        if d.back in ("bridge", "facet", "split"):
            _profile(m, [(x+101, -17), (x+124, -20), (x+161, -78 if square else -51),
                         (x+141, -86 if square else -58)], 0, 16, "gunmetal", 2.6)
        end = -270 if d.back in ("split", "step") else -218
        _profile(m, [(x+35, high-4), (x+52, high+5), (end-29, high+4),
                     (end, 2), (end-13, -22), (x+46, -25)],
                 0, 47, d.panel, 4.2)
    for s in SIDES:
        _stud(m, x+33, s*18.5, -51, 5)
        _stud(m, -183, s*17, -14, 4)
        if low:
            _profile(m, [(x+23,1),(x+49,0),(x+82,-22),(x+47,-59),(x+24,-54)],
                     18*s,7,"gunmetal",2)
            _stud(m,x+39,s*22,-32,9)
            _stud(m,x+39,s*23,-32,5)
            m.rod((x+64,s*14,-70),(-205,s*14,-35),2.3,"gunmetal",n=12)
            for j in range(7):
                m.box((-257+9*j,s*19,-8),(4,4,14),"rubber",1.4,rot=(0,-15,0))
        if rounded:
            # Faded station stencil 07, broken at the curve of the cheek.
            for xx, zz, w, h, angle in ((-7, 8, 11, 3, 0), (-7, -8, 11, 3, 0),
                                          (-12, 0, 3, 13, 0), (-2, 0, 3, 13, 0),
                                          (8, 8, 12, 3, 0), (9, -1, 3, 17, 23)):
                m.box((x+96+xx, 26.2*s, zz-2), (w, 2.1, h), "khaki", rot=(0, angle, 0))
        else:
            if d.back in ("bridge", "split"):
                _field_cover(m, x, s, d.back == "bridge")
            else:
                for j in range(4 if low else 6):
                    m.box((x+62+15*j, s*23.5, -9), (6, 1.6, 13),
                          "black", .6, (0, -28 if wedge else 24, 0))
            if square or wedge:
                _profile(m, [(x+26, -24), (x+49, -29), (x+43, -75), (x+31, -79)],
                         s*18.4, 2, d.accent, .8)
            if low:
                _chip(m, x+67, s*23.55, -18, 56, 3, "steel", .013)


def _lower_arc(m, d, rng):
    """Cast, closed arc. Painted lines and ribs follow its changing tangent."""
    def edge(t, offset):
        a = atan(2*d.curl*t/d.drop)
        return 18+d.curl*t*t+offset*cos(a), -41-d.drop*t+offset*sin(a)

    def band(t0, t1, mid, width, y, depth, color, bevel=0):
        steps = max(1, round(12*(t1-t0)))
        points = []
        for sign in (-1, 1):
            for i in range(steps+1):
                u = i/steps if sign < 0 else 1-i/steps
                points.append(edge(t0+u*(t1-t0), mid+sign*width*.5))
        _profile(m, points, y, depth, color, bevel)

    shell = "rust" if d.back in ("comb","facet") else ("black" if d.curl >= 60 else "rubber")
    ribs = "leather" if shell == "rust" else "gunmetal"
    band(0, 1, 0, 68, 0, 34, shell, 2.4)
    band(.939, .976, 0, 71, 0, 36, ribs, 1)
    band(.972, 1.031, 0, 75, 0, 39, "black", 1.7)
    band(.015, .119, 0, 72, 0, 37, "gunmetal", 1.2)
    for s in SIDES:
        for xx in (-29, 29):
            band(.11, .947, xx, 4, s*17, 3.1, ribs, 1.1)
        if d.back in ("comb","facet"):
            # Smooth resin face with a small mould mark, not stamped steel ribs.
            band(.14,.185,0,55,s*17,2.1,ribs,.7)
            band(.87,.921,0,56,s*17,1.8,ribs,.6)
            px,pz = edge(.79,14)
            m.rod((px,16.9*s,pz),(px,17.5*s,pz),6,ribs,n=20)
            m.rod((px,17.4*s,pz),(px,17.8*s,pz),5,shell,n=20)
            for mark in (-2,0,2):
                m.box((px+mark,17.9*s,pz),(.85,.3,5-abs(mark)),ribs,rot=(0,-19,0))
        elif d.back == "bridge":
            # Three long rolled beads, interrupted by a faded inventory band.
            for xx in (-17, 0, 17):
                start = .17 if xx else .22
                band(start, .905, xx, 9, 17*s, 3.2, ribs)
                band(start+.02, .886, xx, 5, 18.5*s, 1.4, shell)
            band(.73, .819, 0, 67, 19.4*s, 1.6, "canvas")
            band(.745, .762, 0, 66, 20.2*s, .45, "glove")
            for xx in (-25, -17, -8, 24):
                band(.77, .811, xx, 2, 20.2*s, .55, "rubber")
        elif d.back == "split":
            # Broad moulded spine with short grip scallops on either side.
            band(.137, .923, 0, 17, 17*s, 2.8, "black")
            band(.17, .862, 0, 10, 18.3*s, 1.1, ribs)
            for i in range(6):
                t = .18+i*.117
                for xx in (-18, 18):
                    band(t, t+.063, xx, 15, 17*s, 2.4, shell, 1.1)
                    band(t, t+.016, xx, 13, 18.1*s, .6, ribs)
            for xx in (-4, 0, 4):
                band(.877, .909, xx, 1.7, 18.4*s, .6, "canvas")
        elif d.back in LAYERED or d.back == "wedge":
            for i in range(4):
                t = .155+i*.193
                for xx in (-13, 13):
                    band(t, t+.161, xx, 22, 17*s, 2.5, ribs, 1.1)
                    band(t+.02, t+.141, xx, 17, 18.2*s, 1.5, shell, .55)
        else:
            for xx in (-19, -6, 6, 19):
                band(.16, .9, xx, 7, 17*s, 2.6, ribs, .9)
                band(.186, .882, xx, 4, 18.2*s, 1.3, shell, .5)
        for j in range(13):
            t = rng.uniform(.977, 1.018)
            band(t, t+.006, rng.uniform(-32, 32), rng.uniform(1, 7), 19.5*s, .5, "steel")
        if d.back in ("saddle", "square", "wire"):
            band(.66, .78, 0, 70, 18.2*s, 3.5, d.accent, 1)
            band(.71, .738, 0, 70, 20*s, .7, "canvas")
    # Fine abrasions on the two raised rails. Don't change the body's random stream.
    wear = Random(d.back)
    for side in SIDES:
        for rail in (-29, 29):
            for _ in range(19):
                t = wear.uniform(.15, .89)
                band(t, t+wear.uniform(.004, .035), rail+wear.uniform(-.75,.75),
                     wear.uniform(.24,.78), side*18.56, .2,
                     wear.choice(("neutral", "black", "steel", "rubber")))


def _grip(m, d):
    finish = "leather" if d.back in TIMBER else "rubber"
    _skin(m, [(-134, 0, -173, 23, 16), (-134, 0, -168, 26, 20),
              (-131, 0, -154, 24, 19), (-120, 0, -117, 23, 19),
              (-106, 0, -88, 21, 18), (-103, 0, -73, 21, 16),
              (-111, 0, -61, 29, 19), (-109, 0, -43, 28, 17)], finish, True, .56)
    _skin(m, [(-135, 0, -177, 21, 15), (-135, 0, -175, 26, 19),
              (-134, 0, -169, 26, 20)], "black", True)
    for s in SIDES:
        if d.back == "bridge":
            # Recessed black palm pad with a worn ladder tread, not the chevrons.
            _profile(m, [(-149,-157),(-120,-86),(-97,-91),(-118,-155),(-133,-163)],
                     s*18, 3.6, "black", 1.6)
            for j in range(8):
                x, z = -111-j*2.9, -98-j*7.5
                m.box((x,s*20,z),(17+j*.6,2,3.6),"rubber",.9,(0,13,0))
            _stud(m,-135,s*20,-156,3.3)
            continue
        _profile(m, [(-151, -159), (-119, -80), (-94, -86), (-118, -160), (-132, -166)],
                 s*18, 3.3, "glove", 1.3)
        for j in range(10):
            xx, zz = -112-j*2.45, -92-j*6.6
            for k in (-1, 1):
                m.box((xx+k*5.6, s*19.6, zz), (11, 1.6, 2.2), finish, .55,
                      (0, 18*k, 0))
        _stud(m, -136, s*19.5, -157, 3.7)
    _profile(m, [(-97, -49), (-79, -78), (-71, -82), (-33, -82), (-26, -76),
                 (-20, -51), (-12, -52), (-18, -83), (-29, -90),
                 (-74, -90), (-85, -85), (-105, -52)], 0, 15, "gunmetal", 2)
    _profile(m, [(-74, -50), (-61, -54), (-61, -67), (-53, -76), (-64, -73),
                 (-70, -64)], 0, 10, "black", 1.3)


def _label(m, x, y, z):
    # The corner torn away, two layers of adhesive and a faded tally.
    for offset, color in ((0, "canvas"), (.5, "white")):
        face = y+offset*(1 if y > 0 else -1)
        _profile(m, [(x-20, z-7), (x+12, z-9), (x+18, z-5), (x+14, z-2),
                     (x+20, z+1), (x+17, z+7), (x-19, z+9)], face, .65, color)
    for j in range(5):
        m.box((x-12+j*4, y+(.95 if y > 0 else -.95), z), (1.5, .5, 8),
              "glove", rot=(0, -55 if j == 4 else 7, 0))


def _crown(m, left, right, z, base):
    _profile(m, [(left-3, z-4), (left+5, z+4), (right-4, z+4),
                 (right+4, z-3), (right-9, z-8), (left+9, z-8)],
             0, 20, base, 1.8)
    count = round((right-left)/13)
    pitch = (right-left)/count
    for j in range(count):
        xx = left+(j+.5)*pitch
        m.box((xx, 0, z+5), (pitch*.66, 25, 6), "gunmetal", 1.1)
        if j % 4 == 1:
            _chip(m, xx+1, -12.5, z+6, 5, 1.5, "steel", .11)


def _legacy_pressing(m, style, side):
    """Different cast shadows and wear patterns for the three older field props."""
    y = side*22
    if style == "swan":
        # Shallow oval stamping and a worn, folded edge on the timber model.
        m.ell((20,y,-25),(22,1.8,8.7),"black",n=24)
        m.ell((20,y+side,-24),(20,1.5,7),"gunmetal",n=24)
        m.tube([(-133,y,-47),(-114,y,-53),(-95,y,-53),(-84,y,-49)],
               1.4,"gunmetal",n=8)
        if side < 0:
            for j in range(5):
                _chip(m, -68+j*7,y,-23+j*.35,5,1.4,"steel",.06)
            _stud(m,-108,y,-25,5)
    elif style == "wire":
        _profile(m,[(-154,15),(-140,23),(-125,16),(-123,-35),
                    (-143,-41),(-154,-34)],y,7,"gunmetal",2)
        for z in (-31,-12,7):
            m.box((-148,side*25,z),(16,9,16),"black",2)
            m.box((-148,side*29,z),(14,3,13),"gunmetal",1.3)
        _stud(m,-132,side*25,9,4)
        m.ell((22,y,-25),(18,2,7),"black",n=20)
        m.ell((22,y+side,-24),(15,1.8,5),"gunmetal",n=20)
        if side < 0:
            _profile(m,[(-97,-18),(-79,-14),(-18,-16),(-12,-25),
                        (-23,-33),(-95,-32)],y,3,"black",1)
            m.box((-56,-24,-23),(77,3,11),"gunmetal",1.4)
            for j in range(4):
                m.box((-81+j*6,-26,-23),(2,1,8),"black",.35,rot=(0,20,0))
            _stud(m,-25,-26,-23,3)
    else:
        _profile(m,[(0,-23),(8,-17),(36,-18),(42,-24),(35,-32),(6,-32)],
                 y,3,"black",1.4)
        m.ell((21,y+side,-25),(18,2,6),"gunmetal",n=20)
        if side < 0:
            _profile(m,[(-119,-35),(-113,-16),(-89,-14),(-79,-19),
                        (-27,-18),(-21,-31),(-37,-36)],y,5,"gunmetal",1.7)
            m.box((-72,-25,-24),(94,4,8),"black",1)
            m.box((-73,-27,-22),(89,2,5),"gunmetal",.85)
            for x in (-103,-39):
                _stud(m,x,-25,-31,3)
    for x,z in ((56,-10),(67,-20),(54,-35)):
        m.ell((x,y,z),(3.3,2.5,3.3),"gunmetal",n=12)


def _field_pressing(m, d, side):
    """Scuffed relief and a depot stamp, confined to the exterior panel."""
    _profile(m,[(-61,2),(-54,15),(39,15),(52,7),(44,1)],side*21.6,3,"black",1)
    _profile(m,[(-57,4),(-52,13),(37,13),(46,7),(41,4)],side*23,1.7,"gunmetal",.7)
    m.rod((-52,side*24,4),(41,side*24,4),.86,"steel",n=8)
    for i in range(3):
        m.box((27+i*5,side*24,9),(2.1,1.3,6),"rubber",.45,rot=(0,17,0))
    if side < 0:
        verts, faces = _type(FIELD_MARKS[d.back])
        m._surface("white", [(-58-u*12,-24.1-dz*12,-23+v*12) for u,v,dz in verts],
                   faces,smooth=False)
        for x in (-116,-41):
            _stud(m,x,-23,-21,3)
    else:
        for j in range(5):
            m.box((-44+j*4,25,-21+j*.45),(2.2,2,8),"gunmetal",.5,rot=(0,-12,0))


def _bridge_panel(m, side):
    """Chamfered outer casting with a dark seam and a worn depot badge."""
    _profile(m, [(-133,4),(-112,25),(-63,25),(-42,19),(35,19),(51,5)],
             side*21, 4, "black", 1.4)
    _profile(m, [(-127,6),(-110,22),(-65,22),(-45,16),(34,16),(45,6)],
             side*23, 2.6, "gunmetal", 1)
    m.rod((-58,side*24,7),(36,side*24,7),1.2,"steel",n=10)
    for x in (-105,-96,-87,-78):
        m.box((x,side*24,14),(4,2.8,12),"rubber",.9,rot=(0,-18,0))
    _profile(m, [(-119,-14),(-104,-11),(-63,-12),(-49,-22),(-61,-36),
                 (-111,-36)], 21*side, 4, "black", 1.6)
    _profile(m, [(-114,-16),(-68,-15),(-56,-22),(-65,-32),(-110,-32)],
             23*side, 2.8, "gunmetal", 1.2)
    if side < 0:
        verts, faces = _type("B-47")
        m._surface("canvas", [(-86-u*13,-24.4-dz*13,-24+v*13) for u,v,dz in verts],
                   faces, smooth=False)
    else:
        for x in (-101,-91,-81):
            _stud(m,x,side*24.5,-24,3)
    _chip(m,-85,side*24.4,-31,25,1.4,"steel",.015)


def _split_panel(m, side):
    """Rounded stamped edge with two shallow, offset shoulders."""
    _profile(m,[(-126,1),(-116,16),(-62,18),(-54,12),(39,12),(52,2)],
             side*21, 4.5, "gunmetal", 1.5)
    m.tube([(-118,side*23,6),(-110,side*23,12),(-66,side*23,13),
            (-57,side*23,7),(39,side*23,7)],1.8,"black",n=10)
    for x in (-104,-78,28):
        _stud(m,x,side*23,6,3)
    for x in (-42,-31,-20):
        m.box((x,side*21.8,15),(5,2.4,11),"rubber",1.1,rot=(0,18,0))
    _chip(m,-89,side*23.25,15,23,1.4,"steel",.025)


def _bridge_skirt(m, side):
    """Faceted apron and raised border around a recessed, scuffed flat."""
    _profile(m, [(-32,-12),(54,-12),(57,-29),(42,-62),(-21,-68),(-34,-57)],
             side*21, 5, "black", 1.8)
    _profile(m, [(-29,-14),(51,-14),(54,-28),(40,-60),(-20,-65),(-31,-56)],
             side*23, 3, "gunmetal", 1.4)
    _profile(m, [(-20,-20),(42,-20),(43,-28),(32,-51),(-17,-55),(-22,-49)],
             side*24.5, 1.6, "rubber", .7)
    _profile(m, [(-17,-22),(39,-22),(40,-28),(30,-48),(-15,-52),(-19,-48)],
             side*25, 1.8, "gunmetal", .8)
    for j in range(3):
        m.box((1+9*j,side*26,-36),(4,1.8,17),"black",.8,(0,20,0))
    for x,z in ((-25,-17),(46,-18),(-19,-60),(36,-56)):
        _stud(m,x,side*24.5,z,2.5)
    _chip(m,-5,side*24.6,-62,19,1,"steel",.08)


def _body(m, d, rng):
    finish = "khaki" if d.back == "facet" else "gunmetal"
    legacy = d.back in ("comb","swan","wire")
    flat = d.back in LAYERED
    top = 21 if d.back == "step" else (35 if d.back == "bridge" else 29)
    outline = [(-156, 11), (83, 11), (88, -37), (67, -42), (53, -55),
                 (-19, -58), (-32, -51), (-86, -52), (-99, -60),
                 (-129, -58), (-156, -39)]
    if d.back == "bridge":
        outline = [(-156,11),(83,11),(83,-24),(69,-33),(53,-33),(42,-62),
                   (-21,-68),(-34,-52),(-91,-52),(-116,-64),(-137,-53),(-156,-27)]
    _profile(m, outline, 0, 42, finish, 3.5)
    _skin(m, [(-159, 0, -12, 21, 21), (-154, 0, -12, 24, 24),
              (-143, 0, -12, 24, 24), (-140, 0, -12, 21, 21)], "black", power=.4)
    _skin(m, [(-151, 0, -1, 17, 10), (-146, 0, 2, 21, 15),
              (-126, 0, 8, 22, top-10), (-107, 0, 9, 22, top-8),
              (38, 0, 9, 22, top-8), (67, 0, 7, 21, top-10), (83, 0, 7, 18, 14)],
          finish, power=.34 if flat else .82)
    if d.back != "bridge":
        _profile(m, [(-24, -44), (60, -42), (55, -59), (-19, -62)],
                 0, 46, "rubber", 2.2)
    if flat:
        _crown(m, -126, 82, top+2, "black")
    else:
        ribs = {"swan":(-110,-65,-20), "wire":(), "comb":(-116,-105)}.get(
            d.back, (-106,-89,-72))
        for x in ribs:
            _skin(m, [(x-2, 0, 9, 22, top-8), (x, 0, 9, 23, top-6),
                      (x+3, 0, 9, 23, top-6), (x+5, 0, 9, 22, top-8)],
                  "gunmetal" if legacy else "rubber", power=.82, n=20)
        _profile(m, [(24, 24), (48, 40), (76, 39), (85, 21)], 0, 26, "black", 2.6)
        m.box((48, 0, 41), (53, 19, 5), "gunmetal", 1.6, (0, 5, 0))
        for i in range(5):
            m.box((30+6*i, 0, 45-i*.51), (2, 14, 1.4), "steel" if not i else "black")
    for s in SIDES:
        # The two faces have different pressings and framing around the flat.
        m.box((-37, 21.2*s, -7), (203, 3.6, 5), "black", 1.2)
        m.box((-36, 22.7*s, -6), (191, 1.5, 2), "gunmetal", .52)
        if legacy:
            _legacy_pressing(m,d.back,s)
        if d.back == "bridge":
            _bridge_panel(m,s)
        elif s < 0 and not legacy:
            _profile(m, [(-126, -15), (-93, -12), (-79, -17), (-6, -18),
                         (-14, -32), (-103, -37), (-122, -31)],
                     s*21, 3.2, "rubber", 1.4)
            _profile(m, [(-115, -17), (-97, -15), (-84, -20), (-26, -21),
                         (-33, -28), (-103, -32), (-115, -29)],
                     s*22.6, 2.3, "gunmetal", .85)
            if d.back == "split":
                _label(m, -63, -23.7, -23)
            else:
                for j in range(3):
                    m.box((-96+j*6, -23.65, -24), (3, .7, 7),
                          d.accent if j else "steel", rot=(0, 17, 0))
        elif s > 0:
            _profile(m, [(-108, -24), (-27, -15), (-10, -19), (-18, -24),
                         (-106, -34), (-115, -29)], s*21, 5, "rubber", 2)
            m.box((-58, s*23.5, -24), (68, 1.8, 4), "gunmetal", .8, (0, -7, 0))
            _stud(m, -103, s*23.4, -29, 6)
        if d.back == "bridge":
            _bridge_skirt(m,s)
        elif not legacy:
            _profile(m, [(1, -18), (35, -15), (41, -23), (31, -33),
                         (6, -33), (-3, -27)], s*21, 2.9, "black", 1.2)
            m.box((18, s*22.35, -24), (34, 2.2, 11), "gunmetal", .95)
        studs = ((-133,-23,4),(-107,-44,3.5),(-77,-42,3),(-49,-40,3),(49,-17,3.8),(61,-32,4))
        if d.back == "bridge":
            studs = ((-130,-31,5),(-112,-49,3),(-48,-39,4),(66,-19,5))
        for x, z, r in studs:
            _stud(m, x, s*21, z, r)
        _stud(m, -149, s*24, -17, 5.2)
        if d.back == "step":
            _profile(m,[(-134,1),(-118,13),(42,14),(58,8),(52,2),(-90,-1)],
                     21*s,4,"gunmetal",1.4)
            m.rod((-110,23*s,11),(42,23*s,12),1.3,"steel",n=12)
            _stud(m,-127,s*23,-23,7)
            _stud(m,36,s*23,-31,4)
            _label(m,-61,s*23.8,-24)
        elif d.back == "facet":
            _profile(m,[(-131,1),(-120,18),(-87,18),(-82,5),(-95,1)],22*s,5,finish,1.7)
            _stud(m,-110,s*25,10,4.5)
            _profile(m,[(-74,2),(-69,17),(42,17),(47,3)],22*s,3,"black",1)
            m.box((-14,s*24,10),(103,2,10),finish,.7)
            m.rod((-66,s*25,4),(40,s*25,4),1.3,"steel",n=12)
            for x in (-59,34):
                _stud(m,x,s*25,10,2.6)
        elif d.back == "split":
            _split_panel(m,s)
        elif legacy:
            center = 36 if d.back == "swan" else 14
            m.box((center, s*22, 9),(61,3,12),"black",1.45)
            m.box((center+4,s*23.5,10),(49,2,7),"gunmetal",.9)
            m.rod((center-29,s*24,4),(center+26,s*24,4),1.25,"steel",n=10)
        elif d.back in FIELD_MARKS:
            _field_pressing(m,d,s)
        for j in range(18 if d.back == "step" else 8):
            _chip(m, rng.uniform(-119, 49), s*23.4, rng.uniform(-6.7, -5.4),
                  rng.uniform(1.8, 11), rng.uniform(.5, 1.65), "steel", rng.uniform(-.13, .13))


def _stepped_front(m, end):
    """Recessed olive shroud with contrasting scallops above the dark liner."""
    shell, vents = Model(), Model()
    _skin(shell,[(68,0,-16,20,17),(88,0,-16,27,23),(end-19,0,-14,26,21),
                 (end,0,-12,21,17)],"bntg",power=.42,n=32)
    for j in range(5):
        x = 110+j*37
        outline = [(x+sign*(9+5*cos(tau*i/16)),-15+sign*5*sin(tau*i/16))
                   for sign in (1,-1) for i in range(-4,5)]
        _profile(vents,outline,0,80,"black")
    _cut_shell(m,shell,vents,"bntg",5,"rd704")
    m.box((182,0,-15),(183,34,18),"black",3)
    _skin(m,[(79,0,12,18,13),(96,0,14,21,15),(end-27,0,15,21,14),
             (end,0,12,17,11)],"gunmetal",power=.56)
    for x in (81,end-10):
        m.box((x,0,-4),(12,55,65),"gunmetal",4)
        for s in SIDES:
            _stud(m,x,s*28,-11,4)
            _stud(m,x,s*28,12,3)
    for s in SIDES:
        m.rod((91,s*25,-27),(end-18,s*24,-25),1.9,"gunmetal",n=12)
        m.rod((92,s*25,-3),(end-20,s*24,-2),1.6,"gunmetal",n=12)
        for j in range(8):
            x = 105+j*22
            _profile(m,[(x-9,9),(x-5,19),(x+9,19),(x+5,9)],s*21,3,"black",1)
            m.box((x-2,s*22,9),(12,2,1.3),"gunmetal",.45)


def _facet_front(m, end):
    """Two rows of recessed ports with a dark inset behind the rolled lip."""
    shell, vents = Model(), Model()
    _skin(shell,[(68,0,-3,20,24),(86,0,-3,26,32),(end-12,0,-3,25,31),
                 (end,0,-3,22,28)],"khaki",power=.51,n=32)
    for j in range(6):
        x = 117+j*35
        # Extrude a rounded silhouette through the shell. A bevel on the
        # cutter's end faces would be outside the shell and disappear.
        for cx, z, run, radius, slope in ((x,-10,8,5,0),(x+3,12,6,4.5,.22)):
            outline = []
            for side in (1,-1):
                for i in range(-5,6):
                    angle = tau*i/20
                    dx = side*(run+radius*cos(angle))
                    outline.append((cx+dx,z+side*radius*sin(angle)+slope*dx))
            _profile(vents,outline,0,78,"black")
    _cut_shell(m,shell,vents,"khaki",12,"nl545")
    m.box((201,0,0),(214,30,37),"black",3)
    _crown(m,79,end-9,28,"black")
    for side in SIDES:
        for x in (88,end-12):
            _stud(m,x,side*25,-10,4)
            _stud(m,x,side*24,9,3)
        m.rod((95,side*25,1),(end-16,side*24,1),1.4,"khaki",n=10)
        for j in range(6):
            m.box((117+j*35,side*23,-21),(19,2,2),"gunmetal",.7)


def _front(m, d, rng):
    end = d.reach
    if d.front == "facet":
        _facet_front(m,end)
        return
    if d.back == "step":
        _stepped_front(m,end)
        return
    high = d.front in ("block", "long", "shelf")
    wood = d.back in TIMBER
    z = -12 if high else -17
    depth = 24 if high else 21
    _skin(m, [(67, 0, z, 19, 15), (81, 0, z, 24, depth),
              (105, 0, z-2, 27, depth+1), (end-36, 0, z, 26, depth),
              (end-13, 0, z+2, 24, depth-2), (end+1, 0, z+4, 21, depth-4)],
          d.panel, power=.36 if high else .64)
    upper = Model() if d.back in FIELD_MARKS else m
    finish = d.panel if wood or d.back == "wire" else "gunmetal"
    _skin(upper, [(77, 0, 13, 16, 10), (91, 0, 15, 22, 14),
              (end-21, 0, 16, 22, 14), (end-4, 0, 13, 18, 10)],
          finish, power=.47 if high else .8)
    if upper is not m:
        cuts = Model()
        count = 4 if high or d.front == "fin" else 6
        step = (end-115)/count
        for i in range(count):
            cuts.box((94+(i+.5)*step,0,15),(step-7,70,11),"black",3)
        _cut_shell(m,upper,cuts,finish,count,d.front)
        m.box(((end+73)/2,0,15),(end-109,19,16),"black",2)
        for side in SIDES:
            m.rod((95,side*10,11),(end-22,side*10,11),1.2,"gunmetal",n=10)
    for xx in (80, end-7):
        _skin(m, [(xx-6, 0, -5, 22, 27), (xx-3, 0, -5, 26, 33),
                  (xx+4, 0, -5, 26, 33), (xx+6, 0, -5, 22, 29)],
              "gunmetal", power=.46, n=24)
    if d.front in ("shelf", "long"):
        _crown(m, 79, end-9, 31 if d.front == "long" else 28, "black")
    if d.front in ("fin", "grain"):
        # Asymmetric hooked lower silhouette distinguishes the compact wedge.
        lip = -68 if d.front == "fin" else -49
        _profile(m, [(end-77, -28), (end-23, -22), (end-12, lip+2),
                     (end-27, lip), (end-41, -43), (end-62, -39)], 0, 36, d.panel, 4)
    for s in SIDES:
        width = end-110
        mid = 94+width*.5
        cheek = [(94, z+3), (105, z+12), (end-28, z+12), (end-16, z+2),
                 (end-24, z-11), (111, z-15), (95, z-9)]
        _profile(m, cheek, 25*s, 4.8, d.panel if wood else "rubber", 2.1)
        if wood:
            if d.back == "saddle":
                _grain(m, rng, 109, end-29, 27.4*s, z-1, 18, d.accent, "clippers")
        elif d.front == "inlay":
            _profile(m, [(107, z+1), (115, z+9), (end-38, z+9), (end-30, z+2),
                         (end-40, z-8), (116, z-9)], 27.5*s, 2.8, d.panel, 1.1)
            m.box((mid, 29*s, z), (width*.56, 1.7, 4), d.accent, .76)
        elif d.front == "round":
            m.ell((mid, 26*s, z), (width*.43, 5, 13), d.panel, n=20)
            m.box((mid, 30.3*s, z), (width*.49, 1.9, 4), "rubber", .8)
        else:
            count = round((width-20)/(24 if high else 14))
            step = (width-21)/count
            for j in range(count):
                x = 102+(j+.5)*step
                if high:
                    m.box((x, 27.5*s, z), (step-5, 3.2, 12), d.panel, 1.3)
                    m.box((x, 29*s, z), (step-9, 1.6, 7), "black", .7)
                else:
                    m.box((x, 27.5*s, z-1), (step*.47, 4, 19), d.panel,
                          1.6, (0, -21 if d.front == "fin" else 13, 0))
        # Deep dark scallops, with a narrow highlight below each depression.
        n = 0 if d.back in FIELD_MARKS else round(width/(25 if not high else 32))
        for i in range(n):
            x = 94+(i+.5)*width/n
            m.box((x, 21.4*s, 12), (width/n-6, 4, 10), "black", 1.8)
            m.box((x, 23.2*s, 8.5), (width/n-11, 1.25, 1.7), "gunmetal", .55)
        for x in (80, end-7):
            _stud(m, x, s*26, -6, 3.6)
        if d.back in ("wire", "wedge"):
            for j in range(9):
                _chip(m, rng.uniform(108, end-28), 27.38*s, z-10+rng.uniform(-1, 1),
                      rng.uniform(3, 9), rng.uniform(1, 3), "steel", .12)


def _iron_detail(m, d, tower, eye, base):
    """Frame the projected HUD dot without painting a reticle on the mesh."""
    if d.back in LAYERED:
        # Low rail: a raised aperture and ridged side plates, behind the optic seat.
        rear = -112
        for depth, radius, finish in ((rear,1.5,"black"), (rear-2,1.25,"gunmetal")):
            m.tube([(depth,6.8*cos(i*tau/32),eye+6.8*sin(i*tau/32))
                    for i in range(33)],radius,finish,n=10)
        for side in SIDES:
            m.box((rear,side*10,eye-3),(14,4,16),"gunmetal",1.2)
            for i in range(3):
                m.box((rear-7,side*10,eye-5+i*3),(1.3,3,1.3),"black",.4)
            _stud(m,rear,side*12,eye-4,3.5)
    else:
        # Tangent leaf: two bevelled shoulders with a clear notch between them.
        m.box((30,0,eye-10),(13,23,7),"gunmetal",1.3)
        for side in SIDES:
            m.box((28,side*8,eye-5),(8,9,10),"black",1.2)
            m.box((24,side*7,eye-2.4),(1.2,4,1.4),"steel",.35)
            _stud(m,31,side*11,eye-10,3.1)
    for side in SIDES:
        m.tube([(tower,side*y,z) for y,z in
                ((9,base-2),(10,eye-4),(9,eye+2),(7,eye+6))],
               1.95,"gunmetal",n=10)
    m.rod((tower,0,base-2),(tower,0,eye-2),2.2,"black",r2=1.45,n=12)
    m.rod((tower,0,eye-3),(tower,0,eye-2),1.5,"steel",n=12)


def _nose(m, d, eye):
    end, tip = d.reach, d.tip
    short = d.back in ("wire", "square", "wedge", "oval")
    tower = tip-(69 if short else 77)
    _round(m, [(end-14, 14), (end+12, 14), (end+16, 11),
               (tower+10, 11), (tower+18, 10), (tip-14, 10)], "gunmetal", n=24)
    join = min(end+64, tower-7)
    _round(m, [(end-14, 10), (join-7, 10), (join+2, 8)], "rubber", z=16, n=20)
    _profile(m, [(join-17, 24), (join+1, 24), (join+20, 7), (join+18, -9),
                 (join+3, -11), (join-3, 7), (join-16, 11)], 0, 19, "gunmetal", 1.9)
    for x, radius in ((end+8, 15), (join-4, 14), (tower, 15), (tip-40, 13)):
        _round(m, [(x-4, radius-2), (x-2, radius), (x+4, radius), (x+6, radius-2)],
               "black", n=20)
    top = 37 if d.back == "step" else 47
    if d.back in ("bridge", "facet", "split"):
        base = 34
        _profile(m, [(tower-22, 5), (tower-12, 24), (tower+6, 31),
                     (tower+13, 10), (tower+5, 3)], 0, 22, "gunmetal", 2.2)
        m.box((tower, 0, 32), (28, 25, 7), "black", 1.55)
    else:
        base = top-9
        _profile(m, [(tower-22, 2), (tower-5, top-12), (tower+9, top-11),
                     (tower+11, 5), (tower+5, -7)], 0, 16, "gunmetal", 1.55)
        for s in SIDES:
            _stud(m, tower, s*8, 23, 3.5)
            m.box((tower+1, s*9, top-11), (15, 5, 14), "rubber", 1.8)
        m.box((tower+1, 0, top-11), (15, 21, 6), "gunmetal", 1.4)
    _iron_detail(m, d, tower, eye, base)
    # Graphic end treatments: always opaque, including the dark face.
    if d.back == "wire":
        outline = [(tip-49, 12), (tip-42, 16), (tip-26, 14), (tip-5, 23), (tip, 22)]
    elif d.back == "swan":
        outline = [(tip-39, 11), (tip-34, 14), (tip-19, 14), (tip-3, 12), (tip, 11)]
    else:
        outline = [(tip-44, 12), (tip-40, 16), (tip-9, 16), (tip-4, 17), (tip, 15)]
    tone = d.accent if d.back == "square" else "gunmetal"
    _round(m, outline, tone)
    radius = outline[-1][1]
    _round(m, [(tip-.3, radius*.9), (tip+.7, radius*.86)], "steel")
    _round(m, [(tip+.4, radius*.78), (tip+1, radius*.68)], "black")
    if d.back not in ("swan", "wire"):
        for i in range(3):
            x = tip-33+9*i
            _round(m, [(x-2, 15), (x-1, 16.8), (x+1, 16.8), (x+2, 15)], "rubber", n=24)


def build(suffix):
    d = STUDIES[suffix]
    m = Model()
    rng = Random(suffix)
    if d.back in TIMBER or d.back == "slab":
        _solid(m, d, rng)
    else:
        _open(m, d)
    _grip(m, d)
    magazine = Model()
    _lower_arc(magazine, d, rng)
    _body(m, d, rng)
    _front(m, d, rng)
    _nose(m, d, 10*(PORTABLE["weapon_ld_"+suffix].crown + .55))
    midpoint = (max(v.co.x for v in m.bm.verts)+min(v.co.x for v in m.bm.verts))*.5
    for part in (m, magazine):
        for v in part.bm.verts:
            v.co.x -= midpoint
            v.co *= .001
    palm = (round((18+d.curl*.36-midpoint)/10, 2), round((-41-d.drop*.6)/10, 2))
    check_grip(suffix, -114, midpoint)
    if palm != MAG_CONTACTS[suffix]:
        raise ValueError(f"Update MAG_CONTACTS for {suffix} to {palm}")
    return m, magazine


def export_study(model, suffix):
    name = "SM_LD_Study_"+suffix
    obj = model.to_object(name)
    # FBX's own triangulation duplicates the mesh as <name>.001. Triangulate
    # in place instead, retaining the canonical ID on both geometry and node.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    OUT.mkdir(exist_ok=True, parents=True)
    path = OUT/(name+".fbx")
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, object_types={"MESH"},
                             axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                             bake_anim=False, mesh_smooth_type="FACE", use_triangles=False,
                             use_mesh_modifiers=False)
    data = path.read_bytes()
    for tag in (b"Geometry", b"Model"):
        if name.encode()+b"\x00\x01"+tag not in data:
            raise ValueError(f"Unexpected FBX name for {name}: {tag!r}")
    print(name, tuple(round(v, 4) for v in obj.dimensions), "m", len(data), "bytes",
          len(obj.data.loop_triangles), "triangles", list(model.slots), flush=True)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for suffix in STUDIES:
        body, magazine = build(suffix)
        export_study(body, suffix)
        export_study(magazine, suffix+"_Mag")

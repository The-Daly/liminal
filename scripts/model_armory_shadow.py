"""Five original sealed display silhouettes. TKPD is an unconfirmed art ID only.

Run with py -3.13 -B scripts/model_armory_shadow.py. X-centred, +X nose, +Z up;
the drawing grid is converted to metres before export. No working components.
"""

from random import Random
from math import atan, cos, sin, tau

from armory_parts import Assembly
from armory_cloth import cloth_wrap
from expedition_mesh import bpy
from model_display_carbine import _profile, _round, _skin, _stud
from model_armory_east import _chip, _heel, export_study


STUDIES = ("velociraptor", "val", "vss", "vsk94", "tkpd")
SIDES = (-1, 1)


def _window(m, outer, inner, depth, color, radius):
    """Rolled outer edge and continuous bevel through the silhouette opening."""
    n = len(outer)
    assert len(inner) == n
    points = [(x, y, z) for y in (-depth, depth) for path in (outer, inner)
              for x, z in path]
    faces = []
    for i in range(n):
        j = (i+1) % n
        faces.extend(((i, j, j+n, i+n), (i+3*n, j+3*n, j+2*n, i+2*n),
                      (i+2*n, j+2*n, j, i), (i+n, j+n, j+3*n, i+3*n)))
    m._surface(color, points, faces, radius, False)


def _rear(m, style, rng):
    if style == "vss":
        # One sweep of warm wood around the opening, with an asymmetric palm swell.
        _window(m, [(-451, 5), (-417, 15), (-344, 17), (-278, 9), (-237, 3),
                    (-161, 1), (-112, 3), (-92, -46), (-112, -69), (-128, -119),
                    (-134, -154), (-170, -156), (-204, -116), (-248, -89),
                    (-323, -85), (-431, -113)],
                [(-365, -43), (-346, -34), (-309, -30), (-273, -31), (-240, -37),
                 (-208, -42), (-183, -47), (-169, -59), (-165, -78), (-171, -94),
                 (-181, -97), (-193, -94), (-213, -80), (-243, -69),
                 (-303, -63), (-358, -61)], 20, "rust", 3.5)
        _heel(m, -466, 6, -118, 20, "sole")
        _skin(m, [(-419, 0, 6, 17, 9), (-395, 0, 12, 23, 14),
                  (-359, 0, 14, 25, 16), (-288, 0, 9, 23, 13),
                  (-255, 0, 3, 16, 8)], "leather", power=.76)
        for s in SIDES:
            # Dark inlay around the thumb opening rather than raised wood fibres.
            m.tube([(-375,20*s,-49),(-353,20*s,-31),(-309,20*s,-26),
                    (-273,20*s,-27),(-240,20*s,-33),(-208,20*s,-38),
                    (-179,20*s,-44)],1.1,"leather",n=6)
            for i in range(11):
                x = -389+10*i
                m.rod((x,s*20,-6),(x+6,s*20,-6),.8,"khaki",n=6)
            for j in range(6):
                m.box((-136-3*j, s*20, -88-8*j), (19, 1.3, 2), "leather",
                      .54, (0, -22, 0))
            _stud(m, -420, 20*s, -84, 4)
            _stud(m, -148, 20*s, -60, 4)
        return
    if style == "val":
        _heel(m, -431, -2, -104, 14, "sole")
        m.box((-414, 0, -95.7), (9, 35, 4.5), "rubber", 1.2, (0, -8, 0))
        m.tube([(-128, 0, -6), (-374, 0, -8), (-399, 0, -14), (-406, 0, -25),
                (-399, 0, -76), (-390, 0, -90), (-372, 0, -92), (-160, 0, -34),
                (-136, 0, -24)], 10.5, "gunmetal", 20)
        _skin(m, [(-399, 0, -11, 12, 11), (-388, 0, -9, 18, 15),
                  (-363, 0, -7, 20, 17), (-221, 0, -6, 19, 16),
                  (-205, 0, -6, 13, 11)], "meg", power=.7)
        cloth_wrap(m,(-337,-82.42),(-251,-58.9),10.5,
                   ("trim","canvas","canvas","trim","canvas","canvas","trim"))
        for i in range(5):
            x = -281+9*i
            _skin(m, [(x, 0, -6, 20, 17), (x+8, 0, -6, 20.5, 17.5)],
                  "canvas" if i in (0, 4) else "trim", power=.68, n=20)
        for s in SIDES:
            _profile(m, [(-420, -8), (-390, -9), (-402, -46), (-381, -91),
                         (-405, -98)], 10*s, 6, "meg", 2)
            _stud(m, -407, 13*s, -30)
            _stud(m, -400, 13*s, -78)
        return
    if style == "tkpd":
        _window(m, [(-379, 8), (-302, 12), (-193, 1), (-119, 0),
                    (-112,-49), (-204,-49), (-328,-104), (-366,-101)],
                [(-324,-33), (-285,-29), (-225,-29), (-207,-31),
                 (-217,-37), (-249,-50), (-315,-77), (-324,-71)],
                18,"gunmetal",3)
        _skin(m,[(-363,0,1,19,11),(-346,0,5,23,16),(-249,0,8,22,15),
                 (-215,0,3,18,10)],"rubber",power=.54)
        _heel(m, -391, 8, -109, 12, "sole")
        for s in SIDES:
            _profile(m,[(-368,0),(-334,0),(-333,-90),(-356,-84)],s*18,5,"black",2)
            for j in range(3):
                m.box((-353+j*6,s*21,-36),(3,2,34),"gunmetal",.8)
            _stud(m,-346,21*s,-64,4)
            _stud(m,-216,18*s,-18,4)
            m.rod((-322,18*s,-89),(-225,18*s,-47),2.1,"black",n=10)
        return
    if style == "vsk94":
        _window(m, [(-420, 14), (-366, 17), (-163, 4), (-126, -1), (-118, -44),
                    (-198, -51), (-362, -114), (-411, -107)],
                [(-350, -32), (-336, -28), (-255, -29), (-241, -33), (-248, -40),
                 (-288, -56), (-341, -76), (-350, -73)], 19, "rubber", 4.5)
        _heel(m, -433, 16, -113, 10, "sole")
        _profile(m, [(-405, 7), (-377, 24), (-276, 21), (-241, 4),
                     (-258, -10), (-399, -13)], 0, 48, "glove", 4.2)
        for s in SIDES:
            for i in range(5):
                m.box((-397+i*7, 19*s, -56+i*2), (3, 2, 62-i*4),
                      "black", .8, (0, -6, 0))
            m.box((-306, s*19, -79), (110, 2.8, 4.8), "gunmetal", 1.1, (0, -21, 0))
            _stud(m, -385, s*24, 3, 4.5)
            _stud(m, -208, s*19, -27, 4)
        return
    _window(m, [(-330, 20), (-273, 24), (-196, 0), (-134, -1),
                (-133, -36), (-229, -81), (-296, -90), (-320, -65)],
            [(-290, -18), (-264, -19), (-225, -22), (-186, -24),
             (-201, -32), (-244, -54), (-283, -63), (-290, -57)], 17, "gunmetal", 3.5)
    _heel(m, -344, 18, -96, 20, "sole")
    _profile(m, [(-324, 14), (-310, 27), (-264, 28), (-189, 1), (-200, -12),
                 (-304, -14)], 0, 46, "canvas", 4)
    for s in SIDES:
        for j in range(4):
            m.box((-296+j*17, s*23, 4), (9, 2.6, 19-j*2), "rubber",
                  1.1, (0, 30, 0))
        _stud(m, -306, s*17, -49, 4.5)
        _stud(m, -167, s*17, -17, 5)


def _palm(m, style):
    if style != "vss":
        rake = 21 if style in ("tkpd", "vsk94") else 41
        tone = {"tkpd": "neutral_trim", "val": "meg", "velociraptor": "canvas"}.get(
            style, "glove")
        _skin(m, [(-102-rake, 0, -164, 19, 16), (-102-rake, 0, -159, 25, 19),
                  (-102-rake*.88, 0, -141, 24, 20), (-102-rake*.54, 0, -109, 22, 19),
                  (-102-rake*.21, 0, -77, 21, 18), (-111, 0, -59, 28, 17),
                  (-116, 0, -36, 29, 18)], "rubber", True, .61)
        _skin(m, [(-102-rake, 0, -168, 22, 16), (-102-rake, 0, -165, 26, 19),
                  (-102-rake, 0, -159, 26, 19)], "black", True)
        for s in SIDES:
            _profile(m, [(-119-rake*.2, -87), (-92-rake*.21, -81),
                         (-86-rake, -151), (-99-rake, -157), (-118-rake, -149)],
                     18*s, 4, tone, 1.55)
            for j in range(11):
                xx = -104-rake*(.3+.059*j)
                m.box((xx, 20*s, -92-5.15*j), (18, 1.7, 2.1),
                      "rubber", .71, (0, -20, 0))
            _stud(m, -104-rake, 20*s, -148)
    m.tube([(-100, 0, -47), (-82, 0, -73), (-72, 0, -80), (-56, 0, -83),
            (-27, 0, -81), (-17, 0, -75), (-10, 0, -49)], 4.6, "gunmetal", 12)
    _profile(m, [(-67, -47), (-56, -47), (-56, -62), (-49, -71),
                 (-60, -67), (-66, -59)], 0, 11, "black", 1.8)


def _apron(m, style, rng):
    drop, curl, shade = {
        "velociraptor": (147, 69, "canvas"), "val": (131, 32, "meg"),
        "vss": (97, 17, "gunmetal"), "vsk94": (144, 15, "glove"),
        "tkpd": (112, 3, "neutral_trim")
    }[style]

    def strip(center, width, a, b, y, thickness, color, bevel=0):
        path = []
        steps = max(1, round((b-a)*9))
        for sign in (-1, 1):
            for i in range(steps+1):
                t = a+(b-a)*(i if sign < 0 else steps-i)/steps
                rad = atan(2*curl*t/drop)
                offset = center+width*sign*.5
                path.append((25+curl*t*t+offset*cos(rad), -39-drop*t+offset*sin(rad)))
        _profile(m, path, y, thickness, color, bevel)

    strip(0, 63, 0, 1, 0, 33, "rubber", 2.4)
    strip(0, 65, .92, .98, 0, 36, shade, 1.2)
    strip(0, 70, .974, 1.035, 0, 39, "black", 1.5)
    for s in SIDES:
        strip(0, 52, .21, .87, s*16.3, 3.6, shade, 1.45)
        if style in ("velociraptor", "tkpd"):
            for i in range(4):
                t = .25+i*.153
                strip(0, 41, t, t+.097, s*18, 2, "black", .9)
                strip(-4, 30, t+.028, t+.072, s*19, 1.4, shade, .5)
        else:
            for v in (-17, -6, 6, 17):
                strip(v, 7, .25, .83, s*18, 2.8, "black", 1)
                strip(v, 4, .28, .81, s*19.3, 1.5, shade, .62)
        for j in range(9):
            t = rng.uniform(.987, 1.018)
            strip(rng.uniform(-30, 30), rng.uniform(2, 6), t, t+.009, s*19.5, .63, "steel")


def _housing(m, style, rng):
    angular = style in ("velociraptor", "vsk94")
    tone = {"val": "meg", "vss": "gunmetal", "tkpd": "neutral_trim",
            "vsk94": "glove", "velociraptor": "canvas"}[style]
    _profile(m, [(-156, 9), (-114, 18), (72, 18), (101, 4), (89, -34),
                 (67, -43), (56, -57), (-13, -58), (-29, -50),
                 (-92, -51), (-118, -59), (-146, -40)], 0, 43, "gunmetal", 4)
    _skin(m, [(-161, 0, -11, 20, 20), (-156, 0, -10, 24, 24),
              (-143, 0, -9, 24, 24), (-139, 0, -9, 21, 22)], "black", power=.48)
    _profile(m, [(-21, -44), (69, -41), (58, -63), (-13, -64)],
             0, 46, "rubber", 2.6)
    if style == "tkpd":
        _skin(m, [(-164, 0, -4, 18, 15), (-139, 0, 7, 23, 20),
                  (-69, 0, 11, 26, 25), (12, 0, 11, 26, 24), (108, 0, 8, 22, 19)],
              tone, power=.59)
        m.box((-23,0,32),(179,23,9),"gunmetal",2)
        for j in range(14):
            m.box((-86+11*j,0,37),(7,27,6),"black",1)
        for s in SIDES:
            m.box((-105,10*s,41),(13,10,17),"black",1.6)
            _stud(m,-105,15*s,41,3)
            m.box((-29,25*s,10),(114,3,13),"gunmetal",1)
            m.box((-27,26*s,11),(96,2,6),"black",.9)
            m.rod((-68,27*s,8),(19,27*s,8),1.1,"steel",n=10)
    elif angular:
        tall = style == "velociraptor"
        top = 33 if tall else 24
        _profile(m, [(-148, 4), (-129, top-7), (-73, top+4), (68, top+4),
                     (94, 17), (84, -8), (-122, -9)], 0, 46, "rubber", 3.5)
        _profile(m, [(-105, top), (-77, top+11), (72, top+11), (87, top)],
                 0, 25, "gunmetal", 2.1)
        for i in range(12 if tall else 7):
            m.box((-73+13*i, 0, top+12), (8, 29, 7), "black", 1.1)
        for s in SIDES:
            for i in range(6):
                x = -99+i*27
                _profile(m, [(x, 2), (x+12, top-6), (x+24, top-6), (x+17, 2)],
                         23*s, 2.7, tone, 1.1)
    else:
        _skin(m, [(-154, 0, -1, 20, 11), (-141, 0, 6, 21, 17),
                  (-117, 0, 9, 22, 21), (38, 0, 9, 22, 21),
                  (88, 0, 5, 20, 18)], tone, power=.8)
        for x in (-103, -94, -85, 48):
            _skin(m, [(x-2, 0, 9, 22, 20), (x, 0, 9, 23, 22),
                      (x+3, 0, 9, 23, 22), (x+5, 0, 9, 22, 20)],
                  "rubber", power=.81, n=20)
        _profile(m, [(-33, 24), (-18, 37), (39, 36), (56, 22)], 0, 20, "black", 1.8)
        m.box((-1, 0, 38), (62, 22, 5), "gunmetal", 1.5, (0, 4, 0))
        for i in range(6):
            m.box((-23+7*i, 0, 42-i*.5), (2.6, 13, 2), "rubber", .56)
    for s in SIDES:
        m.box((-24, s*22, -8), (215, 4.3, 5), "black", 1.75)
        m.box((-21, s*23.9, -7), (191, 1.5, 2.8), "gunmetal", .65)
        _profile(m, [(-124, -14), (-29, -14), (-13, -23), (-24, -34),
                     (-99, -38), (-126, -31)], s*21, 4, "black", 1.65)
        if s < 0:
            _profile(m, [(-119, -17), (-46, -17), (-28, -22), (-33, -30),
                         (-102, -34), (-120, -28)], s*23, 2.6, tone, .92)
            for j in range(3):
                m.box((-82+j*9, s*24.2, -25), (4, 1.5, 9), "rubber", .52, (0, 23, 0))
            _stud(m, -106, s*24.4, -25, 4)
        else:
            m.box((-73, s*23, -24), (88, 4, 10), "gunmetal", 1.8, (0, -4, 0))
            _stud(m, -42, s*25, -22, 5)
        m.box((27, s*21.4, -24), (54, 4, 20), "rubber", 1.9)
        m.box((28, s*23.35, -24), (42, 2.2, 13), "gunmetal", 1)
        for x, z in ((-131, -25), (-94, -42), (-52, -41), (-31, -42),
                     (63, -19), (61, -33)):
            _stud(m, x, s*21.6, z, 3.3)
        _stud(m, -149, s*24, -17, 4.5)
        for j in range(13):
            _chip(m, rng.uniform(-111, 67), 24.6*s, rng.uniform(-7.8, -6.5),
                  rng.uniform(1.6, 8), rng.uniform(.7, 1.8), "steel", rng.uniform(-.13, .13))
        for x, z in ((-92, -31), (-50, -28), (9, -26), (39, -20)):
            y = 24.3 if x < 0 else 24.45
            if s < 0 or x > 0:
                _chip(m, x, y*s, z, rng.uniform(5, 12), 1.1, "steel", -.12)
        for j in range(7):
            _chip(m, rng.uniform(-8, 50), 23*s, rng.uniform(-60.5, -58.5),
                  rng.uniform(1, 7), rng.uniform(.7, 1.5), "steel", .04)


def _long_outline(m, style, rng):
    olive = style == "val"
    end, tip = (232, 433) if olive else (264, 470)
    cover = "meg" if olive else "rubber"
    _round(m, [(69, 18), (95, 21), (end, 21), (end+24, 20),
               (tip-12, 20), (tip-5, 19), (tip, 16)], "gunmetal", n=32)
    _skin(m, [(76, 0, -6, 22, 26), (93, 0, -9, 25, 30),
              (129, 0, -11, 28, 32), (end-54, 0, -8, 27, 31),
              (end-16, 0, -5, 24, 27), (end, 0, -2, 21, 22)],
          cover, power=.6 if olive else .81, n=32)
    for i in range(2 if olive else 3):
        x = end+22+10*i
        _round(m, [(x-4, 19), (x-2, 21.8), (x+1, 21.8), (x+4, 19)], "black")
    _round(m, [(end-12, 21), (end-8, 24), (end-2, 24), (end+2, 20)], "rubber")
    if olive:
        _round(m, [(end+47, 19), (end+53, 21), (tip-58, 21),
                   (tip-54, 20)], "meg", n=32)
    for s in SIDES:
        _profile(m, [(97, -18), (113, -4), (end-44, -3), (end-15, -14),
                     (end-34, -24), (117, -29)], s*24.8, 6, cover, 2.6)
        if olive:
            for i in range(8):
                m.box((113+12*i, s*27.7, -15), (5, 3.6, 19-i*.4),
                      "trim", 1.56, (0, 17, 0))
        else:
            m.ell((168, s*26, -16), (62, 5, 10), "glove", n=24)
            for i in range(3):
                m.box((147+i*22, s*30, -16), (16, 2.6, 4), "black", 1.15)
        _stud(m, end-32, 27.7*s, -14, 3.2)
        for j in range(8):
            x = rng.uniform(124, end-54)
            _chip(m, x, s*27.7, -25+.04*(x-117)+rng.uniform(.1, 1.3),
                  rng.uniform(3, 9), rng.uniform(.7, 2), "steel", .06)
    _round(m, [(tip-53, 20), (tip-50, 22), (tip-38, 22), (tip-36, 20)], "black")
    _profile(m, [(tip-61, 16), (tip-51, 38), (tip-39, 39), (tip-32, 14)],
             0, 14, "gunmetal", 1.7)
    for s in SIDES:
        m.box((tip-45, s*8, 39), (15, 5, 20), "rubber", 2)
        _stud(m, tip-45, s*7, 30)
    _endcap(m, tip, 17, rng)


def _endcap(m, tip, radius, rng):
    # Opaque painted face, not a through hole.
    _round(m, [(tip-6, radius), (tip-4, radius+1.7),
               (tip-1, radius+1.7), (tip+1, radius)], "rubber", n=32)
    _round(m, [(tip+.5, radius*.91), (tip+1.4, radius*.84)], "steel")
    _round(m, [(tip+1, radius*.78), (tip+2, radius*.69)], "black")
    for j in range(18):
        t = tau*j/18
        y, z = cos(t)*(radius+1.45), sin(t)*(radius+1.45)
        m.rod((tip-4, y, z), (tip-1, y, z), .75,
              "steel" if rng.random() < .14 else "gunmetal", n=6)


def _angular_outline(m, style, rng):
    short = style == "velociraptor"
    end, tip = (260, 334) if short else (222, 398)
    tone = "canvas" if short else "glove"
    _round(m, [(79, 16), (end-11, 18), (end+9, 17), (tip-37, 17),
               (tip-32, 20), (tip-4, 20), (tip, 18)], "gunmetal")
    _profile(m, [(74, 20), (104, 32), (end-34, 28), (end, 13),
                 (end, -19), (end-32, -37), (124, -46), (82, -34)], 0, 51, "rubber", 5)
    _profile(m, [(82, 23), (101, 35), (end-32, 31), (end-5, 18), (104, 20)],
             0, 30, "gunmetal", 2.7)
    if short:
        for i in range(9):
            m.box((101+i*14, 0, 35-i*.45), (9, 29, 7), "black", 1.15)
    else:
        _profile(m, [(148, -31), (192, -26), (188, -59), (165, -63)],
                 0, 37, tone, 4)
        for x in (end+13, end+24, tip-69):
            _round(m, [(x-4, 17), (x-2, 20), (x+4, 20), (x+6, 16)], "black")
        m.box((tip-67, 0, 26), (16, 22, 29), "rubber", 3.8)
    for s in SIDES:
        _profile(m, [(86, 0), (100, 12), (end-28, 10), (end-7, -10),
                     (end-36, -28), (124, -34), (95, -26)],
                 25.6*s, 5, tone, 2.1)
        count = 5 if short else 6
        for i in range(count):
            x = 116+i*(25 if short else 13)
            if short:
                _profile(m, [(x-12, -23), (x+2, 5), (x+17, 5), (x+5, -23)],
                         28*s, 2.5, "black", 1)
                m.box((x+1, 29.2*s, -9), (6, 2, 22), "gunmetal", .85, (0, 24, 0))
            else:
                m.box((x, 28*s, -10), (7, 6, 34), "rubber", 2.1, (0, 7, 0))
        _stud(m, 99, s*28, -12, 3.8)
        _stud(m, end-22, s*28, -10, 3.8)
        for i in range(6):
            _chip(m, 125+11*i, s*28.1, -29+.76*i, rng.uniform(3, 10),
                  rng.uniform(.7, 2.1), "steel", .07)
    for x in (tip-29, tip-20, tip-11):
        _round(m, [(x-3, 19), (x-1, 21), (x+2, 21), (x+3, 19)], "black")
    _endcap(m, tip, 19, rng)


def _closed_outline(m):
    _skin(m,[(68,0,-5,20,22),(87,0,-5,26,31),(204,0,-5,26,29),
             (222,0,-3,19,21)],"meg",power=.43,n=32)
    _round(m,[(209,14),(221,16),(235,12),(294,10),(343,12),(347,9)],"gunmetal",z=2)
    for x,r in ((92,29),(206,27),(238,16),(295,15),(307,16),(337,16)):
        _round(m,[(x-4,r-2),(x-2,r),(x+3,r),(x+5,r-2)],"black",z=2)
    _profile(m,[(225,9),(233,32),(241,33),(248,11)],0,17,"gunmetal",1.3)
    m.rod((237,0,30),(237,0,47),2,"black",r2=1.3,n=12)
    for s in SIDES:
        m.rod((237,s*7,28),(237,s*10,51),2,"gunmetal",n=10)
        _profile(m,[(95,0),(108,6),(186,6),(202,-7),(192,-23),(103,-24)],
                 s*26,4,"rubber",1.4)
        for j in range(7):
            m.box((116+11*j,28*s,-9),(6,3,20),"neutral_trim",1.2,(0,-18,0))
        _stud(m,105,28*s,-11,3)
        _stud(m,192,28*s,-8,3)
        for j in range(5):
            m.box((115+17*j,24*s,13),(12,4,6),"black",1.2)


def build(suffix):
    if suffix not in STUDIES:
        raise KeyError(suffix)
    m = Assembly()
    rng = Random(suffix)
    _rear(m, suffix, rng)
    _palm(m, suffix)
    _apron(m.magazine, suffix, rng)
    _housing(m, suffix, rng)
    if suffix in ("val", "vss"):
        _long_outline(m, suffix, rng)
    elif suffix == "tkpd":
        _closed_outline(m)
    else:
        _angular_outline(m, suffix, rng)
    return m.finish()


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for suffix in STUDIES:
        for part, name in build(suffix).parts(suffix):
            export_study(part, name)

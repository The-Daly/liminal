"""Handheld survey receiver. Run py -3.13 scripts/model_zone_reader.py."""

from math import cos, pi, sin, tau
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from expedition_mesh import Model, bpy


PAINT = "meg_trim"


def _housing(m, y, z, rings, color):
    """Rounded rectangular sections along X: depth, width, height, corner."""
    points, faces = [], []
    for x, w, h, r in rings:
        start = len(points)
        for corner, (sy, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(6):
                a = (corner+j/5)*pi/2
                points.append((x, y+sy*(w/2-r)+r*cos(a), z+sz*(h/2-r)+r*sin(a)))
        if start:
            for j in range(24):
                p, q = start+j, start+(j+1)%24
                faces.append((p-24, q-24, q, p))
    faces.extend((tuple(reversed(range(24))), tuple(range(start, start+24))))
    m._surface(color, points, faces)


def _dial(m):
    y, z = 48, -61
    for x0, x1, radius, finish in (
        (-3, 3, 20, "rubber"), (-4, -2, 18, "steel"),
        (-7, -3, 14, "black"), (-17, -6, 12.5, "gunmetal"),
        (-18, -16, 11, "rubber"),
    ):
        m.rod((x0, y, z), (x1, y, z), radius, finish, n=36)
    for i in range(28):
        a = tau*i/28
        m.box((-11.5, y+12.55*sin(a), z+12.55*cos(a)), (9, 1.45, 1.1),
              "rubber", .4, (-360*i/28, 0, 0))
    for i in range(-10, 11):
        a = i*pi/15
        major = i % 5 == 0
        m.box((-3.26, y+19*sin(a), z+19*cos(a)), (.6, 1.45 if major else .7,
              2.8 if major else 1.5), "white" if i < 9 else "red", .1, (-12*i, 0, 0))
    m.box((-19.5, y, z), (4, 5.4, 20), "black", 1.6, (24, 0, 0))
    m.box((-21.6, y-2.6, z+5.84), (.45, 1.6, 6.2), "white", .16, (24, 0, 0))


def _face(m):
    # Face glass is one uninterrupted quad, including its four corners.
    m.box((1.5, 0, 0), (3, 125, 72), "glass")
    for s in (-1, 1):
        m.box((.7, 0, s*38.5), (4, 132, 5), "black", .65)
        m.box((.7, s*65, 0), (4, 5, 72), "black", .65)
        m.box((-.8, 0, s*40), (6, 141, 6.8), "rubber", 1.6)
        m.box((-.8, s*70.9, 0), (6, 7.2, 86.5), "rubber", 1.8)
        for z in (-74, -39, 39):
            y = s*78
            m.rod((-.2,y,z), (2.5,y,z), 3.4, "rubber")
            m.rod((-1,y,z), (0,y,z), 2.55, "steel")
            m.rod((-1.1,y,z), (-.85,y,z), 1.38, "black", n=6)
    # Recessed horizontal speaker slots, raised ribs and a stamped serial strip.
    m.box((.9, -43, -62), (3, 52, 32), "gunmetal", 1.45)
    for i in range(-4, 5):
        width = 43-1.05*i*i
        m.box((-.85, -43, -62+i*3.35), (1, width, 2.22), "black", .46)
    m.box((.8, -37, 47.5), (2, 58, 6.5), "black", .8)
    for i in range(27):
        m.box((-.35, -63+i*1.32, 47.5), (.38, (.38,.96,.53,.72,.42)[i%5], 4.5), "reflect")
    for i in range(3):
        m.box((-.4, -23+4.2*i, 47.5), (.44, 2, 3.8), "white", .15, (24,0,0))
    # Two sealed membrane keys with tactile +/- marks.
    for i, y in enumerate((-4, 14)):
        m.box((0,y,-66), (5,16,21), "black", 2.2)
        m.box((-3,y,-66), (4,12,16), "rubber", 1.8)
        m.box((-5.1,y,-66), (.5,7,1.3), "white", .2)
        if i:
            m.box((-5.15,y,-66), (.5,1.3,7), "white", .2)
    for y, color in ((-5,"amber"), (5,"mint"), (15,"red")):
        m.rod((-1.1,y,-49), (2,y,-49), 3.25, "gunmetal")
        m.ell((-1.1,y,-49), (1.4,2.35,2.35), color, n=12)
    _dial(m)


def _probe(m):
    # Bell-shaped survey head, captive bands, ribbed case and protective screen.
    m.loft([(x,0,1,r,r) for x,r in ((73,47),(83,46),(94,35),(99,34),
            (136,34),(151,39),(158,39))], PAINT, axis="x", n=40)
    for x, r, width, finish in ((82,46,4,"rubber"), (98,36,5,"gunmetal"),
                                 (104,35,2,"steel"), (137,36,3,"rubber"),
                                 (152,41,8,"rubber"), (160,39,2,"steel"),
                                 (162,36,2,"black")):
        m.rod((x,0,1), (x+width,0,1), r, finish, n=40)
    for i in range(20):
        a = tau*i/20
        m.box((121,34*sin(a),1+34*cos(a)), (26,4.3,3), "rubber", 1.3, (-18*i,0,0))
    for i in range(-6, 7):
        span = 2*(35**2-(5*i)**2)**.5
        m.box((164.3,0,1+5*i), (1.4,span,1.5), "gunmetal", .46)
        m.box((165.4,5*i,1), (1.4,1.4,span), "steel", .42)


def _handle(m):
    m.box((38,0,-85), (61,51,16), "gunmetal", 6)
    m.loft([(8,0,-202,23,19), (8,0,-196,25,20), (10,0,-189,22,18),
            (17,0,-161,23,18.5), (23,0,-130,20,17), (29,0,-110,20,16),
            (34,0,-100,24,19), (37,0,-87,28,22)], "rubber", n=28)
    for i in range(4):
        m.ell((39-3.8*i,0,-132-i*17), (6.4,14,10.4), "black", (0,12,0), n=16)
    for s in (-1,1):
        m.box((17,s*17,-155), (22,3.9,72), "sole", 1.85, (0,12,0))
        for i in range(9):
            m.box((22.9-i*1.45,s*19,-128-i*6.8), (16,1.2,2.25), "rubber",
                  .52, (0,26,0))
    m.rod((8,0,-205),(8,0,-198),24,"gunmetal", n=28)
    m.rod((8,0,-207),(8,0,-205),22,"rubber", n=28)
    m.box((54,0,-106), (12,20,24), "red", 4, (0,13,0))
    m.tube([(65,0,-83),(78,0,-92),(78,0,-114),(70,0,-124),(41,0,-128)],
           4.5, "gunmetal", n=12)


def _strap(m):
    m.box((38,89,-60), (24,9,18), "gunmetal", 3)
    m.tube([(30,91,-60),(30,99,-60),(33,102,-60),(44,102,-60),
            (47,99,-60),(47,91,-60)], 2, "steel")
    m.box((38.5,103,-69), (11,5,20), "black", 1.5)
    # Sewn flat webbing, widening under gravity, with a rolled return.
    points, faces = [], []
    for i in range(64):
        a = tau*i/64
        t = (1-cos(a))/2
        x, y, z = 38-32*t, 103+21*t+(2+20*t)*sin(a), -75-131*t
        dy = (2+20*t)*cos(a)+.5*sin(a)*(21+20*sin(a))
        dz = -65.5*sin(a)
        length = (dy*dy+dz*dz)**.5
        for u,v in ((-5,-.9),(5,-.9),(5,.9),(-5,.9)):
            points.append((x+u,y-v*dz/length,z+v*dy/length))
        for j in range(4):
            p, q = 4*i+j, 4*i+(j+1)%4
            faces.append((p,q,(q+4)%256,(p+4)%256))
    m._surface("canvas", points, faces, smooth=False)
    m.box((38,103,-78), (12,7,9), "leather", 1.7)


def build(m):
    # All workshop dimensions are millimetres, converted once at the boundary.
    _housing(m, 0,-16, [(1,161,128,9),(3,170,137,13),(9,174,141,15),
                        (35,174,141,15),(40,171,138,14)], PAINT)
    _housing(m, 0,-16, [(38,174,141,15),(40,176,143,16),(44,176,143,16),
                        (46,172,139,15)], "rubber")
    _housing(m, 0,-16, [(45,173,140,15),(60,171,138,15),(75,147,117,22),
                        (81,121,105,25)], PAINT)
    for s in (-1, 1):
        m.box((22,s*86,-16), (34,8,108), "rubber", 3.6)
        for i in range(8):
            m.box((22,s*90.3,19-i*9), (22,2.2,4.4), "black", 1)
        for z in (-78,46):
            m.box((20,s*76,z), (37,24,20), "rubber", 8)
        m.box((23,s*50,54.5), (24,31,3), "gunmetal", 1.4)
        for j in range(4):
            m.box((23,s*50-10.5+j*7,56), (17,3,2), "black", .8)
    _face(m)
    _probe(m)
    _handle(m)
    _strap(m)
    for v in m.bm.verts:
        v.co *= .001


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model()
    build(model)
    model.export("SM_LD_ZoneReader")

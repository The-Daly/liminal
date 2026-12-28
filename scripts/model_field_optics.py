"""Blender: py -3.13 -B scripts/model_field_optics.py
Then run unreal_armory_finishes.py with -LDImportOpticView.
"""
from math import copysign, cos, sin, tau

import expedition_mesh
from expedition_mesh import Model, bpy
from model_display_carbine import _plinth, _stud
from mathutils.bvhtree import BVHTree
from mathutils import Vector


def rim(m, sections, material, shape=1.):
    """Wrap the cross section back to its inner edge, never cap the sight picture."""
    points, faces = [], []
    steps = 48
    for i, (x, radius) in enumerate(sections):
        for j in range(steps):
            angle = j * tau / steps
            y, z = (copysign(abs(v)**shape, v) * radius for v in (cos(angle), sin(angle)))
            points.append((x, y, 76 + z))
            a, b = i * steps, (i+1) % len(sections) * steps
            k = (j+1) % steps
            faces.append((a+j, a+k, b+k, b+j))
    m._surface(material, points, faces)


def reflex(m):
    _plinth(m, -50, 72)
    m.box((-50, 0, 51), (65, 39, 11), "rubber", 2)
    rim(m, [(-65,20),(-65,23),(-62,25),(-38,25),(-33,23),(-33,20)], "gunmetal", .54)
    rim(m, [(-66,19),(-66,21),(-64,22),(-62,19)], "black", .54)
    rim(m, [(-35,19.7),(-34,22),(-32,22),(-31,20),(-31,19.7)], "black", .54)
    rim(m, [(-66.3,19),(-66.3,19.55),(-65.8,19.55),(-65.8,19)], "patch", .54)
    m.rod((-49,0,100),(-49,0,102.5),6.5,"black",n=24)
    m.box((-49,0,102.5),(8,1.3,.5),"steel",.2)
    for sign in (-1, 1):
        # Recessed fasteners and witness marks on the camera-facing rim.
        for z in (60,92):
            y = sign*17.8
            m.rod((-65,y,z),(-66.7,y,z),1.52,"gunmetal",n=16)
            m.rod((-66.7,y,z),(-66.9,y,z),.88,"black",n=6)
        for j in range(3):
            m.box((-66.6,sign*21.7,73+j*3),(.6,2 if j==1 else 1,.52),"steel")
        m.box((-49, sign*24, 72), (21, 5, 23), "black", 1.5)
        m.rod((-49,sign*26,75),(-49,sign*27.5,75),6.4,"gunmetal",n=24)
        _stud(m, -49, sign*27.5, 75,3.8)
        for i in range(5):
            m.box((-54+i*2.5,sign*26.5,65),(1,.6,3 if i==2 else 1.6),"patch",.18)
        m.box((-68, sign*18, 54), (10, 3, 3), "patch", .6)
        m.box((-73,sign*19.1,51),(16,1.9,8),"gunmetal",.75)
        for i in range(4):
            m.box((-79+i*4,sign*20.1,51),(1.6,.8,5),"black",.28,rot=(0,18,0))
    for z in (51, 55):
        m.rod((-83,-10,z), (-85,-10,z), 1.6, "red" if z==55 else "steel")
        m.rod((-85,-10,z), (-85.4,-10,z), 1.04, "red" if z==55 else "reflect")
    for y in (-13,13):
        m.rod((-85.8,y,38),(-86.4,y,38),1.8,"steel")
        m.rod((-86.4,y,38),(-86.5,y,38),.98,"black",n=6)
    for y in (-7,0,7):
        m.box((-86.1,y,38),(.3,3.2,1.4),"patch",rot=(-20,0,0))


def _etching(m):
    """Fine interrupted cross on the far glass plane, not a screen overlay."""
    for sign in (-1,1):
        for a,b,w in ((2.6,12,.38),(12,18.5,1.05)):
            mid = sign*(a+b)/2
            m.box((79,mid,76),(.28,b-a,w),"black")
            if sign < 0:
                m.box((79,0,76+mid),(.28,w,b-a),"black")
        for j in range(1,4):
            m.box((79,sign*(3+j*2.6),76),(.32,.4,1.45),"black")
    for j in range(1,4):
        m.box((79,0,76-3-j*2.6),(.32,1.5+j*.8,.4),"black")


def scope(m):
    for x in (-97, -19):
        _plinth(m, x, 33)
        m.box((x,0,51), (20,31,12), "gunmetal", 2)
        rim(m, [(x-10,21),(x-8,25),(x+8,25),(x+10,21)], "black")
        for side in (-1,1):
            m.box((x,side*24,76), (20,7,9), "gunmetal", 1)
            _stud(m, x, side*28, 76)
    rim(m, [(-166,20),(-166,26),(-124,26),(-102,23),(8,23),(46,30),
            (82,30),(87,27),(87,20)], "gunmetal")
    rim(m, [(-173,20),(-173,25),(-169,29),(-134,29),(-130,25),(-130,20)], "rubber")
    for x,r in ((-168,29), (-145,29), (-116,26), (5,23), (57,30), (75,30)):
        rim(m, [(x,r-1),(x+1,r+1),(x+6,r+1),(x+7,r-1)], "black")
    rim(m, [(-174,19),(-174,21),(-170,21),(-170,19)], "glass")
    # A single matte lining hides overlapping shell interiors in the aimed view.
    rim(m, [(-173.9,18.3),(-173.9,19.3),(87,19.3),(87,18.3)], "black")
    # Match the housing's angular samples and recess both edges of the inlay.
    rim(m, [(65,29.6),(65,30.35),(65.35,30.65),(67.65,30.65),
            (68,30.35),(68,29.6)], "patch")
    rim(m, [(83,19),(83,20.5),(86,20.5),(86,19)], "black")
    rim(m, [(86,19),(86,20.5),(87.2,20.5),(87.2,19)], "steel")
    m.rod((-59,0,96), (-59,0,113), 15, "black")
    m.rod((-59,-19,76), (-59,-34,76), 12, "rubber")
    m.rod((-59,-33,76), (-59,-34.4,76), 9.6, "gunmetal",n=32)
    m.box((-59,-34.45,76), (11,.35,1.5), "patch", rot=(0,-20,0))
    for j in range(24):
        a = tau*j/24
        m.rod((-59+14.9*cos(a),14.9*sin(a),98),
              (-59+14.9*cos(a),14.9*sin(a),102 if j%4 == 0 else 100), .5, "reflect", n=6)
    for i in range(32):
        y, z = 29*cos(tau*i/32), 29*sin(tau*i/32)
        m.rod((-158,y,76+z), (-146,y,76+z), 1, "gunmetal", n=8)
        m.rod((-59+y*.51,z*.51,103),(-59+y*.51,z*.51,111),.9,"gunmetal",n=8)
    for side in (-1, 1):
        m.box((-174,side*23,76), (1,4,1), "patch", .2)
    for i in range(48):
        a = tau*i/48
        if i % 24:
            m.box((-173.15,23.1*cos(a),76+23.1*sin(a)),
                  (.48,2.6 if i%6==0 else 1.2,.52),
                  "steel" if i%6==0 else "gunmetal",rot=(360*i/48,0,0))
    _etching(m)


def export():
    expedition_mesh.OUT = expedition_mesh.ROOT / "Saved/FieldGuns"
    for name, draw in (("FieldReflex", reflex), ("FieldScope", scope)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mesh = Model()
        draw(mesh)
        tree = BVHTree.FromBMesh(mesh.bm)
        # Test the clear centre and four quadrants around the etched strokes.
        for y,z in ((0,0),(2,0),(-2,0),(0,2),(0,-2),(12,12),(-12,12),(12,-12),(-12,-12)):
            hit = tree.ray_cast(Vector((-250,y,76+z)), Vector((1,0,0)))[0]
            if hit is not None:
                raise ValueError(f"{name}: obscured sight picture at {hit}")
        for vertex in mesh.bm.verts:
            vertex.co *= .001
        mesh.export("SM_LD_"+name)


if __name__ == "__main__":
    export()

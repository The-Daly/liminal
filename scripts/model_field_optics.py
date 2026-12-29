"""Blender: py -3.13 -B scripts/model_field_optics.py
Then run unreal_armory_finishes.py with -LDImportOpticView.
Use --scope-kit / --reflex-kit and then -LDRefreshScope / -LDRefreshReflex
with -LDRefreshMountedIcon to update all views of one optic.
"""
from math import copysign, cos, sin, tau

import expedition_mesh
from expedition_mesh import Model, bpy
from model_display_carbine import _plinth, _profile, _stud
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
        _profile(m,[(-62,61),(-61,78),(-55,85),(-43,85),(-37,79),
                    (-36,63),(-39,60),(-59,60)],sign*24,5,"black",.8)
        m.rod((-49,sign*26,75),(-49,sign*27.1,75),8.5,"gunmetal",n=32)
        m.rod((-49,sign*27,75),(-49,sign*27.8,75),6.5,"rubber",n=32)
        _stud(m, -49, sign*27.8, 75,4.5)
        for i in range(16):
            a = tau*i/16
            m.box((-49+7.45*cos(a),sign*27.2,75+7.45*sin(a)),
                  (1.6 if i%4==0 else .9,.35,.4),"patch" if i%4==0 else "steel",
                  rot=(0,-360*i/16,0))
        for dx in (-15,15):
            _profile(m,[(-60+dx,33),(-57+dx,39),(-43+dx,39),(-40+dx,33)],
                     sign*20.5,1.5,"black",.45)
            for offset in (-4,0,4):
                m.box((-50+dx+offset,sign*21.3,36),(1.4,.6,4),
                      "gunmetal",.15,rot=(0,20,0))
        m.box((-25,sign*19.5,50),(17,2,7),"gunmetal",.65)
        _stud(m,-20,sign*20.5,50,1.8)
        for x in (-31,-28,-25):
            m.box((x,sign*20.6,50),(1,.3,3),"patch",rot=(0,24,0))
        for i in range(5):
            m.box((-54+i*2.5,sign*26.5,65),(1,.6,3 if i==2 else 1.6),"patch",.18)
        m.box((-68, sign*18, 54), (10, 3, 3), "patch", .6)
        m.box((-73,sign*19.1,51),(16,1.9,8),"gunmetal",.75)
        for i in range(4):
            m.box((-79+i*4,sign*20.1,51),(1.6,.8,5),"black",.28,rot=(0,18,0))
    # Raised control surround and tactile pads on the player-facing edge.
    m.box((-83,5,51),(2.6,24,8.7),"gunmetal",.9)
    for y in (-.5,10.5):
        m.box((-84.7,y,51),(1.9,9.6,7),"black",.85)
        m.box((-85.7,y,51),(.4,4.6,.75),"steel")
    m.box((-85.7,10.5,51),(.4,.75,4.6),"steel")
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


def _dial(m):
    """Layered side cap, grip flutes and chipped enamel index marks."""
    m.loft([(-59,y,76,r,r) for y,r in (
        (-34,9.8),(-33.6,11.7),(-32,12),(-31,12),(-30.6,11),
        (-26,11),(-25.4,12.7),(-23,12.7),(-21,10))],"black",axis="y")
    for i in range(28):
        a = tau*i/28
        x,z = cos(a),sin(a)
        m.rod((-59+11*x,-30.5,76+11*z),(-59+11*x,-26.4,76+11*z),
              .62,"gunmetal",n=8)
        length = 2.3 if i%7 == 0 else 1.1
        m.rod((-59+9*x,-34.1,76+9*z),(-59+(9-length)*x,-34.1,76+(9-length)*z),
              .23,"patch" if i%7==0 else "steel",n=6)
    m.rod((-59,-34,76),(-59,-34.35,76),6.2,"gunmetal",n=32)
    m.rod((-59,-34.3,76),(-59,-34.5,76),5.3,"rubber",n=32)
    m.box((-59,-34.55,76),(8,.4,1.1),"patch",rot=(0,-20,0))


def scope(m):
    for x in (-97, -19):
        _plinth(m, x, 33)
        m.box((x,0,51), (20,31,12), "gunmetal", 2)
        rim(m, [(x-10,21),(x-10,24),(x-9,25),(x-7,25),(x-6,24.4),
                (x+6,24.4),(x+7,25),(x+9,25),(x+10,24),(x+10,21)], "black")
        for side in (-1,1):
            for z in (73.6,78.4):
                m.box((x,side*24,z), (20,7,4.4), "gunmetal", .7)
            for dx in (-6,6):
                _stud(m,x+dx,side*27.5,76,2.2)
            # Carry the visible ring down to its foot, even against a black
            # inspection backdrop. Keep the relief outside the open lens.
            _profile(m, [(x-12,46),(x-10,51),(x-9,61),(x+9,61),
                         (x+10,51),(x+12,46)],side*16,5,"gunmetal",1.1)
            # The lower arc otherwise reads as empty space under bench lighting.
            _profile(m, [(x-9,56),(x-8,72),(x+8,72),(x+9,56)],
                     side*20.5,6,"gunmetal",1)
            for dx in (-6,6):
                m.box((x+dx,side*23.5,64),(1.8,1.2,14),"reflect",.45)
            for edge in (-1,1):
                m.rod((x+edge*9,side*18.3,48),(x+edge*7.5,side*18.3,60),
                      .78,"steel",r2=.5,n=8)
            m.box((x,side*18.5,54),(10,1,7),"black",.45)
            _stud(m,x,side*19,54,3.1)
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
    _dial(m)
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


def export(scope_kit=False, reflex_kit=False):
    from model_display_carbine import reflex as display_reflex, scope as display_scope
    views = [("FieldReflex",reflex), ("FieldScope",scope)]
    if scope_kit:
        views = [("FieldScope",scope), ("Scope",display_scope)]
    elif reflex_kit:
        views = [("FieldReflex",reflex), ("Reflex",display_reflex)]
    for name, draw in views:
        folder = "FieldGuns" if name.startswith("Field") else "Models"
        expedition_mesh.OUT = expedition_mesh.ROOT / "Saved" / folder
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mesh = Model()
        draw(mesh)
        if name.startswith("Field"):
            tree = BVHTree.FromBMesh(mesh.bm)
            # The world prop has solid lens faces; only the aiming version is open.
            for y,z in ((0,0),(2,0),(-2,0),(0,2),(0,-2),(12,12),(-12,12),(12,-12),(-12,-12)):
                hit = tree.ray_cast(Vector((-250,y,76+z)), Vector((1,0,0)))[0]
                if hit is not None:
                    raise ValueError(f"{name}: obscured sight picture at {hit}")
        for vertex in mesh.bm.verts:
            vertex.co *= .001
        mesh.export("SM_LD_"+name)
    if scope_kit or reflex_kit:
        from model_attachment_icons import render
        import model_armory_icons as icons
        optic = "Scope" if scope_kit else "Reflex"
        key = "attachment_" + optic.lower()
        render(key)
        # Use the solid world mesh for the pack overlay, not the hollow ADS view.
        icons.OUT.mkdir(exist_ok=True, parents=True)
        icons.render(key, expedition_mesh.ROOT / "Saved/Models" / ("SM_LD_"+optic+".fbx"),
                     icons.finishes(), layer=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    kit = parser.add_mutually_exclusive_group()
    kit.add_argument("--scope-kit", action="store_true")
    kit.add_argument("--reflex-kit", action="store_true")
    export(**vars(parser.parse_args()))

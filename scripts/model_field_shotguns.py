"""Blender exterior art for the two pipe_shotgun studies in model_pack_studies.

From the project root: py -3.13 -B scripts/model_field_shotguns.py
The inventory illustrations face left. Field meshes face UE +X instead, with
the same overlay origin as model_display_carbine. All end faces are sealed.
"""

from math import cos, sin, tau
from random import Random

from expedition_mesh import Model, ROOT, bpy
from model_display_carbine import _profile, _round, _skin, _stud
from mathutils.bvhtree import BVHTree


OUT = ROOT / "Saved" / "FieldGuns"
PIPE = "SM_LD_PipeShotgun"
SHORT = "SM_LD_SawedOff"
TIPS = {PIPE: 539, SHORT: 327}


def _rear(m, short):
    if short:
        contour = [(-260,-87,11,6), (-256,-85,17,11), (-247,-82,20,17),
                   (-228,-70,21,22), (-208,-51,20,24), (-190,-38,20,26),
                   (-174,-29,21,27), (-161,-23,22,29), (-146,-21,22,29)]
        _skin(m, [(x,0,z,w,h) for x,z,w,h in contour], "rust", power=.68)
        _skin(m, [(-259.5,0,-87,14,7),(-257,0,-86,17.5,11),
                  (-252,0,-84,19,15)], "leather", power=.68)
        for side in (-1, 1):
            _stud(m,-209,side*20,-52,4.5)
            m.rod((-208,side*20.8,-52),(-208,side*22,-52),2.6,"brass")
        return

    _skin(m, [(-390,0,-63,20,43),(-374,0,-61,22,44),(-321,0,-51,22,40),
              (-272,0,-39,21,34),(-239,0,-33,20,31),(-225,0,-30,19,30),
              (-201,0,-28,19,29),(-179,0,-24,20,29),(-151,0,-22,22,29)],
          "rust", power=.57)
    _skin(m,[(-402,0,-63,17,40),(-401,0,-63,20,44),(-399,0,-63,22,46),
             (-391,0,-63,22,46),(-388,0,-63,21,44)],"rubber",power=.49)
    _skin(m,[(-391,0,-63,22,46),(-389,0,-63,22,46),(-387,0,-63,21,45)],
          "leather",power=.49)
    for side in (-1,1):
        for j in range(9):
            m.box((-395,side*21.8,-86+6*j),(6,.85,2),"black",rot=(0,-8,0))
        _stud(m,-345,side*22,-48,4.3)
        m.rod((-345,side*23,-48),(-345,side*23.8,-48),2.6,"brass")
    # Compressed, mismatched cloth bands follow the slope of the cheek piece.
    for j,finish in enumerate(("khaki","canvas","leather","khaki","khaki")):
        x = -224+j*12
        z = -30+j*1.65
        w = 20.2+j*.33
        _skin(m,[(x,0,z,w,30.6),(x+1,0,z+.1,w+.6,31.5),
                 (x+12,0,z+1.7,w+.65,31.3),(x+13,0,z+1.85,w,30.6)],
              finish,power=.54,n=24)
        for side in (-1,1):
            m.box((x+10,side*(w+.55),z),(1.3,.64,22),"canvas",rot=(0,6,0))
    m.tube([(-362,0,-99),(-362,0,-108),(-358,0,-111),(-344,0,-109),
            (-341,0,-107),(-341,0,-96)],1.9,"gunmetal")


# Simple paint strokes survive both the static FBX merge and low texture detail.
_STROKES = {
    "S": ("863520",), "T": ("68","71"), "A": ("036852","35"),
    "I": ("68","71","02"), "O": ("06820",), "N": ("0628",),
    "Q": ("06820","42"), "U": ("6028",), "Y": ("648","41"),
    "/": ("08",), "0": ("06820","08"), "7": ("681",), "2": ("685302",)
}


def _label(m, side, short):
    word = "QUAY / 02" if short else "STATION / 07"
    for i,ch in enumerate(word):
        for path in _STROKES.get(ch, ()):
            for a,b in zip(path,path[1:]):
                def point(d):
                    x = (i-(len(word)-1)*.5)*7.4 + (int(d)%3-1)*2.35
                    # The UE FBX conversion flips the local side axis.
                    return (-73+side*x,side*28.22,-10+(int(d)//3-1)*4.1)
                m.rod(point(a), point(b), .63, "khaki", n=6)


def _guard(m, short):
    """Rolled sheet silhouette with a polished lip on the exposed lower edge."""
    if short:
        outer = [(-141,-53),(-139,-63),(-134,-73),(-128,-79),(-120,-83),
                 (-110,-85),(-97,-85),(-87,-83),(-79,-79),(-73,-73),(-68,-63),(-66,-53)]
        inner = [(-134,-53),(-132,-62),(-128,-70),(-122,-75),(-114,-78),
                 (-95,-78),(-87,-76),(-81,-72),(-76,-64),(-74,-53)]
    else:
        outer = [(-143,-53),(-140,-66),(-135,-78),(-131,-83),(-124,-85),
                 (-91,-85),(-84,-83),(-78,-78),(-68,-64),(-65,-53)]
        inner = [(-135,-53),(-133,-65),(-129,-74),(-125,-77),(-120,-78),
                 (-94,-78),(-87,-76),(-82,-71),(-76,-62),(-74,-53)]
    _profile(m, outer + inner[::-1], 0, 12, "gunmetal", 1.25)
    for side in (-1, 1):
        m.tube([(x,side*5.85,z+1.6) for x,z in outer[2:-2]], .38, "steel", n=6)
    _profile(m,[(-116,-50),(-100,-50),(-104,-59),(-104,-63),(-102,-67),
                (-96,-71),(-101,-72),(-106,-70),(-110,-65)],0,8,"steel",.85)


def _casting(m, short):
    _skin(m,[(-161,0,-21,20,30),(-159,0,-21,23,34),(-153,0,-20,25,37),
             (-141,0,-20,25,38),(6,0,-20,25,38),(13,0,-19,24,36),
             (17,0,-19,20,31)],"gunmetal",power=.32,n=36)
    # Layered side skins with a recessed, shop-stamped inventory panel.
    for side in (-1,1):
        _profile(m,[(-149,-10),(-139,8),(1,8),(9,1),(9,-30),
                    (-5,-44),(-126,-44),(-149,-31)],side*24.6,2.5,"black",1.1)
        m.box((-73,side*26.3,-10),(114,3.2,28),"gunmetal",1.4)
        m.box((-73,side*27.95,1.2),(104,.45,.84),"steel")
        _label(m,side,short)
        for x,z in ((-142,-26),(-115,-35),(-38,-35),(-5,-25)):
            _stud(m,x,side*25.8,z,5.5)
            if x in (-142,-5):
                m.rod((x,side*27,z),(x,side*27.7,z),3.6,"brass",n=16)
            m.box((x,side*27.61,z),(5,.38,1.15),"black",rot=(0,x*3,0))
        m.tube([(-141,side*21.6,12),(-115,side*21.6,12),
                (-60,side*21.6,12),(-15,side*21.6,12)],.6,"steel",n=6)
    _skin(m,[(-162,0,1,12,10),(-155,0,2,18,14),(-145,0,2,19,17),
             (-97,0,2,19,17),(-91,0,1,14,14)],"black",power=.62)
    for j in range(7):
        m.box((-140+5*j,0,18.1),(2.8,22,2.9),"gunmetal",.7)
    _guard(m, short)
    if short:
        _skin(m,[(-107,0,13,11,5),(-100,0,14,14,6),(-22,0,14,14,6),
                 (-12,0,13,12,5)],"steel",power=.47)
        m.box((-60,0,19.9),(72,15,1.4),"gunmetal",.6)
    else:
        m.box((-55,0,22),(93,26,13),"black",2)
        for j in range(10):
            m.box((-95.5+j*9,0,30),(6,27,6),"steel" if j in (0,9) else "gunmetal",1)
    for side in (-1,1):
        m.box((-132,side*7,24),(14,7,14),"gunmetal",2)
        m.box((-139,side*7,27),(1.2,3.8,3.8),"khaki",.5)


def _front(m, short, end, split=False):
    neck = end-54 if short else 354
    _round(m,[(-6,15),(14,17),(31,16),(end-34,15),(end-12,15)],"gunmetal",n=40)
    _round(m,[(8,13),(21,14),(neck-2,14),(neck+6,13),(neck+10,10)],
           "gunmetal",z=-32,n=32)
    for x in ((258,neck) if split else (23,258,neck)):
        _skin(m,[(x-9,0,-16,16,31),(x-7,0,-16,20,35),
                 (x+6,0,-16,20,35),(x+8,0,-16,18,33)],"black",power=.65)
        _skin(m,[(x-5,0,-16,20.4,35.5),(x+3,0,-16,20.4,35.5)],
              "gunmetal",power=.65)
        for side in (-1,1):
            _stud(m,x,side*20.2,-16,3.7)
    _round(m,[(end-31,15),(end-28,18),(end-17,18),(end-15,17),
              (end-13,17),(end-11,18),(end-3,18),(end-1,16.5)],"black",n=36)
    _round(m,[(end-12,17.5),(end-11,18.3),(end-9,18.3)],"steel",n=36)
    _round(m,[(end-1.4,13.5),(end-.4,13.5)],"gunmetal")
    _round(m,[(end-.6,11.8),(end,11.8)],"black")
    m.box((end-24,0,21),(20,10,10),"gunmetal",1.8)
    m.box((end-24,0,29),(13,5.2,10),"brass",1.5)
    m.box((end-30.5,0,30),(1,3.8,4),"khaki",.45)

    if not split:
        _forearm(m, short)
    # These pads belong to the fixed light overlay, not the moving wood.
    for x,length in ((136,42),(223,70)):
        m.box((x,-21,-8),(length,12,19),"gunmetal",2.2)
        for dx in (-length*.36,length*.36):
            _stud(m,x+dx,-27,-8,2.7)


def _forearm(m, short):
    wood = "rubber" if short else "rust"
    _skin(m,[(35,0,-32,17,19),(39,0,-32,23,24),(48,0,-32,26,26),
             (231,0,-32,26,26),(241,0,-32,24,25),(246,0,-32,17,19)],
          wood,power=.63,n=36)
    for i in range(13):
        x = 55+i*14
        _skin(m,[(x-3,0,-32,25.8,25.8),(x-2,0,-32,26.9,27.2),
                 (x+2,0,-32,26.9,27.2),(x+3,0,-32,25.8,25.8)],
              "black" if short else "leather",power=.63,n=24)
    for x in (42,239):
        _skin(m,[(x-3,0,-32,24.5,25.5),(x,0,-32,26,26),
                 (x+4,0,-32,25,25.5)],"black",power=.63)


def _patina(m, short):
    # Sample the curved exterior before adding worn grain and tiny finish losses.
    skin = BVHTree.FromBMesh(m.bm)
    rng = Random(702 if short else 1907)
    for side in (-1,1):
        def surface(x,z):
            hit, _, _, _ = skin.ray_cast((x,side*55,z),(0,-side,0))
            return hit if hit is not None and hit.y*side > 5 else None

        # Timber shader supplies continuous grain. Only model small nicks in the finish.
        for _ in range(18 if short else 30):
            x = rng.uniform(-252,-190) if short else rng.uniform(-386,-271)
            slope = .84 if short else .17
            z = (x+226)*slope-69 if short else (x+375)*slope-61
            z += rng.uniform(-16,16) if short else rng.uniform(-30,29)
            length = rng.uniform(3,17)
            slope += rng.uniform(-.32,.32)
            path = [surface(x+length*t,z+length*slope*t+sin(t*4)*.24)
                    for t in (0,.22,.53,.84,1)]
            if all(p is not None for p in path):
                m.tube(path,rng.uniform(.13,.28),rng.choice(("leather","leather","canvas")),n=5)
        for x1,x2,z in ((-136,-21,-45),(-124,-35,7),(36,234,-50),
                         (53,TIPS[SHORT if short else PIPE]-30,8)):
            for _ in range(14):
                x = rng.uniform(x1,x2)
                hit = surface(x,z+rng.uniform(-2.8,2.8))
                if hit is not None:
                    m.box(hit,(rng.uniform(1,7),.67,.56),
                          "khaki" if z == -50 and not short else "steel",
                          rot=(0,rng.uniform(-27,27),0))


def export_view(name):
    """First-person parts share the same origin as the single-piece pickup."""
    short = name == SHORT
    body, forearm = Model(), Model()
    _rear(body, short)
    _casting(body, short)
    _front(body, short, TIPS[name], split=True)
    _patina(body, short)
    _forearm(forearm, short)
    for part, suffix in ((body,"Body"), (forearm,"Forearm")):
        for vertex in part.bm.verts:
            vertex.co *= .001
        part.export(name + suffix)


def build(name):
    """Return a single UE-oriented Blender mesh plus child FBX socket markers."""
    end = TIPS[name]
    short = name == SHORT
    m = Model()
    _rear(m, short)
    _casting(m, short)
    _front(m, short, end)
    _patina(m, short)
    for vertex in m.bm.verts:
        vertex.co *= .001
    obj = m.to_object(name)
    sockets = {"FieldLight": 0, "Muzzle": end*.001}
    if not short:
        sockets["Reflex"] = 0
    for key,x in sockets.items():
        marker = bpy.data.objects.new("SOCKET_"+key, None)
        bpy.context.collection.objects.link(marker)
        marker.parent = obj
        marker.location.x = x
        marker.empty_display_size = .02
    return obj


def export(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = build(name)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / (name+".fbx")
    result = bpy.ops.export_scene.fbx(filepath=str(path), object_types={"MESH","EMPTY"},
                                      axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                                      bake_anim=False, mesh_smooth_type="FACE", use_triangles=True)
    if "FINISHED" not in result:
        raise RuntimeError(f"Could not export {path}")
    print(path, len(obj.data.loop_triangles), "tris", list(obj.bound_box[0]),
          list(obj.bound_box[6]), [mat.name for mat in obj.data.materials])


if __name__ == "__main__":
    for model in TIPS:
        export(model)

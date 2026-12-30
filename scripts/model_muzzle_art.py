"""Original sealed Hush and Drift cosmetics. Run py -3.13 -B scripts/model_muzzle_art.py.

The mesh origin is the centre of the flat back face. Only the pack portrait
copies are moved into a studio; the FBXs have no camera or placement offset.
"""
from math import cos, sin, tau
from random import Random
from unittest.mock import patch

from expedition_mesh import Model, OUT, ROOT, bmesh, bpy
from model_display_carbine import _profile, _round, _skin, _stud
from mathutils.bvhtree import BVHTree
import model_attachment_icons as studio


def _wrap(m, rings, finish, skew=0, wrinkle=0):
    """Closed cloth silhouette with a bias-cut hem and uneven gathered edges."""
    n = 56
    points, faces = [], []
    for x,r in rings:
        start = len(points)
        for i in range(n):
            a = tau*i/n
            v = r+wrinkle*(.54*sin(5*a+x*.09)+.25*sin(11*a-x*.04)+.21*cos(3*a))
            points.append((x+skew*sin(a),v*cos(a),v*sin(a)))
            if start:
                p,q = start+i,start+(i+1)%n
                faces.append((p-n,q-n,q,p))
    faces.extend((tuple(reversed(range(n))),tuple(range(start,start+n))))
    m._surface(finish,points,faces)


def _scuffs(m, x, r, length, seed):
    rng = Random(seed)
    for i in range(32):
        t = rng.random()
        a = tau*rng.random()
        u = x+length*t
        d = rng.uniform(.018,.115)
        m.tube([(u+.32*sin(k*1.6+i),r*cos(a+k*d),r*sin(a+k*d)) for k in (0,.5,1)],
               rng.uniform(.10,.29),"steel" if i%3 else "black",n=5)


def hush(m):
    """Unmarked textile sleeve with two bound seams and a worn metal rim."""
    _round(m,[(0,18),(1,20),(6,20),(9,22),(23,22),(26,21),
              (145,21),(150,22),(163,22),(168,19),(169,17)],"gunmetal",n=48)
    _round(m,[(5,20),(7,22.4),(17,22.4),(18,22)],"black",n=48)
    for i in range(24):
        a = tau*i/24
        m.box((12,22.2*cos(a),22.2*sin(a)),(7.2,1.9,3.4),"rubber",.78,
              rot=(i*15,0,0))
    _wrap(m,[(24,21),(26,23),(30,24),(38,23.9),(44,24.4),
             (71,24),(91,24.5),(113,24),(131,24.1),(141,23.5),(144,21)],
          "fabric",wrinkle=.72)
    for x in (29,136):
        _wrap(m,[(x-2,23.6),(x-1,25),(x+1,25),(x+2,23.6)],"rubber",wrinkle=.42)
    sleeve = BVHTree.FromBMesh(m.bm)

    def stitch_point(x, side, z):
        hit = sleeve.ray_cast((x,side*35,z),(0,-side,0))[0]
        if hit is None:
            raise ValueError("Stitch outside sleeve")
        return (x,hit.y+side*.22,z)

    for side in (-1,1):
        line = [(x,side*(19.9+.34*sin(x*.24)),14.1+.45*sin(x*.13)) for x in range(30,135,2)]
        m.tube(line,1.15,"rubber",n=8)
        for i in range(0,len(line)-1,2):
            m.rod(line[i],line[i+1],1.21,"gunmetal",n=6)
        # Folded canvas keeper and worn cross-stitch on the sleeve, not the metal.
        _profile(m,[(39,-7),(61,-7),(68,-4),(68,5),(61,8),(39,8)],
                 side*24,2.6,"rubber",.9)
        _profile(m,[(41,-6),(61,-6),(65,-4),(65,4),(61,7),(41,7)],
                 side*25.2,1.7,"khaki",.65)
        for sign in (-1,1):
            for j in range(5):
                x = 43+3.6*j
                z = sign*(4.5-1.8*j)
                m.rod((x,side*26,z),(x+2.6,side*26,z-sign*1.3),.48,"sole",n=5)
        for i in range(16):
            x = 32+i*6.4
            m.rod(stitch_point(x,side,12.3),stitch_point(x+3.5,side,12.1),.51,"khaki",n=5)
    for x in (20,146,150,156):
        _round(m,[(x,21.5),(x+1,22.6),(x+2,22.6),(x+3,21.5)],"black",n=48)
    _round(m,[(168,17),(169.5,16.6),(170,15.2)],"gunmetal",n=48)
    _round(m,[(169.8,15),(170.5,14.6),(171,13.2),(171.3,9)],"sole",n=48)
    _scuffs(m,151.9,22,10.6,81)


def drift(m):
    """Short satin charcoal prop with chamfered flats and recessed dark panels."""
    _round(m,[(0,18),(1,20),(9,20),(12,23),(27,23)],"gunmetal",n=40)
    _skin(m,[(11,0,0,21,22),(15,0,0,25,25),(25,0,0,26,26),
             (73,0,0,25,25),(91,0,0,24,23),(99,0,0,20,19)],
          "black",power=.48,n=36)
    for x in (20,26):
        _skin(m,[(x-2,0,0,24,24),(x,0,0,27,27),(x+2,0,0,27,27),
                 (x+3,0,0,25,25)],"gunmetal",power=.48,n=36)
    for side in (-1,1):
        _profile(m,[(31,-10),(36,-15),(80,-15),(89,-8),(89,8),(80,15),
                    (36,15),(31,10)],side*24,5,"gunmetal",1.8)
        for x in (39,53,67):
            # A broken bright edge separates the inset panels at pack scale.
            _profile(m,[(x-1,-8),(x,-9),(x+5,9),(x+3.6,8)],side*26.6,
                     .85,"steel",.2)
            _profile(m,[(x,-9),(x+7,-9),(x+12,9),(x+5,9)],side*26.5,
                     1.2,"sole",.55)
        for a,b in ((34,42),(43,57),(59,62),(63,79)):
            _profile(m,[(a,10),(b,10),(b+1,13),(a+1,13)],side*26.45,.55,"patch",.15)
        _stud(m,83,side*26,0,2.6)
    _round(m,[(92,21),(95,24),(97,24),(101,22),(104,20)],"gunmetal",n=40)
    _round(m,[(103,19),(104.6,18),(105,14)],"sole",n=40)
    _scuffs(m,1.6,20,6,93)
    _scuffs(m,95,24,2,42)


ART = (
    ("SM_LD_Hush", "attachment_hush", hush, (.60,1,.36), -13),
    ("SM_LD_Drift", "attachment_drift", drift, (.78,1,.45), -10),
)


def export(name, draw):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = Model()
    draw(m)
    for v in m.bm.verts:
        v.co *= .001
    bounds = [(min(a),max(a)) for a in zip(*(v.co for v in m.bm.verts))]
    if bounds[0][0] != 0 or any(lo>=0 or hi<=0 for lo,hi in bounds[1:]):
        raise ValueError((name,bounds))
    for finish in m.slots:
        if not (ROOT/"Content/Expedition/Models"/f"M_Field_{finish}.uasset").is_file():
            raise ValueError("Missing field finish: "+finish)
    model = m.to_object(name)
    # Triangulate the UV'd mesh in place so FBX does not rename a copy .001.
    bm = bmesh.new()
    bm.from_mesh(model.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(model.data)
    bm.free()
    model.data.update()
    model.select_set(True)
    bpy.context.view_layer.objects.active = model
    OUT.mkdir(exist_ok=True, parents=True)
    path = OUT/(name+".fbx")
    result = bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True,
        object_types={"MESH"}, axis_forward="-Y", axis_up="Z", use_mesh_modifiers=False,
        apply_unit_scale=True, bake_anim=False, mesh_smooth_type="FACE", use_triangles=False)
    if "FINISHED" not in result:
        raise RuntimeError(name)
    print(name,len(model.data.polygons),"triangles",bounds,list(m.slots))


def main():
    # Borrow the existing pack camera, lighting and transparent Cycles output.
    swatches = {"fabric": ((.057,.095,.092),.03,.82),
                "khaki": ((.42,.342,.20),.02,.8),
                "neutral_trim": ((.076,.155,.193),.5,.41)}
    for name,key,draw,direction,roll in ART:
        export(name,draw)
        with patch.dict(studio.VIEWS,{key:(direction,roll,draw)}), patch.dict(studio.SURFACES,swatches):
            studio.render(key)
        print(studio.OUT/(key+".png"))


if __name__ == "__main__":
    main()

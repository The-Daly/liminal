"""Original sealed Hush and Drift cosmetics. Run py -3.13 -B scripts/model_muzzle_art.py.

The mesh origin is the centre of the flat back face. Only the pack portrait
copies are moved into a studio; the FBXs have no camera or placement offset.
"""
from math import cos, sin, tau
from random import Random
from unittest.mock import patch

from expedition_mesh import Model, OUT, ROOT, bmesh, bpy
from model_display_carbine import _profile, _round, _skin, _stud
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
    """Long quilted profile, fading gold sash and a broken waveform patch."""
    _round(m,[(0,18),(1,20),(6,20),(9,22),(23,22),(26,21),
              (145,21),(150,22),(163,22),(168,19),(169,17)],"gunmetal",n=48)
    _round(m,[(5,20),(7,22.4),(17,22.4),(18,22)],"black",n=48)
    for i in range(18):
        a = tau*i/18
        m.box((12,22.2*cos(a),22.2*sin(a)),(7.2,1.9,3.4),"rubber",.78,
              rot=(i*20,0,0))
    _round(m,[(20,22.2),(21,22.7),(23,22.7),(24,21)],"steel",n=48)
    _wrap(m,[(24,21),(26,23),(30,24),(38,23.9),(44,24.4),
             (71,24),(91,24.5),(113,24),(131,24.1),(141,23.5),(144,21)],
          "fabric",wrinkle=.72)
    for x in (29,136):
        _wrap(m,[(x-2,23.6),(x-1,25),(x+1,25),(x+2,23.6)],"rubber",wrinkle=.42)
    _wrap(m,[(96,23),(98,25.4),(114,25.4),(116,23)],"rubber",skew=7)
    for x,width in ((99,9),(111,2)):
        _wrap(m,[(x,25),(x+.45,25.8),(x+width-.4,25.8),(x+width,25)],"patch",skew=7)
    for side in (-1,1):
        # The seam catches a raking light even when the badge is turned away.
        line = [(x,side*(19.9+.34*sin(x*.24)),14.1+.45*sin(x*.13)) for x in range(30,135,3)]
        m.tube(line,1.15,"rubber",n=8)
        for i in range(0,len(line)-1,2):
            m.rod(line[i],line[i+1],1.31,"khaki",n=6)
        _profile(m,[(41,-8),(45,-12),(77,-12),(86,-5),(86,9),(81,12),
                    (46,12),(41,7)],side*23.2,5,"rubber",2)
        _profile(m,[(44,-8),(76,-8),(83,-4),(83,8),(44,8)],side*25.6,
                 1.25,"gunmetal",.55)
        for i,h in enumerate((3,7,12,6,9,5,3)):
            m.box((50+i*4.4,side*26.3,0),(2.1,.94,h),"reflect" if i!=2 else "patch",.43)
        for x in (36,128):
            _stud(m,x,side*24,0,2.7)
    _round(m,[(144,21.6),(145,23.7),(150,23.7),(152,22)],"black",n=48)
    _round(m,[(156,22),(157,22.45),(158,22.45),(159,22)],"patch",n=48)
    _round(m,[(168,17),(169.5,16.6),(170,15.2)],"steel",n=48)
    _round(m,[(169.8,15),(170.5,14.6),(171,13.2),(171.3,9)],"sole",n=48)
    for i in range(3):
        m.box((171.36,0,-3.5+3.5*i),(.54,10-i*2,1.45),"gunmetal",.24)
    _scuffs(m,151.9,22,10.6,81)


def drift(m):
    """An asymmetric stack of pale enamel 'ice' over a dark, blunt silhouette."""
    _round(m,[(0,18),(1,20),(9,20),(12,23),(27,23)],"gunmetal",n=40)
    _round(m,[(4,20),(5,21.5),(8,21.5),(9,20)],"red",n=40)
    _skin(m,[(11,0,0,21,22),(15,0,0,25,25),(25,0,0,26,26),
             (73,0,0,25,25),(91,0,0,24,23),(99,0,0,20,19)],
          "black",power=.48,n=36)
    _skin(m,[(18,0,0,24,24),(20,0,0,27,27),(24,0,0,27,27),
             (26,0,0,26,26)],"steel",power=.48,n=36)
    _skin(m,[(27,0,2,24,24),(32,0,2,27,27),(48,0,3,27,27),
             (58,0,4,24,24),(81,0,3,23,23)],"reflect",power=.42,n=36)
    _profile(m,[(32,-16),(42,-25),(66,-33),(86,-25),(92,-14),(84,-8)],
             0,38,"gunmetal",3)
    _profile(m,[(29,19),(38,31),(49,33),(82,29),(92,22),(88,17)],
             0,34,"reflect",3)
    for side in (-1,1):
        _profile(m,[(25,-10),(38,-21),(62,-20),(84,-11),(92,3),(79,21),
                    (56,23),(28,16)],side*24.6,6,"gunmetal",2.5)
        _profile(m,[(29,-7),(42,-17),(50,-17),(69,17),(40,17),(29,12)],
                 side*27,5,"reflect",1.9)
        _profile(m,[(55,-16),(63,-16),(81,15),(73,17)],side*27.6,4,"red",1.55)
        _profile(m,[(69,-14),(80,-10),(90,2),(85,10)],side*26.6,4,"steel",1.35)
        for x,z in ((39,8),(46,-7),(81,-3)):
            _stud(m,x,side*(29.5 if x<60 else 28.4),z,2.85)
        for j in range(3):
            m.box((35+4.1*j,side*29.6,-1),(2,1,5.3),"black",.43,rot=(0,29,0))
        for j in range(4):
            m.box((51+j*6,side*14,30.6-j*.72),(3.7,4,4),"rubber",1.4,
                  rot=(0,7,0))
    _skin(m,[(88,0,0,24,23),(90,0,0,25,24),(94,0,0,25,24),
             (96,0,0,23,22)],"rubber",power=.48,n=32)
    _skin(m,[(95,0,0,23,22),(98,0,0,24,23),(103,0,0,21,20)],
          "gunmetal",power=.47,n=32)
    _skin(m,[(102,0,0,19,18),(104,0,0,17,16),(104.6,0,0,14,13)],
          "neutral_trim",power=.55,n=32)
    for z in (-5,3):
        m.tube([(104.6,-9,z+3),(104.6,0,z-1),(104.6,9,z+3)],1.15,"reflect",n=8)
    _scuffs(m,1.6,20,2.4,93)
    rng = Random(429)
    for side in (-1,1):
        for i in range(24):
            z = rng.uniform(-12,13)
            m.box((68+z*.57+rng.uniform(-1.4,1.4),side*29.64,z),
                  (rng.uniform(.36,1.7),.25,.39),"steel" if i%3 else "rubber",
                  rot=(0,rng.uniform(-21,21),0))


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

"""Build the expedition's original static models in Blender. Units are meters."""
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Saved/Models"
sys.path.insert(0, str(ROOT / "Saved/ModelTools"))
import bpy
import bmesh
from mathutils import Euler, Vector


def rotate(degrees):
    return Euler(tuple(map(math.radians, degrees))).to_matrix()


class Model:
    """One mesh per prop; disjoint closed surfaces retain their material slots."""
    def __init__(self):
        self.bm = bmesh.new()
        self.slots = {}

    def _surface(self, color, points, polygons, bevel=0, smooth=True):
        bm = self.bm
        slot = self.slots.setdefault(color, len(self.slots))
        verts = [bm.verts.new(p) for p in points]
        for polygon in polygons:
            face = bm.faces.new([verts[i] for i in polygon])
            face.normal_update()
            face.material_index = slot
            face.smooth = smooth
        if bevel:
            edges = {e for v in verts for e in v.link_edges}
            res = bmesh.ops.bevel(bm, geom=list(edges), offset=bevel, segments=3,
                                  affect="EDGES", clamp_overlap=True)
            for face in res["faces"]:
                face.smooth = True
                face.material_index = slot

    def box(self, center, size, color, bevel=0, rot=(0,0,0)):
        mat = rotate(rot)
        pts = [Vector(center) + mat @ Vector([v*(.5 if i & (1<<k) else -.5)
                                             for k,v in enumerate(size)]) for i in range(8)]
        faces = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
        self._surface(color, pts, faces, min(bevel,.47*min(size)), False)

    def _sweep(self, rings, n, color, capped=True):
        pts = []
        faces = []
        for index,(center, a, b) in enumerate(rings):
            for j in range(n):
                t = math.tau*j/n
                pts.append(Vector(center) + a*math.cos(t) + b*math.sin(t))
                if index:
                    start = (index-1)*n
                    p,q = start+j, start+(j+1)%n
                    faces.append((p,q,q+n,p+n))
        if capped:
            faces.extend([tuple(reversed(range(n))), tuple(range(len(pts)-n,len(pts)))])
        self._surface(color, pts, faces)

    def ell(self, center, radii, color, rot=(0,0,0), n=20):
        mat = rotate(rot)
        nr = max(n//2, 5)
        rx,ry,rz = radii
        rings = []
        for i in range(1,nr):
            a = math.pi*(i/nr-.5)
            rings.append((Vector(center) + mat @ Vector((0,0,rz*math.sin(a))),
                          mat @ Vector((rx*math.cos(a),0,0)), mat @ Vector((0,ry*math.cos(a),0))))
        self._sweep(rings,n,color)

    def loft(self, rings, color, axis="z", n=24):
        i,j = {"x":(1,2), "y":(0,2), "z":(0,1)}[axis.lower()]
        axes = [Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))]
        self._sweep([((x,y,z),axes[i]*max(.0001,a),axes[j]*max(.0001,b))
                     for x,y,z,a,b in rings],n,color)

    def rod(self, start, end, radius, color, r2=None, n=16):
        d = (Vector(end)-Vector(start)).normalized()
        if not d.length:
            return
        a = d.orthogonal().normalized()
        b = d.cross(a)
        r = radius if r2 is None else max(r2,.0001)
        self._sweep([(start,a*radius,b*radius),(end,a*r,b*r)],n,color)

    def tube(self, points, radius, color, n=10):
        path = [Vector(p) for p in points]
        rings = []
        a = None
        for i,pt in enumerate(path):
            tangent = (path[min(i+1,len(path)-1)] - path[max(0,i-1)]).normalized()
            if not tangent.length:
                continue
            if a is None or abs(a.dot(tangent)) > .99:
                a = tangent.orthogonal().normalized()
            else:
                a = (a - tangent*a.dot(tangent)).normalized()
            rings.append((pt,a*radius,tangent.cross(a)*radius))
        if len(rings) > 1:
            self._sweep(rings,n,color)

    def to_object(self, name):
        bm = self.bm
        if any(not e.is_manifold for e in bm.edges) or any(f.calc_area() <= 0 for f in bm.faces):
            raise ValueError(f"{name}: invalid topology")
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.normal_update()
        # Local, metric UVs: the weathering travels with moving equipment.
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            axis = max(range(3),key=lambda i: abs(f.normal[i]))
            for loop in f.loops:
                p = loop.vert.co
                loop[uv].uv = (p[(axis+1)%3]*4, p[(axis+2)%3]*4)
        for e in bm.edges:
            if e.calc_face_angle(0) > 1.10:
                e.smooth = False
        # FBX import reflects Y between the DCC and the game coordinate frame.
        for v in bm.verts:
            v.co.y *= -1
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.normal_update()
        asset = bpy.data.meshes.new(name)
        for key in self.slots:
            asset.materials.append(bpy.data.materials.get(key) or bpy.data.materials.new(key))
        bm.to_mesh(asset)
        bm.free()
        asset.update()
        obj = bpy.data.objects.new(name,asset)
        bpy.context.collection.objects.link(obj)
        return obj

    def export(self, name):
        obj = self.to_object(name)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        OUT.mkdir(exist_ok=True,parents=True)
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+".fbx")), use_selection=True,
                                 object_types={"MESH"}, axis_forward="-Y",axis_up="Z",
                                 apply_unit_scale=True,bake_anim=False,mesh_smooth_type="FACE",
                                 use_triangles=True)
        print(name, len(obj.data.loop_triangles), "triangles", list(self.slots))


def main():
    import model_pistol, model_glove, model_uniform, model_respirator, model_webbing, model_stalker
    bpy.ops.wm.read_factory_settings(use_empty=True)
    closed = Model()
    model_glove.build(closed, closed=True)
    closed.export("SM_LD_CycleGlove")
    if "--cycle-only" in sys.argv:
        return
    for label, author in [("ServicePistol",model_pistol),("FieldGlove",model_glove),
                          ("Flicker",model_stalker)]:
        m = Model()
        author.build(m)
        m.export("SM_LD_" + label)
    support = Model()
    model_glove.build(support, support=True)
    support.export("SM_LD_SupportGlove")
    magazine = Model()
    model_pistol.magazine(magazine)
    magazine.export("SM_LD_PistolMagazine")
    for i, role in enumerate(("Patrol","Worker","Scout")):
        m = Model()
        for author in (model_uniform,model_respirator,model_webbing):
            author.build(m,i)
        m.export("SM_LD_" + role)


if __name__ == "__main__":
    main()

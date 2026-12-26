"""Adapt CC0 HM08 head topology and its fitted accessories for expedition crew."""
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Saved/Models"
PACK = OUT / "mh_cc0.zip"
PROFILES = (
    ({"caucasian-male-young":.61,"caucasian-male-old":.39},
     "middleage_caucasian_male/middleage_lightskinned_male_diffuse","short01","eyebrow001"),
    ({"african-male-young":.92,"caucasian-male-old":.08},
     "young_african_male/young_darkskinned_male_diffuse","short04","eyebrow001"),
    ({"caucasian-female-young":1.0},
     "young_caucasian_female/young_lightskinned_female_diffuse","ponytail01","eyebrow005"),
)


def source(name):
    if "/" not in name:
        return (OUT/name).read_text(encoding="utf-8-sig").splitlines()
    with ZipFile(PACK) as archive:
        return archive.read(name).decode("utf-8-sig").splitlines()


def obj(name):
    points,uv,polys = [],[],[]
    for line in source(name+".obj"):
        f = line.split()
        if not f:
            continue
        if f[0] == "v":
            points.append(tuple(map(float,f[1:4])))
        if f[0] == "vt":
            uv.append(tuple(map(float,f[1:3])))
        if f[0] == "g" and name == "base" and f[1] != "body" and polys:
            break
        if f[0] == "f":
            polys.append([tuple(int(v)-1 for v in p.split("/")[:2]) for p in f[1:]])
    return points,uv,polys


def fitted(points,name):
    scale = [1,1,1]
    vertices = []
    active = False
    for line in source(name+".mhclo"):
        s = line.split()
        if not s or line.startswith("#"):
            continue
        if s[0].endswith("_scale"):
            axis = "xyz".index(s[0][0])
            scale[axis] = abs(points[int(s[1])][axis]-points[int(s[2])][axis])/float(s[3])
        if s[0] == "verts":
            active = True
        elif active:
            if s[0] == "material":
                continue
            if not s[0].isdigit():
                break
            if len(s)==1:
                vertices.append(points[int(s[0])])
            else:
                vertices.append(tuple(sum(points[int(s[j])][k]*float(s[3+j]) for j in range(3))+
                                      float(s[6+k])*scale[k] for k in range(3)))
    return vertices


def face(index):
    points,uv,polys = obj("base")
    weights,texture,hair,brows = PROFILES[index]
    for key,blend in weights.items():
        for line in source(key+".target"):
            if not line or line.startswith("#"):
                continue
            n,*diff = line.split()
            n = int(n)
            points[n] = tuple(p+blend*float(d) for p,d in zip(points[n],diff))
    eyes = fitted(points,"high-poly")
    mid = [sum(p[i] for p in eyes)/len(eyes) for i in range(3)]
    def convert(p):
        x,y,z = p
        return (-.071-(z-mid[2])*.103,x*.102,1.652+(y-mid[1])*.103)
    def under_collar(point):
        x,y,z = convert(point)
        taper = min(1.,max(0.,(1.56-z)/.075))
        return x*(1-.44*taper)-.006*taper,y*(1-.18*taper),z
    head = list(map(under_collar,points))
    keep = [f for f in polys if min(head[i][2] for i,t in f)>1.41 and
            all(abs(head[i][1]) < (.07 if head[i][2]<1.49 else .106) for i,t in f)]
    from crew_foundation import foundation
    body,full = foundation(index,points,uv,polys,head,keep)
    yield "Face"+str(index),body,uv,full
    for label,name in (("Iris","high-poly"),("Brows"+brows[-1],f"eyebrows/{brows}/{brows}"),
                       ("Hair"+str(index),f"hair/{hair}/{hair}")):
        _,uv,polys = obj(name)
        mapped = list(map(convert,fitted(points,name)))
        if label == "Iris":
            # HM08 has a separate transparent corneal shell in the atlas corner.
            # Only the inner eye should be assigned the opaque iris shader.
            polys = [f for f in polys if not all(uv[j][0]>.85 and uv[j][1]<.16 for _,j in f)]
        yield label,mapped,uv,polys


def eyelids(obj, lookup):
    # Separate the closing motion from the outward roll over the eyeball.
    # Blender interpolates these weights over the subdivided head.
    down = obj.vertex_groups.new(name="lid_down")
    roll = obj.vertex_groups.new(name="lid_roll")
    for side in ("left", "right"):
        for line in source("eye-"+side+"-closure.target"):
            if not line or line.startswith("#"):
                continue
            key, _, dy, dz = line.split()
            i = lookup.get(int(key))
            if i is not None:
                down.add([i],max(0.,-float(dy)/.125),"REPLACE")
                roll.add([i],max(0.,float(dz)/.125),"REPLACE")


def heads(index):
    from expedition_mesh import bpy
    _,texture,hair,brows = PROFILES[index]
    with ZipFile(PACK) as archive:
        for label,path in (("Face"+str(index),"skins/"+texture+".png"),
                           ("Brows"+brows[-1],f"eyebrows/{brows}/{brows}.png"),
                           ("Hair"+str(index),f"hair/{hair}/{hair}_diffuse.png")):
            (OUT/("T_LD_"+label+".png")).write_bytes(archive.read(path))
    for label,pts,uv,faces in face(index):
        # One connected body surface, plus fitted accessory cards and eyes.
        used = sorted({i for f in faces for i,j in f})
        lookup = {i:k for k,i in enumerate(used)}
        mesh = bpy.data.meshes.new(label)
        verts = [(pts[i][0],-pts[i][1],pts[i][2]) for i in used]
        mesh.from_pydata(verts,[],[[lookup[i] for i,j in f] for f in faces])
        mesh.materials.append(bpy.data.materials.new(label))
        channel = mesh.uv_layers.new(name="UVMap")
        for poly,face_data in zip(mesh.polygons,faces):
            poly.use_smooth = True
            for k,(_,j) in zip(poly.loop_indices,face_data):
                channel.data[k].uv = uv[j]
        mesh.update()
        obj = bpy.data.objects.new(label,mesh)
        bpy.context.collection.objects.link(obj)
        bpy.context.view_layer.objects.active = obj
        if label.startswith("Face"):
            from crew_expressions import expressions
            eyelids(obj,lookup)
            expressions(obj,lookup)
            subdivision = obj.modifiers.new("Contour","SUBSURF")
            subdivision.levels = 1
            bpy.ops.object.modifier_apply(modifier=subdivision.name)
        triangulate = obj.modifiers.new("Triangles","TRIANGULATE")
        bpy.ops.object.modifier_apply(modifier=triangulate.name)
        yield obj

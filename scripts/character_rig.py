"""Build a layered Patrol fitting file and a separate skinned UE import sample."""
from math import cos, radians, sin

from expedition_mesh import Model, OUT, Vector, bpy, bmesh
import model_respirator
import model_uniform
import model_webbing
from character_coverage import VOLUMES

NAME = "SK_LD_PatrolProof"
SIDES = ((-1, "_r"), (1, "_l"))
POSES = model_uniform._POSES[0]


def dcc(point):
    x, y, z = point
    return Vector((100*x, -100*y, 100*z))


def rig():
    data = bpy.data.armatures.new("Patrol")
    obj = bpy.data.objects.new("Armature", data)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.show_in_front = True
    data.display_type = "STICK"
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, parent, start, end):
        b = data.edit_bones.new(name)
        b.head, b.tail = dcc(start), dcc(end)
        if parent:
            b.parent = data.edit_bones[parent]

    bone("root", None, (0,0,0), (0,0,.15))
    parent = "root"
    for name, start, end in (("pelvis",.87,1), ("spine_01",1,1.16),
                             ("spine_02",1.16,1.29), ("spine_03",1.29,1.47),
                             ("neck_01",1.47,1.56), ("head",1.56,1.78)):
        bone(name, parent, (0,0,start), (0,0,end))
        parent = name
    bone("jaw", "head", (.02,0,1.61), (-.09,0,1.55))
    for (s, suffix), (ax, ay, toe, kx, elbow, wrist, angle) in zip(SIDES, POSES):
        shoulder = (0,s*.206,1.38)
        hip = (0,s*.094,.89)
        knee = (kx,s*(.094+(ay-.094)*.57),.50)
        ankle = (ax,s*ay,.14)
        e = (elbow[0],s*elbow[1],elbow[2])
        w = (wrist[0],s*wrist[1],wrist[2])
        bone("eye"+suffix, "head", (-.065,s*.034,1.646), (-.10,s*.034,1.646))
        bone("clavicle"+suffix, "spine_03", (0,s*.035,1.415), shoulder)
        for segment, prev, a, b in (
                ("upperarm","clavicle"+suffix,shoulder,e),
                ("lowerarm","upperarm"+suffix,e,w),
                ("thigh","pelvis",hip,knee), ("calf","thigh"+suffix,knee,ankle)):
            bone(segment+suffix, prev, a, b)
            bone(segment+"_twist_01"+suffix, segment+suffix, Vector(a).lerp(Vector(b),.48), b)
        bone("foot"+suffix, "calf"+suffix, ankle,
             (ax-.18*cos(radians(toe)),s*(ay+.18*sin(radians(toe))),.047))
        bone("hand"+suffix, "lowerarm"+suffix, w,
             (w[0]-.15*sin(radians(angle)),w[1],w[2]-.15*cos(radians(angle))))
    for label, parent, x, z in (("helmet","head",0,1.77), ("headset","head",0,1.65),
                                ("visor","head",-.115,1.66), ("rig","spine_03",-.155,1.29),
                                ("pack","spine_03",.17,1.29)):
        bone("attach_"+label, parent, (x,0,z), (x,0,z+.035))
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def weights(part, x, y, z):
    suffix = "_l" if y > 0 else "_r"

    def blend(a, b, t):
        t = max(0.,min(1.,t))
        return {a: 1-t, b: t}

    if part == "Legs":
        if z > .77:
            return blend("thigh"+suffix,"pelvis",(z-.77)/.14)
        return blend("calf"+suffix,"thigh"+suffix,(z-.43)/.14)
    if part == "Sleeves":
        if z > 1.31:
            return blend("upperarm"+suffix,"clavicle"+suffix,(z-1.31)/.14)
        e, w = POSES[int(y > 0)][4:6]
        axis = (Vector(w)-Vector(e)).normalized() + Vector((0,.18,-.98)).normalized()
        t = (Vector((x,abs(y),z))-Vector(e)).dot(axis.normalized())
        return blend("upperarm"+suffix,"lowerarm"+suffix,(t+.055)/.11)
    if part == "Torso":
        if z < 1.10:
            return blend("pelvis","spine_01",(z-.91)/.18)
        if z < 1.22:
            return blend("spine_01","spine_02",(z-1.1)/.12)
        return blend("spine_02","spine_03",(z-1.22)/.13)
    if part == "Head" and z < 1.56:
        return blend("neck_01","head",(z-1.50)/.06)
    rigid = {"Foundation":"pelvis", "Footwear":"foot"+suffix, "Hands":"hand"+suffix,
             "FieldPack":"attach_pack", "Collar":"spine_03", "Apron":"pelvis",
             "Head":"head", "Webbing":"spine_03" if z > 1 else "pelvis"}
    return {rigid[part]: 1.}


def skin(arm, part, model):
    bmesh.ops.triangulate(model.bm, faces=list(model.bm.faces))
    obj = model.to_object(part)
    groups = {}
    for v in obj.data.vertices:
        v.co *= 100
        x,y,z = v.co / 100
        for name, weight in weights(part,x,-y,z).items():
            if weight > 0:
                if name not in groups:
                    if name not in arm.data.bones:
                        raise ValueError(name)
                    groups[name] = obj.vertex_groups.new(name=name)
                groups[name].add([v.index],weight,"REPLACE")
    obj.parent = arm
    obj.modifiers.new("Skin","ARMATURE").object = arm
    return obj


def add_guides(arm):
    collection = bpy.data.collections.new("Coverage | alternate fronts, toggle one")
    bpy.context.scene.collection.children.link(collection)
    for label, pieces in VOLUMES.items():
        model = Model()
        for piece in pieces:
            a, b = piece.rings()
            n = len(a)
            faces = [tuple(range(n)), tuple(range(n,2*n))]
            faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
            model._surface("guide",a+b,faces)
        obj = model.to_object("guide_"+label)
        bpy.context.collection.objects.unlink(obj)
        collection.objects.link(obj)
        for v in obj.data.vertices:
            v.co *= 100
        obj.display_type = "WIRE"
        obj.hide_render = True
        obj.hide_set(label == "extended_front")
        obj.show_in_front = True
        obj.parent = arm
        obj.parent_type = "BONE"
        obj.parent_bone = ("head" if label in ("helmet","visor") else "neck_01" if label == "neck"
                           else "pelvis" if label == "groin" else "spine_03")
        parent = arm.pose.bones[obj.parent_bone]
        matrix = parent.matrix.copy()
        matrix.translation = parent.tail
        obj.matrix_parent_inverse = matrix.inverted()


def check_pose(arm, glove):
    i = min(glove.data.vertices, key=lambda v:v.co.z).index

    def vertex():
        graph = bpy.context.evaluated_depsgraph_get()
        return glove.evaluated_get(graph).data.vertices[i].co.copy()

    start = vertex()
    forearm = arm.pose.bones["lowerarm_r"]
    forearm.rotation_mode = "XYZ"
    forearm.rotation_euler.x = .45
    travel = (vertex()-start).length
    forearm.rotation_euler.x = 0
    if travel < 5 or (vertex()-start).length > .001:
        raise ValueError("Glove did not follow forearm and return to bind pose")
    print(f"Pose test: glove travel {travel:.2f} cm")


def outfit(parts):
    """The removable relay case, storm roll, gorget and apron belong to the lab only."""
    pack = parts["FieldPack"]
    model_webbing.build(parts["Webbing"],0,pack=pack)
    # Fit an equipment frame to the existing back pad.
    pack.box((.237,0,1.362),(.18,.344,.266),"canvas",.034)
    pack.box((.326,0,1.372),(.025,.289,.205),"trim",.012)
    pack.box((.342,0,1.377),(.012,.124,.047),"patch",.005)
    for i in range(5):
        pack.box((.349,-.040+i*.02,1.377),(.005,.011,.027),"khaki",.002)
    for z in (1.29,1.447):
        pack.box((.252,0,z),(.201,.357,.027),"black",.009)
        pack.box((.354,.075,z),(.018,.044,.033),"gunmetal",.005)
        pack.box((.365,.075,z),(.006,.024,.012),"steel",.002)
    pack.tube([(.24,-.082,1.48),(.24,-.07,1.526),(.24,.07,1.526),
               (.24,.082,1.48)],.009,"rubber")
    pack.rod((.251,-.121,1.481),(.251,-.121,1.547),.014,"gunmetal")
    pack.rod((.251,-.121,1.545),(.288,-.121,1.795),.005,"black",.002)
    pack.loft([(.221,y,.987,r,r*.91) for y,r in (
        (-.213,.058),(-.201,.078),(-.14,.08),(-.105,.073),(0,.082),
        (.105,.073),(.144,.08),(.198,.078),(.214,.058))],"fabric",axis="y")
    for s in (-1,1):
        pack.rod((.221,s*.088,.987),(.221,s*.121,.987),.079,"trim")
        pack.rod((.221,s*.213,.987),(.221,s*.216,.987),.047,"canvas")
        pack.rod((.221,s*.216,.987),(.221,s*.218,.987),.031,"trim")
        pack.tube([(.269,s*.104,1.036),(.256,s*.105,1.110),
                   (.25,s*.106,1.243)],.012,"trim")
    collar = parts["Collar"]
    collar.loft([(.007,0,1.397,.105,.174),(.012,0,1.425,.121,.162),
                 (.012,0,1.469,.115,.143),(.007,0,1.521,.110,.121),
                 (.006,0,1.54,.103,.116)],"canvas")
    collar.loft([(.006,0,1.526,.110,.122),(.006,0,1.544,.105,.118),
                 (.006,0,1.55,.095,.109)],"black")
    collar.box((-.102,0,1.483),(.013,.038,.078),"trim",.006)
    apron = parts["Apron"]
    apron.loft([(-.15,0,z,d,w) for z,d,w in (
        (.775,.009,.043),(.81,.024,.084),(.90,.028,.123),
        (.947,.024,.123),(.975,.018,.112))],"canvas",n=24)
    for s in (-1,1):
        apron.tube([(-.151,s*.112,.978),(-.16,s*.117,.911),
                    (-.16,s*.08,.813),(-.154,s*.039,.781),(-.154,0,.781)],.005,"trim")
        apron.box((-.166,s*.072,.968),(.019,.025,.084),"leather",.006)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT.mkdir(exist_ok=True, parents=True)
    units = bpy.context.scene.unit_settings
    units.system, units.scale_length = "METRIC", .01
    arm = rig()
    parts = {p:Model() for p in ("Foundation","Head","Torso","Sleeves","Hands","Legs","Footwear",
                                 "Webbing","FieldPack","Collar","Apron")}
    model_uniform.build(parts["Foundation"],0,layers=parts)
    model_respirator.build(parts["Head"],0)
    outfit(parts)
    layers = {p:skin(arm,p,m) for p,m in parts.items()}
    check_pose(arm,layers["Hands"])
    add_guides(arm)
    bpy.ops.object.select_all(action="DESELECT")
    for layer in layers.values():
        layer.select_set(True)
    bpy.context.view_layer.objects.active = layers["Sleeves"]
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "LD_Patrol.blend"))

    # Keep the source modular. Collapse only the export copy for one UE preview.
    bpy.ops.object.join()
    mesh = bpy.context.object
    mesh.name = NAME
    mesh.shape_key_add(name="Basis")
    flex = mesh.shape_key_add(name="elbow_fold_r")
    elbow = arm.data.bones["lowerarm_r"].head_local
    forearm = mesh.vertex_groups["lowerarm_r"].index
    moved = 0
    for v in mesh.data.vertices:
        if abs(sum(g.weight for g in v.groups)-1.) > .0001:
            raise ValueError(f"Unnormalized weights at vertex {v.index}")
        distance = (v.co-elbow).length
        if distance < 9 and any(g.group == forearm for g in v.groups):
            flex.data[v.index].co.x += .65 * (1-distance/9)
            moved += 1
    if not moved:
        raise ValueError("No vertices for elbow corrective")
    arm.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(OUT / (NAME+".fbx")),use_selection=True,
        object_types={"MESH","ARMATURE"},axis_forward="-Y",axis_up="Z",
        apply_unit_scale=True,bake_anim=False,use_mesh_modifiers=False,
        add_leaf_bones=False,mesh_smooth_type="FACE")
    print(NAME,len(arm.data.bones),"bones,",len(mesh.data.polygons),"triangles,",moved,"corrected vertices")


if __name__ == "__main__":
    main()

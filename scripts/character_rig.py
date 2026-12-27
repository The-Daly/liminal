"""Build the Patrol fitting proof, or all three animated crew exports with --crew."""
import argparse
from math import cos, radians, sin

from expedition_mesh import Model, OUT, Vector, bpy, bmesh
import model_respirator
import model_uniform
import model_webbing
from character_coverage import VOLUMES

NAME = "SK_LD_PatrolProof"
CREW = ("SK_LD_Patrol", "SK_LD_Worker", "SK_LD_Scout")
SIDES = ((-1, "_r"), (1, "_l"))


def dcc(point):
    x, y, z = point
    return Vector((100*x, -100*y, 100*z))


def rig(variant=0, *, proof=False):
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
    poses = model_uniform._POSES[variant]
    for (s, suffix), (ax, ay, toe, kx, elbow, wrist, angle) in zip(SIDES, poses):
        shoulder = (0,s*.206,1.38)
        hip = (0,s*.094,.89)
        knee = (kx,s*(.094+(ay-.094)*.57),.50)
        ankle = (ax,s*ay,.14)
        e = (elbow[0],s*elbow[1],elbow[2])
        w = (wrist[0],s*wrist[1],wrist[2])
        center = (-.065,s*.034,1.646) if proof else (-.065,s*.030,1.652)
        bone("eye"+suffix, "head", center, (-.10,center[1],center[2]))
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
    if not proof:
        for i, name in enumerate(("lid_down", "lid_roll")):
            bone(name, "head", (-.081,0,1.655+i*.005), (-.091,0,1.655+i*.005))
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def weights(part, x, y, z, variant=0):
    suffix = "_l" if y > 0 else "_r"

    def blend(a, b, t):
        t = max(0.,min(1.,t))
        return {a: 1-t, b: t}

    if part == "Body":
        a = abs(y)
        e,w = model_uniform._POSES[variant][int(y > 0)][4:6]
        # The planted feet and outer calves can be wider than the arm cutoff.
        # All three rest poses keep the fingertips above this lower-leg band.
        if z < .14:
            part = "Footwear"
        elif z < .62:
            part = "Legs"
        elif z > 1.45:
            part = "Head"
        elif a > .183 or (a > .132 and x < -.13 and z > .75):
            along = (Vector((x,a,z))-Vector(w)).dot((Vector(w)-Vector(e)).normalized())
            part = "Hands" if along >= 0 else "Sleeves"
        elif z < .91:
            part = "Legs"
        else:
            part = "Torso"
    if part == "Iris":
        return {"eye"+suffix: 1.}
    if part == "Legs":
        if z > .77:
            return blend("thigh"+suffix,"pelvis",(z-.77)/.14)
        return blend("calf"+suffix,"thigh"+suffix,(z-.43)/.14)
    if part == "Sleeves":
        if z > 1.31:
            return blend("upperarm"+suffix,"clavicle"+suffix,(z-1.31)/.14)
        e, w = model_uniform._POSES[variant][int(y > 0)][4:6]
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


def skin(arm, part, model, variant=0):
    bmesh.ops.triangulate(model.bm, faces=list(model.bm.faces))
    obj = model.to_object(part)
    return bind(arm,part,obj,variant)


def bind(arm,part,obj,variant):
    groups = {}
    lids = {g.index for g in obj.vertex_groups if g.name.startswith("lid_")}
    for v in obj.data.vertices:
        v.co *= 100
        x,y,z = v.co / 100
        base = 1. - sum(g.weight for g in v.groups if g.group in lids)
        if base < 0:
            raise ValueError("Excessive eyelid influence")
        for name, weight in weights(part,x,-y,z,variant).items():
            weight *= base
            if weight > 0:
                if name not in groups:
                    if name not in arm.data.bones:
                        raise ValueError(name)
                    groups[name] = obj.vertex_groups.new(name=name)
                if part in ("Body","Legs","Sleeves") and name.startswith(("upperarm_", "lowerarm_", "thigh_", "calf_")):
                    segment = arm.data.bones[name]
                    t = (v.co-segment.head_local).dot(segment.vector)/segment.vector.length_squared
                    twist = name[:-2]+"_twist_01"+name[-2:]
                    portion = weight*.55*max(0.,min(1.,(t-.2)/.7))
                    if portion > 0:
                        if twist not in groups:
                            groups[twist] = obj.vertex_groups.new(name=twist)
                        groups[twist].add([v.index],portion,"REPLACE")
                        weight -= portion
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
    def vertex(index):
        graph = bpy.context.evaluated_depsgraph_get()
        return glove.evaluated_get(graph).data.vertices[index].co.copy()

    # The lowest glove is not always on the same side (notably the Scout).
    for _, suffix in SIDES:
        group = glove.vertex_groups["hand"+suffix].index
        hand = (v for v in glove.data.vertices if any(g.group == group for g in v.groups))
        index = min(hand, key=lambda v: v.co.z).index
        start = vertex(index)
        forearm = arm.pose.bones["lowerarm"+suffix]
        mode = forearm.rotation_mode
        forearm.rotation_mode = "XYZ"
        forearm.rotation_euler.x = .45
        travel = (vertex(index)-start).length
        forearm.rotation_euler.x = 0
        forearm.rotation_mode = mode
        if travel < 5 or (vertex(index)-start).length > .001:
            raise ValueError(f"Glove{suffix} did not follow forearm and return to bind pose")
        print(f"Pose test: glove{suffix} travel {travel:.2f} cm")


def outfit(parts, variant=0):
    """Bind each role's own pack separately; only Patrol wears the heavy extras."""
    pack = parts["FieldPack"]
    model_webbing.build(parts["Webbing"],variant,pack=pack)
    if variant != 0:
        return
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


def build(variant=0, *, proof=False):
    """Export one unanimated skeletal FBX and return its live armature."""
    if variant not in range(len(CREW)):
        raise ValueError(f"Unknown crew variant: {variant}")
    if proof and variant != 0:
        raise ValueError("Only Patrol has a layered fitting proof")
    name = NAME if proof else CREW[variant]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT.mkdir(exist_ok=True, parents=True)
    units = bpy.context.scene.unit_settings
    units.system, units.scale_length = "METRIC", .01
    arm = rig(variant,proof=proof)
    parts = {p:Model() for p in ("Foundation","Head","Torso","Sleeves","Hands","Legs",
                                 "Footwear","Webbing","FieldPack")}
    if variant == 0:
        parts.update(Collar=Model(), Apron=Model())
    model_uniform.build(parts["Foundation"],variant,layers=parts)
    if proof:
        model_respirator.build(parts["Head"],variant)
    elif variant == 0:
        model_respirator._headset(parts["Head"])
        for v in parts["Head"].bm.verts:
            if v.co.x < -.04 and v.co.z < 1.63:
                t = min(1.,(-v.co.x-.04)/.08)
                v.co.y -= .018*t
                v.co.z -= .012*t
                v.co.x += .017*t
    elif variant == 2:
        model_respirator._cap(parts["Head"])
        for vertex in parts["Head"].bm.verts:
            vertex.co.x = vertex.co.x*1.07+.012
            vertex.co.z += .005
    else:
        del parts["Head"]
    outfit(parts,variant)
    if not proof and variant == 0:
        for vertex in parts["Collar"].bm.verts:
            vertex.co.z = 1.42+(vertex.co.z-1.42)*.64
    layers = {p:skin(arm,p,m,variant) for p,m in parts.items()}
    if not proof:
        from crew_faces import heads
        for obj in heads(variant):
            part = "Body" if obj.name.startswith("Face") else "Iris" if obj.name=="Iris" else "Head"
            layers[obj.name] = bind(arm,part,obj,variant)
        from model_lashes import lashes
        fringe = lashes(variant)
        fringe.data.materials[0] = bpy.data.materials["black"]
        layers["Lashes"] = bind(arm, "Head", fringe, variant)
    check_pose(arm,layers["Hands"])
    if proof:
        add_guides(arm)
    bpy.ops.object.select_all(action="DESELECT")
    for layer in layers.values():
        layer.select_set(True)
    bpy.context.view_layer.objects.active = layers["Sleeves"]
    if proof:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "LD_Patrol.blend"))

    # Keep the source modular. Collapse only the export copy.
    bpy.ops.object.join()
    mesh = bpy.context.object
    mesh.name = name
    mesh.shape_key_add(name="Basis")
    if not proof:
        from crew_expressions import apply_expressions
        apply_expressions(mesh)
    flex = mesh.shape_key_add(name="elbow_fold_r",from_mix=False)
    flex.value = 0.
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
    if not proof:
        from crew_correctives import correctives
        print("Fitted morphs",correctives(mesh,arm))
        from model_identity import add_identities
        add_identities(mesh)
    arm.select_set(True)
    result = bpy.ops.export_scene.fbx(filepath=str(OUT / (name+".fbx")),use_selection=True,
        object_types={"MESH","ARMATURE"},axis_forward="-Y",axis_up="Z",
        apply_unit_scale=True,bake_anim=False,use_mesh_modifiers=False,
        add_leaf_bones=False,mesh_smooth_type="FACE")
    if "FINISHED" not in result:
        raise RuntimeError(f"Failed to export {name}")
    print(name,len(arm.data.bones),"bones,",len(mesh.data.polygons),"triangles,",moved,"corrected vertices")
    return arm


def main(crew=False):
    if not crew:
        build(0, proof=True)
        return

    for variant in range(len(CREW)):
        arm = build(variant)
        # Animate before the next character resets the Blender scene.
        from character_motion import animate
        animate(arm, variant)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crew", action="store_true", help="Export all crew meshes and animations")
    main(crew=parser.parse_args().crew)

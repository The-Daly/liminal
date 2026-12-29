"""Bake the Blender pack illustrations into grounded, single-mesh pickups."""
from expedition_mesh import Model, bmesh, bpy
import model_pack_studies as art


FINISH = {
    "Parkerized steel": "black", "Charcoal rubber": "rubber", "Blued steel": "gunmetal",
    "Nickel": "steel", "Tarnished brass": "brass", "Aged cream": "white",
    "Khaki": "khaki", "Oxblood lacquer": "red", "Field enamel": "meg", "Copper": "rust",
}


def bake(name, build):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    art.palette()
    build(segments=12)
    for obj in bpy.context.scene.objects:
        if obj.type == "FONT":
            obj.data.resolution_u = 2
        for mod in obj.modifiers:
            if mod.type == "BEVEL":
                mod.segments = 2
    graph = bpy.context.evaluated_depsgraph_get()
    model = Model()
    for obj in bpy.context.scene.objects:
        if obj.type == "EMPTY":
            continue
        part = obj.evaluated_get(graph)
        bm = bmesh.new()
        bm.from_mesh(part.to_mesh())
        part.to_mesh_clear()
        if obj.type == "FONT":
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
        bm.verts.index_update()
        verts = [model.bm.verts.new(part.matrix_world @ v.co) for v in bm.verts]
        slot = model.slots.setdefault(FINISH[obj.active_material.name], len(model.slots))
        for source in bm.faces:
            face = model.bm.faces.new([verts[v.index] for v in source.verts])
            face.material_index = slot
            face.smooth = source.smooth
        bm.free()
    # Centre the opened lid as well as the tray. UE looks toward +Y, right is -X.
    verts = model.bm.verts
    cx, cy = ((min(v.co[i] for v in verts)+max(v.co[i] for v in verts))/2 for i in (0,1))
    floor = min(v.co.z for v in verts)
    for v in verts:
        x,y,z = v.co
        v.co = ((cx-x)*.1, (y-cy)*.1, (z-floor)*.1)
    model.export("SM_LD_Loose"+name)


if __name__ == "__main__":
    bake("AmmoCarton", art.ammo_carton)
    bake("AmmoCase", art.ammo_case)

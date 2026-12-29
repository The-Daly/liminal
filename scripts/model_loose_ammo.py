"""Make floor stacks and matching single-cell art from the reload props."""
from math import radians
from expedition_mesh import Model, OUT, bpy
from mathutils import Matrix, Vector
from model_armory_icons import finishes, render
import model_reload_round
import model_reload_shell
from model_display_carbine import _round


def scatter(name):
    prop = Model()
    if name == "LoosePistolRounds":
        _round(prop, [(-16,5),(-15,5.4),(-14,5.4),(-13,4.6),(-12,5.1),(4,5)], "brass")
        _round(prop, [(3,4.6),(8,4.5),(11,3.9),(13,3),(14,1.6),(14.4,.6)], "rust")
        _round(prop, [(-16.3,2),(-16,2.2)], "steel")
        for vertex in prop.bm.verts:
            vertex.co *= .001
        layout = [(-18,-16,10),(20,-20,170),(-12,1,-4),(25,-2,2),(-20,20,158),(20,16,-9)]
    elif name == "LooseShells":
        model_reload_shell.build(prop)
        layout = [(-10,-27,8), (0,0,0), (4,28,174)]
    else:
        prop = model_reload_round.build()
        layout = [(-6,-30,6), (3,-11,2), (0,7,-2), (-9,29,169)]
    # Preserve the authored material slots and close each piece independently.
    stack = Model()
    prop.bm.verts.index_update()
    slots = tuple(prop.slots)
    floor = min(v.co.z for v in prop.bm.verts)
    for x,y,angle in layout:
        turn = Matrix.Rotation(radians(angle), 3, "Z")
        shift = Vector((x*.001, y*.001, -floor))
        verts = [stack.bm.verts.new(turn @ v.co + shift) for v in prop.bm.verts]
        for source in prop.bm.faces:
            face = stack.bm.faces.new([verts[v.index] for v in source.verts])
            face.smooth = source.smooth
            face.material_index = stack.slots.setdefault(slots[source.material_index], len(stack.slots))
    prop.bm.free()
    return stack


if __name__ == "__main__":
    scatter("LoosePistolRounds").export("SM_LD_LoosePistolRounds")
    for name, key in (("LooseRifleRounds","ammo_rifle_crude"), ("LooseShells","ammo_shell_crude")):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scatter(name).export("SM_LD_"+name)
        render(name, OUT/("SM_LD_"+name+".fbx"), finishes(), inventory_key=key)

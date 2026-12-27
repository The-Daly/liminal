"""Headless Cycles pack portraits: py -3.13 -B scripts/model_attachment_icons.py"""

from math import cos, radians, sin, tau

from expedition_mesh import Model, ROOT, bpy
from mathutils import Matrix, Vector
from model_display_carbine import field_light
from model_field_optics import reflex, rim, scope
from model_pack_studies import finish, obj


OUT = ROOT / "Saved" / "AttachmentIcons"
WIDTH, HEIGHT = 256, 180

# Only the studio copies get lens reflections, paint and edge highlights.
# The actual sight openings and the field viewmodel assets are untouched.
def _reflex(m):
    reflex(m)
    rim(m, [(-66.3,19), (-66.3,19.55), (-65.8,19.55), (-65.8,19)], "copper", .54)
    for z in (51, 55):
        m.rod((-85,-10,z), (-85.4,-10,z), 1.04, "red" if z == 55 else "reflect")
    for y in (-13, 13):
        m.rod((-85.8,y,38), (-86.4,y,38), 1.8, "steel")
        m.rod((-86.4,y,38), (-86.5,y,38), .98, "black", n=6)
    for y in (-7, 0, 7):
        m.box((-86.1,y,38), (.3,3.2,1.4), "patch", rot=(-20,0,0))


def _scope(m):
    scope(m)
    rim(m, [(83,19), (83,20), (86,20), (86,19)], "black")
    rim(m, [(86,19), (86,20.5), (87.2,20.5), (87.2,19)], "steel")
    m.ell((84,0,76), (2.6,19.6,19.6), "coating", n=64)
    for j in range(24):
        a = tau*j/24
        m.rod((-59+14.9*cos(a),14.9*sin(a),98),
              (-59+14.9*cos(a),14.9*sin(a),102 if j%4 == 0 else 100), .5, "reflect", n=6)
    m.rod((-59,-34,76), (-59,-34.4,76), 9.6, "gunmetal", n=32)
    m.box((-59,-34.45,76), (11,.35,1.5), "patch", rot=(0,-20,0))
    rim(m, [(52,29.9), (52,30.6), (54.5,30.6), (54.5,29.9)], "copper")


def _light(m):
    field_light(m)
    m.ell((312,-50,-18), (1.7,12.6,12.6), "silvered", n=48)
    m.rod((313.5,-50,-18),(313.9,-50,-18),3.7,"patch",n=24)
    m.box((314,-50,-18),(.4,4.6,4.6),"reflect",.15)
    for j in range(12):
        a = tau*j/12
        m.rod((312.25,-50+13*cos(a),-18+13*sin(a)),
              (313.05,-50+10*cos(a),-18+10*sin(a)),.38,"steel",n=6)


# Camera vector, roll and model generator. The Blender mesh has mirrored Y.
VIEWS = {
    "attachment_reflex": ((-1,.54,.32), -6, _reflex),
    "attachment_scope": ((.67,1,.34), -8, _scope),
    "attachment_light": ((1,.86,.42), -18, _light),
}
SURFACES = {
    "gunmetal": ((.109,.141,.164), .81,.33),
    "steel": ((.44,.462,.438), .88,.29),
    "rubber": ((.036,.037,.035), .02,.61),
    "sole": ((.021,.022,.025), .04,.52),
    "black": ((.037,.044,.049), .52,.37),
    "patch": ((.66,.412,.106), .3,.45),
    "red": ((.74,.037,.013), .22,.34),
    "glass": ((.011,.067,.093), .62,.15),
    "reflect": ((.82,.78,.61), .28,.28),
    "copper": ((.55,.192,.061), .71,.34),
    "coating": ((.023,.19,.255), .57,.135),
    "silvered": ((.64,.696,.723), .84,.155),
}


def _material(key):
    mat = finish("Studio " + key, *SURFACES[key], grain=132)
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    if key in ("coating", "silvered", "glass"):
        # Leave the polished faces clean; coarse fabric grain blurs small glints.
        tree.links.remove(shader.inputs["Normal"].links[0])
        shader.inputs["Coat Weight"].default_value = .65
        shader.inputs["Coat Roughness"].default_value = .09
    return mat


def _studio(scene, model, direction, roll):
    # Fit the actual projected vertices, including loose leads and the mount,
    # rather than framing the much larger rotated bounding box.
    normal = Vector(direction).normalized()
    basis = normal.to_track_quat("Z","Y").to_matrix() @ Matrix.Rotation(radians(roll),3,"Z")
    projected = [basis.transposed() @ v.co for v in model.data.vertices]
    lo, hi = (Vector([fn(v[i] for v in projected) for i in range(3)]) for fn in (min,max))
    center = basis @ ((lo+hi)*.5)
    model.location = -center
    camera = obj(bpy.data.cameras.new("Pack portrait"), None, normal*5, basis.to_euler())
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(hi.x-lo.x, (hi.y-lo.y)*WIDTH/HEIGHT)*1.104
    scene.camera = camera
    for name, xyz, watts, width, height, color in (
        ("Key", (-2.3,2.8,2.2), 440, 2.7, 1.65, (1,.885,.76)),
        ("Cool edge", (1.7,1.5,-1.65), 580, 3.3,.53, (.68,.84,1)),
        ("Lower bounce", (.5,-2.2,1.3), 135, 2.8,1.3, (.87,.91,1)),
        ("Strip", (2.7,.55,2.15), 195, .55,2.2, (1,.95,.83)),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.shape = "RECTANGLE"
        data.energy, data.size, data.size_y, data.color = watts, width, height, color
        pos = basis @ Vector(xyz)
        obj(data, None, pos, (-pos).to_track_quat("-Z","Y").to_euler())
    if normal.x > 0:
        # A narrow card reflected across the two curved lens faces. Neither
        # portrait shows a powered beam, glow, or active equipment indicator.
        data = bpy.data.lights.new("Lens strip", "AREA")
        data.shape = "RECTANGLE"
        data.energy = 22 if model.name == "attachment_light" else 42
        data.size, data.size_y = .42, 2.5
        data.color = (.7,.91,1.)
        pos = Vector((normal.x,-normal.y,-normal.z))*3.4 + Vector((.85,.18,.47))
        obj(data, None, pos, (-pos).to_track_quat("-Z","Y").to_euler())
    scene.world = bpy.data.worlds.new("Neutral reflection")
    scene.world.color = (.26,.28,.31)


def render(key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    direction, roll, draw = VIEWS[key]
    mesh = Model()
    draw(mesh)
    # Scale the studio subject, not the game mesh. This also keeps the grain
    # and softbox sizes consistent across three very different silhouettes.
    length = max(max(v.co[i] for v in mesh.bm.verts) - min(v.co[i] for v in mesh.bm.verts)
                 for i in range(3))
    for v in mesh.bm.verts:
        v.co *= 1.6 / length
    model = mesh.to_object(key)
    for slot in model.material_slots:
        slot.material = _material(slot.material.name)
    _studio(scene, model, direction, roll)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = True
    scene.cycles.filter_width = 1.15
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 12
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    OUT.mkdir(exist_ok=True, parents=True)
    scene.render.filepath = str(OUT / (key + ".png"))
    if "FINISHED" not in bpy.ops.render.render(write_still=True):
        raise RuntimeError("Render failed: " + key)


if __name__ == "__main__":
    for item in VIEWS:
        render(item)

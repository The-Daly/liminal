"""Relight the infantry studies. py -3.13 -B scripts/model_armory_icons.py [suffix ...]"""
import ast
import re
import sys

from expedition_mesh import OUT as MODELS, ROOT, bpy
from armory_catalog import MAG_CONTACTS
from model_pack_studies import OUT, finish, obj
from mathutils import Matrix, Vector
import numpy as np


MOUNTED = {"nsv", "m2hb", "kpvt", "m240", "m242", "pkmt", "m60d"}
FIELD = {"service_pistol", "survey_rifle", "pipe_shotgun", "sawed_off"}
WIDTH, HEIGHT = 512, 360


def infantry():
    register = (ROOT / "docs/design/GUNS.md").read_text(encoding="utf-8")
    names = set(re.findall(r"`plat_([a-z0-9_]+)`", register)) - FIELD - MOUNTED
    if len(names) != 60:
        raise ValueError(f"Expected 60 infantry studies, got {len(names)}")
    return names


def finishes():
    # Read only the literal finish table; the UE module itself cannot run in bpy.
    tree = ast.parse((ROOT / "scripts/unreal_expedition_models.py").read_text(encoding="utf-8-sig"))
    return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and getattr(n.targets[0], "id", None) == "FINISHES")


def studio(scene, *, overhead=False):
    cam = obj(bpy.data.cameras.new("Inventory ortho"), None)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.56
    direction = Vector((-.4, -1, 1.45) if overhead else (-.055, -1, .109)).normalized()
    cam.location = direction * 6
    cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    for name, point, power, width, height, tint in (
            ("Key", (-1.8,-2.9,3.3), 360, 3., 1.65, (1.,.87,.72)),
            ("Slate fill", (1.8,-2.,.62), 115, 1.8, 1.3, (.71,.85,1.)),
            ("Top edge", (0,1.55,2.26), 340, 3., .55, (.8,.91,1.)),
            ("Bounce", (-.5,-1.4,-1.8), 54, 2.4, .42, (1.,.77,.52))):
        light = bpy.data.lights.new(name,"AREA")
        light.shape = "RECTANGLE"
        light.energy, light.size, light.size_y, light.color = power, width, height, tint
        lamp = obj(light, None, point)
        lamp.rotation_euler = (-Vector(point)).to_track_quat("-Z","Y").to_euler()
    scene.world = bpy.data.worlds.new("Reflector")
    scene.world.color = (.21,.235,.26)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 5
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 5
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    return cam.rotation_euler.to_matrix()


def frame(meshes, basis):
    # The export reflects Y. Turn the detailed side towards camera, nose left
    # like the Survey Rifle. Fit the projected vertices, not the empty box corners.
    turn = Matrix.Diagonal((-1., -1., 1., 1.))
    bounds = []
    for item in meshes:
        projection = basis.transposed().to_4x4() @ turn @ item.matrix_world
        vertices = np.empty((len(item.data.vertices), 3), dtype=np.float32)
        item.data.vertices.foreach_get("co", vertices.ravel())
        screen = vertices @ np.array(projection.to_3x3()).T + np.array(projection.translation)
        bounds.extend((screen.min(axis=0), screen.max(axis=0)))
    low, high = np.min(bounds, axis=0), np.max(bounds, axis=0)
    width, height, _ = high - low
    # Leave two more pixels for the outline's reconstruction filter.
    scale = min(476/width, 328/height) * 2.56/WIDTH
    center = basis @ Vector((low+high)/2)
    transform = Matrix.Scale(float(scale),4) @ Matrix.Translation(-center) @ turn
    for item in meshes:
        item.matrix_world = transform @ item.matrix_world
    return tuple(round(float(v)*100, 3) for v in (low[0], high[0], low[1], high[1]))


def verify(path):
    image = bpy.data.images.load(str(path), check_existing=False)
    try:
        if tuple(image.size) != (WIDTH,HEIGHT) or image.channels != 4:
            raise ValueError(f"{path.name}: expected RGBA {WIDTH}x{HEIGHT}")
        pixels = np.empty((HEIGHT,WIDTH,4),dtype=np.float32)
        image.pixels.foreach_get(pixels.ravel())
        y,x = np.nonzero(pixels[:,:,3] > 0)
        if not x.size or x.min() < 16 or x.max() >= WIDTH-16 or y.min() < 10 or y.max() >= HEIGHT-10:
            raise ValueError(f"{path.name}: blank or clipped")
        return f"{x.max()-x.min()+1} x {y.max()-y.min()+1}"
    finally:
        bpy.data.images.remove(image)


def render(name, source, palette, *, layer=False, inventory_key=None):
    if name == "nl545":
        palette = {**palette, "khaki": ((.30,.207,.121),.46,.28),
                   "rust": ((.42,.102,.024),.59,0.)}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source), use_anim=False, use_image_search=False)
    if name in MAG_CONTACTS:
        magazine = source.with_name(source.stem+"_Mag.fbx")
        bpy.ops.import_scene.fbx(filepath=str(magazine), use_anim=False, use_image_search=False)
    scene = bpy.context.scene
    meshes = [o for o in scene.objects if o.type == "MESH"]
    if not meshes:
        raise ValueError(f"No mesh: {source}")
    materials = {}
    for item in meshes:
        for slot in item.material_slots:
            key = slot.material.name.partition(".")[0].removeprefix("M_Field_")
            if key not in materials:
                rgb, rough, metal = palette[key]
                materials[key] = finish("Worn "+key, rgb, metal, rough, 215 if metal else 125)
            slot.material = materials[key]
    bounds = frame(meshes, studio(scene, overhead=name in ("LooseShells", "LooseRifleRounds")))
    if layer:
        print("Projected centimetres", name, bounds)
    stem = inventory_key or ("mounted_" if layer else "weapon_ld_")+name
    path = OUT / (stem+".png")
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("PACK", path.name, verify(path), flush=True)


def render_shotgun(key):
    from armory_models import MESHES
    name, = MESHES[key]
    source = ROOT / "Saved" / "FieldGuns" / ("SM_LD_"+name+".fbx")
    palette = finishes()
    stain = (.175,.074,.032) if name == "PipeShotgun" else (.244,.081,.022)
    palette["rust"] = (stain, .4, 0.)
    render(name, source, palette, inventory_key=key)


def measure_layers():
    """Record the studio crop, including asymmetrical stocks and magazines."""
    from armory_models import MESHES, PARTS
    import json
    bounds = {}
    for key, names in {**MESHES, **{k:(v,) for k,v in PARTS.items()}}.items():
        if key == "weapon_service_pistol":
            continue
        if names[0] in ("PipeShotgun", "SawedOff"):
            names = (names[0]+"Body", names[0]+"Forearm")
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for name in names:
            source = MODELS / ("SM_LD_"+name+".fbx")
            bpy.ops.import_scene.fbx(filepath=str(source), use_anim=False, use_image_search=False)
        scene = bpy.context.scene
        meshes = [item for item in scene.objects if item.type == "MESH"]
        bounds[key] = frame(meshes, studio(scene))
    target = ROOT / "scripts" / "pack_projections.json"
    target.write_text(json.dumps(bounds, sort_keys=True).replace(', "', ',\n "')+"\n", encoding="ascii")


def main(args):
    if args == ["--service-pistol"]:
        OUT.mkdir(exist_ok=True, parents=True)
        return render("ServicePistol", MODELS / "SM_LD_ServicePistol.fbx", finishes(),
                      inventory_key="weapon_service_pistol")
    if args == ["--measure"]:
        return measure_layers()
    if args == ["--mounted"]:
        from armory_models import PARTS
        OUT.mkdir(exist_ok=True, parents=True)
        palette = finishes()
        for key, mesh in PARTS.items():
            render(key, MODELS / ("SM_LD_"+mesh+".fbx"), palette, layer=True)
        return
    names = infantry()
    pending = set(args) if args else names
    if pending - names:
        raise ValueError(f"Not infantry: {sorted(pending - names)}")
    palette = finishes()
    OUT.mkdir(exist_ok=True, parents=True)
    for name in sorted(pending):
        render(name, MODELS / ("SM_LD_Study_"+name+".fbx"), palette)


if __name__ == "__main__":
    main(sys.argv[1:])

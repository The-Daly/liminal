"""Import Blender-authored traces without resaving the expedition map."""
import unreal as u

import model_office_imprint as imprint
import model_office_overlap as overlap
import model_office_spill as spill
from office_traces import TRACES
from unreal_expedition_models import ASSETS, FINISHES, FOLDER, finish, import_mesh


def prepare():
    # Reuse the world-space 244 cm projection on both locker poses.
    materials = {
        "wallpaper": ASSETS.load_asset("/Game/Expedition/Surfaces/M_Halls_wallpaper"),
        "skirting": ASSETS.load_asset("/Game/Expedition/M_Station_skirting"),
    }
    for module in (imprint, spill, overlap):
        for key, (r, g, b, rough, metal) in module.FINISHES.items():
            if key in FINISHES:
                raise ValueError("Duplicate trace finish: " + key)
            FINISHES[key] = ((r, g, b), rough, metal)
            materials[key] = finish(key)

    names = {"Imprint"}
    for site in TRACES.values():
        names.update((site.stocked, site.remnant))
    for name in sorted(names):
        mesh, slots = import_mesh("SM_LD_" + name)
        for i, key in enumerate(slots):
            # FBX reimport retains unreferenced slots from the old broken slab.
            if key in ("ov_cast", "ov_break"):
                key = "wallpaper"
            material = materials.get(key) or ASSETS.load_asset(f"{FOLDER}/M_Field_{key}")
            if not material:
                raise RuntimeError(f"Missing {name} finish: {key}")
            mesh.set_material(i, material)
        if not slots or not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError("Could not save " + name)
    u.log(f"LD: TRACES READY: {len(names)} meshes, {len(materials)} finishes including wall and trim")


if __name__ == "__main__":
    prepare()

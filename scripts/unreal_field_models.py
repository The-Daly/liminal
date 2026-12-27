"""Import the original field optics and both shotguns without rebuilding the map."""
import unreal as u

from unreal_expedition_models import ASSETS, FOLDER, import_mesh
from unreal_field_shotguns import FIELD_GUNS, prepare


def import_optics():
    for name in ("SM_LD_FieldReflex", "SM_LD_FieldScope"):
        mesh, slots = import_mesh(name, source_name=str((FIELD_GUNS / name).resolve()))
        for i, key in enumerate(slots):
            material = ASSETS.load_asset(f"{FOLDER}/M_Field_{key}")
            if not material:
                raise RuntimeError("Missing sight finish: " + key)
            mesh.set_material(i, material)
        if not slots or not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError("Failed to save " + name)


if __name__ == "__main__":
    import_optics()
    prepare()
    u.log("LD: FIELD MODELS READY")

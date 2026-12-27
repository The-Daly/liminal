"""Re-fit the three existing crew rigs and nine fitting-room hair meshes only."""
import unreal as u

from unreal_expedition_cast import CREW, skeletal
from unreal_expedition_models import ASSETS, FOLDER, SOURCE, import_mesh
from expedition_scene import PRESETS


def prepare():
    from unreal_operator_assets import surface
    surface("M_LD_Fibre")
    args = u.SystemLibrary.get_command_line()
    folder = SOURCE / "Tailored" if "-LDTailored" in args else SOURCE
    for role in PRESETS:
        if "-LDHairOnly" not in args:
            skeletal(role, refit=True, source=folder)
            u.log("LD: OPERATOR refit " + role)
        for style in (1, 2, 3):
            name = f"SM_LD_Hair{role}{style}"
            mesh, slots = import_mesh(name, source_name=f"SM_LD_Portrait{role}{style}")
            if "fabric" not in slots or set(slots) - {"fabric", "rubber"}:
                raise RuntimeError(f"{name}: unexpected hair slots {slots}")
            for i, slot in enumerate(slots):
                mat = ASSETS.load_asset(CREW + "/M_LD_Fibre" if slot == "fabric"
                                        else FOLDER + "/M_Field_rubber")
                if not mat:
                    raise RuntimeError("No finish for " + slot)
                mesh.set_material(i, mat)
            if not ASSETS.save_loaded_asset(mesh, False):
                raise RuntimeError("Saving " + name)
            u.log(f"LD: OPERATOR {name} slots {slots}")
    u.log("LD: OPERATOR REFIT READY")


if __name__ == "__main__":
    prepare()

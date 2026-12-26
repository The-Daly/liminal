"""Import optional Service Halls actors using the existing field materials."""
import unreal as u

from field_sites import DENS
from unreal_expedition_models import ASSETS, FOLDER, import_mesh


def prepare():
    for name in (*DENS, "RationStand", "RationCase", "TagWater", "TagSecurity", "TagGeneral", "TagTrade"):
        mesh, slots = import_mesh("SM_LD_" + name)
        if not slots:
            raise RuntimeError("No material slots: " + name)
        for index, key in enumerate(slots):
            mat = ASSETS.load_asset(FOLDER + "/M_Field_" + key)
            if not mat:
                raise RuntimeError(name + ": missing field finish " + key)
            mesh.set_material(index, mat)
        if not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError("Cannot save " + name)
    u.log("LD: FIELD ASSETS READY")


if __name__ == "__main__":
    prepare()

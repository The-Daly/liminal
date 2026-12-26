"""Import Service Halls actors after building their surface library."""
import unreal as u

from field_sites import DENS
from unreal_expedition_models import ASSETS, FOLDER, import_mesh
from unreal_entity_surfaces import FOLDER as ENTITIES, finish


def prepare():
    names = (*DENS, "Flicker")
    if "-LDEntitiesOnly" not in u.SystemLibrary.get_command_line():
        names += ("RationStand", "RationCase", "TagWater", "TagSecurity", "TagGeneral", "TagTrade")
    for name in names:
        dest = ENTITIES if name in DENS or name == "Flicker" else FOLDER
        mesh, slots = import_mesh("SM_LD_" + name, dest)
        if not slots:
            raise RuntimeError("No material slots: " + name)
        for index, key in enumerate(slots):
            mat = finish(name, key)
            if not mat:
                raise RuntimeError(name + ": missing field finish " + key)
            mesh.set_material(index, mat)
        if not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError("Cannot save " + name)
    u.log("LD: FIELD ASSETS READY")


if __name__ == "__main__":
    prepare()

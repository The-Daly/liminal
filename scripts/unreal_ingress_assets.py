"""Import the sealed cabinets, wall intrusions and alternative search meshes."""
import unreal as u

from ingress_sites import SCENES
from locker_phases import PHASES
from loot_arrangements import FINDS
from unreal_expedition_models import ASSETS, FOLDER, import_mesh


def prepare():
    names = [s.name for s in SCENES]
    for family, entries in (("Find", FINDS), ("Phase", PHASES)):
        names.extend(f"{family}{i:02d}" for i in range(1, len(entries)+1))
    save_meshes(names)


def save_meshes(names, materials=None):
    for name in names:
        mesh, slots = import_mesh("SM_LD_"+name)
        for i, key in enumerate(slots):
            material = (materials or {}).get(key) or ASSETS.load_asset(f"{FOLDER}/M_Field_{key}")
            if not material:
                raise RuntimeError(f"{name}: missing material {key}")
            mesh.set_material(i, material)
        if not slots or not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError("Could not save " + name)
    u.log(f"LD: INGRESS READY {len(names)} meshes")


if __name__ == "__main__":
    prepare()

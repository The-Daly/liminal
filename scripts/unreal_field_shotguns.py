"""UE 5.7 Python commandlet: import only the two field props, never a map."""

import unreal as u

from unreal_expedition_models import ASSETS, FOLDER, SOURCE, import_mesh


FIELD_GUNS = SOURCE.parent / "FieldGuns"
MODELS = {
    "SM_LD_PipeShotgun": {"FieldLight": 0., "Reflex": 0., "Muzzle": 53.9},
    "SM_LD_SawedOff": {"FieldLight": 0., "Muzzle": 32.7},
}
FINISHES = ("black", "brass", "canvas", "gunmetal", "khaki", "leather",
            "rubber", "rust", "steel")


def prepare():
    """Reimport at the existing +X overlay pivot. Return asset paths."""
    for name in MODELS:
        path = FIELD_GUNS / (name + ".fbx")
        if not path.is_file():
            raise FileNotFoundError(f"{path}: run scripts/model_field_shotguns.py first")
    materials = {}
    for key in FINISHES:
        path = f"{FOLDER}/M_Field_{key}"
        materials[key] = ASSETS.load_asset(path)
        if not materials[key]:
            raise RuntimeError("Missing field finish: " + path)

    imported = []
    for name, sockets in MODELS.items():
        # The shared importer accepts an absolute stem and appends .fbx.
        mesh, slots = import_mesh(name, source_name=str((FIELD_GUNS / name).resolve()))
        if set(slots) != set(materials) or len(slots) != len(materials):
            raise RuntimeError(f"{name}: unexpected FBX finishes {slots}")
        for i, key in enumerate(slots):
            mesh.set_material(i, materials[key])

        # Overlay art already contains the offset from the shared pivot.
        # Normalize FBX empty transforms explicitly, in Unreal centimetres.
        for key, x in sockets.items():
            socket = mesh.find_socket(key)
            if not socket:
                raise RuntimeError(f"{name}: missing SOCKET_{key} in imported mesh")
            socket.set_editor_properties(dict(relative_location=u.Vector(x, 0, 0),
                                              relative_rotation=u.Rotator(),
                                              relative_scale=u.Vector(1, 1, 1)))
        if not ASSETS.save_loaded_asset(mesh, only_if_is_dirty=False):
            raise RuntimeError("Failed to save " + name)
        imported.append(FOLDER + "/" + name)
        u.log(f"LD: {name} / sockets {list(sockets)} / {len(slots)} field finishes")
    u.log("LD: FIELD SHOTGUNS READY")
    return imported


if __name__ == "__main__":
    prepare()

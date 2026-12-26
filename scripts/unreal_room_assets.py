"""Import the personal room's static meshes and one-shot party voices in UE."""
import unreal as u

from unreal_expedition_media import SAVED, imported
from unreal_expedition_models import ASSETS, FOLDER, import_mesh


PROPS = (
    "Storage1", "Storage2", "Storage3", "Storage4",
    "Cooker1", "Cooker2", "Cooker3", "Cooker4",
    "Frame0", "Frame1", "Frame2", "Frame3",
    "Fairy", "Lamp", "Sweater", "Hat", "Coat", "Curio", "PaintTag", "Pry", "WornHat",
)


def prepare():
    for name in PROPS:
        mesh, slots = import_mesh("SM_LD_" + name)
        for index, key in enumerate(slots):
            material = ASSETS.load_asset(FOLDER + "/M_Field_" + key)
            if not material:
                raise RuntimeError(f"Missing {name} finish: {key}")
            mesh.set_material(index, material)
        if not slots or not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError(f"Could not save room mesh: {name}")

    for voice in range(3):
        for line in range(3):
            path = SAVED / "PartyVoices" / f"VO{voice}_{line}.wav"
            clip = imported("Voices", path)
            if not isinstance(clip, u.SoundWave):
                raise RuntimeError(f"Invalid room voice: {path}")
            clip.set_editor_property("looping", False)
            if not ASSETS.save_loaded_asset(clip, False):
                raise RuntimeError(f"Could not save room voice: {path}")


if __name__ == "__main__":
    prepare()
    u.log("LD: ROOM ASSETS READY")

"""Import just the three attachment portraits in a rendered UE editor session."""

import struct

import unreal as u

from unreal_expedition_media import ASSETS, ROOT, SAVED, TOOLS


KEYS = ("attachment_reflex", "attachment_scope", "attachment_light")
DESTINATION = ROOT + "/PackIcons"


def prepare(keys=KEYS):
    """Import or refresh the named UI textures. Return their game asset paths."""
    if "-run=pythonscript" in u.SystemLibrary.get_command_line().lower():
        raise RuntimeError("Texture reimport requires -ExecutePythonScript, not a commandlet")
    sources = [SAVED / "AttachmentIcons" / (key + ".png") for key in keys]
    # Check the complete set before touching any existing assets. Texture size
    # reported by Interchange can be zero until the next editor render frame.
    for source in sources:
        with source.open("rb") as stream:
            header = stream.read(26)
        if (header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" or
                header[16:] != struct.pack(">IIBB", 256, 180, 8, 6)):
            raise ValueError(f"Expected a 256x180 RGBA8 PNG: {source}")

    paths = []
    for source in sources:
        task = u.AssetImportTask()
        task.set_editor_properties(dict(filename=str(source), destination_path=DESTINATION,
                                        destination_name=source.stem, automated=True,
                                        replace_existing=True, save=True))
        TOOLS.import_asset_tasks([task])
        path = DESTINATION + "/" + source.stem
        texture = ASSETS.load_asset(path)
        if not task.get_editor_property("imported_object_paths") or not isinstance(texture, u.Texture2D):
            raise RuntimeError(f"Texture import failed: {source}")
        texture.set_editor_properties(dict(srgb=True, never_stream=True,
                                           compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON))
        if not ASSETS.save_loaded_asset(texture, False):
            raise RuntimeError("Could not save " + path)
        paths.append(path)
        u.log("LD: IMPORTED " + path)
    u.log("LD: ATTACHMENT ICONS READY")
    return paths


if __name__ == "__main__":
    selected = ["attachment_"+part.lower() for part in ("Scope","Reflex","Light")
                if f"-LD{part}Only" in u.SystemLibrary.get_command_line()]
    prepare(selected or KEYS)

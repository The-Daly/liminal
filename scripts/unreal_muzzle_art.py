"""Run in a rendered UE editor with Execute Python Script, not a commandlet.

Imports or refreshes only the Hush and Drift static meshes and pack portraits.
"""
import struct

import unreal as u

from unreal_expedition_media import ASSETS, ROOT, SAVED, TOOLS
from unreal_expedition_models import FOLDER, SOURCE, import_field_mesh


ART = (("SM_LD_Hush", "attachment_hush"), ("SM_LD_Drift", "attachment_drift"))
ICONS = ROOT + "/PackIcons"


def _preflight():
    png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + struct.pack(">IIBB", 256, 180, 8, 6)
    for name, key in ART:
        fbx = SOURCE / (name + ".fbx")
        data = fbx.read_bytes()
        if not data.startswith(b"Kaydara FBX Binary") or name.encode() not in data:
            raise ValueError("Expected named Blender FBX: " + str(fbx))
        icon = SAVED / "AttachmentIcons" / (key + ".png")
        with icon.open("rb") as source:
            if source.read(len(png)) != png:
                raise ValueError("Expected 256x180 RGBA8 portrait: " + str(icon))


def _portrait(key):
    source = SAVED / "AttachmentIcons" / (key + ".png")
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(source), destination_path=ICONS,
                                    destination_name=key, automated=True,
                                    replace_existing=True, save=True))
    TOOLS.import_asset_tasks([task])
    path = ICONS + "/" + key
    texture = ASSETS.load_asset(path)
    if not task.get_editor_property("imported_object_paths") or not isinstance(texture, u.Texture2D):
        raise RuntimeError("Texture import failed: " + str(source))
    texture.set_editor_properties(dict(srgb=True, never_stream=True,
                                       compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON))
    if not ASSETS.save_loaded_asset(texture, False):
        raise RuntimeError("Could not save " + path)
    u.log("LD: IMPORTED " + path)
    return path


def prepare():
    """Return the four imported game asset paths. No map or gameplay changes."""
    if "-run=pythonscript" in u.SystemLibrary.get_command_line().lower():
        raise RuntimeError("Use a rendered editor session for texture reimport")
    _preflight()
    from unreal_armory_finishes import apply
    from unreal_pack_studies import import_studies
    paths = []
    for name, key in ART:
        apply(import_field_mesh(name, name))
        paths.append(FOLDER + "/" + name)
        paths.append(_portrait(key))
        if "-LDRefreshMountedIcon" in u.SystemLibrary.get_command_line():
            import_studies("mounted_"+key+".png")
    u.log("LD: MUZZLE ART READY")
    return paths


if __name__ == "__main__":
    prepare()

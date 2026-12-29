"""Import only original Blender field studies. Existing items without renders stay intact."""
import struct

import unreal as u

from item_registry import load_registry
from starter_packs import ISSUE
from unreal_expedition_media import ASSETS, ROOT, SAVED, TOOLS


def import_studies(pattern="*.png", skin=False):
    # Reimport emits Content Browser events requiring a live Slate application.
    if "-run=pythonscript" in u.SystemLibrary.get_command_line().lower():
        raise RuntimeError("Use rendered -ExecutePythonScript, not a commandlet")
    folder = ROOT + "/PackIcons"
    names = set(load_registry().items) | {bag.role for bag in ISSUE.values()}
    from armory_models import PARTS
    names.update("mounted_"+part for part in PARTS)
    paths = sorted((SAVED / ("KitSkin" if skin else "PackStudies")).glob(pattern))
    if not paths:
        raise FileNotFoundError("Render the Blender studies before importing")
    for source in paths:
        # Interchange may report zero texture size until the next render frame.
        with source.open("rb") as file:
            header = file.read(24)
        if not skin and (header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", header[16:24]) != (512, 360)):
            raise RuntimeError(f"Expected 512x360 PNG: {source.name}")
        if skin:
            if source.stem not in {"KitSleeve", "KitPocket", "KitTray", "KitStub", "KitRecord", "KitLining"}:
                raise ValueError(source.name)
        elif source.stem not in names:
            raise ValueError(f"Unmapped item: {source.name}")
        task = u.AssetImportTask()
        task.set_editor_properties(dict(filename=str(source), destination_path=folder,
                                        automated=True, replace_existing=True, save=True))
        TOOLS.import_asset_tasks([task])
        texture = ASSETS.load_asset(folder + "/" + source.stem)
        if not task.get_editor_property("imported_object_paths") or not texture:
            raise RuntimeError(f"Import failed: {source}")
        texture.set_editor_properties(dict(srgb=True, compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON))
        if not ASSETS.save_loaded_asset(texture, False):
            raise RuntimeError(f"Could not save texture: {source.name}")
        u.log("LD: IMPORTED STUDY " + source.stem)
    category = "KIT SURFACES" if skin else "BLENDER STUDIES"
    u.log(f"LD: IMPORTED {len(paths)} {category}")


if __name__ == "__main__":
    selection = next((arg.split("=", 1)[1] for arg in u.SystemLibrary.get_command_line().split()
                      if arg.startswith("-LDStudies=")), None)
    if "-LDPistolIcon" in u.SystemLibrary.get_command_line():
        import_studies("weapon_service_pistol.png")
    elif "-LDShotgunIcons" in u.SystemLibrary.get_command_line():
        for name in ("weapon_pipe_shotgun", "weapon_sawed_off"):
            import_studies(name+".png")
    elif "-LDKitLining" in u.SystemLibrary.get_command_line():
        import_studies("KitLining.png", skin=True)
    elif "-LDKitSkin" in u.SystemLibrary.get_command_line():
        import_studies("Kit*.png", skin=True)
    elif "-LDMountedIcons" in u.SystemLibrary.get_command_line():
        import_studies("mounted_attachment_*.png")
    elif selection is None:
        import_studies()
    else:
        from armory_catalog import selected_studies
        for key in selected_studies(selection):
            import_studies("weapon_ld_"+key+".png")

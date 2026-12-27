"""Second pass: import/refresh all 25 UI portraits via -ExecutePythonScript."""
import unreal as u

from unreal_expedition_media import ASSETS, ROOT, TOOLS
from unreal_roster_cards import card_png, sources


DESTINATION = ROOT + "/Roster"


def prepare():
    if "-run=pythonscript" in u.SystemLibrary.get_command_line().lower():
        raise RuntimeError("Use a rendered editor with -ExecutePythonScript, not a commandlet")
    paths = sources()
    # Validate every input before replacing any existing card assets.
    seen = set()
    for path in paths:
        try:
            data = card_png(path.read_bytes())
        except Exception as exc:
            raise RuntimeError(f"Invalid roster capture: {path}") from exc
        if data in seen:
            raise ValueError(f"Duplicate roster portrait: {path}")
        seen.add(data)

    assets = []
    for path in paths:
        task = u.AssetImportTask()
        task.set_editor_properties(dict(filename=str(path), destination_path=DESTINATION,
                                        destination_name=path.stem, automated=True,
                                        replace_existing=True, save=True))
        TOOLS.import_asset_tasks([task])
        ref = DESTINATION + "/" + path.stem
        texture = ASSETS.load_asset(ref)
        if not task.get_editor_property("imported_object_paths") or not isinstance(texture, u.Texture2D):
            raise RuntimeError("Could not import " + ref)
        texture.set_editor_properties(dict(srgb=True, never_stream=True,
                                           lod_group=u.TextureGroup.TEXTUREGROUP_UI,
                                           compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON))
        if not ASSETS.save_loaded_asset(texture, False):
            raise RuntimeError("Could not save " + ref)
        assets.append(ref)
        u.log("LD: IMPORTED " + ref)
    u.log("LD: ROSTER IMPORT READY")
    return assets


if __name__ == "__main__":
    prepare()

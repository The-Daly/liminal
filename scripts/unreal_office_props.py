"""Import the office, station furniture and field-kit illustrations in the rendered editor."""
import unreal as u

from expedition_sets import SETS
from unreal_expedition_media import ROOT, SAVED, FINISH, imported
from unreal_expedition_models import ASSETS, FOLDER, finish, import_mesh
from unreal_expedition_build import material

SURFACES = {
    ("Crate", "khaki"): "ply", ("Locker", "neutral_trim"): "enamel",
    ("SupplyBox", "bntg_trim"): "case", ("FileCabinet", "neutral"): "enamel",
}
PROPS = ("Locker", "Crate", "SupplyBox", "FileCabinet", "OfficeDesk",
         "OfficeSecretary", "OfficeDrafting", "OfficeTyping",
         "Chairs", "BlindDoor", "InsetHouse", "HomeTape", "WallTape",
         "ChairKnot", "Sofa", "ZoneReader", "Atrium", "AtriumFloor",
         "DisplayCarbine", "SurveyMagazine", "Reflex", "Scope", "FieldLight")


def prepare(sets=False):
    court = "-LDCourt" in u.SystemLibrary.get_command_line()
    if not sets and not court and "-LD" not in u.SystemLibrary.get_command_line():
        finish("hazard")
    furniture = ("MedicalLocker","Cinema","Archive","Switchboard","Cot","Cart","ServiceDoor", *SETS.values())
    names = furniture if sets else PROPS
    if court:
        names = ("InsetHouse",)
    if "-LDThresholdExtension" in u.SystemLibrary.get_command_line():
        names = ("InsetHouse", "ChairKnot", "Sofa", "ZoneReader", "Atrium", "AtriumFloor")
    if "-LDDisplayOnly" in u.SystemLibrary.get_command_line():
        names = ("DisplayCarbine","SurveyMagazine","Reflex","Scope","FieldLight")
    if "-LDMagazineOnly" in u.SystemLibrary.get_command_line():
        names = ("DisplayCarbine", "SurveyMagazine")
    if "-LDTouchups" in u.SystemLibrary.get_command_line():
        names = ("Quarters","ReadingRoom","Cart","Cot","ServiceDoor")
    if "-LDCotOnly" in u.SystemLibrary.get_command_line():
        names = ("Cot",)
    for name in names:
        mesh, slots = import_mesh("SM_LD_" + name)
        for i, key in enumerate(slots):
            surface = SURFACES.get((name, key))
            if key.startswith("hotel_"):
                mat = material(key)
            elif name in SETS.values() and key in FINISH:
                mat = ASSETS.load_asset(ROOT + "/Surfaces/M_Halls_" + key)
            elif name in SETS.values() and key not in ("steel","black","gunmetal"):
                mat = ASSETS.load_asset(ROOT + "/M_Station_" + key)
            elif name.endswith("Tape") and key == "patch":
                mat = ASSETS.load_asset(FOLDER + "/M_Field_hazard")
            elif surface:
                mat = ASSETS.load_asset(ROOT + "/Surfaces/M_Halls_" + surface)
            else:
                mat = ASSETS.load_asset(FOLDER + "/M_Field_" + key)
            if not mat:
                raise RuntimeError(f"Missing {name} finish: {key}")
            if name == "ServiceDoor":
                usage = u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES
                if not u.MaterialEditingLibrary.has_material_usage(mat,usage):
                    u.MaterialEditingLibrary.set_material_usage(mat,usage)
                    if not ASSETS.save_loaded_asset(mat,False):
                        raise RuntimeError(key)
            mesh.set_material(i, mat)
        if not slots or not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError(name)


def icons():
    from item_registry import load_registry
    from starter_packs import ISSUE
    for name in [*load_registry().items, *(pack.role for pack in ISSUE.values())]:
        tex = imported("PackIcons", SAVED / "PackIcons" / (name + ".png"))
        tex.set_editor_properties(dict(srgb=True, compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON))
        if not ASSETS.save_loaded_asset(tex, False):
            raise RuntimeError(name)


if __name__ == "__main__":
    if "-LDMagazineOnly" in u.SystemLibrary.get_command_line():
        from unreal_pack_studies import import_studies
        prepare()
        import_studies("weapon_survey_rifle.png")
    elif "-LDIconsOnly" in u.SystemLibrary.get_command_line():
        icons()
    else:
        prepare("-LDSetsOnly" in u.SystemLibrary.get_command_line())
    u.log("LD: OFFICE ASSETS READY")

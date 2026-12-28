"""Import the sealed Blender studies into the field prop library, without rebuilding a map."""
import unreal as u
from armory_catalog import selected_studies
from unreal_expedition_models import ASSETS, FOLDER, SOURCE, import_field_mesh

if __name__ == "__main__":
    command = u.SystemLibrary.get_command_line()
    selection = next((part.split("=",1)[1] for part in command.split() if part.startswith("-LDStudies=")), None)
    keys = selected_studies(selection)
    polish = "-LDArmoryFinishes" in command or "-LDBindFinishes" in command
    if polish:
        import unreal_armory_finishes as finishes
        if "-LDArmoryFinishes" in command:
            finishes.build()
    if "-LDArmoryIcons" in u.SystemLibrary.get_command_line():
        from unreal_pack_studies import import_studies
        import_studies("weapon_ld_*.png")
    for key in keys:
        name = "SM_LD_Study_"+key
        if not (SOURCE / (name+".fbx")).exists():
            raise FileNotFoundError(name)
        if ASSETS.does_asset_exist(FOLDER+"/"+name) and "-LDReplaceStudies" not in u.SystemLibrary.get_command_line():
            mesh = ASSETS.load_asset(FOLDER+"/"+name)
        else:
            mesh = import_field_mesh(name, "ARMORY")
        if polish:
            finishes.apply(mesh)
            u.log("LD: POLISHED " + name)
        half = mesh.get_bounds().box_extent
        if not (20 < half.x < 200 and 1 < half.y < 60 and 3 < half.z < 90):
            raise ValueError(f"Unexpected game scale {name}: {half}")
    u.log(f"LD: ARMORY IMPORT COMPLETE {len(keys)}")

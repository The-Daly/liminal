"""Import the original field optics and both shotguns without rebuilding the map."""
import unreal as u

from unreal_expedition_models import ASSETS, FOLDER, import_mesh, import_field_mesh
from unreal_field_shotguns import FIELD_GUNS, prepare


def import_optics(names=("SM_LD_FieldReflex", "SM_LD_FieldScope")):
    for name in names:
        mesh, slots = import_mesh(name, source_name=str((FIELD_GUNS / name).resolve()))
        for i, key in enumerate(slots):
            material = ASSETS.load_asset(f"{FOLDER}/M_Field_{key}")
            if not material:
                raise RuntimeError("Missing sight finish: " + key)
            mesh.set_material(i, material)
        if not slots or not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError("Failed to save " + name)


if __name__ == "__main__":
    selected = [optic for optic in ("Scope","Reflex")
                if f"-LD{optic}Only" in u.SystemLibrary.get_command_line()]
    light = "-LDLightOnly" in u.SystemLibrary.get_command_line()
    shell = "-LDReloadShellOnly" in u.SystemLibrary.get_command_line()
    round_only = "-LDReloadRoundOnly" in u.SystemLibrary.get_command_line()
    loose = "-LDLooseAmmoOnly" in u.SystemLibrary.get_command_line()
    boxes = "-LDAmmoBoxesOnly" in u.SystemLibrary.get_command_line()
    if boxes:
        for name in ("AmmoCarton", "AmmoCase"):
            import_field_mesh("SM_LD_Loose"+name, "AMMO BOX")
    if loose:
        from unreal_pack_studies import import_studies
        import_field_mesh("SM_LD_LoosePistolRounds", "LOOSE AMMO")
        for name, key in (("LooseRifleRounds","ammo_rifle_crude"), ("LooseShells","ammo_shell_crude")):
            import_field_mesh("SM_LD_"+name, "LOOSE AMMO")
            import_studies(key+".png")
    if round_only:
        import_field_mesh("SM_LD_ReloadRound", "RELOAD ROUND")
    if shell:
        import_field_mesh("SM_LD_ReloadShell","RELOAD SHELL")
    if light:
        import_field_mesh("SM_LD_FieldLight","LIGHT")
    if selected:
        for optic in selected:
            import_optics(("SM_LD_Field"+optic,))
            import_field_mesh("SM_LD_"+optic,optic.upper())
    elif not any((light, shell, round_only, loose, boxes)):
        import_optics()
        prepare()
    u.log("LD: FIELD MODELS READY")

"""Import the office radiator and/or hub water cooler without opening a map."""
from pathlib import Path
import sys

import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / "scripts"))
from radiator_sites import MODEL
from unreal_expedition_models import ASSETS, FINISHES, FOLDER, finish, import_field_mesh


def prepare():
    return import_field_mesh("SM_LD_" + MODEL, "OFFICE RADIATOR")


def prepare_cooler():
    key = "refill_blue"
    if not ASSETS.does_asset_exist(FOLDER+"/M_Field_"+key):
        # Borrow the field finish recipe only for this new, frosted blue PET.
        if key in FINISHES:
            finish(key)
        else:
            FINISHES[key] = ((.042,.182,.344),.31,0)
            try:
                finish(key)
            finally:
                del FINISHES[key]
    return import_field_mesh("SM_LD_RefillCooler", "REFILL COOLER", (key,))


if __name__ == "__main__":
    args = u.SystemLibrary.get_command_line()
    if "-LDRefillOnly" not in args:
        prepare()
    if "-LDRadiatorOnly" not in args:
        prepare_cooler()

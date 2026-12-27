"""UE 5.7 Python commandlet: import the four Blender station meshes only."""
from pathlib import Path
import sys

import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / "scripts"))
from faction_hub import BAYS, DIVIDER
from unreal_expedition_models import import_field_mesh


def prepare():
    for name in (DIVIDER, *(bay.model for bay in BAYS.values())):
        mesh = import_field_mesh("SM_LD_" + name, "HUB")
        bounds = mesh.get_bounds()
        if abs(bounds.origin.z - bounds.box_extent.z) > .5:
            raise ValueError(f"{name}: floor pivot required, got {bounds}")
        if name != DIVIDER and (bounds.box_extent.x > 180 or bounds.box_extent.y > 56
                                or bounds.box_extent.z > 187.5):
            raise ValueError(f"{name}: workbay overflow: {bounds}")


if __name__ == "__main__":
    prepare()

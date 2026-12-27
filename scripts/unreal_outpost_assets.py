"""Rebuild the stained carpet film and import the outpost, crash and loose items."""
import unreal as u

from unreal_expedition_models import ASSETS, FOLDER
from unreal_ingress_assets import save_meshes
from unreal_threshold_weave import weave


def prepare():
    maps = {key: ASSETS.load_asset(f"/Game/Expedition/Surfaces/ld_weave_{key}_1k")
            for key in ("diff", "mask", "nor_dx", "wear")}
    dried = weave(maps, FOLDER, "M_Field_oldblood", pigment=(.33, .022, .028))
    save_meshes(("CrashClosed", "CrashOpen", "Outpost", "OutpostTrail", "LooseBattery",
                 "LooseFlask", "LooseRounds", "LooseParcel"), {"oldblood": dried})
    u.log("LD: OUTPOST READY")


if __name__ == "__main__":
    prepare()

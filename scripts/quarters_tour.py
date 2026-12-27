"""An opt-in, isolated M.E.G. walkthrough. Never touch the normal character slot."""
import json
from tempfile import mkdtemp
from pathlib import Path

from expedition_run import ExpeditionRun
from room_catalog import CATALOG
from room_model import COOKER, STORAGE


def furnishings():
    return {CATALOG[key].kind: key for key in (
        "bedding_bunker_wool_blanket", "lamp_archive_reading_lamp",
        "lights_amber_teardrop_lights", "print_reservoir_at_dusk", "curio_copper_kettle",
    )}


def preview_profile(saved):
    path = Path(mkdtemp(prefix="QuartersTour-", dir=saved)) / "meg.json"
    ExpeditionRun(path)
    profile = json.loads(path.read_text(encoding="utf-8"))
    profile["home"].update(loft=True, storage_tier=len(STORAGE)-1, cooker_tier=len(COOKER)-1,
                           equipped=furnishings(), owned=sorted(CATALOG))
    path.write_text(json.dumps(profile), encoding="utf-8")
    return path

"""Shared placements for optional encounters, guide destinations and supply cases."""
from dataclasses import dataclass

import expedition_scene as scene
from expedition_run import AMMO, RESUPPLY, WATER


@dataclass(frozen=True)
class Den:
    cell: tuple[int, int]
    # Straight aisle direction for placing the warning light and observation point.
    axis: tuple[int, int]
    # Centre height and dimensions of the trace-only core, in metres.
    core: tuple[float, float, float, float]

    offset: float = 0.

    @property
    def xy(self):
        x, y = self.cell
        # The Duller follows the partition rather than the middle of the passage.
        return x * scene.CELL + self.offset, y * scene.CELL

    def along(self, metres):
        x, y = self.xy
        return x + self.axis[0] * metres, y + self.axis[1] * metres


DENS = {
    "Hound": Den((-49, -7), (0, 1), (.63, 1.35, .63, .92)),
    "Clump": Den((53, -39), (0, 1), (.77, 1.04, 1.12, 1.18)),
    "Duller": Den((-39, -16), (0, 1), (1.26, .40, .49, 1.6), 2.95),
    "Smiler": Den(scene.SMILER_CELL, (1, 0), (1.53, .42, .56, .58)),
    "Weaver": Den((50, 18), (1, 0), (3.12, 1.06, 1.06, 1.14)),
    "Mimic": Den((53, 14), (0, 1), (1.01, .50, .57, 1.62)),
}


def ration_sites():
    for zone, bundle in RESUPPLY.items():
        x, y = scene.ZONES[zone]
        label = f"Resupply / {bundle[AMMO]} live 9mm + {bundle[WATER]} water"
        yield scene.Station("resupply", zone, x + 2, y - 2, label)


def tag_model(key):
    if key == "utility_room_cluster":
        return "TagSecurity"
    if key in ("fogged_storage_bay", "arrival"):
        return "TagWater"
    return "TagGeneral"


def marker(prefix, key):
    return "LD_" + prefix + "_" + key.replace(" ", "_")

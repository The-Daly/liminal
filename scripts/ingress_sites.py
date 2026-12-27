"""Level 0 lower annexes. Floor pivots in world metres on the wallpaper face.

The back of each object is at y; its front projects towards -Y. Display sites
are scenery only. Only the keys in FINDS refer to existing search claims.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Site:
    layer: int
    x: float
    y: float
    name: str
    side: int = 0  # -1: wall on left, +1: wall on right, looking toward +Y

    @property
    def target(self):
        return self.x, self.y - .68

    def accessible(self, x, y):
        # Both returns are 77-80 cm from the pivot. Keep the cross-wall
        # side out of reach even when within the normal 2.1 m use radius.
        return y < self.target[1] and (x-self.x)*self.side < .74


# One interruption per bay, offset from both walking axes. Separate the two
# cars and the street fixtures by floor rather than constructing a street.
SCENES = (
    Site(1, -175.10, -246.08, "IngressCouch"),
    Site(2, -175.95, -534.08, "IngressTable"),
    Site(1, -148.25, -606.08, "IngressChair"),
    Site(2, -319.65, -336.08, "IngressSedan"),
    Site(3, -148.50, -336.08, "IngressBurnt"),
    Site(2, -436.20, -696.08, "IngressLamp"),
    Site(1, -382.85, -354.08, "IngressStop"),
    Site(3, -508.50, -534.08, "IngressCrossing"),
)

# Inside corners, alternating which jamb shelters the cabinet. Reserve the
# full 2.30 x 1.10 m footprint even when using the narrower standing model.
LOCKERS = (
    Site(1, -7.43, -444.08, "Sample01"),
    Site(1, -298.57, -732.08, "Sample02"),
    Site(2, -223.43, -264.08, "Sample03"),
    Site(2, -28.57, -678.08, "Sample04"),
    Site(3, -259.43, -462.08, "Sample05"),
    Site(3, -226.57, -768.08, "Sample06"),
)

# Keep the original case, depth and 18 m bay. These are wall pivots, NOT
# the prompt targets: aim just ahead of the prop (y - .68), clear of both walls.
FINDS = {
    "annex-2-3-1": Site(2, -62.15, -426.08, "WestReturn", -1),
    "annex-3-3-3": Site(3, -47.90, -716.105, "EastReturn", 1),
}

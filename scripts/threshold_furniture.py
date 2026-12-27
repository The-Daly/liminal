"""Level 0 prop placements, floor pivots in metres. Keep maze centre lines clear."""
from random import Random

import threshold_maze as maze


def scenery():
    # The partition stays in the wallpaper batch. The furniture is authored in Blender.
    yield 0, 0, 1.39, 10., .18, 2.78, "wallpaper"
    yield 0, 0, .054, 10.029, .209, .108, "skirting"


def offices(layer):
    if not layer:
        # Turn left from the start. Face the open drawer towards the aisle.
        yield "FileCabinet", -2.40, -122.62, 0
        yield "OfficeDesk", -1.98, -124.23, 0
        yield "ChairKnot", 6.96, -121.65, 14
        yield "Sofa", -2.92, -135.1, 0
    else:
        # Leave the far end of this wall empty. The tea setting belongs
        # only in the isolated annex, never in a row of office furniture.
        desk = ("OfficeSecretary", "OfficeDrafting", "OfficeTyping")[layer-1]
        yield desk, -2.17, -113.83, -90
        if layer <= 2:
            yield "FileCabinet", -.61, -113.56, -90
        if layer == 1:
            yield "FileCabinet", .24, -113.37, -85
        yield "BlindDoor", -5.8, -102., 12

    # One occupied quadrant at most per pool. Leave whole districts stripped
    # as the offices thin out. Odd districts have piers at (+/-6, +6).
    # Local offsets keep both centre lines and the case at the crossing clear.
    dressing = (
        (
            # One position missing from a row of workstations.
            (0, "OfficeSecretary", -4.86, -6.80, 0),
            (0, "OfficeTyping", -4.73, -2.52, -5),
            # The pier swallows the far end of the desk, stopping short of the CRT.
            (1, "OfficeDesk", -5.49, 5.35, 0),
            (3, "FileCabinet", 6., 5.08, -90),
        ),
        (
            # Two drawers left facing into the aisle, one unit pulled forward.
            (1, "FileCabinet", -5.05, 6., 0),
            (1, "FileCabinet", -4.74, 4.94, 12),
            (2, "OfficeDesk", 3.52, -4.44, 180),
            (2, "OfficeDrafting", 5.40, -4.37, 0),
        ),
        (
            # Chairs is a complete upended tea setting, not a repeatable seat.
            (0, "Chairs", 4.72, 3.37, -32),
            (3, "OfficeTyping", 4.58, 5.86, 180),
        ),
        (
            (1, "FileCabinet", -3.27, -5.81, 107),
        ),
    )
    _, halls, pools = maze._plan(layer, Random(maze._SEEDS[layer]))
    for district, name, dx, dy, yaw in dressing[layer]:
        cells = sorted(c for c, d in pools.items() if d == district and c not in halls)
        x, y = maze.center(cells[len(cells)//2])
        yield name, x+dx, y+dy, yaw
    # The right edge is always the sealed outer wall, regardless of maze seed.
    if not layer:
        yield "InsetHouse", maze.EAST-.09, maze.center(maze.ENTRY)[1], 180
    else:
        yield ("OfficeTyping", "OfficeSecretary", "OfficeDrafting")[layer-1], -4., -236.7, 0
        yield "FileCabinet", -4.43, -238.18, 0


def waymarks(zones):
    # Only the final approach, never a line through the maze.
    for y in (-93., -85.5):
        yield "HomeTape", -.52, y, .002, 90
    for y in (-98.,):
        yield "WallTape", -2.88, y, 1.16, 0
    for y in (-46., -58.):
        yield "HomeTape", .62, y, .002, -90
    for zone, side in (("meg_archive_office", 1), ("bntg_broken_trader_kiosk", -1),
                       ("clippers_route_wall", -1)):
        x, y = zones[zone]
        for distance in (7., 16.):
            yield "HomeTape", x + side*distance, y+.48, .002, 180 if side == 1 else 0


# Local X/Y offset, width, depth, and height. Leave the open arch walkable.
BLOCKS = {
    "FileCabinet": ((-.09, 0, .68, .74, 1.42), (.31, 0, .24, .68, 1.08)),
    "OfficeDesk": ((-.43, 0, .90, 1.96, 1.2), (.39, 0, .89, .71, 1.04)),
    "OfficeSecretary": ((-.43, 0, .90, 1.96, 1.20),),
    "OfficeDrafting": ((-.43, 0, .90, 1.96, 1.30),),
    "OfficeTyping": ((-.43, 0, .90, 1.96, 1.10),),
    "Chairs": ((.06, 0, 1.18, 1.78, 1.55),),
    "BlindDoor": ((0, .608, .17, .21, 1.85), (0, -.608, .17, .21, 1.85),
                  (.25, -.43, .49, .13, 1.81), (.75, -.23, .49, .13, 1.81)),
    "InsetHouse": ((.27, 0, .54, 3.1, 2.66),),
    "ChairKnot": ((0,0,1.23,1.24,2.46),),
    "Sofa": ((.51, -.1, 1.03, 2.08, 1.4),),
}

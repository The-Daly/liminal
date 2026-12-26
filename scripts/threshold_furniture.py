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
    else:
        # The two sides of the plaster disagree about the floor height.
        yield "OfficeDesk", -2.17, -113.83, -90
        yield "FileCabinet", -.61, -113.56, -90
        yield "FileCabinet", .24, -113.37, -85
        yield "Chairs", 2.71, -113.82, -90
        yield "BlindDoor", -5.8, -102., 12

    # One big, mostly vacant room per district. Keep some bays entirely bare.
    _, halls, pools = maze._plan(layer, Random(maze._SEEDS[layer]))
    for district in range(4):
        cells = sorted(c for c, d in pools.items() if d == district and c not in halls)
        x, y = maze.center(cells[len(cells)//2])
        for offset in (-4.3, -1.84, 2.8):
            yield "OfficeDesk", x-4, y+offset, 0
        yield "FileCabinet", x-4.42, y+1.1, 0
        yield "FileCabinet", x-4.38, y+.26, -4
        yield "BlindDoor", x+3, y-4, 180
        a, b = maze.center(cells[0])
        yield "Chairs", a+3.4, b-3.5, 23
    # The right edge is always the sealed outer wall, regardless of maze seed.
    if not layer:
        yield "InsetHouse", 5.9, -237, 180
    else:
        yield "OfficeDesk", -4., -236.7, 0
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
    "Chairs": ((.06, 0, 1.18, 1.78, 1.55),),
    "BlindDoor": ((0, .608, .17, .21, 1.85), (0, -.608, .17, .21, 1.85),
                  (.25, -.43, .49, .13, 1.81), (.75, -.23, .49, .13, 1.81)),
    "InsetHouse": ((-.72, 0, 1.90, 4.96, 2.65), (.72, 0, 1.06, 4.89, 1.1)),
}

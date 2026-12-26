"""Level 1 scenery. Positions are box centers; dimensions are full sizes in meters."""


def _stage():
    parts = [
        (7, 8, .18, 5.6, 3.6, .36, "rust"),
        (7, 5.9, .09, 4, .6, .18, "ink"),
        (7, 9.4, 1.98, 5.4, .2, 3.24, "ink"),
        (7, 9.25, 2.05, 3.6, .1, 2.4, "bone"),
        (7, 9, 3.8, 5.6, 1, .4, "red"),
        (7, 8.46, 3.66, 5.6, .08, .12, "amber"),
    ]
    for side in (-1, 1):
        for i, depth in enumerate((.4, .7, .5)):
            parts.append((7 + side * (1.96 + i * .32), 9.3 - depth / 2, 1.98,
                          .32, depth, 3.24, "rust" if i == 1 else "red"))
    for x in range(5, 10):
        parts.append((x, 6.48, .44, .36, .24, .16, "amber"))
    return parts


def _seats():
    parts = []
    for row, y in enumerate((5.4, 7, 8.6)):
        parts.append((7, y, .18, 4, .42, .36, "ink"))
        for i in range(5):
            x = 5.4 + .8 * i
            if (row, i) == (1, 3):  # One seat ripped off its rail.
                continue
            parts.extend([
                (x, y, .44, .68, .68, .16, "rust"),
                (x, y + .26, .88, .68, .16, .72, "red"),
            ])
        for i in range(6):
            parts.append((5 + .8 * i, y, .54, .1, .4, .36, "metal"))
    return parts


def _box_office():
    parts = [
        (7, 7, .55, 3.4, 2.4, 1.1, "red"),
        (7, 7, 1.18, 3.8, 2.8, .16, "bone"),
        (7, 5.74, .62, 2.9, .12, .66, "rust"),
        (7, 8.1, 2.13, 3, .2, 1.74, "ink"),
        (7, 7, 3.25, 4, 3, .5, "red"),
        (7, 7, 3.56, 4.3, 3.3, .12, "amber"),
        (7, 6, 1.42, .72, .42, .32, "metal"),
        (7, 5.76, 1.43, .5, .06, .08, "ink"),
        (7, 5.66, 1.41, .22, .14, .04, "amber"),
    ]
    for x in (5.4, 8.6):
        parts.append((x, 7, 2.13, .2, 2.4, 1.74, "rust"))
    for i in range(9):
        parts.append((5.4 + .4 * i, 5.43, 3.25, .16, .14, .16,
                      "ink" if i in (2, 7) else "amber"))
    return parts


def _projector():
    parts = [
        (7, 7.5, .1, 1.5, 2, .2, "ink"),
        (7, 7.5, .85, .6, .9, 1.3, "metal"),
        (7, 7.5, 1.9, 1, 2.2, .8, "blue"),
        (7, 6.1, 1.9, .54, .6, .54, "ink"),
        (7, 5.73, 1.9, .7, .14, .7, "metal"),
        (7, 5.62, 1.9, .48, .08, .48, "white"),
    ]
    for y in (6.85, 8.15):
        parts.extend([
            (7, y, 2.88, .32, .96, 1.16, "ink"),
            (7, y - .53, 2.88, .32, .1, .96, "ink"),
            (7, y + .53, 2.88, .32, .1, .96, "ink"),
            (6.78, y, 2.88, .12, .32, .32, "amber"),
        ])
    return parts


def _switchboard():
    parts = [(7, 8, .15, 5, 1.6, .3, "ink")]
    for i, x in enumerate((5.4, 7, 8.6)):
        parts.extend([
            (x, 8, 1.7, 1.52, 1.3, 2.8, "metal"),
            (x, 7.29, 1.7, 1.32, .12, 2.58, "blue"),
            (x, 7.17, 2.52, .88, .12, .52, "ink"),
            (x, 7.07, 2.52, .64, .08, .3, "teal" if i != 1 else "red"),
            (x, 7.1, 1.74, .2, .26, .52, "bone"),
            (x, 8, 3.7, .38, .38, 1.2, "ink"),
            (x, 8, 4.35, .68, .68, .1, "metal"),
        ])
        for z in (.7, .88, 1.06):
            parts.append((x, 7.19, z, .86, .08, .08, "ink"))
    return parts


def _pump():
    parts = [
        (7, 7, .18, 4.8, 3, .36, "metal"),
        (7, 7, .54, 3.8, 2, .36, "ink"),
        (7, 7, 1.4, 3.4, 1.6, 1.36, "teal"),
        (5, 7, 1.4, .6, 1, 1, "rust"),
        (9, 7, 1.4, .6, 1, 1, "rust"),
    ]
    for x in (5, 9):
        parts.extend([
            (x, 7, 2.65, .4, .4, 1.5, "rust"),
            (x, 7, 3.5, .6, .6, .2, "amber"),
            (x, 7, 4, .4, .4, .8, "rust"),
            (x, 6.55, 2.48, .16, .5, .16, "metal"),
            (x, 6.21, 2.48, .8, .18, .12, "red"),
            (x, 6.21, 2.25, .12, .18, .34, "red"),
            (x, 6.21, 2.71, .12, .18, .34, "red"),
        ])
    for i in range(8):
        parts.append((5.6 + .4 * i, 6.1, 1.4, .16, .2, 1.08, "ink"))
    return parts


def _rack():
    parts = []
    for x in (4.6, 9.4):
        for y in (7, 8.8):
            parts.append((x, y, 1.95, .18, .18, 3.9, "blue"))
    for level in range(3):
        deck = .32 + 1.25 * level
        parts.append((7, 7.9, deck - .08, 4.62, 2, .16, "rust"))
        for i, x in enumerate((5.5, 7, 8.5)):
            if (level, i) in ((1, 0), (2, 1)):
                continue
            height = (.68, .95, .54)[(level + i) % 3]
            parts.extend([
                (x, 7.9, deck + height / 2, 1.32, 1.6, height, "olive" if i == 1 else "bone"),
                (x, 7.07, deck + .3, .44, .06, .26, "white"),
            ])
    return parts


def _freight():
    parts = []
    for x, y, count in ((5.6, 6, 2), (8.2, 8, 3)):
        for offset in (-.84, 0, .84):
            parts.append((x + offset, y, .1, .32, 2, .2, "rust"))
        parts.append((x, y, .26, 2.4, 2, .12, "rust"))
        for i in range(count):
            z = .77 + .9 * i
            parts.append((x, y, z, 2.16, 1.8, .9, "olive" if i == 0 else "bone"))
        for offset in (-.68, .68):
            for side in (-1, 1):
                parts.append((x + offset, y + side * .93, .32 + .45 * count,
                              .12, .06, .9 * count, "ink"))
            parts.append((x + offset, y, .35 + .9 * count, .12, 1.92, .06, "ink"))
    return parts


def _gantry():
    # Repeating portal frames and a stepped lane chevron, readable from the spine.
    parts = [
        (7, 7, 3.9, 5.6, 1.2, 1, "metal"),
        (7, 6.32, 3.9, 5.2, .16, .84, "blue"),
        (7, 6.18, 3.9, 2.3, .12, .14, "white"),
        (7, 7, 3.34, 3, .44, .12, "white"),
    ]
    for sign in (-1, 1):
        x = 7 + sign * 2.18
        parts.extend([
            (x, 7, .32, 1.16, 1.8, .64, "ink"),
            (x, 7, .72, 1.06, 1.6, .16, "amber"),
            (x, 7, 2.1, .86, 1.2, 2.6, "bone"),
            (x, 6.34, 2.1, .4, .12, 2.6, "blue"),
            (x, 6.2, 1.5, .24, .16, .66, "amber"),
            (8, 6.18, 3.9 + sign * .14, .22, .12, .14, "white"),
            (7.83, 6.18, 3.9 + sign * .28, .22, .12, .14, "white"),
        ])
    return parts


def _duct():
    # A floor-level return with a recessed grille, not a traversable exit.
    parts = [
        (7, 7.6, .12, 3.8, 4, .24, "metal"),
        (7, 7.6, 1.7, 3.8, 4, .28, "metal"),
        (7, 8.8, .9, 3.2, .2, 1.32, "ink"),
        (7, 8.6, 3.12, 3.8, 2, 2.56, "olive"),
    ]
    for x in (5.25, 8.75):
        parts.append((x, 7.6, .9, .3, 4, 1.32, "metal"))
    for y in (5.8, 6.6, 7.4):
        parts.append((7, y, 1.9, 4, .16, .12, "rust"))
        for x in (5, 9):
            parts.append((x, y, .92, .2, .16, 1.84, "rust"))
    for i in range(7):
        parts.append((5.65 + .45 * i, 8.62, .9, .12, .16, 1.32, "metal"))
    for i in range(6):
        parts.append((5.5 + .6 * i, 5.56, 1.7, .32, .08, .24, "amber"))
    return parts


def _conduits():
    parts = []
    for i, color in enumerate(("rust", "metal", "teal")):
        x = 5.6 + 1.4 * i
        parts.extend([
            (x, 7, .42, .7, 5, .84, color),
            (x, 9.08, 1.66, .7, .84, 1.64, color),
            (x, 9.08, 3.56, .7, .84, 1.68, color),
            (x, 4.4, .42, .56, .2, .6, "ink"),
            (x, 9.08, 2.6, .88, 1, .24, "ink"),
        ])
    for y in (5.2, 7.8):
        parts.append((7, y, .94, 4.6, .26, .2, "metal"))
        for x in (4.8, 9.2):
            parts.append((x, y, .42, .2, .26, .84, "amber"))
    return parts


# NE, SE, NW, SW. Kits are authored facing -Y; turn the west pair toward +X.
_CORNERS = {
    "abandoned_theater_corner": (_stage, _seats, _box_office, _projector),
    "utility_room_cluster": (_switchboard, _pump, _pump, _switchboard),
    "fogged_storage_bay": (_rack, _freight, _freight, _rack),
    "main_service_spine": (_gantry, _gantry, _gantry, _gantry),
    "crawlspace_route": (_duct, _conduits, _conduits, _duct),
}


def scenery(zone: str) -> list[tuple]:
    """Return fresh center-based boxes in the four corners of a seed zone."""
    boxes = []
    for index, kit in enumerate(_CORNERS.get(zone, ())):
        for x, y, z, dx, dy, dz, color in kit():
            if index >= 2:
                x, y, dx, dy = -y, x, dy, dx
            if index % 2:
                y = -y
            boxes.append((x, y, z, dx, dy, dz, color))
    return boxes

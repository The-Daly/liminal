"""Text-free, west-facing industrial scenery in zone-local meters."""


def _route(x, points, tape, pin):
    """Run rectilinear tape between pins on a YZ board."""
    parts = []
    for (y, z), (ny, nz) in zip(points, points[1:]):
        parts.append((x, (y + ny) / 2, (z + nz) / 2, .03,
                      max(.055, abs(y - ny)), max(.055, abs(z - nz)), tape))
    for y, z in points:
        parts.append((x - .035, y, z, .07, .12, .12, pin))
    return parts


def _office_bay(x, y, width):
    # A freestanding partition with a shallow fluorescent valance.
    parts = [
        (x, y, 1.75, .16, width, 3.50, "bone"),
        (x - .10, y, 3.14, .08, width - .20, .21, "blue"),
        (x - .46, y, 3.49, 1.12, width + .06, .16, "metal"),
    ]
    for side in (-1, 1):
        parts.extend([
            (x - .13, y + side * (width / 2 - .08), 1.72, .25, .14, 3.44, "blue"),
            (x - .78, y + side * width / 4, 3.37, .22, width * .40, .08, "white"),
        ])
    return parts


def _hub():
    parts = _office_bay(10.76, -4.3, 4.9) + _office_bay(10.76, 4.3, 4.9)
    # Vented steel lockers, inset latches and a low changing bench.
    parts.append((10.17, -4.3, 1.39, 1.03, 4.38, 2.78, "metal"))
    for i in range(5):
        y = -6.02 + .86 * i
        parts.extend([
            (9.62, y, 1.42, .10, .80, 2.58, "blue"),
            (9.54, y - .26, 1.34, .08, .15, .34, "ink"),
            (9.485, y - .26, 1.40, .04, .10, .07, "teal"),
        ])
        for z in (2.28, 2.37, 2.46):
            parts.append((9.56, y, z, .03, .48, .04, "metal"))
    parts.append((8.55, -4.30, .50, .65, 3.72, .12, "bone"))
    for y in (-5.88, -2.72):
        parts.append((8.55, y, .22, .52, .12, .44, "metal"))

    # Cot, folded blanket, reading light and compact emergency cupboard.
    parts.extend([
        (9.80, 5.08, .49, 1.27, 2.53, .16, "metal"),
        (9.80, 5.08, .68, 1.21, 2.46, .22, "white"),
        (9.80, 5.94, .865, .80, .55, .15, "bone"),
        (9.80, 4.31, .84, 1.25, .83, .10, "blue"),
        (9.19, 4.31, .685, .09, .83, .39, "blue"),
        (10.40, 5.87, 1.68, .61, .93, .12, "metal"),
        (10.21, 5.87, 1.60, .19, .80, .05, "white"),
        (10.26, 2.82, 1.20, .86, 1.34, 2.40, "blue"),
        (9.81, 2.82, 1.83, .08, 1.21, 1.00, "white"),
        (9.75, 2.82, 1.83, .055, .60, .17, "teal"),
        (9.72, 2.82, 1.83, .035, .17, .60, "teal"),
        (10.13, 2.82, 2.46, 1.14, 1.40, .12, "metal"),
    ])
    for y in (4.02, 6.14):
        parts.append((9.80, y, .205, 1.11, .14, .41, "metal"))
    for y in (2.45, 2.82, 3.19):
        parts.extend([
            (9.94, y, 2.70, .19, .19, .36, "teal"),
            (9.94, y, 2.91, .12, .12, .06, "white"),
        ])
    return parts


def _archive():
    parts = _office_bay(8.85, -5.3, 6.9) + _office_bay(8.85, 5.3, 6.9)
    # Color-indexed file stacks. A partly withdrawn box breaks the grid.
    for y in (-8.38, -6.33, -4.28, -2.23):
        parts.append((8.17, y, 1.47, 1.23, .11, 2.94, "metal"))
    for row, color in enumerate(("blue", "teal", "amber")):
        z = .24 + row * .91
        parts.append((8.12, -5.305, z, 1.32, 6.40, .12, "blue"))
        for col in range(6):
            if (row, col) in ((2, 0), (1, 4)):
                continue
            y = -7.85 + 1.02 * col
            x = 7.64 if (row, col) == (1, 2) else 8.02
            parts.extend([
                (x, y, z + .39, .94, .84, .66, "bone"),
                (x - .48, y, z + .59, .04, .85, .095, color),
                (x - .49, y, z + .34, .06, .30, .085, "ink"),
            ])
    # Low archive trolley with a push bar and a return bin.
    for x in (5.60, 6.33):
        for y in (-6.82, -5.22):
            parts.append((x, y, .115, .13, .23, .23, "ink"))
    parts.extend([
        (5.965, -6.02, .29, 1.06, 2.04, .12, "metal"),
        (5.965, -6.94, .72, .95, .10, .82, "blue"),
        (5.965, -6.94, 1.14, 1.12, .16, .12, "ink"),
        (5.965, -5.80, .67, .89, 1.23, .64, "blue"),
        (5.965, -5.80, 1.02, .95, 1.30, .08, "white"),
    ])

    # Traced service routes sit above the scanner line, visible over the cast.
    parts.extend([
        (8.67, 5.30, 1.87, .23, 5.90, 2.08, "metal"),
        (8.54, 5.30, 1.87, .06, 5.70, 1.90, "white"),
    ])
    parts += _route(8.50, [(2.78, 1.39), (3.65, 1.39), (3.65, 2.45),
                          (5.55, 2.45), (5.55, 1.82), (7.87, 1.82)], "blue", "red")
    parts += _route(8.49, [(4.31, 2.45), (4.31, 1.23), (6.86, 1.23),
                          (6.86, 2.57), (7.61, 2.57)], "teal", "amber")
    parts.append((6.18, 5.3, 1.00, 1.52, 6.14, .14, "bone"))
    for y in (2.83, 5.30, 7.77):
        parts.extend([
            (6.18, y, .465, 1.25, 1.04, .93, "blue"),
            (5.54, y, .72, .07, .65, .07, "metal"),
        ])
    for y in (3.26, 5.30, 7.34):
        parts.extend([
            (6.20, y, 1.17, .93, 1.20, .20, "metal"),
            (6.20, y, 1.285, .74, .97, .035, "teal"),
            (6.62, y, 1.52, .13, 1.16, .56, "ink"),
            (6.54, y, 1.56, .05, .90, .32, "blue"),
            (6.50, y - .16, 1.58, .04, .43, .05, "white"),
        ])
    return parts


def _freight(x, y, base, finish):
    parts = [
        (x, y, base + .45, 1.20, 1.58, .90, finish),
        (x, y, base + .95, 1.28, 1.66, .10, "metal"),
        (x - .625, y, base + .76, .08, .29, .25, "ink"),
        (x - .68, y, base + .76, .04, .13, .12, "amber"),
    ]
    for offset in (-.53, .53):
        parts.append((x, y + offset, base + .52, 1.34, .10, 1.00, "metal"))
    return parts


def _kiosk():
    # Ticket wicket: a sheared grille and a shutter jammed halfway down.
    parts = [
        (8.95, -5.30, 1.72, .24, 6.84, 3.44, "metal"),
        (7.27, -5.30, 3.54, 3.78, 6.92, .24, "rust"),
        (5.31, -5.30, 3.50, .15, 6.96, .37, "ink"),
        (5.22, -6.35, 3.50, .05, 4.36, .15, "amber"),
        (5.22, -2.64, 3.50, .05, 1.25, .15, "amber"),
        (6.21, -5.30, .52, 1.20, 6.58, 1.04, "rust"),
        (6.14, -5.30, 1.10, 1.62, 6.76, .12, "metal"),
        (5.59, -5.30, .30, .10, 6.64, .18, "ink"),
        (6.05, -6.32, 2.47, .12, 4.04, .11, "metal"),
        (6.05, -3.12, 1.89, .12, 1.87, .12, "amber"),
    ]
    for y in (-8.54, -4.17, -2.06):
        parts.append((6.05, y, 2.28, .27, .21, 2.31, "ink"))
    for i, bottom in enumerate((1.55, 1.55, 1.55, 1.55, 2.12, 2.38, 1.84, 1.55, 1.55)):
        parts.append((6.05, -8.22 + .46 * i, (3.44 + bottom) / 2,
                      .09, .08, 3.44 - bottom, "metal"))
    for i in range(8):
        parts.append((6.05, -3.12, 2.01 + i * .18, .16, 1.99, .155, "rust"))
    for i in range(10):
        parts.append((5.52, -8.32 + i * .67, .30, .06, .31, .16, "amber"))
    # Backlit stock board and squat ticket reader with an open change tray.
    parts.extend([
        (8.70, -6.32, 2.09, .28, 3.85, 1.84, "ink"),
        (7.45, -6.32, 3.36, .32, 3.95, .14, "white"),
        (5.79, -7.31, 1.51, .64, .68, .70, "ink"),
        (5.45, -7.31, 1.70, .06, .51, .19, "amber"),
        (5.44, -7.31, 1.47, .08, .39, .055, "metal"),
        (5.38, -7.31, 1.26, .44, .57, .08, "metal"),
    ])
    for i, color in enumerate(("teal", "amber", "bone", "red")):
        z = 1.55 + i * .37
        parts.extend([
            (8.54, -7.80, z, .06, .21, .20, color),
            (8.54, -6.60 + .19 * i, z, .06, 1.54 + .38 * i, .10, "bone"),
        ])

    # Locked cargo cage behind the weighing station.
    for x in (6.72, 9.50):
        for y in (2.13, 8.45):
            parts.append((x, y, 1.82, .24, .24, 3.64, "rust"))
        for z in (.20, 1.85, 3.50):
            parts.append((x, 5.29, z, .20, 6.44, .24, "amber"))
    for z in (.19, 1.84, 3.49):
        parts.append((8.11, 5.29, z, 2.80, 6.29, .18, "metal"))
    for i in range(15):
        parts.append((6.70, 2.45 + .405 * i, 1.87, .08, .065, 3.32, "metal"))
    for y, z in ((3.25, .28), (5.28, .28), (7.31, .28), (3.25, 1.93), (7.31, 1.93)):
        parts += _freight(7.90, y, z, "olive" if y == 3.25 else "rust")
    parts.extend([
        (6.57, 5.28, 1.50, .22, .42, .68, "ink"),
        (6.44, 5.28, 1.62, .08, .28, .20, "red"),
        (5.84, 7.07, .16, 1.44, 2.08, .32, "ink"),
        (5.84, 7.07, .39, 1.46, 2.11, .14, "metal"),
        (5.84, 5.93, .80, .16, .27, 1.60, "amber"),
        (5.84, 5.93, 1.66, .32, .68, .47, "metal"),
        (5.66, 5.93, 1.68, .06, .53, .25, "teal"),
    ])
    parts += _freight(5.84, 7.07, .46, "bone")
    return parts


def _route_wall():
    # An occupied mezzanine assembled from office partitions and bed frames.
    parts = [
        (9.39, -5.30, 1.94, .21, 6.83, 3.88, "metal"),
        (7.87, -5.30, 2.09, 3.47, 6.92, .20, "ink"),
        (7.83, -5.30, 2.22, 3.44, 6.90, .07, "rust"),
        (7.94, -6.46, 3.92, 3.21, 4.56, .15, "olive"),
        (7.40, -6.46, 3.80, .20, 3.33, .10, "white"),
        (6.16, -6.39, 3.12, .10, 4.48, .10, "teal"),
        (6.20, -6.39, 2.69, .07, 4.48, .065, "metal"),
    ]
    for y in (-8.53, -6.39, -4.25, -2.04):
        parts.append((6.24, y, 1.94, .18, .16, 3.88, "metal"))
    for i, panel in enumerate(("blue", "olive", "bone", "rust", "teal")):
        y = -8.05 + i * 1.36
        parts.extend([
            (9.22, y, 3.02, .19, 1.30, 1.60, panel),
            (9.10, y - .38, 3.02, .10, .07, 1.59, "metal"),
        ])
    for z, blanket in ((.40, "olive"), (1.31, "teal")):
        parts.extend([
            (8.02, -6.97, z, 1.49, 2.84, .14, "metal"),
            (8.02, -6.97, z + .17, 1.34, 2.66, .20, blanket),
            (8.02, -7.92, z + .34, .88, .47, .14, "bone"),
        ])
    for y in (-8.33, -5.61):
        parts.append((8.02, y, .98, 1.52, .11, 1.96, "rust"))
    # The break in the railing lines up with the ladder.
    for y in (-3.76, -2.74):
        parts.append((6.06, y, 1.63, .14, .12, 3.26, "amber"))
    for i in range(8):
        parts.append((6.03, -3.25, .245 + i * .275, .11, 1.01, .085, "metal"))
    parts.extend([
        (5.74, -4.23, 2.10, .17, .16, 4.20, "ink"),
        (5.94, -4.23, 2.13, .58, .26, .18, "teal"),
        (5.74, -4.23, 3.99, .23, 1.68, .14, "amber"),
        (5.74, -4.23, 4.22, .32, .32, .25, "red"),
    ])
    for y, length, color in ((-4.88, .57, "red"), (-4.56, .89, "bone"), (-3.60, .43, "teal")):
        parts.append((5.74, y, 3.92 - length / 2, .06, .19, length, color))

    # Route tape runs over mismatched panels beside a wall of salvaged CRTs.
    parts.extend([
        (8.52, 5.30, 1.87, .25, 6.88, 3.74, "rust"),
        (8.32, 4.02, 1.95, .20, 4.14, 3.05, "ink"),
        (8.32, 7.42, 1.95, .20, 2.50, 3.05, "olive"),
        (7.71, 5.30, 3.74, 2.14, 6.97, .14, "metal"),
        (6.93, 4.02, 3.61, .20, 3.75, .13, "white"),
        (6.93, 7.42, 3.61, .20, 1.94, .13, "amber"),
    ])
    parts += _route(8.21, [(2.27, 1.25), (2.94, 1.25), (2.94, 2.73),
                          (4.35, 2.73), (4.35, 1.88), (5.71, 1.88)], "teal", "bone")
    parts += _route(8.20, [(3.62, 2.73), (3.62, 1.56), (4.96, 1.56),
                          (4.96, 3.12), (5.74, 3.12)], "red", "amber")
    for row in range(3):
        for col in range(2):
            y, z = 6.82 + 1.18 * col, 1.10 + .91 * row
            screen = ("teal", "blue", "ink")[(row + col) % 3]
            parts.extend([
                (7.89, y, z, .72, 1.12, .85, "metal"),
                (7.50, y, z + .05, .09, .96, .60, screen),
                (7.50, y + .32, z - .335, .08, .13, .06, "red"),
            ])
    # Spool bench and two camcorders on salvaged pedestal mounts.
    parts.append((6.16, 4.02, .94, 1.40, 3.83, .13, "olive"))
    for y, color in ((2.60, "teal"), (4.02, "red"), (5.44, "bone")):
        parts.extend([
            (6.16, y, .44, .91, .42, .88, "metal"),
            (6.16, y, 1.04, .49, .49, .07, "ink"),
            (6.16, y, 1.25, .35, .35, .36, color),
            (6.16, y, 1.45, .49, .49, .07, "ink"),
        ])
    for y, z in ((6.63, 1.21), (8.13, 1.77)):
        parts.extend([
            (5.90, y, .07, .87, .79, .14, "ink"),
            (5.90, y, z / 2, .12, .12, z, "metal"),
            (5.90, y, z, .74, .42, .34, "ink"),
            (5.42, y, z, .26, .29, .26, "metal"),
            (5.27, y, z, .05, .21, .18, "teal"),
            (5.90, y, z + .20, .39, .08, .09, "red"),
        ])
    return parts


_BUILDERS = {
    "hub": _hub,
    "meg_archive_office": _archive,
    "bntg_broken_trader_kiosk": _kiosk,
    "clippers_route_wall": _route_wall,
}


def scenery(zone: str) -> list[tuple]:
    """Return fresh (x, y, z, dx, dy, dz, color) boxes, or [] off-post."""
    build = _BUILDERS.get(zone)
    return build() if build else []

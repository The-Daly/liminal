"""Industrial landmarks for the optional Service Halls wings, in local meters."""


def _room(*corners):
    # Author in the NE corner looking south, then turn each assembly about
    # the room center. Keep clear of the shell's posts at (+/-4, +/-4).
    boxes = []
    for turns, parts in enumerate(corners):
        for x, y, z, dx, dy, dz, color in parts:
            for _ in range(turns):
                x, y, dx, dy = -y, x, dy, dx
            boxes.append((x, y, z, dx, dy, dz, color))
    return boxes


def _pump(paint, valve):
    # Stepped volute, recessed impeller and the square handwheel on its shaft.
    parts = [
        (7.15, 7.47, .21, 5.14, 4.43, .42, "concrete"),
        (6.62, 7.33, .60, 3.34, 3.53, .36, "metal"),
        (6.62, 8.39, 1.74, 2.09, 2.30, 2.02, "ink"),
        (6.62, 6.64, 1.83, 3.08, 1.48, 1.72, paint),
        (6.62, 6.64, 1.83, 2.38, 1.45, 2.60, paint),
        (6.62, 6.64, 1.83, 1.46, 1.40, 3.02, paint),
        (6.62, 5.85, 1.83, 2.33, .23, 1.33, "metal"),
        (6.62, 5.85, 1.83, 1.67, .26, 2.11, "metal"),
        (6.62, 5.68, 1.83, 1.55, .14, 1.52, "ink"),
        (6.62, 5.37, 1.83, .49, .65, .49, "cement"),
        (6.62, 5.02, 1.83, 1.68, .15, .11, valve),
        (6.62, 5.02, 1.83, .11, .17, 1.68, valve),
        (6.62, 4.91, 1.83, .30, .12, .30, "metal"),
        # Return loop over the motor, with flanges and a sight glass.
        (6.62, 7.08, 3.29, .52, .48, .95, "rust"),
        (7.83, 7.08, 3.67, 2.97, .56, .52, "rust"),
        (9.06, 7.08, 2.05, .53, .53, 3.36, "rust"),
        (9.06, 7.08, .54, .92, .92, .27, "metal"),
        (9.06, 6.77, 1.96, .35, .18, 1.69, "ink"),
        (9.06, 6.66, 1.75, .15, .07, 1.05, "teal"),
        (9.06, 6.63, 2.28, .22, .06, .075, "white"),
    ]
    for sign in (-1, 1):
        parts.extend([
            (6.62 + sign * .84, 5.02, 1.83, .14, .18, 1.82, valve),
            (6.62, 5.02, 1.83 + sign * .84, 1.55, .18, .14, valve),
            (6.62 + sign * 1.01, 5.72, 1.83, .19, .15, .19, "cement"),
            (9.06, 7.08, 1.99 + sign * 1.04, .76, .76, .15, "metal"),
            (7.83 + sign * .69, 7.08, 3.67, .15, .72, .70, "metal"),
        ])
    for i in range(6):
        parts.append((6.62, 7.55 + i * .36, 1.74, 2.42, .12, 2.27, paint))
    return parts


def _sump(depth):
    # Catch basin with a partly retracted grating and two drop pipes.
    parts = [
        (7.23, 7.25, .13, 5.24, 5.17, .26, "concrete"),
        (7.23, 7.25, .275, 4.86, 4.76, .07, "ink"),
        (7.23, 7.25, .31, 4.57, 4.48, .07, "teal"),
        (7.23, 4.83, .44, 5.15, .29, .43, "cement"),
        (7.23, 9.67, .44, 5.15, .29, .43, "cement"),
        (7.23, 4.83, 1.53, 5.12, .14, .12, "ochre"),
        (7.23, 4.83, 1.06, 5.12, .09, .08, "metal"),
        (7.23, 9.21, 2.97, 4.50, .51, .49, "metal"),
    ]
    for x in (4.85, 7.23, 9.61):
        parts.append((x, 4.83, 1.07, .12, .13, .94, "ochre"))
    for x in (4.82, 9.64):
        parts.append((x, 7.25, .44, .30, 4.61, .43, "cement"))
    for i in range(depth):
        parts.append((5.09 + .32 * i, 7.25, .68, .14, 4.93, .08, "metal"))
    for x in (5.73, 8.73):
        parts.extend([
            (x, 9.21, 1.68, .45, .45, 2.95, "metal"),
            (x, 8.27, 2.97, .36, 2.19, .36, "teal"),
            (x, 7.38, 1.66, .37, .37, 2.77, "teal"),
            (x, 7.38, .93, .72, .72, .34, "rust"),
            (x, 7.38, 2.64, .56, .56, .16, "metal"),
            (x, 8.47, 2.97, .54, .13, .54, "metal"),
        ])
    return parts


def _sump_gallery():
    return _room(_pump("teal", "red"), _sump(5), _pump("blue", "ochre"), _sump(10))


def _parcel(x, y, base, size, wrap):
    # Strapping is continuous over the top and down both sides.
    w, d, h = size
    z = base + h / 2
    return [
        (x, y, z, w, d, h, wrap),
        (x - w * .18, y, z, .09, d + .035, h + .03, "ink"),
        (x, y + d * .18, z, w + .035, .09, h + .04, "bone"),
        (x + w * .20, y - d / 2, z + .06, w * .27, .04, h * .37, "white"),
    ]


def _hoist():
    # Traveling crane stopped off-center with a full pallet in the slings.
    parts = [
        (7.22, 7.10, 3.64, 5.37, .66, .39, "ochre"),
        (7.22, 7.10, 3.89, 5.40, .87, .13, "metal"),
        (6.68, 7.10, 3.51, 1.09, 1.03, .66, "rust"),
        (6.68, 6.55, 3.54, .71, .16, .42, "ink"),
        (6.68, 6.43, 3.54, .21, .14, .20, "cement"),
        (6.68, 7.10, 2.74, 2.92, .23, .18, "metal"),
        (6.68, 7.10, 1.08, 2.96, 2.26, .19, "rust"),
    ]
    for x in (4.94, 9.50):
        parts.extend([
            (x, 7.10, .16, .76, 4.96, .32, "metal"),
            (x, 7.10, 1.89, .45, .50, 3.37, "ochre"),
            (x, 7.10, .65, .54, .62, .74, "ink"),
        ])
        for y in (5.05, 9.15):
            parts.append((x, y, .35, .67, .61, .37, "rust"))
    for sign in (-1, 1):
        parts.extend([
            (6.68 + sign * .32, 7.10, 3.01, .08, .08, .54, "ink"),
            (6.68 + sign * 1.36, 7.10, 1.91, .09, .10, 1.73, "ink"),
            (6.68 + sign * .96, 7.10, .93, .23, 2.17, .14, "bone"),
        ])
    parts += _parcel(6.05, 7.10, 1.18, (1.13, 1.81, 1.20), "bone")
    parts += _parcel(7.32, 7.10, 1.18, (1.22, 1.76, .68), "olive")
    parts += _parcel(7.18, 7.00, 1.89, (.86, 1.13, .56), "rust")
    return parts


def _sorter():
    # Belt rollers disappear under the rubber fingers of a scanning arch.
    parts = [
        (7.23, 7.23, .78, 2.60, 5.13, .27, "ink"),
        (7.23, 7.97, 2.87, 3.83, 1.52, .61, "ochre"),
        (7.23, 7.19, 2.90, 3.35, .09, .18, "ink"),
        (7.23, 7.12, 2.90, 1.32, .06, .07, "red"),
    ]
    for x in (5.75, 8.71):
        parts.extend([
            (x, 7.97, 1.40, .65, 1.43, 2.80, "metal"),
            (x, 7.22, 1.56, .45, .12, 1.68, "ochre"),
            (x, 7.23, .88, .39, 5.21, .34, "rust"),
        ])
        for y in (4.94, 9.46):
            parts.append((x, y, .38, .30, .31, .76, "metal"))
    for i in range(14):
        parts.append((7.23, 4.88 + i * .36, .95, 2.72, .24, .16, "cement"))
    for i, length in enumerate((1.48, 1.45, .94, .63, .75, 1.43, 1.50)):
        parts.append((6.24 + .33 * i, 7.47, 2.60 - length / 2,
                      .30, .13, length, "ink"))
    parts += _parcel(6.76, 5.52, 1.04, (1.05, 1.26, .91), "bone")
    parts += _parcel(7.68, 6.92, 1.04, (.93, 1.28, .58), "rust")
    return parts


def _pigeonholes():
    parts = [(7.22, 9.35, 1.87, 5.22, .23, 3.74, "ink")]
    for i in range(5):
        parts.append((4.68 + 1.27 * i, 8.45, 1.88, .13, 1.91, 3.76, "metal"))
    for i in range(4):
        parts.append((7.22, 8.41, .13 + i * 1.20, 5.26, 2.01, .14, "ochre"))
    for col, row, wrap in ((0, 0, "olive"), (1, 0, "bone"), (2, 0, "rust"),
                           (0, 1, "bone"), (2, 1, "olive"), (3, 1, "rust"),
                           (1, 2, "rust"), (3, 2, "bone")):
        y = 7.78 if (col, row) == (2, 1) else 8.37
        parts += _parcel(5.315 + 1.27 * col, y, .21 + row * 1.2,
                         (1.04, 1.36, .71 + .09 * col), wrap)
    return parts


def _trolleys():
    parts = []
    for x, y in ((5.77, 6.50), (8.60, 7.85)):
        parts.extend([
            (x, y, .39, 2.16, 3.05, .18, "metal"),
            (x, y + 1.40, 1.67, 1.97, .15, .17, "rust"),
            (x, y, .55, 2.12, 3.01, .15, "ochre"),
        ])
        for offset in (-.91, .91):
            parts.append((x + offset, y + 1.40, 1.08, .13, .12, 1.31, "rust"))
            for end in (-1.23, 1.23):
                parts.append((x + offset, y + end, .17, .21, .39, .34, "ink"))
        parts += _parcel(x, y + .43, .64, (1.86, 1.46, .81), "bone")
        parts += _parcel(x - .28, y - .93, .64, (1.21, .96, .60), "blue")
    parts += _parcel(8.72, 8.32, 1.48, (1.43, 1.23, .95), "olive")
    return parts


def _parcel_bay():
    return _room(_hoist(), _sorter(), _pigeonholes(), _trolleys())


def _horn_bank(heights, finish):
    # Five square horns on unequal risers, like the pipes of an organ.
    parts = [
        (7.22, 8.24, .22, 5.30, 2.75, .44, "concrete"),
        (7.22, 8.24, .73, 5.02, 2.30, .62, "blue"),
        (7.22, 7.06, .77, 4.81, .14, .24, "ink"),
        (7.22, 6.97, .77, 4.43, .08, .08, "white"),
        (7.22, 8.99, 1.25, 4.76, .23, .27, "rust"),
    ]
    for i, z in enumerate(heights):
        x = 5.18 + i * 1.02
        parts.extend([
            (x, 8.53, (z + 1) / 2, .39, .47, z - 1, "metal"),
            (x, 8.79, 1.15, .23, .49, .43, "rust"),
            (x, 8.53, z - .51, .55, .62, .15, finish),
            (x, 7.92, z, .44, 1.72, .42, "metal"),
            (x, 7.06, z, .68, .64, .63, finish),
            (x, 6.63, z, .95, .36, .87, finish),
            (x, 6.43, z, .81, .09, .73, "ink"),
            (x, 6.36, z, .31, .07, .24, "metal"),
        ])
    return parts


def _relay_desk(trace):
    # Stepped insulators on the end cabinets, patch cords over the center
    # strip, and a fixed trace above the operator's keyboard.
    parts = [
        (7.22, 8.43, .54, 2.88, 2.20, 1.08, "blue"),
        (7.22, 7.96, 1.14, 3.00, 3.06, .17, "metal"),
        (7.22, 8.65, 1.95, 2.70, 1.41, 1.51, "cement"),
        (7.22, 7.91, 2.08, 2.37, .17, .94, "ink"),
        (7.22, 7.94, 1.40, 2.29, .15, .14, "metal"),
        (7.22, 6.94, 1.27, 2.06, .66, .10, "ink"),
        (7.22, 6.80, 1.34, 1.88, .21, .05, "bone"),
        (7.22, 8.96, 3.08, 4.07, .18, .18, "rust"),
    ]
    for i, height in enumerate(trace):
        parts.append((6.22 + .25 * i, 7.81, 2.08, .12, .08, height, "teal"))
    for x in (5.24, 9.20):
        parts.extend([
            (x, 8.34, 1.55, 1.25, 2.49, 3.10, "metal"),
            (x, 7.06, 1.52, 1.07, .13, 2.61, "ink"),
            (x, 8.34, 3.46, .34, .34, .86, "rust"),
            (x, 7.09, 2.30, .87, .42, .62, "blue"),
            (x, 6.85, 2.30, .67, .11, .36, "bone"),
            (x, 6.78, 2.30, .08, .07, .28, "red"),
        ])
        for z in (3.27, 3.48, 3.69):
            parts.append((x, 8.34, z, .84, .84, .10, "white"))
        for z in (.57, 1.00, 1.43):
            parts.append((x, 6.95, z, .80, .18, .11, "cement"))
    for x, z, color in ((6.48, 2.90, "red"), (7.22, 3.31, "ochre"), (7.96, 3.60, "teal")):
        parts.append((x, 8.96, z, .46, .09, .09, color))
        for offset in (-.19, .19):
            parts.append((x + offset, 8.96, (z + 2.65) / 2, .08, .08, z - 2.65, color))
    return parts


def _relay_choir():
    return _room(
        _horn_bank((2.04, 2.66, 3.50, 2.66, 2.04), "bone"),
        _relay_desk((.08, .14, .32, .51, .78, .51, .32, .14, .08)),
        _horn_bank((3.49, 3.08, 2.67, 2.26, 1.85), "teal"),
        _relay_desk((.21, .63, .36, .15, .08, .15, .36, .63, .21)),
    )


def _return_line(top, paint):
    # Insulated loop to a louvered service cabinet across the outer aisle.
    # The two drops straddle the cell center, with 3.35 m under the collars.
    parts = [
        (5.9, 9.4, .16, 1.64, .96, .32, "concrete"),
        (5.9, 9.4, 1.5, 1.36, .8, 2.36, "metal"),
        (5.9, 8.95, 1.5, 1.18, .1, 2.12, paint),
        (5.9, 8.86, 2.17, .84, .08, .24, "ink"),
        (5.67, 8.8, 2.17, .22, .04, .1, "amber"),
        (5.9, 9.4, 3.05, .36, .36, .74, "rust"),
        (5.9, 7.7, 3.6, .36, 2.02, .36, "bone"),
        (5.9, 6, (top + 3.42) / 2, .36, .36, 3.42 - top, "rust"),
    ]
    for z in (.75, .97, 1.19):
        parts.append((5.9, 8.86, z, .84, .08, .09, "ink"))
    for side in (-1, 1):
        parts.append((5.9, 7.7 + side * 1.08, 3.6, .5, .14, .5, "metal"))
        parts.append((5.9, 7.7 + side * 1.515, 3.6, .36, .73, .36, "bone"))
    return parts


def _receiver(paint, level):
    # A stepped pressure vessel with crimp bands and a protected sight tube.
    parts = _return_line(3.12, paint)
    parts.extend([
        (5.9, 6, .16, 2.54, 2.64, .32, "concrete"),
        (5.9, 6, .45, 1.54, 1.54, .26, "metal"),
        (5.9, 6, 2.78, 1.6, 1.6, .24, paint),
        (5.9, 6, 3.01, .9, .9, .22, "metal"),
    ])
    for z, height, finish in ((.67, .18, "metal"), (1.62, 1.72, paint), (2.57, .18, "metal")):
        lip = .04 if finish == "metal" else 0
        parts.append((5.9, 6, z, 2 + 2 * lip, 1.12, height, finish))
        for side in (-1, 1):
            parts.extend([
                (5.9, 6 + side * .68, z, 1.68 + 2 * lip, .24, height, finish),
                (5.9, 6 + side * (.9 + lip / 2), z, 1.12, .2 + lip, height, finish),
            ])
    parts.extend([
        (5.9, 4.93, 1.62, .46, .14, 1.66, "ink"),
        (5.9, 4.82, 1 + level / 2, .16, .08, level, "teal"),
        (5.9, 4.82, 1.03 + level, .2, .08, .06, "mint"),
    ])
    for z in (.94, 2.32):
        parts.append((5.9, 4.77, z, .54, .18, .12, "metal"))
    for i in range(5):
        parts.append((6.06, 4.84, 1.18 + i * .22, .09, .04, .035, "white"))
    return parts


def _plate_exchanger(paint, plates):
    # Compressed plate stack between two bolted cheeks, over a rusted drip pan.
    parts = _return_line(2.64, paint)
    parts.extend([
        (5.9, 6, .16, 2.56, 2.62, .32, "concrete"),
        (5.9, 6, .4, 2.4, 2.38, .16, "rust"),
        (5.9, 6, .49, 1.68, 2.2, .02, "ink"),
        (5.9, 6, 1.55, 1.72, 1.14, 1.52, "ink"),
        (5.9, 6, 2.45, 1.72, .66, .28, "metal"),
        (5.9, 6, 2.615, .6, .6, .05, "ochre"),
    ])
    for i in range(plates):
        x = 5.04 + (i + .5) * 1.72 / plates
        for side in (-1, 1):
            parts.append((x, 6 + side * .695, 1.55, .09, .25, 1.52, "cement"))
    for side in (-1, 1):
        x = 5.9 + side
        parts.extend([
            (x, 6, 1.56, .28, 2.1, 2.16, paint),
            (x + side * .19, 6, 1.55, .1, .84, .84, "metal"),
            (x + side * .28, 6, 1.55, .08, .52, .52, "rust"),
        ])
        for z in (.89, 2.2):
            parts.append((5.9, 6 + side * .92, z, 1.72, .12, .12, "metal"))
            for end in (-1, 1):
                parts.append((x + side * .19, 6 + end * .92, z, .1, .22, .22, "ochre"))
    return parts


def _condensate_court():
    return _room(
        _receiver("teal", 1.1),
        _plate_exchanger("blue", 9),
        _receiver("blue", .28),
        _plate_exchanger("teal", 7),
    )


_BUILDERS = {
    "Sump Gallery": _sump_gallery,
    "Lost Parcel Bay": _parcel_bay,
    "Relay Choir": _relay_choir,
    "Condensate Court": _condensate_court,
}


def scenery(name: str) -> list[tuple]:
    """Fresh center-based (x, y, z, dx, dy, dz, color) boxes, empty off-wing."""
    build = _BUILDERS.get(name)
    return build() if build else []

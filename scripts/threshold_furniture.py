"""Misplaced office furniture. Local box centers and full dimensions in meters."""


def _back(x, z, reach, cloth):
    # Only the padded back and the ends of the armrests escaped the paper.
    y = -reach
    yield x, y, z, .56, .094, .60, "metal"
    yield x, y-.061, z+.071, .49, .077, .386, cloth
    yield x, y-.073, z-.192, .46, .104, .109, cloth
    yield x, y+.025, z-.292, .104, .073, .28, "ink"
    yield x, y/2, z-.409, .116, reach, .061, "metal"
    yield x, y-.027, z-.376, .055, .051, .047, "ink"
    for side in (-1, 1):
        yield x+side*.143, y-.100, z+.065, .009, .009, .344, "ink"
        yield x+side*.108, y, z+.336, .022, .030, .106, "cement"
        yield x+side*.284, y/2-.066, z-.208, .062, reach+.098, .042, "ink"
        yield x+side*.270, y-.01, z-.239, .044, .072, .072, "metal"
    yield x, y-.015, z+.431, .362, .108, .137, cloth


def _table(side, z):
    # Matching cut edges on opposite faces; the two halves disagree on height.
    yield 0, side*.511, z, 2.36, .866, .074, "skirting"
    yield 0, side*.508, z+.042, 2.338, .850, .014, "bone"
    yield 0, side*.946, z-.003, 2.34, .013, .021, "trim_zero"
    yield 0, side*.810, z-.098, 2.066, .062, .124, "olive"
    for x in (-1.01, 1.01):
        yield x, side*.467, z-.094, .068, .781, .12, "olive"
        yield x, side*.818, z-.386, .081, .081, .696, "metal"
        yield x, side*.818, z-.717, .090, .090, .069, "ink"
        yield x, side*.862, z-.105, .029, .012, .027, "cement"
    # One open drawer with a recessed pull, its rails disappearing into plaster.
    yield -.52, side*.613, z-.152, .66, 1.063, .033, "skirting"
    for x in (-.831, -.209):
        yield x, side*.61, z-.095, .024, 1.052, .109, "trim_zero"
    yield -.52, side*1.156, z-.109, .688, .045, .162, "olive"
    yield -.52, side*1.182, z-.099, .214, .012, .052, "ink"
    yield -.52, side*1.195, z-.082, .222, .026, .015, "cement"
    for i, color in enumerate(("rust", "white", "bone", "white")):
        yield .49+.018*i, side*(.23+.024*i), z+.056+.012*i, .32, .42, .012, color


def _inverted_chair(x, y, z, cloth):
    # Legs lead up into the next seat. The hanging back faces the aisle.
    yield x, y, z, .535, .497, .047, "metal"
    yield x, y, z-.046, .510, .472, .061, cloth
    for dx in (-.235, .235):
        for dy in (-.209, .209):
            yield x+dx, y+dy, z+.212, .033, .033, .44, "metal"
            yield x+dx, y+dy, z+.423, .042, .042, .043, "ink"
        yield x+dx, y-.209, z-.239, .029, .035, .493, "metal"
        yield x+dx, y, z+.162, .023, .437, .024, "metal"
        yield x+dx*.84, y-.248, z-.416, .019, .012, .019, "cement"
    yield x, y-.209, z-.39, .498, .068, .202, cloth
    yield x, y-.208, z-.493, .504, .072, .018, "ink"


def scenery():
    """Yield the partition and its three vignettes, centered on the wall."""
    yield 0, 0, 1.39, 10., .18, 2.78, "wallpaper"
    yield 0, 0, .054, 10.029, .209, .108, "skirting"

    for x, z, reach, cloth in ((-4.29, 1.04, .16, "olive"),
                                (-3.43, 1.23, .29, "teal"),
                                (-2.57, 1.53, .42, "teal"),
                                (-1.71, 1.96, .56, "olive")):
        yield from _back(x, z, reach, cloth)

    yield from _table(-1, 1.27)
    yield from _table(1, 1.72)

    for i, cloth in enumerate(("rust", "olive", "olive", "teal")):
        yield from _inverted_chair(2.45+.104*i, -.96+.132*i, 2.35-.245*i, cloth)
    for i, cloth in enumerate(("teal", "rust")):
        yield from _inverted_chair(3.94-.086*i, -.60-.14*i, 2.35-.254*i, cloth)

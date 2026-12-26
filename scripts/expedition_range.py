"""Security training annex. World meters, box centers and full dimensions."""

if __package__:
    from .service_halls_plan import CELL, RANGE
else:
    from service_halls_plan import CELL, RANGE


# The loan interaction is on the visitor side of the counter, facing +Y.
_X, _Y = RANGE[0] * CELL, RANGE[1] * CELL
BENCH = (_X - 16, _Y + 4)
FIRING_LINE = (_X - 8, _Y)
TARGETS = [(_X + 15, _Y + offset, 1.58) for offset in (-2.5, 0, 2.5)]
PLATE = [
    (0, 0, 0, .10, 1.12, 1.52, "white"),
    (-.06, 0, 0, .025, .57, .57, "red"),
    (-.08, 0, 0, .02, .19, .19, "ink"),
    (0, 0, .79, .12, 1.2, .08, "ochre"),
    (0, 0, -1.15, .1, .12, .8, "metal"),
]


def inside(x, y):
    return abs(x - _X) < 20 and abs(y - _Y) < 12


def _loan_counter():
    x, y = BENCH
    yield x, y + 1.55, .5, 4.8, 1, 1, "blue"
    yield x, y + 1.55, 1.06, 5.2, 1.3, .12, "metal"
    yield x, y + .86, 1.06, 5.2, .08, .12, "ochre"
    yield x, y + 1.01, .18, 4.8, .08, .36, "ink"
    # A receipt book, its carbon copy and a pair of scuffed loan cases.
    yield x, y + 1.3, 1.16, .58, .48, .08, "bone"
    yield x, y + 1.3, 1.21, .56, .46, .02, "white"
    yield x + .53, y + 1.22, 1.13, .32, .4, .02, "teal"
    for side in (-1, 1):
        cx = x + side * 1.55
        yield cx, y + 1.6, 1.26, 1, .56, .28, "olive"
        yield cx, y + 1.6, 1.45, 1.04, .6, .1, "ink"
        for offset in (-.32, .32):
            yield cx + offset, y + 1.26, 1.34, .1, .08, .24, "metal"

    # Pegboard behind the counter. Two sets of ear defenders are still out.
    rack_y = y + 6
    yield x, rack_y, 1.5, 5.2, .32, 3, "ink"
    yield x, rack_y - .25, 1.96, 5, .18, 1.72, "blue"
    yield x, rack_y - .5, 3.1, 5.4, 1.4, .2, "metal"
    yield x, rack_y - 1, 2.96, 4.8, .18, .08, "glow"
    for i in range(6):
        cx = x - 2 + .8 * i
        yield cx, rack_y - .5, 2.38, .1, .32, .08, "metal"
        yield cx, rack_y - .38, 1.42, .38, .08, .12, "red" if i in (1, 4) else "bone"
        if i in (1, 4):
            continue
        yield cx, rack_y - .52, 2.46, .48, .14, .08, "ink"
        for side in (-1, 1):
            yield cx + side * .2, rack_y - .52, 2.29, .08, .14, .26, "ink"
            yield cx + side * .2, rack_y - .52, 2.03, .18, .28, .26, "ochre"


def _lanes():
    x, y = FIRING_LINE
    # Short partitions leave the central bay a full fan of sight to all
    # three targets. Beyond them only painted lines divide the lanes.
    for offset in (-3.4, -1.25, 1.25, 3.4):
        edge = y + offset
        color = "ochre" if abs(offset) > 3 else "white"
        yield x + 1, edge, .12, 3, .28, .24, "ink"
        yield x + 1, edge, 1.12, 2.8, .16, 1.76, "blue"
        yield x + 1, edge, 2.05, 2.8, .24, .1, "metal"
        yield x - .45, edge, 1.12, .1, .2, 1.76, color
        yield x + 13.5, edge, .009, 22, .12, .018, color

    for _, lane, _ in TARGETS:
        yield x - .85, lane, .009, 1.5, 1.36, .018, "ink"
        yield x, lane, .009, .2, 1.48, .018, "ochre"
        for side in (-1, 1):
            yield x - .6, lane + side * .25, .024, .44, .12, .012, "bone"
        for interval in (5, 10, 15, 20):
            yield x + interval, lane, .009, .12, .7, .018, "white"

    # Three dark acoustic baffles with bright leading edges. The hangers
    # sit between the shell's cable trays and the columns on the 8 m grid.
    for dx in (5.5, 13.5, 21.5):
        for side in (-1, 1):
            yield x + dx, y + side * 2.5, 4, .12, .12, .8, "metal"
        yield x + dx, y, 3.39, .74, 7.4, .42, "ink"
        yield x + dx - .41, y, 3.53, .08, 7.4, .08, "ochre"
        yield x + dx, y, 3.14, .2, 6.8, .08, "glow"


def _backstop():
    # Continuous ribbed rubber wall, deliberately no target silhouettes.
    x, y = _X + 19, _Y
    yield x, y, 1.8, .6, 12, 3.6, "metal"
    for i in range(-5, 6):
        yield x - .46, y + i, 1.8, .32, .96, 3.4, "ink"
    for side in (-1, 1):
        yield x - .54, y + side * 5.74, 1.8, .48, .48, 3.6, "ochre"
        yield x - .83, y + side * 5.74, 3.16, .1, .32, .36, "amber"
    yield x - .84, y, .24, .44, 10.96, .48, "metal"


def _ready_area():
    # Steel kit lockers opposite a slatted waiting bench. One empty locker
    # has its door missing, leaving a bare shelf and a single return tag.
    x, y = FIRING_LINE
    for i in range(6):
        cx = x + i * 1.04
        yield cx, y + 10, 1.12, 1, 1.2, 2.24, "ink"
        if i == 2:
            yield cx, y + 9.1, 1.68, 1, .6, .08, "metal"
            yield cx, y + 8.76, 1.54, .18, .08, .28, "red"
            continue
        yield cx, y + 9.32, 1.12, .94, .16, 2.12, "olive"
        yield cx - .32, y + 9.18, 1, .08, .12, .4, "metal"
        for height in (1.7, 1.84):
            yield cx, y + 9.21, height, .58, .06, .08, "ink"
    for dx in (-1, 2.5, 6):
        yield x + dx, y - 9.5, .22, .32, 1, .44, "metal"
    for dy in (-.36, 0, .36):
        yield x + 2.5, y - 9.5 + dy, .5, 8, .32, .12, "rust"


def scenery() -> list[tuple]:
    """Return static world boxes only; the expedition owns signs and moving targets."""
    return [*_loan_counter(), *_lanes(), *_backstop(), *_ready_area()]

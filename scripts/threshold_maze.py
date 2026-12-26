"""Four independent yellow-office annexes. Absolute XY, floor-relative Z, metres."""

from collections import defaultdict
from random import Random


SIZE = 31
STEP = 18
NORTH = -228
HEIGHT = 2.78
WIDTH = SIZE * STEP
# Keep the east wall west of the Level 1 ticket booth and its access route.
EAST = STEP / 2
WEST = EAST - WIDTH
MID = (WEST + EAST) / 2
SOUTH = NORTH - WIDTH
ENTRY = (SIZE - 1, 0)
_SEEDS = (17209, 40977, 64101, 87719)


def center(cell):
    i, j = cell
    return (i - ENTRY[0]) * STEP, NORTH - (j + .5) * STEP


def _plan(layer, rng):
    # A backtracking tree guarantees that even the most isolated suite has
    # a route home. Use ordered candidates, never a set's iteration order.
    graph = {(i, j): set() for j in range(SIZE) for i in range(SIZE)}

    def join(a, b):
        graph[a].add(b)
        graph[b].add(a)

    stack = [ENTRY]
    while stack:
        i, j = cell = stack[-1]
        choices = [p for p in ((i-1, j), (i+1, j), (i, j-1), (i, j+1))
                   if p in graph and not graph[p] and p != ENTRY]
        if not choices:
            stack.pop()
            continue
        nxt = rng.choice(choices)
        join(cell, nxt)
        stack.append(nxt)

    # Offset galleries never form a direct perimeter bypass. Each of the
    # four districts also has a broad open-plan pool among the smaller rooms.
    halls = {}
    pools = {}
    for district, (x0, y0) in enumerate(((1, 2), (16, 2), (1, 16), (16, 16))):
        horizontal = (district + layer) % 2 == 0
        offset = rng.choice((2, 10))
        line = [(x0+k, y0+offset) if horizontal else (x0+offset, y0+k)
                for k in range(13)]
        for a, b in zip(line, line[1:]):
            join(a, b)
        halls.update((cell, horizontal) for cell in line)
        across, deep = ((5, 4), (4, 3), (3, 3), (3, 2))[layer]
        start = rng.randrange(1, 13-across)
        edge = 6 if offset == 2 else 1
        for u in range(start, start+across):
            for v in range(edge, edge+deep):
                cell = (x0+u, y0+v) if horizontal else (x0+v, y0+u)
                pools[cell] = district

    closed = []
    for cell in graph:
        i, j = cell
        for other in ((i+1, j), (i, j+1)):
            if other not in graph or other in graph[cell]:
                continue
            if cell in pools and pools[cell] == pools.get(other):
                join(cell, other)
            else:
                closed.append((cell, other))
    for a, b in rng.sample(closed, (240, 145, 72, 18)[layer]):
        join(a, b)
    return graph, halls, pools


def _partition(x, y, w, d):
    yield x, y, HEIGHT/2, w, d, HEIGHT, "wallpaper"
    # Thicken across the wall only: the clear width at a jamb stays exact.
    across_x, across_y = int(w <= d), int(d <= w)
    yield x, y, .054, w + .03*across_x, d + .03*across_y, .108, "skirting"
    if max(w, d) >= STEP:
        yield x, y, HEIGHT-.028, w+.018*across_x, d+.018*across_y, .056, "trim_zero"


def _shell():
    # Large coplanar tiles, no shaft geometry or floor discontinuities.
    tile = WIDTH / 9
    for i in range(9):
        for j in range(9):
            x, y = WEST+(i+.5)*tile, NORTH-(j+.5)*tile
            yield x, y, -.095, tile, tile, .19, "carpet"
            yield x, y, HEIGHT+.07, tile, tile, .14, "acoustic"

    for edge in (WEST, EAST):
        yield from _partition(edge, (NORTH+SOUTH)/2, .18, WIDTH)
        yield from _partition((edge+(-2 if edge<0 else 2))/2, NORTH, abs(edge)-2, .18)
    yield from _partition(MID, SOUTH, WIDTH, .18)
    for i in range(1, SIZE*6):
        yield WEST+3*i, (NORTH+SOUTH)/2, HEIGHT-.009, .023, WIDTH, .018, "trim_zero"
        yield MID, NORTH-3*i, HEIGHT-.010, WIDTH, .023, .020, "trim_zero"


def _walls(layer, rng, graph, halls, pools):
    # Accumulate by wall axis, then merge abutting segments before adding
    # skirting. This saves thousands of instances in the denser annexes.
    lines = defaultdict(list)
    for cell, neighbors in graph.items():
        i, j = cell
        x, y = center(cell)
        for other, horizontal, fixed, mid in (
            ((i+1, j), False, x+9, y), ((i, j+1), True, y-9, x)
        ):
            if other not in graph:
                continue
            line = lines[horizontal, fixed]
            if other not in neighbors:
                line.append((mid-9, mid+9))
            elif cell in pools and pools[cell] == pools.get(other):
                continue
            else:
                # Leave every open edge traversable on its centre line.
                gap = rng.uniform(2.0, 5.0) - .30*layer
                if cell in halls and other in halls:
                    gap = 2.35
                returns = rng.random()
                if returns < .25 + .16*layer:
                    line.extend(((mid-9, mid-gap), (mid+gap, mid+9)))
                elif returns < .81 + .05*layer:
                    line.append((mid-9, mid-gap) if rng.randrange(2) else (mid+gap, mid+9))
    for (horizontal, fixed), pieces in lines.items():
        merged = []
        for a, b in sorted(pieces):
            if merged and a <= merged[-1][1]:
                merged[-1] = merged[-1][0], b
            else:
                merged.append((a, b))
        for a, b in merged:
            if horizontal:
                yield from _partition((a+b)/2, fixed, b-a, .16)
            else:
                yield from _partition(fixed, (a+b)/2, .16, b-a)


def _interior(layer, rng, cell, halls, pools):
    x, y = center(cell)
    if layer == 0 and cell == ENTRY:
        # The court reads through a domestic-sized opening before the reveal.
        # The center route through the entry cell is to the west, not the east.
        for s in (-1,1):
            yield from _partition(1.25,y+s*4.9,.18,7.76)
        yield 1.25,y,2.51,.18,2.04,.54,"wallpaper"
    if cell in halls:
        # Interrupted parallel walls frame a 216 m line of sight. At the
        # middle of each bay both lateral passages remain clear.
        for sign in (-1, 1):
            offset = sign * 2.35
            if halls[cell]:
                yield from _partition(x+sign*4.5, y+offset, 6.2, .20)
            else:
                yield from _partition(x+offset, y+sign*4.5, .20, 6.2)
        return
    if cell in pools:
        if pools[cell] % 2:
            for sign in (-1, 1):
                yield from _partition(x+sign*6, y+6, .83, .83)
        return

    # Freestanding returns and piers live in the quadrants, separated
    # from every boundary by a walkable gap; no accidental sealed closets.
    a, b = rng.choice((-1, 1)), rng.choice((-1, 1))
    kind = rng.random()
    if kind < .23 - .06*layer:
        yield from _partition(x+6*a, y+3*b, rng.choice((.62, 1.1, 1.6)), .74)
    elif kind < .67 - .09*layer:
        reach = rng.uniform(3.2, 5.8)
        yield from _partition(x+a*(7-reach/2), y+b*7, reach, .21)
        yield from _partition(x+a*7, y+b*(7-reach/2), .21, reach)
    else:
        offset = rng.uniform(1.45, 3.0) - .10*layer
        for sign in (-1, 1):
            u, v = sign*offset, sign*4.5*b
            if a > 0:
                yield from _partition(x+u, y+v, .23, rng.uniform(4.2, 6.5))
            else:
                yield from _partition(x+v, y+u, rng.uniform(4.2, 6.5), .23)
        if layer and rng.random() < .19*layer:
            yield from _partition(x+6, y-6*b, .64, .64)


def scenery(layer):
    """Yield (x, y, z, width, depth, height, finish) boxes for one annex."""
    if type(layer) is not int or not 0 <= layer < len(_SEEDS):
        raise ValueError("Expected an annex layer from 0 to 3")
    rng = Random(_SEEDS[layer])
    graph, halls, pools = _plan(layer, rng)
    yield from _shell()
    yield from _walls(layer, rng, graph, halls, pools)
    for cell in graph:
        x, y = center(cell)
        yield from _interior(layer, rng, cell, halls, pools)
        if cell in halls or rng.random() < .09:
            w, d = (.36, 18) if halls.get(cell, False) else (18, .36)
            yield x, y, HEIGHT-.16, w, d, .32, "wallpaper"
            yield x, y, HEIGHT-.327, w, d, .014, "trim_zero"
        horizontal = halls[cell] if cell in halls else rng.randrange(2)
        w, d = (2.32, .48) if horizontal else (.48, 2.32)
        for dx in (-4.5, 4.5):
            for dy in (-4.5, 4.5):
                finish = "ballast_dim" if rng.random() < .08+.08*layer else "ballast"
                yield x+dx, y+dy, HEIGHT-.029, w, d, .058, finish

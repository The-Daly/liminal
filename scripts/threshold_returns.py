"""Unoccupied Level 0 partitions. World metres, including the layer drop."""

from random import Random

import threshold_maze as maze


def _box(left, right, near, far, bottom, top, key):
    return ((left+right)/2, (near+far)/2, (bottom+top)/2,
            right-left, far-near, top-bottom, key)


def _panel(left, right, near, far, paper, height=None):
    # The plinth wraps both exposed jambs. Bury the paper in the profile
    # instead of sharing the skirting's bottom or the ceiling's top plane.
    yield _box(left, right, near, far, .075 if height else .081,
               height or maze.HEIGHT+.011, paper)
    yield _box(left-.019, right+.019, near-.019, far+.019,
               -.006 if height else -.003, .128 if height else .121, "skirting")
    if height:
        yield _box(left-.012, right+.012, near-.012, far+.012,
                   height-.055, height+.006, "skirting")
        yield _box(left-.035, right+.035, near-.035, far+.035,
                   height-.004, height+.032, "skirting")


def _bulkhead(left, right, front, bottom):
    # Set the fascia back from the lip. The narrow dark reveal has depth;
    # the light grid continues above, with no lens buried in this drop.
    yield _box(left, right, front, front+.94, bottom+.155, 2.795, "acoustic")
    yield _box(left+.035, right-.035, front+.165, front+.69,
               bottom+.093, bottom+.177, "skirting")
    yield _box(left+.012, right-.012, front+.067, front+.775,
               bottom, bottom+.112, "paper_pale")


def _approach():
    # First sightline from (0,-123). The double return leaves the station
    # dogleg and sweep to the east bridge open, even at the timber nosing.
    yield from _panel(-2.94, -2.52, -120.39, -116.84, "paper_pale")
    yield from _panel(-2.54, -1.14, -120.02, -119.78, "paper_pale", 1.105)
    yield from _bulkhead(-2.55, 2.935, -120.43, 2.315)
    yield from _panel(2.63, 2.94, -116.48, -114.21, "paper_pale")
    yield from _panel(1.36, 2.65, -114.78, -114.57, "wallpaper", .975)
    # A short, interrupted chair rail dies into the existing right return.
    yield _box(2.607, 2.646, -116.44, -114.75, .921, .956, "skirting")

    # Seen from the OFFICE jambs, the near pattern slips across a pale
    # second plane as the player rounds the corner towards the station.
    yield from _panel(-2.83, -2.33, -110.44, -108.053, "wallpaper")
    yield from _panel(-2.36, -.22, -109.79, -109.55, "paper_pale", 1.075)
    yield from _panel(2.34, 2.65, -109.95, -108.053, "paper_pale")
    yield from _bulkhead(-2.39, 2.39, -110.80, 2.405)


def _cut(style, shift, lift):
    """One open quadrant, viewed along +v. Leave the other three unclaimed."""
    if style == 0:
        # A short sightline above the wood, a long one alongside the fin.
        yield from _panel(6.41, 6.79, 1.81, 6.96, "paper_pale")
        yield from _panel(1.86+shift, 6.43, 2.20, 2.42, "wallpaper", 1.13+lift)
        yield from _bulkhead(1.64, 6.44, 1.87, 2.36+lift)
    elif style == 1:
        # Thick offset cheeks under one lintel. The far blade only obscures
        # half the opening: a sidestep shows ordinary, empty carpet beyond.
        yield from _panel(1.74, 2.94+shift, 1.97, 2.37, "wallpaper")
        yield from _panel(5.54, 6.88, 1.78, 2.78, "paper_pale")
        yield from _bulkhead(2.89+shift, 5.59, 1.83, 2.27+lift)
        yield from _panel(3.91+shift, 6.72, 6.33, 6.59, "wallpaper")
    elif style == 2:
        # Parallel screens of unequal height, open at opposite ends.
        yield from _panel(1.83, 2.10, 2.52+shift, 6.97, "wallpaper")
        yield from _panel(6.25, 6.46, 1.74, 5.57-shift, "paper_pale", 1.025+lift)
        yield from _bulkhead(2.06, 6.96, 6.02, 2.405+lift)
    else:
        # An occasional deep, empty recess. The service prop is separate.
        yield from _panel(1.89, 6.94, 6.49, 6.78, "paper_pale")
        yield from _panel(2.14, 2.54, 1.95, 5.03, "wallpaper")
        yield from _panel(5.94, 6.82, 2.66+shift, 3.13+shift, "paper_pale")
        yield from _bulkhead(2.18, 6.82, 5.91, 2.32+lift)


def _reserved(layer):
    import crash_site
    import ingress_sites as ingress
    import outpost_site
    import threshold_furniture
    import threshold_stack
    from office_traces import TRACES

    points = [(x, y) for _, x, y, _ in threshold_furniture.offices(layer)]
    points.extend((x, y) for _, _, x, y in threshold_stack.fixtures(layer))
    sites = (*ingress.SCENES, *ingress.LOCKERS, *ingress.FINDS.values(),
             crash_site.SITE, outpost_site.SITE)
    points.extend((s.x, s.y) for s in sites if s.layer == layer)
    points.extend(s.target for s in TRACES.values() if s.layer == layer)
    return {maze.ENTRY, *(_cell(x, y) for x, y in points)}


def _cell(x, y):
    return int((x-maze.WEST)/maze.STEP), int((maze.NORTH-y)/maze.STEP)


def _bays(layer):
    # Respect the seeded floor without consuming its decoration RNG. Existing
    # interior walls mark every quadrant they touch; perimeter walls start
    # outside +/-8 m. Do not narrow galleries or fill the open-plan pools.
    _, halls, pools = maze._plan(layer, Random(maze._SEEDS[layer]))
    skip = _reserved(layer) | halls.keys() | pools.keys()
    busy = set()
    for x, y, z, w, d, h, key in maze.scenery(layer):
        if key != "wallpaper" or h < 2:
            continue
        cell = _cell(x, y)
        cx, cy = maze.center(cell)
        if abs(x-cx) > 8 or abs(y-cy) > 8:
            continue
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            if sx*(x-cx)+w/2 > 0 and sy*(y-cy)+d/2 > 0:
                busy.add((cell, sx, sy))

    rng = Random(7319+layer)
    for j in range(maze.SIZE):
        for i in range(maze.SIZE):
            cell = i, j
            if cell in skip:
                continue
            if not layer and cell == (29, 0):
                # The first bay west of the window. Two distinct depth planes.
                yield cell, 1, 1, False, 0, .16, -.04
                yield cell, -1, 1, False, 1, -.12, .05
                continue
            if rng.random() > (.205, .175, .15, .12)[layer]:
                continue
            free = [(a, b) for a in (-1, 1) for b in (-1, 1) if (cell, a, b) not in busy]
            if free:
                sx, sy = rng.choice(free)
                style = rng.choice((0, 0, 1, 1, 2, 2, 3 if rng.random() < .28 else 1))
                yield (cell, sx, sy, rng.choice((True, False)), style,
                       rng.uniform(-.18, .51), rng.uniform(-.09, .09))


def partitions(layer):
    """All office partitions, in stable map build order."""
    from threshold_suites import pieces as suites

    if layer:
        yield from suites(layer)
    yield from pieces(layer)


def pieces(layer):
    """Yield world (x,y,z,width,depth,height,finish); no extra Z offset."""
    from threshold import DEPTH

    if type(layer) is not int or layer not in range(4):
        raise ValueError("Expected an office layer from 0 to 3")
    if not layer:
        yield from _approach()
    for cell, sx, sy, swap, style, shift, lift in _bays(layer):
        cx, cy = maze.center(cell)
        for u, v, z, w, d, h, key in _cut(style, shift, lift):
            if swap:
                u, v, w, d = v, u, d, w
            yield cx+sx*u, cy+sy*v, z-layer*DEPTH, w, d, h, key

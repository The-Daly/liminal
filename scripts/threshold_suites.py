"""Vacant suites on the three lower Level 0 landings. World metres, Z up."""

from math import floor

from threshold import DEPTH, EDGE, HEIGHT, STEP


def _course(bounds, bottom, top, finish, lip=0.):
    west, east, south, north = bounds
    return ((west+east)/2, (south+north)/2, (bottom+top)/2,
            east-west+2*lip, north-south+2*lip, top-bottom, finish)


def _between(low, high, origin):
    # Landing ceiling runners are 17 mm wide, on the 6 m bay centres.
    for i in range(floor((low-origin)/STEP), floor((high-origin)/STEP)+1):
        centre = origin + STEP*i
        a, b = max(low, centre+.0085), min(high, centre+STEP-.0085)
        if a < b:
            yield a, b


def _to_ceiling(bounds, bottom, finish):
    # Notch just the top moulding, leaving the overhead grid continuous.
    seat = HEIGHT-.019
    yield _course(bounds, bottom, seat, finish)
    west, east, south, north = bounds
    for a, b in _between(west, east, 0.):
        for c, d in _between(south, north, EDGE-STEP/2):
            yield _course((a,b,c,d), seat, HEIGHT, "trim_zero")


def _wall(bounds, paper="wallpaper", *, rail=False):
    # Stack the courses edge to edge; the plinth wraps even the short ends.
    yield _course(bounds, 0., .114, "skirting", .018)
    if rail:
        yield _course(bounds, .114, .89, paper)
        yield _course(bounds, .89, .932, "skirting", .014)
        yield from _to_ceiling(bounds, .932, paper)
    else:
        yield from _to_ceiling(bounds, .114, paper)


def _sill(bounds, paper):
    # The pawn is a 35 cm sphere at eye height (1.58 m). The wall itself
    # must catch the pawn, not just a thin projecting moulding.
    yield _course(bounds, 0., .114, "skirting", .018)
    yield _course(bounds, .114, 1.285, paper)
    yield _course(bounds, 1.285, 1.314, "trim_zero", .023)
    yield _course(bounds, 1.314, 1.357, "skirting", .071)


def _window(left, right, y, divider):
    span = left, right, y-.126, y+.126
    yield from _sill(span, "wallpaper")
    for a, b in ((left+.34, divider-.056), (divider+.056, right-.73)):
        yield _course((a,b,y-.009,y+.009), 1.357, 2.286, "office_glass")
    for a, b in ((left, left+.34), (divider-.056, divider+.056), (right-.73, right)):
        yield _course((a,b,y-.126,y+.126), 1.357, 2.286, "paper_pale")
        for x in (a, b):
            yield _course((x-.021,x+.021,y-.154,y-.126), 1.357, 2.286, "skirting")
            yield _course((x-.021,x+.021,y+.126,y+.154), 1.357, 2.286, "skirting")
    yield _course(span, 2.286, 2.32, "skirting", .036)
    yield from _to_ceiling((left,right,y-.14,y+.14), 2.32, "paper_pale")


def _beam(bounds, bottom):
    # Thin recessed joint between the paper fascia and the stepped underside.
    yield from _to_ceiling(bounds, bottom+.108, "paper_pale")
    yield _course(bounds, bottom+.071, bottom+.108, "skirting", -.045)
    yield _course(bounds, bottom, bottom+.071, "acoustic", -.018)


def _reception():
    # The two lights behind the aperture belong to the next room. The broad
    # reveal ends short of a second screen, leaving both ways round it open.
    yield from _window(31.55, 41.82, -150.61, 38.18)
    yield from _wall((31.55, 36.22, -156.55, -156.24), "paper_pale")
    yield from _wall((43.88, 44.29, -156.57, -148.74), rail=True)
    yield from _sill((23.19, 28.54, -151.44, -151.19), "paper_pale")
    yield from _wall((19.85, 20.68, -155.92, -149.31))

    # In the west only the lower counter survives. An offset return hides
    # one end from the central aisle; the other opens onto bare carpet.
    yield from _sill((-26.75, -15.06, -185.94, -185.65), "wallpaper")
    yield from _wall((-31.91, -31.17, -191.91, -181.72), "paper_pale", rail=True)
    yield from _wall((-19.75, -10.35, -190.97, -190.63), rail=True)
    yield from _wall((-13.56, -13.1, -184.47, -179.96), "paper_pale")

    # A smaller reverse-facing hatch well away from the first counter.
    yield from _window(-42.21, -35.79, -96.42, -40.34)
    yield from _wall((-38.36, -29.51, -102.02, -101.71))
    yield from _wall((-26.98, -26.54, -102.69, -95.64), "paper_pale")


def _conference():
    # Long, empty centre. Two breaks in the side walls do not face one
    # another. The plain end plane has a deep reveal, not a lit exit.
    for bounds in ((-34.8,-22.77,-174.37,-174.07), (-19.06,-10.29,-174.37,-174.07),
                   (-34.8,-29.83,-162.31,-161.96), (-26.08,-12.84,-162.31,-161.96)):
        yield from _wall(bounds, rail=True)
    yield from _wall((-35.04,-34.61,-171.85,-164.52), "paper_pale", rail=True)
    yield from _wall((-10.33,-9.54,-165.74,-162.05), "paper_pale")
    yield from _wall((-10.33,-9.54,-171.29,-169.89))
    # Between banks of real fixtures. Decreasing spans and a change in
    # which edge is low make the long ceiling read differently in reverse.
    for x, south, north, width, low in (
            (-32.86,-173.97,-162.43,1.72,2.255),
            (-26.79,-173.97,-164.32,1.18,2.384),
            (-20.91,-170.88,-162.43,.82,2.46),
            (-14.77,-173.97,-166.1,.51,2.51)):
        yield from _beam((x-width/2,x+width/2,south,north), low)

    # The eastern approach has the same moulding but no enclosed hall.
    yield from _wall((12.97, 25.8, -190.37, -190.02), "paper_pale", rail=True)
    yield from _wall((26.88, 27.45, -187.68, -179.52), rail=True)
    yield from _wall((31.52, 39.93, -181.21, -180.86), "paper_pale")
    yield from _beam((29.12, 41.84, -186.41, -185.76), 2.37)
    yield from _wall((32.55, 33.21, -192.28, -188.4))
    yield from _wall((12.85, 13.21, -185.97, -180.77))


def _screens():
    # Looking west from the final switchback: an interrupted arcade. The
    # apparent column on one side resolves into a long blade from the other.
    for x, w, south, north, paper in (
            (40.23,1.25,-191.19,-184.97,"wallpaper"),
            (35.07,.46,-181.74,-178.96,"paper_pale"),
            (31.17,.74,-187.3,-184.59,"paper_pale"),
            (27.38,1.74,-181.08,-179.3,"wallpaper"),
            (22.71,.41,-192.71,-185.28,"wallpaper"),
            (19.47,.71,-183.76,-179.68,"paper_pale"),
            (15.07,2.15,-187.31,-185.46,"wallpaper"),
            (10.29,.44,-185.42,-179.65,"wallpaper")):
        yield from _wall((x-w/2,x+w/2,south,north), paper)
    yield from _sill((25.83, 37.32, -191.38, -191.12), "paper_pale")

    # The bottom floor has no west shaft. Let a few unusually deep piers
    # frame the broad unbroken pool of light that replaces it.
    for bounds, paper in (
            ((-44.16,-41.29,-136.77,-136.28), "paper_pale"),
            ((-38.42,-37.83,-132.21,-118.58), "wallpaper"),
            ((-35.39,-29.42,-116.07,-115.44), "paper_pale"),
            ((-32.97,-31.32,-135.73,-133.27), "wallpaper"),
            ((-28.68,-28.29,-130.31,-121.32), "paper_pale"),
            ((-24.85,-19.42,-139.12,-138.84), "wallpaper"),
            ((-22.82,-21.94,-128.15,-126.33), "wallpaper"),
            ((-17.25,-16.62,-124.57,-110.31), "wallpaper"),
            ((-14.88,-10.27,-132.65,-132.08), "paper_pale")):
        yield from _wall(bounds, paper)


def pieces(layer):
    """Yield (x, y, z, width, depth, height, finish) with the drop applied once."""
    if type(layer) is not int or layer not in range(4):
        raise ValueError("Expected an office layer from 0 to 3")
    if layer:
        for x, y, z, w, d, h, key in (_reception, _conference, _screens)[layer-1]():
            yield x, y, z-layer*DEPTH, w, d, h, key

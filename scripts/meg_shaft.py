"""Containment bay in station-local metres. North is -Y; the shell owns the cut."""

WEST, EAST = 13.8, 17.1
NORTH, SOUTH = -10.4, -7.85
CX, CY = (WEST + EAST) / 2, (NORTH + SOUTH) / 2
WIDTH, DEPTH = EAST - WEST, SOUTH - NORTH
LADDER_Y = NORTH + .13
EYE = 1.58

# Keep the southwest stand east of the door swing; the west aisle is the
# approach from research. Each head faces inward along its local X axis.
_STANDS = ((12.40, -12.06, 1), (18.51, -12.06, -1),
           (13.70, -5.27, 1), (18.51, -5.27, -1))


def props():
    # The five-metre service ladder has its feet at the pivot, cleats on -X.
    # Rotate the cleats onto the north liner, leaving a metre of grab rail.
    yield "ServiceLadder", CX, LADDER_Y, -4., 90.


def _block(x, y, w, d):
    return x, y, EYE, w, d, .4, "SetCollision"


def _lining():
    # Face the slab cut from inside. Recess the dark backing to the foot of
    # the ladder, not the floor plane, so the returns have real parallax.
    yield CX, CY, -3.99, WIDTH, DEPTH, .02, "void"
    for side in (-1, 1):
        x = CX + side * (WIDTH / 2 - .02)
        y = CY + side * (DEPTH / 2 - .02)
        yield x, CY, -2., .04, DEPTH, 4., "metal"
        yield CX, y, -2., WIDTH - .08, .04, 4., "metal"
        for z in (-.18, -1.32, -2.57, -3.82):
            yield x - side * .029, CY, z, .025, DEPTH - .08, .065, "ink"
            yield CX, y - side * .029, z, WIDTH - .13, .025, .065, "ink"
        for offset in (-.78, .78):
            yield x - side * .035, CY + offset, -2., .042, .055, 3.98, "roof"
            yield CX + offset, y - side * .035, -2., .055, .042, 3.98, "roof"
        # Hooded work strips at depth, not a lit platform or a second route.
        yield x - side * .045, CY, -3.38, .055, .75, .15, "ink"
        yield x - side * .076, CY, -3.39, .012, .63, .055, "amber"


def _stripe(x, y, length, count, along_x):
    # The station box contract has no rotation. Stagger the paint in three
    # narrow courses over one continuous black edge strip.
    w, d = (length, .19) if along_x else (.19, length)
    yield x, y, .005, w, d, .01, "ink"
    pitch = length / count
    for i in range(count):
        for row in (-1, 0, 1):
            a = (i + .5 - count / 2) * pitch + row * .052
            b = row * .055
            if along_x:
                yield x + a, y + b, .012, pitch * .53, .055, .004, "ochre"
            else:
                yield x + b, y - a, .012, .055, pitch * .53, .004, "ochre"


def _rail(x, y, w, d):
    yield x, y, .53, w, d, .036, "metal"
    yield x, y, 1.01, w, d, .05, "hotel_silver"
    yield _block(x, y, max(.10, w), max(.10, d))


def _guards():
    # Rails sit on the inner lip. Only the ladder bay breaks the north rail.
    left, right = WEST + .025, EAST - .025
    top, bottom = NORTH + .025, SOUTH - .025
    gap = 1.12
    span = (right - left - gap) / 2
    yield from _rail(CX, bottom, right - left, .044)
    for side in (-1, 1):
        x = CX + side * (right - left) / 2
        yield from _rail(x, CY, .044, bottom - top)
        yield from _rail(x - side * span / 2, top, span, .044)
        yield from _stripe(CX, CY + side * (DEPTH / 2 + .095), WIDTH + .38, 10, True)
        yield from _stripe(CX + side * (WIDTH / 2 + .095), CY, DEPTH, 7, False)
        for y in (top, bottom, CY):
            yield from _post(x, y)
            if y != CY:
                yield x, y, .112, .071, .071, .039, "amber"
        yield from _post(CX + side * gap / 2, top)
    yield from _post(CX, bottom)
    # Stop the eye-height pawn just inside the cut. Keep the aim segment
    # from (15.45, -11.3) to the north sill free of invisible geometry.
    yield _block(CX, LADDER_Y, gap, .15)


def _post(x, y):
    yield x, y, .023, .135, .135, .046, "metal"
    yield x, y, .517, .059, .059, .942, "metal"
    yield x, y, .887, .064, .064, .087, "ochre"
    yield x, y, 1.01, .068, .068, .06, "ink"


def _stand(x, y, direction):
    # Folding T-outrigger tripod, telescoping column and recessed lamp face.
    yield x - direction * .055, y, .095, .42, .044, .046, "metal"
    yield x + direction * .155, y, .095, .046, .47, .046, "metal"
    for dx, dy in ((-.245, 0.), (.155, -.21), (.155, .21)):
        yield x + direction * dx, y + dy, .04, .075, .075, .08, "ink"
    yield x, y, .435, .061, .061, .68, "metal"
    yield x, y, .776, .088, .088, .079, "ochre"
    yield x, y, 1.075, .033, .033, .54, "hotel_silver"
    yield x, y, 1.35, .062, .32, .038, "metal"
    for side in (-1, 1):
        yield x, y + side * .15, 1.445, .046, .022, .18, "metal"
    yield x, y, 1.50, .18, .276, .224, "ink"
    yield x + direction * .095, y, 1.50, .02, .243, .187, "ochre"
    yield x + direction * .107, y, 1.50, .008, .209, .15, "hotel_lit"
    yield x + direction * .045, y, 1.621, .196, .286, .02, "metal"
    yield _block(x - direction * .045, y, .49, .50)


def boxes():
    yield from _lining()
    yield from _guards()
    for stand in _STANDS:
        yield from _stand(*stand)


def lamps():
    yield CX, CY, -3.17, (1., .51, .13), 420
    for x, y, direction in _STANDS:
        yield x + direction * .20, y, 1.50, (1., .79, .46), 155

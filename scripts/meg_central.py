"""M.E.G. radio room and open survey island. Local metres, north is -Y."""

EYE = 1.58
TOP = .79
CONSOLES = (-.38, 2.32)
ARCHIVE = (5.45, -3.63)
WARM = (1., .70, .36)


def _furniture():
    # Mesh pivot and yaw, then floor footprint relative to the rotated pivot.
    for x in CONSOLES:
        yield ("OfficeDesk", x, -11.23, 0, 90), ((0, -.43, 1.96, .90), (-.24, .45, .74, .90))
    yield ("FileCabinet", -2.23, -11.69, 0, 90), ((0, 0, .75, .90),)
    yield ("OfficeSecretary", -1.93, -9.66, 0, 0), ((-.43, 0, .9, 1.96),)
    yield ("OfficeTyping", 2.62, -7.52, 0, -90), ((0, .43, 1.96, .90),)
    # The full survey board, scanner, lamp and index drawers face the table.
    yield ("HubArchive", *ARCHIVE, 0, 180), ((0, 0, 3.56, 1.10),)
    yield ("FileCabinet", 7.92, -3.61, 0, 90), ((0, 0, .75, .90),)


def props():
    for prop, _ in _furniture():
        yield prop


def _block(x, y, w, d):
    return x, y, EYE, w, d, .4, "SetCollision"


def _seat(x, y, back, sideways=False):
    """Steel sled chair. Back points away from the work surface."""
    def part(u, v, z, w, d, h, key):
        if sideways:
            return x + back*v, y + u, z, d, w, h, key
        return x + u, y + back*v, z, w, d, h, key

    yield _block(x, y, .52, .52)
    for u in (-.213, .213):
        yield part(u, 0, .016, .032, .48, .032, "metal")
        yield part(u, -.20, .22, .032, .035, .40, "metal")
        yield part(u, .20, .42, .032, .035, .81, "metal")
    yield part(0, 0, .419, .49, .46, .045, "metal")
    yield part(0, -.018, .464, .47, .41, .052, "hotel_curtain")
    yield part(0, .221, .783, .50, .045, .226, "metal")
    yield part(0, .180, .79, .47, .049, .186, "olive")


def _task_light(x, y, z, side):
    yield x, y, z+.018, .20, .19, .036, "metal"
    yield x, y, z+.282, .038, .038, .50, "hotel_black"
    yield x+side*.15, y, z+.52, .34, .035, .035, "metal"
    yield x+side*.30, y, z+.49, .10, .095, .09, "metal"
    yield x+side*.30, y, z+.433, .265, .155, .072, "olive"
    yield x+side*.30, y, z+.387, .235, .134, .021, "hotel_lit"


def _radio(x, y, height, count):
    """Stacked receivers with tuning windows, patch strips and telltales."""
    yield x, y, height/2, .68, .74, height, "metal"
    yield x, y+.375, height/2, .614, .022, height-.12, "ink"
    for n in range(count):
        z = height-.205-.246*n
        yield x, y+.399, z, .577, .033, .219, "roof" if n % 2 else "metal"
        yield x-.09, y+.42, z+.023, .296, .015, .096, "ink"
        yield x-.09, y+.43, z+.023, .262, .006, .048, "blue" if n % 3 else "bone"
        yield x+.19, y+.437, z+.006, .08, .049, .081, "hotel_black"
        yield x+.096, y+.421, z+.045, .023, .014, .021, "mint" if n == 1 else "ochre"
    yield x, y+.403, .17, .52, .055, .18, "metal"


def _communications():
    yield from _radio(.97, -11.79, 1.60, 5)
    yield from _radio(4.34, -11.82, 2.09, 7)
    for i, x in enumerate(CONSOLES):
        # The moulded CRTs are part of OfficeDesk. Inset the signal in the
        # bezel, just ahead of the curved glass, not over the whole monitor.
        cx = x + .157
        yield cx, -11.544, 1.041, .334, .004, .244, "blue"
        yield cx-.03, -11.541, 1.116, .225, .002, .009, "white"
        for row, width in enumerate((.129, .184, .102) if i else (.205, .087, .155)):
            yield cx-.141+width/2, -11.541, 1.069-row*.024, width, .002, .008, "cement"
        yield cx-.119, -11.541, .95, .041, .002, .008, "glow"
    yield from _seat(-1.52, -9.68, 1, sideways=True)
    yield from _seat(2.48, -7.96, -1)
    yield from _task_light(3.25, -6.78, .738, -1)


def _plan(x, y, flip):
    """Two halves of an inked, folded floor survey with grease-pencil marks."""
    yield x, y, TOP+.005, 1.67, 1.02, .010, "white"
    for u in (-.55, 0, .55):
        yield x+u, y, TOP+.011, .006, .97, .002, "hotel_tile"
    for u, v, w, d in ((-.49, -.26, .43, .27), (-.10, -.30, .22, .19),
                       (.37, -.20, .54, .37), (-.26, .19, .84, .32),
                       (.28, .18, .13, .25)):
        yield x+flip*u, y+v, TOP+.013, w, d, .004, "roof"
        yield x+flip*u, y+v, TOP+.016, w-.031, d-.029, .003, "hotel_tile"
    yield x-.18*flip, y-.05, TOP+.019, .69, .023, .004, "rust"
    yield x+.16*flip, y+.067, TOP+.019, .021, .235, .004, "rust"
    yield x+.16*flip, y+.18, TOP+.023, .06, .06, .006, "red"
    yield x+flip*.61, y+.31, TOP+.014, .32, .16, .008, "bone"
    yield x+flip*.61, y+.28, TOP+.020, .25, .027, .004, "metal"


def _briefing():
    # Two joined trestles. The west short end is the unseated dispatch desk.
    yield _block(5.10, -.94, 5., 1.70)
    for x in (3.85, 6.35):
        yield x, -.94, TOP-.034, 2.494, 1.70, .068, "hotel_tile"
        yield x, -.94, .68, 2.47, 1.665, .084, "metal"
        for side in (-1, 1):
            leg = x+side*1.08
            yield leg, -.94, .034, .095, 1.51, .068, "metal"
            for v in (-.58, .58):
                yield leg, -.94+v, .351, .078, .078, .59, "metal"
    yield from _plan(4.08, -.97, 1)
    yield from _plan(6.33, -.86, -1)
    yield from _task_light(2.87, -1.41, TOP, 1)
    for x, y, cover in ((2.83, -.50, "blue"), (5.17, -1.31, "ochre"), (7.36, -.65, "olive")):
        yield x, y, TOP+.014, .33, .425, .028, cover
        yield x, y+.01, TOP+.032, .284, .369, .008, "white"
        yield x, y-.168, TOP+.046, .14, .041, .023, "metal"
        for i, w in enumerate((.178, .209, .118)):
            yield x-.107+w/2, y-.071+i*.036, TOP+.038, w, .012, .004, "roof"
    for x, y in ((3.33, -2.08), (4.53, -2.20), (5.72, -2.07), (6.92, -2.17)):
        yield from _seat(x, y, -1)
    for x, y in ((3.64, .25), (4.97, .35), (6.66, .24)):
        yield from _seat(x, y, 1)
    yield from _seat(7.99, -.89, 1, sideways=True)


def boxes():
    for (_, x, y, _, _), footprints in _furniture():
        for dx, dy, w, d in footprints:
            yield _block(x+dx, y+dy, w, d)
    yield from _communications()
    yield from _briefing()


def lamps():
    yield .92, -10.92, 2.36, (.71, .86, 1.), 270
    yield 2.95, -6.78, 1.08, WARM, 64
    yield 3.17, -1.41, 1.13, WARM, 74
    # Built-in reading lamp after the archive's half turn.
    yield ARCHIVE[0]+1.024, ARCHIVE[1]+.159, 1.54, WARM, 110

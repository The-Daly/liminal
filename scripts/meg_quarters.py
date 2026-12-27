"""Occupied M.E.G. side rooms in station metres (+Y south). C is the player's loft.

The station shell owns the walls, north doors, ceiling and floor. All mesh
pivots below are at floor level. Collision dimensions are in the rotated frame.
"""


# Centre X, writing station, blanket, woven trim, light colour and power.
ROOMS = (
    (-12, "OfficeSecretary", "olive", "trim_zero", (1., .65, .32), 345),
    (-7, "OfficeTyping", "hotel_curtain", "bone", (1., .72, .42), 310),
    (3, "OfficeDrafting", "olive", "hotel_wood", (1., .68, .34), 375),
    (8, "OfficeDesk", "trim_zero", "hotel_wood_dark", (1., .77, .49), 325),
    (13, "OfficeSecretary", "teal", "skirting", (1., .62, .31), 340),
)
EYE = 1.58
BED = (-1.63, 9.13)
DESK = (.76, 7.13)
LAMP = (2.045, 6.86)


def _furniture(cx, desk):
    """Mesh, room-relative pivot, yaw, then one or more local XY contact rectangles."""
    x, y = BED
    yield "Cot", x, y, 180, ((x, y, 1.30, 2.52),)
    x, y = DESK
    # These desks are authored with the knee opening at the pivot, not the centre.
    # Only OfficeDesk already includes its own rolling chair.
    contacts = ((x, y-.43, 1.96, .90),)
    if desk == "OfficeDesk":
        contacts += ((x, y+.39, .71, .89),)
    yield desk, x, y, 90, contacts
    x, y = LAMP
    yield "Lamp", x, y, 0, ((x, y, .50, .50),)
    # The paired lockers open towards -X; the drawer trunk opens towards +X.
    for y in (8., 8.83):
        yield "Locker", 1.98, y, 0, ((1.98, y, .64, .80),)
    if cx in (-7, 8):
        yield "Storage2", 1.96, 9.96, 180, ((1.96, 9.96, .67, 1.30),)
    else:
        yield "Locker", 1.98, 9.66, 0, ((1.98, 9.66, .64, .80),)
    yield "Storage1", BED[0], 10.89, -90, ((BED[0], 10.89, 1.04, .56),)


def props():
    for cx, desk, *_ in ROOMS:
        for name, x, y, yaw, _ in _furniture(cx, desk):
            yield name, cx+x, y, 0., yaw


def _runner(x, trim):
    # A bound edge, two selvage lines and uneven bars across the short ends.
    y = 8.98
    yield x, y, .004, 1.02, 2.24, .008, "hotel_seam"
    yield x, y, .009, .96, 2.18, .004, "hotel_curtain"
    for side in (-1, 1):
        yield x+side*.425, y, .012, .019, 2.14, .003, trim
        for offset, width in ((.91, .028), (.985, .062), (1.047, .012)):
            yield x, y+side*offset, .012, .821, width, .003, trim


def _bedding(cx, cloth, trim):
    # A folded coverlet between the cot model's pillow and hanging foot blanket.
    x, y = cx+BED[0], BED[1]-.13
    yield x, y, .770, 1.095, .795, .035, cloth
    yield x, y-.32, .795, 1.106, .138, .019, cloth
    yield x, y-.264, .806, 1.086, .017, .004, trim
    if cx == -7:
        for i in range(-3, 4):
            yield x+i*.147, y+.07, .789, .054, .63, .004, "hotel_seam"
    if cx in (-7, 8):
        for i in range(5):
            yield x, y-.18+i*.126, .792, 1.082, .044, .003, trim
    else:
        yield x, y+.327, .789, 1.076, .024, .004, trim


def _chair(x, y):
    """Steel-framed writing chair tucked towards the north-facing work surface."""
    yield x, y, EYE, .52, .56, .4, "SetCollision"
    yield x, y, .425, .488, .452, .046, "metal"
    yield x, y, .468, .467, .433, .052, "hotel_curtain"
    for side in (-1, 1):
        a = x + side*.212
        for dy, h in ((-.183, .413), (.196, .877)):
            yield a, y+dy, h/2, .032, .032, h, "metal"
            yield a, y+dy, .014, .043, .043, .028, "ink"
        yield a, y, .212, .025, .383, .025, "metal"
    yield x, y+.199, .775, .498, .067, .216, "hotel_wood_dark"
    yield x, y+.157, .775, .467, .035, .182, "hotel_curtain"


def _mementos(cx):
    # Small field prints pinned above the writing surface, not shared signage.
    if cx == 8:
        for dx, z, colour in ((.13, 1.61, "blue"), (.56, 1.72, "olive"), (.94, 1.57, "rust")):
            yield cx+dx, 6.18, z, .325, .04, .257, "hotel_wood_dark"
            yield cx+dx, 6.204, z, .293, .01, .226, "white"
            yield cx+dx, 6.212, z+.008, .256, .009, .171, colour
    elif cx == 3:
        # Route sketch with two pin colours over the drafter's tilted board.
        x = cx+.68
        yield x, 6.18, 1.78, 1.23, .04, .762, "hotel_wood_dark"
        yield x, 6.204, 1.78, 1.17, .016, .706, "bone"
        for dx, z, w, h in ((-.255,1.62,.43,.012), (-.04,1.76,.012,.293),
                             (.18,1.9,.44,.012), (.4,1.83,.012,.15)):
            yield x+dx, 6.215, z, w, .009, h, "metal"
        for dx, z, key in ((-.47,1.62,"red"), (.4,1.75,"teal")):
            yield x+dx, 6.224, z, .032, .016, .032, key
    else:
        for i in range(2 if cx == 13 else 1):
            x, z = cx+.06+i*.32, 1.64+i*.092
            yield x, 6.174, z, .265, .028, .36, "bone"
            yield x, 6.193, z+.153, .034, .014, .027, "red"
            for j in range(4):
                yield x-.018, 6.19, z+.061-j*.039, .174-.017*j, .006, .009, "hotel_seam"


def boxes():
    for cx, desk, cloth, trim, *_ in ROOMS:
        for *_, contacts in _furniture(cx, desk):
            for x, y, w, d in contacts:
                yield cx+x, y, EYE, w, d, .4, "SetCollision"
        if desk != "OfficeDesk":
            yield from _chair(cx+DESK[0], 7.69 if cx != 3 else 7.89)
        yield from _runner(cx-.39, trim)
        yield from _bedding(cx, cloth, trim)
        yield from _mementos(cx)


def lamps():
    for cx, _, _, _, colour, power in ROOMS:
        yield cx+LAMP[0], LAMP[1], 1.395, colour, power

"""A single, continuous detour off the east end of the bridge. Metres, +X outbound."""

ENTRY = -123.
HALL = 76.
MID = -129.
STAIR_Y = -120.75
TOP = 79.
RUN = 10.8
DROP = 6.
STAIRS = 36
TUNNEL = (62., 66.)
RISE = .80


def inside(x, y):
    return 57. <= x <= HALL+30 and MID-10 <= y <= MID+10


def smooth(value):
    t = min(1., max(0., value))
    return t*t*(3-2*t)


def offset(x, y):
    """Offset of the 35 cm flying pawn's centre from standing eye height."""
    if not inside(x,y):
        return 0.
    if x < HALL:
        # Four carpeted treads each side. Duck before the lintel reaches the camera.
        d = min(x-TUNNEL[0], TUNNEL[1]-x)
        return RISE*smooth((d+2.45)/1.38) - .94*smooth((d+1.42)/.96)
    if y < STAIR_Y-1.27:
        return 0. if x < TOP else -DROP
    return -DROP*min(1.,max(0., (x-TOP)/RUN))


def structure():
    from threshold import partition, HEIGHT
    # One small step-up in the low office link. The head space at the crest
    # is 1.12 m; the same camera constraint runs in either direction.
    yield 66.5,ENTRY,-.1,19.,8.,.20,"carpet"
    yield 66.5,ENTRY,HEIGHT+.07,19.,8.,.14,"acoustic"
    for sign in (-1,1):
        yield from partition(66.5, ENTRY+3.93*sign, 19.,.16)
        yield from partition(57.,ENTRY+2.1*sign,.16,1.82)
        yield from partition(64.,ENTRY+2.49*sign,8.92,3.44)
        # A knife-thin false passage beyond the return, with genuine light behind it.
        yield from partition(71.,ENTRY+2.37*sign,.22,2.24)
        yield 59.45,ENTRY+2.15*sign,.79,.075,3.05,.048,"trim_zero"
        yield 68.5,ENTRY+2.15*sign,.79,.075,3.05,.048,"trim_zero"
    for i in range(4):
        h = (i+1)*.20
        for x in (59.72+i*.36,68.28-i*.36):
            yield x, ENTRY,h/2,.36,1.55,h,"carpet"
            yield x, ENTRY,h-.014,.368,1.54,.026,"trim_zero"
    yield 64.,ENTRY,.4,6.04,1.55,.80,"carpet"
    yield 64.,ENTRY,2.35,4.,1.56,.86,"wallpaper"
    yield 64.,ENTRY,1.925,3.99,1.55,.025,"acoustic"
    for x in (58.5,69.75,73.7):
        yield x,ENTRY,2.755,1.18,.588,.05,"ballast"
    for i in range(31):
        yield 57.3+i*.6,ENTRY,2.773,.012,7.86,.014,"trim_zero"
    for i in range(-6,7):
        yield 66.5,ENTRY+i*.60,2.771,19.,.012,.014,"trim_zero"
    yield from partition(73.45,-125.3,.18,3.44)
    yield from partition(74.55,-120.26,.18,2.32)
    # Recessed backing for the modelled curtain walls and the carpet medallion.
    yield 91.,MID,-6.12,30.,20.,.20,"hotel_joint"
    yield 91.,MID,13.1,30.,20.,.20,"hotel_ceiling"
    yield 106.1,MID,3.5,.2,20.,19.,"hotel_plaster"
    for y in (-139.10,-118.90):
        yield 91.,y,3.5,30.,.20,19.,"hotel_plaster"
    for y,w in ((-133.,12.),(-119.5,1.)):
        yield 75.9,y,3.5,.20,w,19.,"hotel_plaster"
    yield 75.9,-123.5,7.89,.20,7.,10.22,"hotel_plaster"
    yield 75.9,-123.5,-3.,.2,7.,6.,"hotel_plaster"
    yield 77.5,-123.,-3.,3.,8.,6.,"hotel_tile"
    # Closed parapets at the overlook, high enough to block the pawn even
    # if it looks down. The visual rail height need not equal camera height.
    yield 77.5,-126.94,.405,3.,.12,.81,"hotel_plaster"
    yield 78.94,-124.40,.405,.12,5.2,.81,"hotel_plaster"
    yield 78.94,-124.40,.83,.16,5.2,.04,"hotel_seam"
    yield 77.5,-126.94,.83,3.,.16,.04,"hotel_seam"
    yield 77.5,-126.94,1.28,3.,.12,1.02,"SetCollision"
    yield 78.94,-124.40,1.28,.12,5.2,1.02,"SetCollision"
    for i in range(STAIRS):
        x = TOP + (i+.5)*RUN/STAIRS
        z = -i*DROP/STAIRS
        yield x,STAIR_Y,(z-DROP)/2,.3,2.32,z+DROP,"hotel_tile"
        yield x+.134,STAIR_Y,z+.006,.03,2.32,.012,"hotel_seam"
        yield x,-121.89,(z+.84-DROP)/2,.30,.14,z+.84+DROP,"hotel_plaster"
        yield x,-121.89,z+.85,.30,.16,.025,"hotel_seam"
        yield x,-121.89,z+1.3,.30,.13,1.02,"SetCollision"
        yield x,-119.35,(z+1.-DROP)/2,.30,.62,z+1.+DROP,"hotel_plaster"
        yield x,-119.35,z+1.36,.30,.62,1.06,"SetCollision"
    yield 104.9,-121.2,-5.,1.45,2.9,2.,"SetCollision"


def lamps():
    # Soft interior bounce with the nearer right wall brighter than the rear.
    for x,y,z,p,r in ((83,-120,4,2450,1660),(82,-132,6,1900,2000),
                      (94,-135,4,2050,2020),(100,-126,5,1310,1820),
                      (90,-128,-2,870,1510),(101,-130,-3,380,1380)):
        yield x,y,z,p,(1.,.93,.89),r

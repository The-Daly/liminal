"""M.E.G. HQ. North is -Y. Units are metres relative to the cyan arrival ring."""
import meg_central
import meg_east
import meg_quarters
import meg_shaft
import meg_west

WINGS = (meg_central, meg_east, meg_quarters, meg_shaft, meg_west)
X = 1400.
BEDROOMS = (-12, -7, -2, 3, 8, 13)
DECK = 2.56
RING_SEGMENTS = 32
LADDER = (-1.90, 8.48)

# Station action, world focus centre, half extents, prompt.
SITES = {
    "hq_entry": ("headquarters", (-2.65,-60.5,1.47), (.44,.11,.62), "M.E.G. headquarters"),
    "hq_storage": ("deposit", (X+meg_west.LOCKER[0],meg_west.LOCKER[1],.94), (.35,1.24,.94), "Personal locker"),
    "hq_range": ("deploy", (X+meg_west.BUTTON[0],*meg_west.BUTTON[1:]), (.20,.14,.24), "Training range"),
    "hq_water": ("refill", (X+12.23,-3.10,.88), (.26,.25,.88), "Almond Water"),
    "hq_dispatch": ("dispatch", (X+2.91,-.94,.77), (.36,.85,.18), "Briefing table"),
    "hq_shaft": ("ladder", (X+meg_shaft.CX,meg_shaft.LADDER_Y,.43), (.41,.22,.56), "Descend to Level 0"),
    "hq_up": ("ladder", (X+LADDER[0],LADDER[1],1.34), (.41,.22,1.34), "Sleeping loft"),
    "hq_down": ("ladder", (X+LADDER[0],LADDER[1],2.91), (.41,.23,.42), "Workshop"),
}


def stations(station):
    return tuple(station(action,key,*center[:2],text)
                 for key,(action,center,_,text) in SITES.items())


def inside(x, y):
    return X-16 < x < X+20 and -13 < y < 12


def private(x, y):
    return abs(x-X+2) < 2.46 and 6.08 < y < 11.52


def _wall(x1, y1, x2, y2, key="wallpaper", height=3.65):
    x, y = (x1+x2)/2, (y1+y2)/2
    w, d = abs(x2-x1), abs(y2-y1)
    for z, h, thickness, finish in ((height/2,height,.14,key), (.08,.16,.175,"skirting"),
                                      (height-.12,.18,.18,"metal")):
        yield x,y,z,w or thickness,d or thickness,h,finish


def _slab(a, b, c, d, key="concrete"):
    yield (a+c)/2, (b+d)/2, -.1, c-a, d-b, .20, key


def _plaques():
    """Label, supporting face XYZ, outward yaw, text cm, plate width in metres."""
    for cx, letter in zip(BEDROOMS, "ABCDEF"):
        yield "QUARTERS " + letter, cx+.76, 6.01, 1.61, -90, 11, 1.32
    yield "00   /   THRESHOLD", -14.29, 3., 1.93, 0, 12, 1.57
    yield "M.E.G.    /    FIELD STATION   01", 5.55, -4.18, 3.01, 90, 18, 3.82
    # Above the issue rack, inside the end of the olive partition.
    yield "RANGE", -4.65, -5.48, 2.83, 90, 17, 1.07
    yield "STORAGE", -8.93, meg_west.LOCKER[1], 2.48, 0, 16, 1.28
    yield "CONTAINMENT    /    00", meg_shaft.CX, -12.43, 2.49, 90, 19, 2.95
    yield "RADIO", 1., -12.43, 2.45, 90, 17, 1.08
    yield "RESEARCH", 8.77, -12.43, 2.88, 90, 17, 1.43
    # Face the mess entrance; offset WATER onto the north wall clear of the cooler.
    yield "MESS", 18.93, 1.24, 2.08, 180, 17, 1.02
    yield "WATER", 13.45, -4.78, 2.44, 90, 16, 1.09


_NORMAL = {0: (1,0), 90: (0,1), 180: (-1,0), -90: (0,-1)}


def _backplates():
    for _, x, y, z, yaw, size, width in _plaques():
        nx, ny = _NORMAL[yaw]
        height = .20 + size/80
        # Seat the pressed rim 3 mm into the support; inset the enamel face.
        for offset, depth, border, key in ((.012,.030,0.,"metal"), (.029,.008,.036,"ink")):
            w, d = (depth, width-border) if nx else (width-border, depth)
            yield x+nx*offset, y+ny*offset, z, w, d, height-border, key


def signs():
    for label, x, y, z, yaw, size, _ in _plaques():
        nx, ny = _NORMAL[yaw]
        # TextRender is horizontally centred but bottom anchored. Clear the face by 5 mm.
        yield label, x+nx*.038, y+ny*.038, z-size/200, yaw, size


def shell():
    yield from meg_quarters._runner(-2.31,"trim_zero")
    # Cut a real shaft. There is no floor, even an invisible one, inside its rim.
    yield from _slab(-9,-12.5,11.9,1.85,"carpet")
    yield from _slab(11.9,-12.5,19,-10.4)
    yield from _slab(11.9,-10.4,13.8,-7.85)
    yield from _slab(17.1,-10.4,19,-7.85)
    yield from _slab(11.9,-7.85,19,1.85)
    yield from _slab(-14.5,1.85,-3,4.1,"carpet")
    yield from _slab(-3,1.85,19,4.1,"carpet")
    yield from _slab(-14.5,4.1,15.5,11.52)
    yield 5,-4.2,3.74,28,16.6,.18,"acoustic"
    yield -8.75,2.975,2.88,11.5,2.25,.20,"acoustic"
    yield .5,5.09,3.4,30,1.98,.20,"acoustic"
    yield from _wall(-9,-12.5,19,-12.5)
    yield from _wall(-9,-12.5,-9,1.85)
    yield from _wall(19,-12.5,19,4.1)
    yield from _wall(-14.5,1.85,-3,1.85)
    yield from _wall(-14.5,1.85,-14.5,6.08)
    yield from _wall(15.5,4.1,15.5,6.08)
    yield from _wall(-14.5,4.1,.5,4.1)
    yield from _wall(2.8,4.1,19,4.1)
    yield 1.65,4.1,3.,2.3,.19,1.3,"metal"
    yield from _wall(-3,-12.5,-3,-6.3,"concrete")
    yield from _wall(-9,-5.55,-4,-5.55,"olive")
    yield from _wall(-9,-2.35,-7.65,-2.35,"metal")
    yield from _wall(5.25,-12.5,5.25,-6.4)
    yield from _wall(11.9,-12.5,11.9,-7.,"metal")
    yield from _wall(11.9,-5.2,11.9,-4.85,"metal")
    yield from _wall(11,-4.85,19,-4.85)
    yield from _wall(11,-1.4,19,-1.4)
    yield from _wall(11,1.26,11,4.1)
    yield from _wall(11,-1.4,11,-.7)
    yield from _wall(16.4,-4.85,16.4,-1.4,"metal")
    yield from _wall(3.42,-4.25,8.62,-4.25,"olive")
    # Shaft safety and the amber walk-out portal at the end of the office throat.
    yield 15.45,-9.125,1.58,3.27,2.54,.95,"SetCollision"
    yield -14.4,3.,1.23,.08,1.96,2.46,"ochre"
    yield -14.33,3.,1.25,.08,1.82,2.34,"olive"
    yield -14.27,3.,1.47,.05,.48,.10,"glow"
    for x in (-12., -9., -6., -3.):
        yield x,3,2.755,.56,1.16,.052,"glow"
    for x in (-1.42, 1.42):
        yield x,-1.65,.005,.049,7.33,.01,"ochre"
    for y in (-1.4,1.4):
        yield -1.1,y,.012,.52,.054,.014,"ochre"
        yield 1.1,y,.012,.52,.054,.014,"ochre"
    # Front door on the common corridor and a separate shell for each of A-F.
    for cx in BEDROOMS:
        h = 5.32 if cx == -2 else 3.24
        yield cx,8.8,h+.08,5,5.44,.16,"roof"
        yield from _wall(cx-2.5,11.52,cx+2.5,11.52,"blue",h)
        yield from _wall(cx-2.5,6.08,cx-1.78,6.08,"cement",h)
        yield from _wall(cx-.42,6.08,cx+2.5,6.08,"cement",h)
        yield cx-1.1,6.08,(h+2.3)/2,1.36,.14,h-2.3,"metal"
        for side in (-1,1):
            yield cx-1.1+.68*side,6.08,1.16,.075,.21,2.32,"metal"
        yield cx,5.13,3.26,1.14,.34,.08,"glow"
        yield cx,8.31,h-.06,.84,.32,.11,"glow"
    for i in range(7):
        x = -14.5 + i*5
        yield from _wall(x,6.08,x,11.52,"cement",5.32 if i in (2,3) else 3.24)
    for x, y in ((0,0), (0,-5), (5.6,1.8), (9.7,-3), (9.7,1.), (-4.7,-4.),
                 (1.,-9.), (8.,-9.), (14.,-10.), (14.,1.)):
        yield x,y,3.57,1.46,.54,.15,"metal"
        yield x,y,3.49,1.34,.44,.026,"glow"
    yield from _backplates()
    for wing in WINGS:
        for box in wing.boxes():
            # Only the painted tread gets the brighter yellow, not posts or worklights.
            if wing is meg_shaft and box[-1] == "ochre" and box[2] < .02:
                yield (*box[:-1], "hotel_lit")
            else:
                yield box


def lamps():
    for wing in WINGS:
        yield from wing.lamps()
    for x in BEDROOMS:
        yield x,5.08,3.04,(1.,.74,.43),325
        yield x,8.31,2.97 if x != -2 else 4.96,(1.,.83,.58),295 if x != -2 else 165
    for x,y in ((0,0),(0,-5),(5.6,1.8),(9.7,-3),(9.7,1.),(-4.7,-4.),(1.,-9.),(8.,-9.),
                (14.,-10.),(14.,1.)):
        yield x,y,3.35,(1.,.88,.64),580
    for x in (-12., -9., -6., -3.):
        yield x,3.,2.59,(1.,.9,.53),370
    yield -2.,7.,2.15,(1.,.68,.36),175

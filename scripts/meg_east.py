"""M.E.G. east workrooms. Station-local metres; +Y south, no shell or offset."""

from math import sqrt


# Last two values are the footprint after rotation, not model-local dimensions.
_FURNITURE = (
    ("MedicalLocker", 6.39, -11.81, 0., -90, 1.30, .85),
    ("FileCabinet", 7.65, -11.78, 0., 90, .75, .90),
    ("Cart", 11.05, -8.66, 0., 0, 1.06, 2.03),
    # The tap projects 23 cm along local X, placing its nose at X=12.
    ("RefillCooler", 12.23, -3.10, 0., 180, .46, .42),
    ("Cooker4", 15.56, -.69, 0., 90, 1.36, .93),
)


def props():
    for name, x, y, z, yaw, _, _ in _FURNITURE:
        yield name, x, y, z, yaw
    yield "TagWater", 12.50, -3.10, 1.78, 180
    yield "LooseBattery", 7.17, -8.88, .91, 13
    yield "LooseFlask", 15.31, 2.68, .81, -14


def _block(x, y, w, d):
    # The flying pawn collides at eye height, above the tables and chairs.
    return x, y, 1.58, w, d, .4, "SetCollision"


def _chair(x, y, dx, dy):
    """Back faces (dx,dy), one of the four cardinal directions."""
    yield _block(x, y, .52, .54)
    for s in (-1, 1):
        for side in (-1, 1):
            h = .89 if side == 1 else .46
            yield x+.196*(side*dx-s*dy), y+.196*(side*dy+s*dx), h/2, .032, .032, h, "metal"
    yield x, y, .456, .488, .488, .058, "hotel_wood_dark"
    yield x, y, .493, .47, .47, .032, "olive"
    w, d = (.065,.485) if dx else (.485,.065)
    yield x+.215*dx, y+.215*dy, .805, w, d, .204, "hotel_wood_light"
    yield x+.215*dx, y+.215*dy, .918, w+.005, d+.005, .022, "metal"


def _table(x, y, width, depth, top, surface):
    yield _block(x, y, width, depth)
    for s in (-1, 1):
        for t in (-1, 1):
            yield (x+s*(width/2-.112), y+t*(depth/2-.108), (top-.08)/2,
                   .058, .058, top-.08, "metal")
    yield x, y, top-.095, width-.12, depth-.13, .092, "metal"
    yield x, y, top-.036, width, depth, .072, surface
    yield x, y, top-.058, width+.006, depth+.006, .012, "hotel_joint"


def _papers(x, y, z):
    yield x, y, z+.009, .27, .344, .018, "hotel_wood_dark"
    yield x-.007, y+.009, z+.022, .232, .302, .008, "white"
    yield x, y-.133, z+.027, .094, .042, .014, "metal"
    for j in range(4):
        yield x-.022, y-.06+j*.035, z+.027, .152-.014*(j%2), .009, .002, "concrete"


def _round(x, y, z, radius, height, key, slices=9):
    # Adjacent chords keep these vessels round in plan using the box batch.
    step = 2*radius/slices
    for i in range(slices):
        dx = (i+.5)*step-radius
        yield x+dx, y, z+height/2, step, 2*sqrt(radius**2-dx**2), height, key


def _pressure_vessel(x, y):
    for z,h,r,key in ((0,.15,.398,"metal"), (.15,.19,.36,"hotel_silver"),
                      (.34,1.18,.385,"teal"), (1.52,.13,.358,"hotel_silver"),
                      (1.65,.095,.282,"cement"), (1.745,.12,.115,"metal")):
        yield from _round(x, y, z, r, h, key)
    for z in (.43,1.37):
        yield from _round(x, y, z, .403, .044, "metal")
    yield x, y+.386, 1.09, .21, .02, .16, "bone"
    yield x, y+.398, 1.131, .18, .008, .033, "ochre"
    yield x, y, 1.963, .064, .064, .21, "hotel_silver"


def _research():
    # Back-wall pressure pair and return manifold. Keep the long axis of
    # the bench parallel to the clear southern approach to containment.
    for x in (9.52,10.88):
        yield from _pressure_vessel(x, -11.77)
    yield 10.2,-11.77,2.072, 1.424,.068,.068,"metal"
    yield 10.2,-11.77,1.65, .059,.059,.85,"hotel_silver"
    yield 10.2,-11.77,1.232, .683,.064,.062,"metal"
    yield 10.2,-11.706,1.76, .177,.103,.052,"red"

    yield from _table(8.,-9.33,3.99,1.04,.91,"hotel_tile")
    for x in (7.23,8.88):
        yield from _chair(x,-8.38,0,1)
    for x in (6.42,9.58):
        yield x,-9.33,.396,.536,.847,.79,"concrete"
        for j in range(3):
            z = .157+j*.236
            yield x,-8.889,z,.493,.044,.215,"cement"
            yield x,-8.85,z+.046,.19,.042,.026,"metal"
    # Bench analyser with a recessed sample tray and an attached reader.
    yield 6.52,-9.35,1.124,.68,.59,.428,"hotel_plaster"
    yield 6.52,-9.05,1.20,.571,.023,.17,"metal"
    yield 6.45,-9.035,1.2,.366,.011,.105,"teal"
    for j in range(3):
        yield 6.74,-9.029,1.146+j*.052,.061,.024,.026,"ochre"
    yield 6.52,-9.032,.986,.544,.145,.067,"hotel_black"
    yield 7.48,-9.59,.934,.432,.235,.048,"metal"
    yield 7.48,-9.59,1.088,.073,.071,.283,"hotel_silver"
    yield 7.48,-9.56,1.345,.754,.082,.438,"ink"
    yield 7.48,-9.516,1.345,.692,.012,.371,"blue"
    for i,width in enumerate((.27,.15,.225,.18)):
        yield 7.19+width/2,-9.508,1.445-i*.057,width,.006,.014,"hotel_silver"
    yield 7.52,-9.164,.931,.487,.175,.042,"metal"
    for i in range(4):
        yield 7.52,-9.225+i*.04,.955,.436,.023,.006,"concrete"
    yield from _papers(8.04,-9.09,.91)
    # Twin racks, glass sample tubes, colour-coded stoppers.
    for x,y in ((8.49,-9.53),(9.47,-9.29)):
        yield x,y,.949,.52,.24,.078,"metal"
        for i,key in enumerate(("teal","teal","white","ochre","white")):
            cx = x-.19+i*.095
            yield from _round(cx,y,.988,.034,.172,"hotel_silver",5)
            yield cx,y,1.175,.072,.072,.03,key
    # The bench lamp is supported by its own uprights, not the room shell.
    for x in (6.14,9.86):
        yield x,-9.765,1.51,.046,.046,1.2,"metal"
    yield 8.,-9.765,2.105,3.804,.084,.068,"metal"
    yield 8.,-9.667,2.092,2.15,.208,.067,"hotel_silver"
    yield 8.,-9.644,2.05,2.03,.12,.018,"glow"


def _water():
    # Freestanding enamel backplate supports the bottle plaque above the tap.
    yield 12.55,-3.10,.985,.10,.79,1.97,"metal"
    yield 12.498,-3.10,1.938,.012,.766,.04,"ochre"
    yield _block(12.55,-3.10,.10,.79)
    # A jacketed horizontal tank in a bolted steel cradle.
    x, y = 14.66, -3.81
    yield x,y,.093,2.91,1.53,.186,"metal"
    yield _block(x,y,2.91,1.53)
    for dx in (-1.014,1.014):
        yield x+dx,y,.312,.162,1.32,.26,"concrete"
    for i in range(13):
        dz = (i-6)*.105
        depth = 2*sqrt(.685**2-dz**2)
        yield x,y,1.086+dz,2.654,depth,.105,"teal"
        band_height = .112 if i in (0,12) else .105
        for dx in (-1.104,0.,1.104):
            yield x+dx,y,1.086+dz,.062,depth+.054,band_height,"hotel_silver"
    for side in (-1,1):
        yield x+side*1.375,y,1.08,.096,.637,.711,"metal"
    yield 13.,y,1.09,.519,.11,.11,"hotel_silver"
    yield 12.767,y,.902,.086,.086,.485,"metal"
    yield 12.767,-3.45,.675,.08,.795,.089,"metal"
    yield 12.618,-3.1,.675,.31,.09,.089,"hotel_silver"
    yield 13.75,-3.112,1.09,.175,.09,.733,"metal"
    yield 13.75,-3.057,1.09,.069,.026,.614,"bone"
    yield 13.75,-3.04,.981,.041,.009,.381,"blue"
    yield 15.735,-2.706,.613,.565,.564,1.226,"concrete"
    yield 15.735,-2.423,.793,.47,.062,.607,"metal"
    yield 15.735,-2.389,.924,.338,.02,.172,"blue"
    for i,key in enumerate(("ochre","white","teal")):
        yield 15.616+i*.119,-2.383,.682,.077,.043,.082,key
    yield 15.735,-2.998,.673,.119,.28,.129,"hotel_silver"
    yield _block(15.735,-2.706,.565,.59)
    for i in range(4):
        yield 12.998+i*.72,-2.207,.005,.553,.064,.01,"ochre"


def _mess():
    # Icebox, narrow pantry, existing double oven, and a twin drainboard.
    yield 12.411,-.723,1.002,1.032,.85,2.004,"metal"
    for z,h in ((.66,1.249),(1.654,.645)):
        yield 12.411,-.27,z,.987,.105,h,"hotel_plaster"
        yield 12.045,-.191,z,.033,.068,h*.51,"metal"
    yield 12.598,-.213,1.716,.327,.018,.21,"bone"
    yield 12.597,-.193,1.814,.062,.029,.057,"teal"
    for x in (13.156,14.527):
        yield x,-.74,.874,.048,.746,1.748,"metal"
    for z in (.115,.555,.996,1.429):
        yield 13.841,-.74,z,1.37,.744,.048,"hotel_wood_light"
        for i,key in enumerate(("olive","hotel_tile","metal","ochre")):
            h = .164+.042*((i+int(z*10))%4)
            yield 13.37+i*.302,-.694,z+.024+h/2,.268,.515,h,key
            yield 13.37+i*.302,-.432,z+.024+h/2,.161,.013,.071,"bone"
    yield 17.33,-.69,.445,1.96,.798,.89,"hotel_wood"
    yield 17.33,-.69,.927,2.016,.859,.074,"hotel_silver"
    yield _block(17.33,-.69,2.016,.859)
    for x in (16.845,17.815):
        yield x,-.269,.468,.913,.046,.727,"hotel_wood_light"
        yield x,-.218,.713,.233,.062,.029,"metal"
        yield x,-.673,.969,.765,.53,.012,"metal"
        yield x,-.673,.976,.685,.45,.006,"concrete"
    yield 17.38,-1.033,1.169,.053,.057,.41,"hotel_silver"
    yield 17.38,-.876,1.364,.056,.36,.047,"hotel_silver"
    yield 17.38,-.713,1.304,.054,.055,.124,"hotel_silver"
    for x in (16.414,18.252):
        yield x,-1.071,1.46,.046,.046,.995,"metal"
    yield 17.33,-1.071,1.923,1.929,.055,.06,"metal"
    for x,r in ((16.67,.145),(17.017,.112),(17.75,.133)):
        yield x,-1.07,1.76,.038,.052,.315,"metal"
        yield x,-1.062,1.561,2*r,.078,2*r,"hotel_black"
    yield 18.411,1.836,.472,.754,3.09,.944,"hotel_wood_dark"
    yield 18.408,1.836,.965,.784,3.136,.049,"hotel_tile"
    yield _block(18.408,1.836,.784,3.136)
    for y in (.738,1.823,2.89):
        yield 18.025,y,.48,.038,.963,.746,"hotel_wood_light"
        yield 17.99,y,.713,.042,.281,.034,"metal"

    # Four mismatched seats leave the south aisle and west entrance open.
    yield 14.87,2.465,.006,3.446,2.549,.012,"hotel_joint"
    yield 14.87,2.465,.014,3.358,2.466,.007,"hotel_curtain"
    yield from _table(14.87,2.465,2.775,1.014,.81,"hotel_wood_light")
    for x in (14.26,15.52):
        yield from _chair(x,1.645,0,-1)
    yield from _chair(13.099,2.442,-1,0)
    yield from _chair(16.67,2.537,1,0)
    yield from _papers(13.822,2.61,.81)
    for x,y in ((14.324,2.245),(15.807,2.493),(14.52,2.751)):
        yield from _round(x,y,.81,.121,.019,"hotel_plaster")
        yield from _round(x,y,.829,.053,.097,"white",7)
        yield from _round(x,y,.926,.042,.002,"hotel_wood_dark",7)
        yield x+.063,y,.878,.036,.029,.041,"white"
    for z,r,h,key in ((.81,.104,.039,"metal"),(.849,.097,.271,"teal"),
                      (1.12,.072,.028,"hotel_silver"),(1.148,.066,.047,"ink")):
        yield from _round(14.883,2.363,z,r,h,key)


def boxes():
    for _, x, y, _, _, w, d in _FURNITURE:
        yield _block(x, y, w, d)
    yield from _research()
    yield from _water()
    yield from _mess()


def lamps():
    yield 8.,-9.286,1.942,(.78,.96,1.),260
    yield 8.81,-7.148,2.583,(1.,.829,.597),650
    yield 13.096,-2.693,2.385,(.799,.958,1.),480
    yield 16.895,-.139,2.18,(1.,.722,.409),445
    yield 14.783,2.358,2.286,(1.,.792,.506),525

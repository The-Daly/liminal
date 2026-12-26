"""Detached, sealed house for a single indoor court. Metres, front +X, floor pivot."""
from math import atan, cos, degrees, radians, sin, tau
from random import Random

from expedition_mesh import Model, bpy


DOOR = -1.15
WINDOW = 1.04
RIDGE = -.48
POST = 1.087
CORNER = 2.273
DIVIDER = -.146


def _extrude(m, a, b, profile, finish, depth=False):
    """A continuous milled profile along Y, or a gable section along X."""
    n = len(profile)
    points = [(d, u, z) if depth else (u, d, z) for d in (a, b) for u, z in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i, j, j+n, i+n))
    m._surface(finish, points, faces, smooth=False)


def _shell(m):
    # Continuous foundation and enclosed rear volume. X=0 is the door wall.
    m.box((-.782, 0, 1.105), (1.564, 4.512, 2.21), "neutral")
    m.box((-.79, 0, .079), (1.598, 4.58, .158), "neutral_trim")
    rng = Random(287)
    for i in range(18):
        z = .14+i*.115
        spans = [(-2.243, DOOR-.55), (DOOR+.55, 2.243)]
        if z > .70:
            spans[1:] = [(DOOR+.55, WINDOW-.83), (WINDOW+.83, 2.243)]
        for left, right in spans:
            _extrude(m, left, right, [(-.004,z), (.069,z), (.082,z+.007),
                     (.082,z+.021), (.059,z+.128), (-.004,z+.128)], "neutral_trim")
        _extrude(m, -2.235, 2.235, [(-1.56,z), (-1.602,z), (-1.602,z+.014),
                 (-1.582,z+.124), (-1.56,z+.124)], "neutral_trim")
        for s in (-1, 1):
            start = rng.uniform(2.296, 2.302)
            _extrude(m, -1.533, .016, [(s*u, z+h) for u, h in (
                (2.25,0), (start,0), (start,.014), (2.282,.129), (2.25,.129))],
                "neutral_trim", True)
    for s in (-1, 1):
        for x in (-1.553, .034):
            m.box((x, s*CORNER, 1.102), (.134, .129, 2.204), "white", .005)
            m.box((x, s*2.336, .119), (.148, .019, .237), "khaki", .003)
        m.box((-.769, s*2.297, .076), (1.46, .055, .152), "neutral", .004)
        m.box((-.769, s*2.316, .159), (1.47, .035, .03), "white")
        m.box((-.769, s*2.299, 2.149), (1.466, .071, .108), "white")
        m.box((-.769, s*2.33, 2.087), (1.466, .025, .027), "neutral")
        _side_window(m, s)
    m.box((-1.59, 0, .077), (.052, 4.483, .154), "neutral")
    m.box((-1.596, 0, 2.144), (.042, 4.493, .115), "white")
    for left, right in ((-2.26, DOOR-.55), (DOOR+.55, 2.26)):
        _extrude(m, left, right, [(-.003,0), (.113,0), (.113,.135),
                 (.101,.142), (.101,.157), (.083,.169), (-.003,.169)], "white")


def _side_window(m, s):
    # One narrow pantry sash, one wide pair with a dropped lower blind.
    x, w, bottom, top = ((-.898, .68, .837, 1.974) if s < 0
                         else (-.743, 1.106, 1.064, 1.967))
    z, h = (bottom+top)/2, top-bottom

    def board(u, v, a, b, height, size, color="white"):
        m.box((u, s*v, height), (a, b, size), color)

    board(x, 2.305, w+.14, .025, z, h+.127, "neutral")
    board(x, 2.322, w, .028, z, h, "glass")
    for sign in (-1, 1):
        board(x+sign*(w/2+.035), 2.342, .077, .089, z, h+.095)
        board(x+sign*(w/2+.077), 2.364, .017, .043, z, h+.125, "khaki")
        board(x+sign*(w/2-.014), 2.351, .032, .039, z, h)
    board(x, 2.362, w+.193, .114, top+.044, .083)
    board(x, 2.392, w+.225, .079, top+.087, .022, "khaki")
    board(x, 2.369, w+.214, .153, bottom-.011, .054)
    board(x, 2.338, w+.134, .063, bottom-.071, .073, "neutral")
    if s < 0:
        board(x, 2.365, w, .046, z-.014, .058)
        for offset in (-.11, .11):
            board(x+offset, 2.349, .022, .031, z+h*.25, h*.5)
        board(x, 2.351, w, .031, top-.186, .023)
        for i in range(7):
            board(x, 2.341, w-.058, .013, bottom+.042+i*.054, .045, "fabric")
    else:
        board(x+.093, 2.367, .065, .058, z, h)
        for offset in (-.366, -.142, .32):
            board(x+offset, 2.355, .017, .026, top-.113, .223)
        board(x, 2.365, w, .051, top-.223, .044)
        for i in range(12):
            board(x-.23, 2.346, .587, .022, top-.267-i*.044, .038,
                  "canvas" if i not in (5, 7) else "khaki")
        for dx in (.24, .393):
            board(x+dx, 2.354, .022, .038, bottom+.31, .626)


def _drain(m):
    # Only the pantry eave still has its gutter. A dogleg clears the cornice.
    _extrude(m, -1.616, 1.214, [(-2.388,2.229), (-2.464,2.229), (-2.48,2.253),
             (-2.48,2.216), (-2.455,2.188), (-2.407,2.188), (-2.388,2.207)],
             "neutral", depth=True)
    m.tube([(-.265,-2.427,2.206), (-.265,-2.426,2.114), (-.265,-2.401,2.059),
            (-.265,-2.364,2.021), (-.265,-2.354,1.944), (-.267,-2.354,.974),
            (-.257,-2.364,.257), (-.251,-2.379,.193), (-.216,-2.412,.146),
            (-.14,-2.426,.114)], .036, "neutral", n=12)
    for z, y in ((.334,-2.363), (.973,-2.354), (1.825,-2.354)):
        m.box((-.265,-2.315,z), (.144,.063,.028), "gunmetal")
        m.rod((-.265,y,z-.019), (-.265,y,z+.019), .045, "gunmetal", n=12)
        for dx in (-.058, .058):
            m.rod((-.265+dx,-2.345,z), (-.265+dx,-2.352,z), .007, "rust", n=6)


def _roof(m):
    # Full-depth roof: unequal pitches meet at one continuous, exposed ridge.
    _extrude(m, -1.573, 1.113, [(-2.373,2.194), (2.373,2.194),
             (RIDGE,2.682)], "neutral_trim", True)
    m.box((.56, 0, 2.19), (1.119, 4.568, .025), "neutral")
    for i in range(12):
        m.box((.047+.094*i, 0, 2.175), (.09, 4.51, .016), "neutral_trim")
    for x in (-1.588, 1.126):
        m.box((x, 0, 2.199), (.086, 4.804, .074), "white", .003)
        m.box((x, 0, 2.239), (.116, 4.829, .019), "khaki")
    rng = Random(361)
    for s in (-1, 1):
        run = 2.48-s*RIDGE
        pitch = .45/run

        def slope(a, b, start, stop, level, thick, color):
            u, v = RIDGE+s*start, RIDGE+s*stop
            high, low = level-start*pitch, level-stop*pitch
            _extrude(m, a, b, [(u,high-thick), (v,low-thick),
                     (v,low), (u,high)], color, True)

        slope(-1.65, 1.25, 0, run, 2.721, .071, "gunmetal")
        slope(1.165, 1.234, 0, run-.012, 2.708, .116, "white")
        slope(1.228, 1.246, 0, run-.012, 2.693, .035, "neutral")
        slope(-1.642, -1.567, 0, run-.012, 2.702, .107, "white")
        m.box((-.199, s*2.404, 2.229), (2.833, .116, .078), "white")
        # Split slate courses; the short offcuts alternate between opposite ends.
        count = 10 if s < 0 else 14
        for j in range(count):
            a = -1.65
            while a < 1.249:
                b = min(1.25, a+(.164 if j%2 and a == -1.65 else .332))
                slope(a, b-.003, run*j/count, run*(j+1)/count-.003,
                      rng.uniform(2.728, 2.738), .019, rng.choice(("rubber",)*5+("gunmetal",)))
                a = b
        for j in range(5):
            z = 2.249+j*.071
            lo = max(0., (2.636-z)/pitch)
            hi = max(0., (2.636-z-.068)/pitch)
            _extrude(m, 1.103, 1.14, [(RIDGE,z), (RIDGE+s*lo,z),
                     (RIDGE+s*hi,z+.068), (RIDGE,z+.068)], "neutral_trim", True)
    _extrude(m, -1.65, 1.25, [(RIDGE-.099,2.696), (RIDGE,2.724),
             (RIDGE+.099,2.71), (RIDGE+.099,2.738), (RIDGE,2.76),
             (RIDGE-.099,2.732)], "gunmetal", True)
    for x, sign in ((1.15, 1), (-1.58, -1)):
        m.box((x, RIDGE, 2.408), (.035, .466, .207), "rubber")
        for i in range(5):
            m.box((x+sign*.021, RIDGE, 2.33+.037*i), (.026, .436, .028),
                  "neutral", rot=(0, -sign*28, 0))
        for side in (-1, 1):
            m.box((x+sign*.025, RIDGE+side*.235, 2.41), (.05, .029, .241), "white")
            m.box((x+sign*.025, RIDGE, 2.41+side*.109), (.05, .455, .023), "white")


def _casing(m, center, half, base):
    for s in (-1, 1):
        height = 2.156-base
        for x, offset, d, w, color in ((.107,.014,.154,.034,"white"),
                                      (.144,.072,.068,.096,"white"),
                                      (.183,.105,.021,.022,"khaki"),
                                      (.186,.039,.018,.016,"white")):
            m.box((x, center+s*(half+offset), base+height/2), (d,w,height), color,.003)
    m.box((.118,center,2.16),(.174,2*half+.25,.082),"white",.004)
    _extrude(m, center-half-.156, center+half+.156,
             [(.082,2.184), (.195,2.184), (.209,2.201), (.226,2.206),
              (.226,2.223), (.082,2.223)], "white")


def _window(m):
    # Broad sitting-room light with one narrow casement and a leaded transom.
    _casing(m, WINDOW, .83, .722)
    m.box((.024, WINDOW, 1.427), (.066, 1.679, 1.398), "rubber")
    m.box((.064, WINDOW, 1.427), (.022, 1.64, 1.363), "glass")
    for y in (-.804, .261, .807):
        m.box((.137, WINDOW+y, 1.425), (.081, .054, 1.38), "white", .003)
    for z in (.754, 1.783, 2.091):
        m.box((.145, WINDOW, z), (.07, 1.635, .052), "white", .003)
    for j in range(6):
        y = WINDOW-.656+j*.263
        m.tube([(.128,y-.127,1.94), (.128,y,2.075), (.128,y+.127,1.94),
                (.128,y,1.804), (.128,y-.127,1.94)], .007, "neutral", n=5)
        if j:
            m.box((.134, y-.131, 1.938), (.044, .019, .261), "white")
    # Half-drawn shade. The cords are still straight; the wooden bottom bar is not.
    for i in range(14):
        m.box((.091, WINDOW-.274, 1.721-i*.043), (.016, 1.024, .039),
              "khaki" if i not in (2, 10) else "canvas", rot=(0, 22, 0))
    m.box((.115, WINDOW-.273, 1.132), (.034, 1.018, .038), "neutral", rot=(-1.65,0,0))
    for dy in (-.677, .141):
        m.rod((.106, WINDOW+dy, 1.13), (.106, WINDOW+dy, 1.766), .003, "white", n=6)
    for i in range(2):
        y = WINDOW+.201+i*.013
        z = .917+i*.055
        m.tube([(.123,y,1.769), (.121,y-.01,1.382), (.123,y,z)], .002, "khaki", n=6)
        m.rod((.123,y,z-.031), (.123,y,z), .009, "brass", r2=.004, n=8)
    for z in (1.053, 1.432):
        m.box((.149, WINDOW+.529, z), (.024, .512, .027), "white")
    m.box((.178, WINDOW+.261, 1.24), (.022, .042, .104), "brass", .004)
    m.rod((.185,WINDOW+.261,1.255), (.213,WINDOW+.342,1.231), .01, "brass")
    _extrude(m, WINDOW-.998, WINDOW+.998, [(.066,.68),(.262,.68),(.278,.69),
             (.278,.72),(.27,.727),(.066,.746)],"white")
    m.box((.124,WINDOW,.637),(.088,1.877,.094),"white",.004)
    m.box((.165,WINDOW,.593),(.032,1.904,.021),"khaki",.003)


def _brickwork(m):
    rng = Random(418)
    m.box((.05, DOOR, 1.105), (.043, 1.108, 2.057), "neutral", .002)
    for row in range(27):
        edge = -.555
        while edge < .555:
            width = .114 if row%2 and edge == -.555 else .222
            end = min(.555, edge+width)
            y = DOOR+(edge+end)/2
            z = .084+(row+.5)*.076
            half = (end-edge)/2-rng.uniform(.004,.006)
            h = rng.uniform(.032,.034)
            color = rng.choice(("rust","rust","rust","leather","rust","leather","canvas"))
            # Two clipped perimeter rings and a recessed mortar bed, not painted lines.
            x = rng.uniform(.084,.094)
            points, faces = [], []
            for d, inset in ((.064,0), (x-.003,0), (x,.003)):
                a, b = half-inset, h-inset
                c = .004
                for u,v in ((a-c,-b),(a,-b+c),(a,b-c),(a-c,b),
                            (-a+c,b),(-a,b-c),(-a,-b+c),(-a+c,-b)):
                    points.append((d, y+u, z+v))
            for j in range(16):
                k = j-7 if j%8 == 7 else j+1
                faces.append((j,k,k+8,j+8))
            faces.extend((tuple(reversed(range(8))),tuple(range(16,24))))
            m._surface(color,points,faces,smooth=False)
            edge = end


def _door(m):
    _brickwork(m)
    _casing(m, DOOR, .55, .045)
    m.box((.203, DOOR, .033), (.42, 1.329, .066), "neutral", .009)
    m.box((.173, DOOR, .076), (.23, 1.113, .034), "brass", .005)
    for i in range(4):
        m.rod((.194+i*.024, DOOR-.54, .092), (.194+i*.024, DOOR+.54, .092),
              .0027, "gunmetal", n=8)
    m.box((.768,DOOR,.057), (.599,1.015,.018), "rubber", .008)
    m.box((.768,DOOR,.067), (.558,.966,.008), "canvas", .003)
    for s in (-1,1):
        m.box((.768+s*.236,DOOR,.071),(.009,.898,.002),"leather")
        m.box((.768,DOOR+s*.445,.071),(.481,.009,.002),"leather")

    # Local coordinates relative to the hinge pin; the lock edge swings toward +X.
    angle = -61
    c, s = cos(radians(angle)), sin(radians(angle))

    def at(x, y, z):
        return (.21+c*x-s*y, DOOR-.534+s*x+c*y, z)

    def board(x,y,z,d,w,h,finish,bevel=.003):
        m.box(at(x,y,z),(d,w,h),finish,bevel,rot=(0,0,angle))

    board(0,.532,1.109,.054,1.064,2.018,"clippers",.006)
    for z in (.344,1.123,1.913):
        board(.028,.046,z,.005,.091,.102,"brass",.001)
        for i in range(5):
            m.rod(at(.023,0,z-.06+.024*i),at(.023,0,z-.037+.024*i),
                  .011,"brass" if i%2 else "gunmetal")
    for y in (.303,.761):
        for z,h in ((.519,.57),(1.313,.756),(1.864,.211)):
            board(.028,y,z,.013,.377,h,"leather",.006)
            board(.037,y,z,.022,.334,h-.043,"clippers",.01)
            for sign in (-1,1):
                board(.036,y+.186*sign,z,.019,.014,h,"clippers",.005)
                board(.036,y,z+sign*(h-.014)/2,.019,.368,.014,"clippers",.005)
    board(.032,.532,.16,.012,1.019,.081,"brass",.003)
    board(0,1.065,1.059,.041,.006,.194,"brass",.002)
    board(0,1.074,1.047,.023,.017,.034,"gunmetal",.003)
    for side in (-1,1):
        for z,r in ((1.047,.044),(1.198,.032),(1.691,.013)):
            m.rod(at(side*.026,.994 if z<1.5 else .532,z),
                  at(side*.043,.994 if z<1.5 else .532,z),r,"brass",n=24)
        m.rod(at(.04*side,.994,1.047),at(.089*side,.994,1.047),.017,"brass")
        m.ell(at(.09*side,.994,1.047),(.033,.035,.035),"brass",n=20)
        board(.044*side,.994,1.198,.004,.004,.019,"rubber",.001)
        m.rod(at(.043*side,.532,1.691),at(.046*side,.532,1.691),.008,"glass")


def _deck(m):
    # Continuous skirt under individual floorboards, no unsupported front lip.
    m.box((.611, 0, .016), (1.238, 4.711, .032), "neutral")
    m.box((1.232, 0, .024), (.036, 4.726, .048), "neutral_trim")
    rng = Random(91)
    for i in range(35):
        y = (i-17)*.135
        finish = "neutral" if i in (3, 14, 21, 30) else "neutral_trim"
        m.box((.622, y, .039), (1.243, .131, .02), finish)
        for dy in (-.039, .039):
            x = 1.184+rng.uniform(-.006,.006)
            m.rod((x,y+dy,.047), (x,y+dy,.05), .0038, "gunmetal", n=6)


def _return(m, s):
    # Boxed wainscot and deep sills. One return is glazed; the other has an
    # open lower light beneath a short fixed sash, exposing the hinge side.
    y = s*CORNER
    m.box((.554,y,.425), (1.052,.113,.806), "neutral")
    for i in range(9):
        x = .148+i*.103
        for face in (-1, 1):
            m.box((x,y+face*.058,.442), (.099,.019,.617), "neutral_trim")
            m.box((x-.041,y+face*.068,.442), (.013,.009,.617), "neutral")
    for z, depth, h, color in ((.105,.147,.126,"white"), (.77,.145,.081,"white"),
                                (.822,.19,.045,"khaki"), (.851,.206,.023,"white"),
                                (1.878,.125,.048,"white"), (2.117,.145,.104,"white")):
        m.box((.56, y, z), (1.03,depth,h), color, .003)
    m.box((.55,y,1.987), (.963,.032,.19), "glass")
    for x in (.278, .514, .751):
        m.box((x,y,1.986), (.032,.072,.193), "white")
    if s > 0:
        m.box((.55, y, 1.355), (.955,.028,1.008), "glass")
        m.box((.551, y, 1.348), (.929,.081,.049), "white")
        for x in (.389, .701):
            m.box((x, y, 1.358), (.034,.082,1.003), "white")
    else:
        for x in (.132, .964):
            m.box((x, y, 1.358), (.062,.122,1.006), "white")
        for x in (.188, .908):
            _extrude(m, y-.045, y+.045, [(x-.044,1.856), (x+.044,1.856),
                     (x+.044,1.78), (x,1.719), (x-.044,1.78)], "white")


def _post(m, y):
    m.box((POST,y,1.109),(.142,.147,2.162),"white",.005)
    for z, w, h, color in (
            (.16,.193,.248,"neutral"), (.294,.202,.048,"white"),
            (.332,.171,.035,"khaki"), (.934,.168,.035,"white"),
            (1.978,.166,.037,"khaki"), (2.021,.18,.054,"white"),
            (2.068,.212,.045,"white"), (2.119,.24,.063,"neutral")):
        m.box((POST,y,z),(w,w,h),color,.003)
    for dy in (-.048,.048):
        m.box((POST+.071,y+dy,1.465),(.008,.011,.979),"khaki")
    # Curved sawn brackets share the post head and the long front header.
    for s in (-1, 1):
        if abs(y+s*.34) > CORNER:
            continue
        profile = [(y+s*d,z) for d,z in ((.063,1.771), (.113,1.771), (.125,1.848),
                   (.144,1.9), (.177,1.944), (.223,1.971), (.31,1.988),
                   (.344,2.016), (.344,2.112), (.063,2.112))]
        _extrude(m, POST-.039, POST+.039, profile, "white", True)


def _balustrade(m):
    rng = Random(58)
    center = (DIVIDER+CORNER)/2
    length = CORNER-DIVIDER-.12
    # Sag into the outer corner. Each tenon follows the local rail height.
    drop = .014
    tilt = -degrees(atan(drop))
    for z, w, h, color in ((.174,.087,.078,"white"), (.829,.088,.086,"white"),
                           (.886,.134,.039,"khaki"), (.912,.142,.021,"white")):
        m.box((POST, center, z), (w,length,h), color, .004, (tilt if z > .5 else 0,0,0))
    for i in range(15):
        y = center+(i-7)*.15+rng.uniform(-.009,.009)
        lean = rng.uniform(-.016, .021) if i != 4 else -.046
        top = .794-drop*(y+lean-center)
        width = rng.uniform(.037,.045)
        # One lost spindle has only a split heel still pegged into the shoe.
        if i == 10:
            m.box((POST,y,.267),(.054,.054,.124),"white",.002)
            _extrude(m, POST-.024, POST+.024,
                     [(y-.026,.324),(y+.026,.324),(y+.025,.385),
                      (y-.007,.358),(y-.021,.419)], "leather", True)
            continue
        m.loft([(POST, y+t*lean, .205+(top-.205)*t, width*r, width*r)
                for t,r in ((0,.79),(.145,.79),(.16,.99),(.192,.99),(.214,.65),
                            (.26,.49),(.365,.44),(.47,.62),(.57,.84),(.618,.83),
                            (.682,.54),(.72,.49),(.738,.84),(.77,.84),(.785,.69),
                            (1,.69))], "white", n=10)
        if i in (1, 4, 9, 14):
            m.rod((POST,y+.157*lean,.295), (POST,y+.19*lean,.317),
                  width*1.01, "khaki", n=10)


def _wear(m):
    # Feathered islands of exposed undercoat along edges and below wet joints.
    rng = Random(776)
    for x, y, z, span, count in ((POST+.071,DIVIDER,.45,1.44,16),
                                  (POST+.071,-CORNER,.37,1.3,9),
                                  (POST+.071,CORNER,.37,1.3,14),
                                  (.178,DOOR-.622,.154,1.62,13),
                                  (.178,WINDOW-.902,.995,.81,6)):
        for _ in range(count):
            u = y+rng.uniform(-.037,.038)
            low = z+span*rng.random()
            size = rng.uniform(.009,.081)
            w = rng.uniform(.002,.008)
            _extrude(m, x-.014, x+.002, [(u-w,low), (u+w,low+size*.29),
                     (u+w*.51,low+size*.75), (u,low+size), (u-w*.65,low+size*.54)],
                     rng.choice(("khaki","canvas","neutral")), True)


def _porch(m):
    _deck(m)
    for s in (-1,1):
        _return(m, s)
    m.box((POST, 0, 2.14),(.226,4.726,.124),"neutral_trim")
    m.box((1.203, 0, 2.113),(.019,4.74,.058),"white")
    for y in (-CORNER, DIVIDER, CORNER):
        _post(m, y)
    _balustrade(m)
    _wear(m)
    # Dead bell and a cold, hooded lantern, not a guide light.
    y = -.338
    m.box((.113,y,1.754),(.089,.128,.248),"gunmetal",.011)
    m.tube([(.152,y,1.819),(.174,y,1.869),(.21,y,1.902),
            (.285,y,1.912),(.337,y,1.892),(.348,y,1.835)],.013,"gunmetal")
    x = .348
    m.loft([(x,y,z,r,r) for z,r in ((1.514,.009),(1.53,.025),(1.548,.02),
            (1.579,.079),(1.596,.079),(1.6,.066))],"gunmetal",n=8)
    m.loft([(x,y,1.594,.064,.064),(x,y,1.787,.09,.09)],"glass",n=8)
    for i in range(8):
        a = tau*i/8
        m.rod((x+.065*cos(a),y+.065*sin(a),1.586),
              (x+.091*cos(a),y+.091*sin(a),1.794),.005,"gunmetal",n=8)
    m.loft([(x,y,z,r,r) for z,r in ((1.777,.096),(1.785,.107),(1.793,.107),
            (1.803,.085),(1.844,.03),(1.852,.021),(1.858,.018))],"gunmetal",n=8)
    m.ell((x,y,1.859),(.018,.018,.023),"brass",n=14)
    m.box((.19,DOOR+.631,1.031),(.033,.052,.095),"brass",.006)
    m.rod((.205,DOOR+.631,1.031),(.221,DOOR+.631,1.031),.014,"rubber")


def build(m):
    _shell(m)
    _roof(m)
    _drain(m)
    _window(m)
    _door(m)
    _porch(m)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model()
    build(model)
    model.export("SM_LD_InsetHouse")

"""B.N.T.G. parcel wicket. Run py -3.13 -B scripts/model_hub_exchange.py.

Floor pivot; the customer stands on the -Y side. All dimensions are metres.
"""
from math import cos, pi, radians, sin
from random import Random

from expedition_mesh import Model, ROOT, bpy


NAME = "SM_LD_HubExchange"
PAINT, BAND = "bntg", "bntg_trim"
IRON, EDGE = "gunmetal", "steel"


def _stud(m, x, y, z, r=.009, finish=EDGE):
    m.rod((x, y+.005, z), (x, y-.005, z), r, finish, n=6)


def _pull(m, x, y, z, width, reach=.046):
    """Folded drawer pull with feet sunk into the mounting plate."""
    left, right = x-width/2, x+width/2
    for u in (left, right):
        m.rod((u, y+.006, z), (u, y-.011, z), .022, IRON, n=12)
    path = [(left, y, z)]
    for i in range(5):
        a = i*pi/8
        path.append((left+.021*(1-cos(a)), y-reach+.021*(1-sin(a)), z))
    for i in range(5):
        a = i*pi/8
        path.append((right-.021*(1-sin(a)), y-reach+.021*(1-cos(a)), z))
    path.append((right, y, z))
    m.tube(path, .010, EDGE, n=10)


def _number(m, value, x, y, z, height, finish):
    # Small applied warehouse numerals. Separate strokes keep the stencil cuts.
    strokes = ((0, .46), (.26, .23), (.26, -.23), (0, -.46),
               (-.26, -.23), (-.26, .23), (0, 0))
    digits = ("012345", "12", "01643", "01623", "5612",
              "05623", "056432", "012", "0123456", "015623")
    # Facing the -Y counter in UE, screen right is local -X.
    for i, digit in enumerate(value):
        u = x - (i-(len(value)-1)/2)*.78*height
        for s in digits[int(digit)]:
            dx, dz = strokes[int(s)]
            w, h = (.395, .102) if not dx else (.098, .326)
            m.box((u-dx*height, y, z+dz*height), (w*height, .003, h*height), finish)


def _cabinet(m):
    # A deep plinth and hemmed steel carcass, with a boot recess below.
    m.box((0, 0, .068), (3.36, .978, .136), IRON, .012)
    m.box((0, 0, .526), (3.398, .946, .813), PAINT, .017)
    m.box((0, 0, .937), (3.456, 1.024, .056), IRON, .009)
    m.box((0, 0, .976), (3.50, 1.10, .048), EDGE, .012)
    m.box((0, -.503, .883), (3.411, .069, .065), BAND, .005)
    m.box((0, -.535, .853), (3.391, .012, .011), IRON)
    for x in (-1.638, -.853, .853, 1.638):
        m.box((x, -.48, .495), (.065, .060, .735), IRON, .006)
        for z in (.18, .794):
            _stud(m, x, -.51, z, .012)

    # Two docket drawers, then the broad pressed apron below the opening.
    for z in (.318, .66):
        m.box((-1.246, -.474, z), (.693, .019, .329), IRON)
        m.box((-1.246, -.487, z), (.674, .029, .312), PAINT, .009)
        _pull(m, -1.246, -.501, z+.048, .227, .039)
        m.box((-1.246, -.504, z-.065), (.162, .012, .062), "brass", .004)
        m.box((-1.246, -.510, z-.065), (.141, .003, .043), "khaki")
        _number(m, "17" if z < .5 else "16", -1.246, -.512, z-.065, .031, IRON)
    m.box((0, -.476, .49), (1.593, .021, .665), IRON, .009)
    m.box((0, -.49, .49), (1.554, .021, .623), PAINT, .009)
    for i in range(-5, 6):
        m.box((i*.137, -.503, .491), (.064, .021, .523), PAINT, .010)
    for x in (-.735, .735):
        for z in (.217, .763):
            _stud(m, x, -.50, z)
    # Vented lock-up and hasp.
    m.box((1.247, -.475, .49), (.687, .024, .675), IRON)
    m.box((1.247, -.491, .49), (.662, .026, .652), PAINT, .009)
    for i in range(9):
        z = .251+i*.051
        m.box((1.306, -.504, z), (.342, .005, .020), IRON)
        m.box((1.306, -.511, z+.011), (.351, .025, .011), PAINT,
              .003, rot=(23, 0, 0))
    for z in (.265, .715):
        m.rod((1.572, -.505, z-.064), (1.572, -.505, z+.064), .019, EDGE, n=10)
        m.box((1.566, -.504, z), (.105, .014, .052), IRON)
    m.box((1.008, -.504, .512), (.085, .018, .148), IRON, .008)
    m.rod((1.008, -.509, .512), (1.008, -.523, .512), .028, "brass", n=20)
    m.box((1.008, -.523, .512), (.028, .003, .006), IRON, rot=(0, -22, 0))
    # Small interruptions along the paint where the bins rub the counter.
    rng = Random(443)
    for x in (-1.47, -.47, .35, .58, 1.52):
        for i in range(4):
            m.box((x+i*.041, -.5376, .903-rng.random()*.029),
                  (.009+rng.random()*.026, .0018, .002+rng.random()*.004),
                  rng.choice((IRON, "neutral")), rot=(0, rng.uniform(-14, 14), 0))


def _cage(m):
    # Separate grille planes and a deeper boxed cap: the wall remains visible
    # between the crossbars. Mesh wraps both ends, not the service opening.
    for sign in (-1, 1):
        x = sign*1.665
        for y in (-.148, .437):
            m.box((x, y, 1.948), (.103, .101, 1.908), PAINT, .008)
            m.box((x, y, 1.068), (.136, .139, .143), IRON, .008)
            m.box((x, y, 2.826), (.127, .125, .112), IRON, .006)
        m.box((sign*.866, -.148, 1.941), (.092, .103, 1.897), IRON, .005)
        m.box((sign*.866, -.201, 1.555), (.060, .012, 1.065), PAINT, .004)
        for z in (1.061, 1.52, 1.994):
            _stud(m, sign*.866, -.208, z)
        for z in (1.044, 2.015, 2.793):
            m.box((x, .139, z), (.059, .561, .062), IRON, .004)
            m.box((sign*1.266, -.15, z), (.765, .066, .075), PAINT, .005)
        for i in range(5):
            u = sign*(1.001+.133*i)
            m.rod((u, -.158, 1.047), (u, -.158, 2.833), .014, IRON, n=10)
        for i in range(4):
            y = -.032+i*.118
            m.rod((x, y, 1.059), (x, y, 2.814), .012, IRON, n=8)
        for z in (1.323, 1.674, 2.279, 2.532):
            m.rod((sign*.895, -.141, z), (x, -.141, z), .009, EDGE, n=8)
            m.rod((x-sign*.016, -.131, z), (x-sign*.016, .439, z), .008, IRON, n=8)
        # Cap stiffeners and gusset bolts visible in three-quarter views.
        m.rod((x, -.134, 2.53), (x, .28, 2.89), .026, PAINT, n=8)
        for z in (1.062, 2.83):
            _stud(m, x, -.216 if z < 2 else -.209, z, .013)
    m.box((0, .142, 2.912), (3.478, .77, .093), PAINT, .012)
    m.box((0, .141, 2.965), (3.514, .796, .029), IRON, .006)
    m.box((0, -.243, 2.911), (3.412, .017, .034), BAND, .003)
    m.box((0, -.149, 2.792), (1.70, .082, .089), IRON, .004)
    m.box((0, -.141, 2.065), (1.697, .076, .074), IRON, .004)
    for i in range(-6, 7):
        x = i*.126
        m.rod((x, -.145, 2.075), (x, -.145, 2.79), .012, IRON, n=10)
    m.rod((-.85, -.129, 2.598), (.85, -.129, 2.598), .008, EDGE, n=8)


def _hatch(m):
    # Shutter parked partway up. The end channels and paired sheaves show
    # how it slides; an uninterrupted opening remains under the grab bar.
    m.box((0, -.222, 2.267), (1.686, .05, .389), PAINT, .009)
    for i in range(6):
        m.box((0, -.249, 2.111+i*.061), (1.632, .017, .021), IRON, .004)
    m.box((0, -.23, 2.068), (1.704, .092, .059), BAND, .008)
    m.box((0, -.23, 2.033), (1.637, .066, .021), "rubber", .005)
    _pull(m, 0, -.274, 2.067, .254)
    for sign in (-1, 1):
        x = sign*.834
        m.box((x, -.235, 1.76), (.046, .078, 1.53), EDGE, .005)
        m.box((x, -.275, 1.763), (.029, .009, 1.457), IRON)
        m.box((x, -.228, 1.043), (.076, .114, .082), BAND, .005)
        x = sign*.721
        for y1, y2, radius, finish in ((-.154, -.221, .029, EDGE),
                                      (-.205, -.224, .081, IRON),
                                      (-.22, -.253, .064, "brass"),
                                      (-.25, -.261, .079, IRON),
                                      (-.26, -.27, .021, EDGE)):
            m.rod((x, y1, 2.786), (x, y2, 2.786), radius, finish, n=24)
        path = [(x-.069, -.236, 2.44)]
        for i in range(13):
            a = pi*i/12
            path.append((x-.069*cos(a), -.236, 2.786+.069*sin(a)))
        path.append((x+.069, -.236, 2.44))
        m.tube(path, .007, "rubber", n=8)
    m.box((0, -.26, 2.27), (.397, .026, .252), IRON, .009)
    m.box((0, -.274, 2.27), (.369, .014, .224), BAND, .006)
    _number(m, "04", 0, -.282, 2.27, .15, "white")
    for x in (-.161, .161):
        _stud(m, x, -.281, 2.27, .008)


def _crate(m, x, y, base, w, d, h, tag, panel):
    # A darker core shows through individual slats. The binding straps pass
    # across the lid, around the ends and under the lower cleat.
    front, back = y-d/2, y+d/2
    mid, top = base+h/2, base+h
    m.box((x, y, mid), (w-.034, d-.046, h-.015), "leather", .008)
    for i in range(4):
        z = base+(i+.5)*h/4
        m.box((x, y, z), (w-.018, d-.02, h/4-.006), panel, .003)
    for z in (base+.027, top-.027):
        m.box((x, y, z), (w, d, .052), "khaki", .005)
    for side in (-1, 1):
        u = x+side*(w/2-.037)
        m.box((u, front+.008, mid), (.052, .033, h-.078), "khaki", .004)
        for z in (base+.074, top-.074):
            _stud(m, u, front-.009, z, .006, IRON)
        u = x+side*w*.284
        for v in (front, back):
            m.box((u, v, mid), (.034, .025, h+.002), IRON, .003)
        for z in (base, top):
            m.box((u, y, z), (.035, d+.012, .009), IRON)
        m.box((u, front-.014, mid-.036), (.051, .014, .060), EDGE, .004)
        m.box((u, front-.022, mid-.036), (.029, .005, .034), IRON)
    m.box((x, front+.008, mid+.027), (.194, .009, .100), "white", .002)
    m.box((x-.063, front+.002, mid+.027), (.027, .005, .093), BAND)
    _number(m, tag, x+.018, front+.0025, mid+.027, .063, IRON)


def _freight(m):
    for sign in (-1, 1):
        x = sign*1.266
        m.box((sign*.898, .439, 1.945), (.066, .065, 1.903), IRON, .005)
        m.box((x, .16, 1.996), (.777, .618, .055), EDGE, .005)
        m.box((x, .16, 1.956), (.74, .06, .039), IRON)
    _crate(m, -1.26, .165, 1.003, .611, .47, .54, "31", "neutral")
    _crate(m, 1.263, .158, 1.003, .651, .48, .433, "22", "khaki")
    _crate(m, 1.294, .163, 1.441, .567, .43, .371, "08", "neutral")
    _crate(m, -1.253, .172, 2.026, .603, .455, .324, "15", "neutral")
    # A single clearance strip on the empty right shelf, not a glowing marker.
    m.box((1.24, -.185, 2.014), (.243, .011, .047), "khaki", .003)
    for i in range(5):
        m.box((1.162+.031*i, -.191, 2.014), (.013, .003, .031), IRON, rot=(0, 21, 0))


def _scale(m):
    x, y = -.419, -.048
    m.box((x, y, 1.029), (.518, .526, .064), "rubber", .022)
    m.box((x, y, 1.073), (.492, .492, .073), PAINT, .028)
    m.loft([(x, y, z, a, b) for z, a, b in (
        (1.09, .213, .212), (1.118, .206, .206), (1.18, .159, .173),
        (1.31, .124, .138), (1.481, .104, .114), (1.526, .116, .12),
        (1.55, .11, .115))], PAINT, n=32)
    m.rod((x, y, 1.534), (x, y, 1.65), .059, EDGE, n=24)
    m.rod((x, y, 1.598), (x, y, 1.634), .102, IRON, n=24)
    # Shallow pressed weighing pan, rolled rim and raised platform.
    m.loft([(x, y, z, a, b) for z, a, b in (
        (1.622, .177, .114), (1.642, .284, .204), (1.667, .319, .238),
        (1.68, .324, .24), (1.689, .318, .237))], EDGE, n=40)
    m.box((x, y, 1.691), (.464, .281, .011), "rubber", .005)
    m.box((x, y, 1.764), (.297, .20, .138), "khaki", .011, rot=(0, 0, -6))
    for t in (-.072, .072):
        m.box((x+t, y-.105*t, 1.766), (.016, .202, .14), "leather", .003,
              rot=(0, 0, -6))
    # Tubular glass would hide the painted dial with these opaque field slots.
    # Instead seat the face behind a real stepped bezel.
    z = 1.342
    for first, last, radius, key in ((-.06, -.237, .207, PAINT),
                                    (-.226, -.275, .222, EDGE),
                                    (-.269, -.285, .211, IRON),
                                    (-.28, -.289, .191, "white")):
        m.rod((x, first, z), (x, last, z), radius, key, n=56)
    for i in range(51):
        angle = (i-25)*5.2
        a = radians(angle)
        major = i % 5 == 0
        r = .164 if major else .171
        m.box((x+r*sin(a), -.290, z+r*cos(a)),
              (.006 if major else .003, .003, .029 if major else .015),
              BAND if i >= 45 else IRON, rot=(0, angle, 0))
        if i % 10 == 0:
            _number(m, str(i//5), x+.121*sin(a), -.290, z+.121*cos(a), .032, IRON)
    a = radians(-38)
    m.rod((x, -.288, z), (x, -.302, z), .024, IRON, n=20)
    m.box((x+.052*sin(a), -.297, z+.052*cos(a)), (.011, .008, .19),
          "red", .003, rot=(0, -38, 0))
    m.rod((x, -.301, z), (x, -.309, z), .013, "brass", n=16)
    m.box((x, -.290, z-.062), (.079, .003, .014), BAND)
    for side in (-1, 1):
        _stud(m, x+side*.153, -.284, z-.13, .005, "brass")


def _manifests(m):
    # Rear pinboard is attached between the back uprights. Keep its left
    # half dark and low so the silhouette of the scale stays distinct.
    m.box((0, .439, 1.381), (1.781, .042, .778), IRON, .008)
    m.box((0, .414, 1.398), (1.701, .018, .674), "neutral", .004)
    for i, x in enumerate((.045, .316, .575)):
        z = 1.474 - i*.028
        m.box((x, .398, z), (.214, .02, .306), "leather", .006)
        m.box((x, .387, z), (.19, .009, .274), "khaki" if i == 1 else "white")
        m.box((x, .38, z+.126), (.098, .015, .043), EDGE, .005)
        m.box((x, .379, z+.079), (.158, .008, .018), BAND)
        for j in range(6):
            width = .069+.023*((i+3*j) % 4)
            m.box((x-.079+width/2, .382, z+.041-.021*j), (width, .003, .004), "neutral")
        m.box((x+.041, .381, z-.101), (.061, .005, .022), BAND, rot=(0, 9, 0))
    # A ticket book parked alongside the transfer tray.
    m.box((-.078, -.341, 1.012), (.16, .27, .027), "leather", .006)
    m.box((-.078, -.344, 1.036), (.141, .244, .024), "khaki", .003)
    m.box((-.078, -.345, 1.048), (.137, .24, .003), "white")
    m.box((-.078, -.241, 1.051), (.113, .028, .011), EDGE, .003)
    for i in range(7):
        m.box((-.083, -.281-i*.023, 1.05), (.099, .0025, .002), "neutral")


def _transfer(m):
    # Two runners, an open-ended sliding parcel tray and its hand grip.
    for x in (.123, .686):
        m.box((x, -.063, 1.022), (.067, .891, .05), IRON, .007)
        m.box((x, -.091, 1.05), (.034, .809, .026), EDGE, .004)
    m.box((.404, -.123, 1.073), (.698, .724, .035), EDGE, .008)
    m.box((.404, -.122, 1.092), (.597, .685, .012), "rubber", .004)
    for x in (.078, .731):
        m.box((x, -.127, 1.122), (.036, .71, .088), PAINT, .008)
    m.box((.404, -.477, 1.112), (.673, .035, .089), BAND, .006)
    _pull(m, .404, -.493, 1.112, .239)
    for x in (.151, .657):
        _stud(m, x, -.494, 1.112)
    for i in range(10):
        y = -.407+i*.063
        m.rod((.089, y, 1.114), (.717, y, 1.114), .024, EDGE, n=12)
    m.box((.443, .024, 1.212), (.318, .259, .152), "khaki", .008)
    m.box((.443, .023, 1.213), (.054, .263, .155), "leather", .003)
    m.box((.354, .013, 1.288), (.093, .157, .004), "white", rot=(0, 0, -9))


def build():
    m = Model()
    for part in (_cabinet, _cage, _hatch, _freight, _scale, _manifests, _transfer):
        part(m)
    bounds = [(min(v.co[i] for v in m.bm.verts), max(v.co[i] for v in m.bm.verts))
              for i in range(3)]
    print("UE bounds, metres:", bounds)
    (x0, x1), (y0, y1), (z0, z1) = bounds
    if not (-1.8 <= x0 < x1 <= 1.8 and -.56 <= y0 < y1 <= .56
            and z0 == 0 and z1 <= 3.75):
        raise ValueError(bounds)
    for slot in m.slots:
        path = ROOT / "Content/Expedition/Models" / f"M_Field_{slot}.uasset"
        if not path.is_file():
            raise FileNotFoundError(path)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build().export(NAME)

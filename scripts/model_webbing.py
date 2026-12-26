"""Torso-mounted field kit for the -X facing crew. Dimensions in metres."""

from math import dist, sqrt


def _stitch(m, path, thread):
    """Short, recessed running stitches along a curved panel edge."""
    for a, b in zip(path, path[1:]):
        count = max(1, round(dist(a, b) / .008))
        for i in range(count):
            ends = [tuple(x + (y-x)*(i+t)/count for x, y in zip(a, b))
                    for t in (.16, .84)]
            m.rod(*ends, .0008, thread, n=5)


def _harness(m, variant):
    # The front risers flare over the ribs, narrow at the collarbones and
    # overlap the padded shoulder saddles before continuing down the back.
    web = ("trim", "khaki", "leather")[variant]
    width = (.029, .025, .021)[variant]
    for s in (-1, 1):
        m.loft([
            (-.082, s*.142, 1.017, .010, .017),
            (-.105, s*.131, 1.091, .012, width),
            (-.126, s*.121, 1.210, .012, width),
            (-.137, s*.110, 1.307, .013, width),
            (-.133, s*.108, 1.341, .012, width-.002),
            (-.127, s*.109, 1.366, .012, width),
            (-.116, s*.113, 1.397, .013, width),
            (-.099, s*.119, 1.418, .013, width),
        ], web, n=16)
        m.loft([
            (-.110, s*.117, 1.400, width, .013),
            (-.088, s*.120, 1.430, width+.002, .013),
            (-.048, s*.126, 1.447, width+.005, .013),
            ( .004, s*.130, 1.455, width+.005, .012),
            ( .058, s*.124, 1.446, width+.003, .012),
            ( .094, s*.112, 1.416, width, .016),
            ( .124, s*.104, 1.364, width, .015),
        ], web, axis="x", n=12)
        m.loft([
            (.090, s*.135, 1.029, .014, .018),
            (.115, s*.114, 1.180, .015, width),
            (.129, s*.103, 1.321, .014, width),
            (.113, s*.108, 1.393, .014, width),
        ], web, n=12)
        # Overlocked edge, followed by a sloped ladder lock and keeper.
        m.tube([(-.144, s*(.110+width*.80), 1.308),
                (-.140, s*(.108+width*.76), 1.341),
                (-.134, s*(.109+width*.80), 1.366),
                (-.123, s*(.113+width*.80), 1.397),
                (-.105, s*(.119+width*.80), 1.419),
                (-.088, s*(.120+width*.80), 1.438),
                (-.048, s*(.126+width*.80), 1.456),
                ( .004, s*(.130+width*.80), 1.464),
                ( .058, s*(.124+width*.80), 1.455),
                ( .094, s*(.112+width*.80), 1.425)], .0019, "trim", n=7)
        m.box((-.135, s*.110, 1.379), (.012, 2*width+.004, .027),
              "gunmetal", bevel=.004, rot=(0, 26, 0))
        m.box((-.141, s*.110, 1.382), (.005, 2*width-.009, .016),
              web, rot=(0, 26, 0))
        m.rod((-.144, s*.110-width, 1.382), (-.144, s*.110+width, 1.382),
              .0022, "steel", n=8)
        if variant == 1:
            # Narrow reflective insets, with canvas still visible either side.
            m.loft([(-.148, s*.110, 1.316, .004, .009),
                    (-.144, s*.108, 1.341, .004, .009),
                    (-.139, s*.109, 1.362, .004, .008)], "reflect", n=10)
            m.loft([(.138, s*.108, 1.274, .005, .009),
                    (.143, s*.103, 1.322, .004, .009),
                    (.132, s*.106, 1.369, .005, .008)], "reflect", n=10)

    # Load belt, bound edges and a center-release clasp.
    m.loft([(.004, .003, .991, .150, .182),
            (.004, .003, .995, .155, .185),
            (.002, .004, 1.010, .154, .182),
            (.003, .000, 1.031, .151, .178),
            (.003, .000, 1.035, .145, .174)], web, n=40)
    for x, y, z, rx, ry in ((.004, .003, .996, .156, .186), (.003, 0, 1.028, .152, .180)):
        m.loft([(x, y, z, rx, ry), (x, y, z+.0025, rx, ry)], "trim", n=40)
    m.loft([(-.151, y, 1.013, rx, rz) for y, rx, rz in (
        (-.042, .008, .015), (-.036, .012, .021), (.036, .012, .021),
        (.042, .008, .015))], "rubber", axis="y", n=12)
    m.box((-.163, 0, 1.013), (.008, .046, .031), "gunmetal", bevel=.003)
    for s in (-1, 1):
        m.box((-.169, s*.016, 1.013), (.005, .006, .021), "steel")
        m.box((-.134, s*.085, 1.014), (.015, .018, .055),
              "leather", rot=(0, 0, -s*24))


def _bib(m, variant):
    # Thin, wrapped lower panel; cut the top back for arm movement.
    top = (1.376, 1.295, 1.262)[variant]
    face = ("canvas", "leather", "fabric")[variant]
    # Ease at the lower ribs, then scoop the armholes. Keep the face on
    # the same cross sections as its backing, including the short Scout cut.
    cut = [
        (-.112,  .000, 1.053, .034, .090),
        (-.116,  .001, 1.066, .039, .121),
        (-.116,  .003, 1.093, .043, .137),
        (-.118,  .002, 1.132, .047, .146),
        (-.119, -.001, 1.172, .050, .148),
        (-.120, -.002, 1.191, .048, .144),
        (-.122,  .000, top-.058, .050, .129),
        (-.125,  .001, top-.039, .047, .112),
        (-.130,  .000, top-.021, .038, .093),
        (-.134,  .000, top-.009, .027, .071),
    ]
    m.loft([(x+.027, y, z, rx+.021, ry+.010) for x,y,z,rx,ry in cut],
           "trim", n=32)
    m.loft(cut, face, n=32)
    for s in (-1, 1):
        def seam(fraction):
            return [(x-rx*sqrt(1-fraction**2), y+s*ry*fraction, z)
                    for x,y,z,rx,ry in cut]

        m.tube(seam(.92), .0026, "trim", n=7)
        _stitch(m, seam(.85)[2:], "canvas" if variant else "khaki")
    m.tube([(-.141, -.066, top-.009), (-.157, -.037, top-.009),
            (-.161, 0, top-.009), (-.157, .037, top-.009),
            (-.141, .066, top-.009)], .0022, "trim", n=8)
    if variant == 0:
        # Slightly bowed rows with vertical bartacks, not a flat chest grid.
        for z in (1.205, 1.237, 1.269):
            m.loft([(x, y, z-.004*(y/.124)**2, .004, .010) for x, y in (
                (-.141, -.124), (-.157, -.093), (-.168, -.052), (-.173, 0),
                (-.168, .052), (-.157, .093), (-.141, .124))], "trim", axis="y", n=10)
            for s in (-1, 1):
                for x, y in ((-.174, .024), (-.166, .071)):
                    m.rod((x, s*y, z-.010), (x, s*y, z+.008), .0015, "canvas", n=6)
    elif variant == 1:
        m.loft([(x, y, 1.199, .0035, .006) for x, y in (
            (-.139, -.131), (-.161, -.085), (-.170, -.027),
            (-.171, .017), (-.161, .085), (-.139, .131))], "reflect", axis="y", n=10)
    else:
        m.tube([(-.148, -.105, 1.331), (-.164, -.075, 1.295),
                (-.181, -.045, 1.238), (-.192, -.051, 1.185)], .005, "leather", n=8)
        m.tube([(-.148, .105, 1.331), (-.160, .090, 1.269),
                (-.170, .083, 1.228), (-.182, .090, 1.185)], .005, "leather", n=8)

    # Curved woven badge. Keep the door readable without a luminous barcode.
    z = top - .052
    for x, height, width, shade in ((-.173, .021, .055, "trim"),
                                    (-.177, .018, .052, "patch")):
        m.loft([(x+.006*t*t, width*t, z, .004, height*h)
                for t,h in ((-1,.56),(-.94,.89),(-.83,1),(-.4,1),(0,1),
                            (.4,1),(.83,1),(.94,.89),(1,.56))], shade, axis="y", n=12)
    m.tube([(-.178, -.037, z-.011), (-.178, -.037, z+.011),
            (-.180, -.020, z+.011), (-.180, -.020, z-.011)], .0016, "reflect", n=7)
    for i in range(variant+1):
        y = .007 + i*.011
        x = -.181 + .006*(y/.052)**2
        m.rod((x, y, z-.008), (x, y+.003, z+.008), .002, "khaki", n=6)


def _radio(m):
    # Rubberized receiver in a harness sleeve, with a flexible whip and
    # the remote speaker lead disappearing over the outside of the shoulder.
    m.box((-.153, -.117, 1.288), (.043, .048, .112), "rubber", bevel=.008)
    for y in (-.141, -.093):
        m.loft([(-.153, y, 1.232, .016, .008),
                (-.153, y, 1.238, .022, .012),
                (-.153, y, 1.337, .022, .012),
                (-.153, y, 1.344, .021, .007)], "rubber", n=12)
    m.loft([(-.152, -.117, 1.225, .023, .031),
            (-.152, -.117, 1.233, .032, .043),
            (-.152, -.117, 1.266, .032, .042),
            (-.152, -.117, 1.273, .030, .040)], "trim", n=16)
    m.rod((-.153, -.151, 1.277), (-.153, -.151, 1.304), .005, "red", n=8)
    m.box((-.178, -.117, 1.323), (.011, .046, .022), "gunmetal", bevel=.004)
    m.box((-.184, -.117, 1.323), (.004, .035, .012), "glass", bevel=.0015)
    for i in range(5):
        z = 1.281 + i*.006
        m.rod((-.176, -.136, z), (-.176, -.098, z), .0018, "gunmetal", n=6)
    for y in (-.132, -.103):
        m.rod((-.154, y, 1.341), (-.154, y, 1.355), .008, "gunmetal", n=10)
    m.rod((-.154, -.132, 1.353), (-.132, -.146, 1.454), .0044, "rubber", r2=.0026, n=8)
    m.rod((-.154, -.103, 1.354), (-.154, -.103, 1.357), .003, "amber", n=10)
    m.rod((-.186, -.117, 1.249), (-.181, -.117, 1.249), .006, "steel", n=10)
    m.tube([(-.146, -.146, 1.312), (-.146, -.161, 1.318),
            (-.124, -.172, 1.352), (-.099, -.170, 1.395),
            (-.091, -.149, 1.430), (-.047, -.137, 1.455)], .004, "black", n=8)


def _pouch(m, x, y, z, w, h, cloth):
    # w is half-width. The folded cap overlaps the gusset and the snap strap.
    m.loft([(x, y, z+fraction*h, depth, w*scale) for fraction, depth, scale in (
        (-.50, .012, .64), (-.46, .021, .88), (-.32, .025, .97),
        (-.18, .024, 1), (-.09, .022, .96), (.18, .024, 1),
        (.43, .016, .86))], cloth, n=18)
    m.loft([(x-.008, y, z+fraction*h, depth, w*scale) for fraction, depth, scale in (
        (.02, .019, .55), (.08, .021, .90), (.16, .021, 1.01),
        (.38, .020, .99), (.47, .017, .91), (.50, .011, .72))], "trim", n=18)
    m.loft([(x-offset, y, z+f*h, .003, width) for f,offset,width in (
        (-.22,.026,.005), (-.18,.026,.009), (-.07,.025,.009),
        (.05,.029,.008), (.22,.030,.008), (.34,.028,.009))], "leather", n=10)
    m.rod((x-.031, y, z-.12*h), (x-.027, y, z-.12*h), .004, "brass", n=10)
    for s in (-1, 1):
        _stitch(m, [(x-.029, y+s*w*.23, z+.092*h),
                    (x-.026, y+s*w*.49, z+.115*h),
                    (x-.022, y+s*w*.72, z+.151*h)], "khaki")


def _tools(m, variant):
    if variant == 0:
        _pouch(m, -.155, -.094, 1.118, .041, .111, "fabric")
        _pouch(m, -.174, -.006, 1.121, .044, .123, "canvas")
        _pouch(m, -.159, .086, 1.124, .042, .115, "fabric")
    elif variant == 1:
        _pouch(m, -.167, -.079, 1.120, .067, .121, "khaki")
        # Riveted split pocket with a capped marker and a driver handle.
        for i, (y, top, shade) in enumerate(((.030, 1.224, "leather"), (.064, 1.216, "red"),
                                              (.101, 1.250, "rubber"))):
            x = -.182 + i*.010
            m.rod((x, y, 1.109), (x, y, top), .010, shade, r2=.013, n=10)
            m.rod((x, y, top-.021), (x, y, top-.016), .013, "steel", n=10)
        m.loft([(-.161, .066, 1.051, .021, .051),
                (-.164, .066, 1.066, .032, .069),
                (-.164, .066, 1.161, .036, .075),
                (-.164, .066, 1.173, .033, .074)], "canvas", n=16)
        for y in (.041, .081):
            m.box((-.197, y, 1.113), (.006, .009, .110), "leather")
            m.rod((-.204, y, 1.159), (-.198, y, 1.159), .005, "brass", n=8)
    else:
        # Sling-mounted compact survey camera, with an inset lens and finder.
        _pouch(m, -.151, -.113, 1.117, .037, .116, "leather")
        m.box((-.189, .020, 1.120), (.056, .133, .096), "rubber", bevel=.013)
        for y in (-.046, .086):
            m.loft([(-.189, y, 1.072, .027, .012),
                    (-.189, y, 1.080, .030, .020),
                    (-.189, y, 1.156, .030, .020),
                    (-.189, y, 1.168, .027, .014)], "rubber", n=14)
        m.loft([(-.190, y, 1.163, rx, rz) for y, rx, rz in (
            (-.061, .015, .006), (-.046, .030, .011), (.085, .030, .011),
            (.103, .014, .006))], "gunmetal", axis="y", n=16)
        for i in range(5):
            z = 1.091 + i*.010
            m.rod((-.219, -.053, z), (-.219, -.031, z), .0025, "black", n=6)
        m.box((-.217, .070, 1.152), (.010, .030, .018), "glass")
        m.rod((-.190, -.034, 1.171), (-.190, -.034, 1.178), .011, "steel", n=12)
        for start, end, radius, shade in (
            (-.227, -.210, .041, "gunmetal"), (-.246, -.226, .036, "black"),
            (-.249, -.244, .034, "steel"), (-.253, -.248, .031, "rubber"),
            (-.254, -.252, .025, "glass")):
            m.rod((start, .018, 1.114), (end, .018, 1.114), radius, shade, n=24)
        m.rod((-.222, -.040, 1.152), (-.214, -.040, 1.152), .004, "red", n=8)


def _clip(m, variant):
    # Bent wire clip on the free riser. Leave the sprung gate visibly separate.
    m.box((-.153, .109, 1.320), (.015, .027, .045), "leather")
    m.rod((-.166, .109, 1.332), (-.159, .109, 1.332), .005, "brass", n=10)
    m.tube([(-.166, .098, 1.295), (-.164, .097, 1.307),
            (-.163, .102, 1.312), (-.163, .118, 1.312),
            (-.164, .124, 1.305), (-.169, .132, 1.268),
            (-.170, .125, 1.261), (-.170, .109, 1.261),
            (-.169, .102, 1.267)], .0038, "steel", n=8)
    m.rod((-.169, .102, 1.267), (-.166, .098, 1.295), .003, "gunmetal", n=8)
    m.rod((-.169, .101, 1.272), (-.167, .099, 1.287), .005, "brass", n=10)
    if variant == 0:
        m.box((-.171, .116, 1.246), (.008, .019, .038), "patch")
        m.box((-.174, .116, 1.223), (.009, .036, .035), "steel")
        m.box((-.180, .116, 1.223), (.004, .027, .022), "glass")
    elif variant == 2:
        # Liquid compass on a short lanyard above the camera.
        m.tube([(-.170, .117, 1.262), (-.175, .112, 1.240),
                (-.177, .105, 1.230)], .003, "leather", n=8)
        for x, r, color in ((-.178, .026, "brass"), (-.184, .022, "glass")):
            m.rod((x-.004, .105, 1.209), (x+.004, .105, 1.209), r, color, n=20)
        m.rod((-.189, .105, 1.209), (-.189, .112, 1.226), .003, "red", r2=.0007, n=8)
        m.rod((-.189, .105, 1.209), (-.189, .098, 1.192), .003, "white", r2=.0007, n=8)


def _pack(m, variant):
    bottom, top, width, cloth = (
        (1.067, 1.396, .137, "fabric"),
        (1.026, 1.262, .153, "leather"),
        (1.084, 1.387, .126, "canvas"),
    )[variant]
    # Padded back panel, reinforced boot and a softer upper gusset.
    m.loft([(.132, 0, bottom, .024, width*.80),
            (.136, 0, bottom+.027, .042, width),
            (.144, 0, top-.038, .043, width),
            (.138, 0, top, .023, width*.71)], "trim", n=20)
    m.loft([(.168, 0, bottom+.005, .035, width*.76),
            (.167, 0, bottom+.031, .060, width),
            (.169, 0, bottom+.097, .066, width+.004),
            (.164, 0, top-.066, .066, width),
            (.157, 0, top-.023, .056, width*.91),
            (.151, 0, top+.003, .028, width*.68)], cloth, n=22)
    m.loft([(.167, 0, bottom, .039, width*.78),
            (.168, 0, bottom+.025, .061, width),
            (.168, 0, bottom+.054, .066, width+.004)], "rubber", n=20)
    # Bellows pocket and a zipper that runs around its top corners.
    mid = bottom + .108
    m.loft([(.214, 0, mid-.057, .019, .071),
            (.216, 0, mid-.047, .039, .092),
            (.219, 0, mid+.036, .041, .093),
            (.214, 0, mid+.054, .027, .081)], "fabric", n=18)
    m.tube([(.236, -.082, mid-.030), (.239, -.080, mid+.021),
            (.241, -.067, mid+.038), (.254, -.035, mid+.043),
            (.256, 0, mid+.044), (.254, .035, mid+.043),
            (.241, .067, mid+.038), (.239, .080, mid+.021),
            (.236, .082, mid-.030)], .0032, "black", n=7)
    m.box((.254, .039, mid+.040), (.010, .017, .010), "steel")
    m.tube([(.258, .039, mid+.040), (.264, .052, mid+.010),
            (.264, .046, mid+.008), (.258, .039, mid+.040)], .0022, "khaki", n=6)
    m.tube([(.146, -.050, top-.006), (.148, -.042, top+.021),
            (.149, -.025, top+.030), (.149, .025, top+.030),
            (.148, .042, top+.021), (.146, .050, top-.006)], .008, "trim", n=10)

    for s in (-1, 1):
        # Compression straps turn in at both ends instead of floating off the bag.
        m.loft([(.187, s*.070, bottom+.008, .007, .012),
                (.218, s*.072, bottom+.042, .009, .013),
                (.221, s*.094, mid, .010, .012),
                (.216, s*.090, top-.071, .009, .012),
                (.202, s*.073, top-.023, .009, .013),
                (.167, s*.061, top+.001, .008, .012)], "trim", n=10)
        m.box((.224, s*.091, top-.081), (.017, .034, .030), "rubber")
        m.box((.233, s*.091, top-.081), (.006, .021, .017), "khaki")
        m.rod((.236, s*.091-.014, top-.081), (.236, s*.091+.014, top-.081),
              .0025, "gunmetal", n=8)

    if variant == 0:
        m.loft([(.221, 0, top-.145, .020, .067),
                (.225, 0, top-.128, .030, .084),
                (.222, 0, top-.055, .029, .083),
                (.207, 0, top-.039, .024, .066)], "canvas", n=16)
        m.box((.252, 0, top-.088), (.012, .116, .042), "patch")
        for s in (-1, 1):
            m.box((.259, s*.031, top-.088), (.004, .048, .010), "reflect")
    elif variant == 1:
        m.loft([(.179, 0, top-.071, .062, .139),
                (.178, 0, top-.041, .064, .143),
                (.166, 0, top-.010, .054, .127),
                (.151, 0, top+.010, .034, .099)], "khaki", n=20)
        m.loft([(.261-.012*abs(y)/.058, y, mid, .005, .010)
                for y in (-.058, -.031, 0, .031, .058)], "reflect", axis="y", n=10)
    else:
        # Rolled weather cape, bound with two straps. The knotted shock cord
        # below it is stowed flat so it cannot project into the arms.
        z = top+.013
        m.loft([(.202, y, z, r, r*.92) for y, r in (
            (-.157, .038), (-.147, .047), (-.081, .041), (0, .046),
            (.081, .041), (.147, .047), (.157, .038))], "fabric", axis="y", n=20)
        for s in (-1, 1):
            m.rod((.202, s*.070, z), (.202, s*.092, z), .044, "leather", n=20)
            m.rod((.202, s*.156, z), (.202, s*.159, z), .028, "trim", n=16)
            m.rod((.202, s*.158, z), (.202, s*.161, z), .019, "fabric", n=16)
            m.tube([(.215, s*.076, top-.042), (.241, 0, top-.080),
                    (.226, -s*.079, top-.117), (.249, 0, top-.157),
                    (.246, s*.068, top-.183)], .0037, "khaki", n=7)
        m.box((.243, 0, top-.080), (.013, .019, .016), "rubber")


def build(m, variant, *, pack=None):
    """Dress a patrol (0), worker (1) or scout (2) torso in local space."""
    if variant not in (0, 1, 2):
        raise ValueError("Expected patrol, worker or scout")
    _harness(m, variant)
    _bib(m, variant)
    _radio(m)
    _clip(m, variant)
    _tools(m, variant)
    _pack(pack if pack is not None else m, variant)

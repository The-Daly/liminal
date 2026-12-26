"""Torso-mounted field kit for the -X facing crew. Dimensions in metres."""


def _harness(m, variant):
    # The front risers flare over the ribs, narrow at the collarbones and
    # overlap the padded shoulder saddles before continuing down the back.
    web = ("trim", "khaki", "leather")[variant]
    width = (.034, .032, .024)[variant]
    for s in (-1, 1):
        m.loft([
            (-.078, s*.143, 1.017, .014, .019),
            (-.103, s*.134, 1.091, .016, width),
            (-.129, s*.120, 1.210, .015, width),
            (-.138, s*.110, 1.307, .017, width),
            (-.127, s*.109, 1.366, .015, width),
            (-.099, s*.119, 1.418, .017, width),
        ], web, n=12)
        m.loft([
            (-.110, s*.117, 1.400, width, .013),
            (-.088, s*.120, 1.432, width+.002, .016),
            (-.048, s*.126, 1.453, width+.005, .016),
            ( .004, s*.130, 1.462, width+.005, .015),
            ( .058, s*.124, 1.449, width+.003, .014),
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
        m.tube([(-.136, s*(.110+width*.80), 1.308),
                (-.134, s*(.109+width*.80), 1.366),
                (-.103, s*(.119+width*.80), 1.419),
                (-.067, s*(.124+width*.80), 1.450),
                (-.012, s*(.129+width*.80), 1.468),
                ( .051, s*(.124+width*.80), 1.459),
                ( .101, s*(.110+width*.80), 1.411)], .0024, "trim", n=6)
        m.box((-.137, s*.110, 1.379), (.014, 2*width+.004, .031),
              "gunmetal", rot=(0, 26, 0))
        m.box((-.144, s*.110, 1.382), (.005, 2*width-.009, .016),
              web, rot=(0, 26, 0))
        m.rod((-.147, s*.110-width, 1.382), (-.147, s*.110+width, 1.382),
              .0032, "steel", n=8)
        if variant == 1:
            # Narrow reflective insets, with canvas still visible either side.
            m.loft([(-.148, s*.110, 1.316, .009, .019),
                    (-.142, s*.109, 1.362, .007, .019)], "reflect", n=10)
            m.loft([(.138, s*.108, 1.274, .008, .018),
                    (.143, s*.103, 1.322, .006, .018),
                    (.131, s*.106, 1.369, .007, .018)], "reflect", n=10)

    # Load belt, bound edges and a center-release clasp.
    m.loft([(0, 0, z, rx, ry) for z, rx, ry in (
        (.986, .142, .178), (.992, .149, .184),
        (1.034, .150, .186), (1.041, .143, .180))], web, n=32)
    for z in (.996, 1.031):
        m.loft([(0, 0, z, .151, .187), (0, 0, z+.003, .151, .187)], "trim", n=32)
    m.loft([(-.151, y, 1.013, rx, rz) for y, rx, rz in (
        (-.042, .008, .015), (-.036, .012, .021), (.036, .012, .021),
        (.042, .008, .015))], "rubber", axis="y", n=12)
    m.box((-.164, 0, 1.013), (.008, .046, .031), "gunmetal")
    for s in (-1, 1):
        m.box((-.169, s*.016, 1.013), (.005, .006, .021), "steel")
        m.box((-.134, s*.085, 1.014), (.015, .018, .055),
              "leather", rot=(0, 0, -s*24))


def _bib(m, variant):
    # Thin, wrapped lower panel; cut the top back for arm movement.
    top = (1.376, 1.295, 1.262)[variant]
    face = ("canvas", "leather", "fabric")[variant]
    m.loft([
        (-.093, 0, 1.049, .047, .111),
        (-.094, 0, 1.065, .061, .149),
        (-.093, 0, 1.107, .068, .164),
        (-.098, 0, 1.194, .070, .161),
        (-.104, 0, top-.044, .066, .139),
        (-.105, 0, top-.009, .056, .094),
        (-.105, 0, top, .045, .079),
    ], "trim", n=24)
    m.loft([
        (-.129, 0, 1.059, .018, .094),
        (-.126, 0, 1.080, .040, .139),
        (-.123, 0, 1.177, .052, .152),
        (-.127, 0, top-.057, .052, .134),
        (-.136, 0, top-.023, .037, .092),
        (-.137, 0, top-.010, .023, .072),
    ], face, n=24)
    for s in (-1, 1):
        m.tube([(-.126, s*.131, 1.068), (-.128, s*.151, 1.151),
                (-.136, s*.134, top-.052), (-.150, s*.085, top-.012),
                (-.157, 0, top-.009)], .0035, "trim", n=7)
    if variant == 0:
        # Slightly bowed rows with vertical bartacks, not a flat chest grid.
        for z in (1.203, 1.237, 1.271):
            m.loft([(x, y, z, .006, .012) for x, y in (
                (-.140, -.137), (-.163, -.101), (-.177, -.054), (-.181, 0),
                (-.177, .054), (-.163, .101), (-.140, .137))], "trim", axis="y", n=8)
            for s in (-1, 1):
                for x, y, angle in ((-.185, .024, 5), (-.177, .071, 15)):
                    m.box((x, s*y, z), (.005, .004, .023), "khaki", rot=(0, 0, -s*angle))
    elif variant == 1:
        m.loft([(x, y, 1.203, .006, .013) for x, y in (
            (-.135, -.141), (-.165, -.085), (-.180, 0),
            (-.165, .085), (-.135, .141))], "reflect", axis="y", n=10)
    else:
        m.tube([(-.148, -.105, 1.331), (-.164, -.075, 1.295),
                (-.181, -.045, 1.238), (-.192, -.051, 1.185)], .005, "leather", n=8)
        m.tube([(-.148, .105, 1.331), (-.160, .090, 1.269),
                (-.170, .083, 1.228), (-.182, .090, 1.185)], .005, "leather", n=8)

    # Bound faction tab with a raised door glyph and three short issue bars.
    z = top - .052
    m.box((-.177, 0, z), (.013, .129, .055), "trim")
    m.box((-.185, 0, z), (.005, .116, .044), "patch")
    m.tube([(-.189, -.046, z-.013), (-.189, -.046, z+.013),
            (-.189, -.026, z+.013), (-.189, -.026, z-.013)], .0024, "reflect", n=6)
    m.box((-.189, -.034, z), (.003, .004, .004), "reflect")
    for i, length in enumerate((.050, .036, .021)):
        m.box((-.189, -.006+length/2, z+.009-i*.009), (.003, length, .004), "reflect")


def _radio(m):
    # Rubberized receiver in a harness sleeve, with a flexible whip and
    # the remote speaker lead disappearing over the outside of the shoulder.
    m.box((-.153, -.117, 1.288), (.043, .048, .112), "rubber")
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
    m.box((-.180, -.117, 1.323), (.011, .049, .023), "gunmetal")
    m.box((-.187, -.117, 1.323), (.004, .039, .014), "glass")
    for i in range(5):
        z = 1.281 + i*.006
        m.rod((-.176, -.136, z), (-.176, -.098, z), .0018, "gunmetal", n=6)
    for y in (-.132, -.103):
        m.rod((-.154, y, 1.341), (-.154, y, 1.355), .008, "gunmetal", n=10)
    m.rod((-.154, -.132, 1.353), (-.132, -.146, 1.454), .0044, "rubber", r2=.0026, n=8)
    m.rod((-.154, -.103, 1.354), (-.154, -.103, 1.358), .006, "amber", n=10)
    m.rod((-.186, -.117, 1.249), (-.181, -.117, 1.249), .006, "steel", n=10)
    m.tube([(-.146, -.146, 1.312), (-.146, -.161, 1.318),
            (-.124, -.172, 1.352), (-.099, -.170, 1.395),
            (-.091, -.149, 1.430), (-.047, -.137, 1.455)], .004, "black", n=8)


def _pouch(m, x, y, z, w, h, cloth):
    # w is half-width. The folded cap overlaps the gusset and the snap strap.
    m.loft([(x, y, z+fraction*h, depth, w*scale) for fraction, depth, scale in (
        (-.50, .016, .72), (-.42, .027, .94), (-.24, .030, 1),
        (.24, .029, .98), (.45, .022, .85))], cloth, n=14)
    m.loft([(x-.011, y, z+fraction*h, depth, w*scale) for fraction, depth, scale in (
        (.02, .022, .66), (.11, .025, 1), (.40, .025, 1.02),
        (.51, .018, .83))], "trim", n=14)
    m.box((x-.035, y, z+.07*h), (.009, .020, h*.55), "leather")
    m.rod((x-.043, y, z-.09*h), (x-.038, y, z-.09*h), .006, "brass", n=10)
    m.tube([(x-.021, y-w*.89, z+.10*h), (x-.033, y-w*.55, z+.04*h),
            (x-.034, y, z+.02*h), (x-.033, y+w*.55, z+.04*h),
            (x-.021, y+w*.89, z+.10*h)], .002, "khaki", n=6)


def _tools(m, variant):
    if variant == 0:
        for s in (-1, 0, 1):
            _pouch(m, -.181+.020*abs(s), s*.097, 1.122, .046, .129,
                   "fabric" if s else "canvas")
    elif variant == 1:
        _pouch(m, -.167, -.079, 1.120, .067, .121, "khaki")
        # Riveted split pocket with a capped marker and a driver handle.
        for i, (y, top, shade) in enumerate(((.030, 1.230, "amber"), (.064, 1.216, "red"),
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
        m.box((-.189, .020, 1.120), (.056, .133, .096), "rubber")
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

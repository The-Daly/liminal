"""Author the open field cache and its four +X-facing relief signs in meters."""

from math import cos, exp, sin, tau

from expedition_mesh import Model, bpy


TEAL = "clippers_trim"


def _stamp(m, x, depth, contour, finish, bevel=.001):
    """Emboss a closed YZ silhouette, including reentrant ticket notches."""
    n = len(contour)
    points = [(u, y, z) for u in (x, x + depth) for y, z in contour]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j+n, i+n))
    m._surface(finish, points, faces, bevel=bevel, smooth=False)


def _fastener(m, x, y, z):
    m.rod((x-.001, y, z), (x+.003, y, z), .007, "steel", r2=.0055, n=12)
    m.box((x+.003, y, z), (.001, .008, .0016), "black", rot=(25, 0, 0))


def _plate(m, enamel):
    for x, d, w, h, color in ((0, .012, .150, .130, "gunmetal"),
                              (.011, .006, .145, .125, enamel),
                              (.016, .004, .137, .117, "black")):
        c = .021
        _stamp(m, x, d, [(-w+c, -h), (w-c, -h), (w, -h+c), (w, h-c),
                         (w-c, h), (-w+c, h), (-w, h-c), (-w, -h+c)], color)
    for y in (-.120, .120):
        for z in (-.097, .097):
            _fastener(m, .020, y, z)


def water(m):
    _plate(m, TEAL)
    _stamp(m, .019, .010, [(-.059, -.090), (.023, -.090), (.032, -.080),
                           (.032, .045), (.014, .061), (-.049, .061),
                           (-.067, .045), (-.067, -.080)], "white", .002)
    m.box((.025, -.017, .081), (.012, .076, .029), "reflect", .004)
    m.tube([(.024, .025, .030), (.024, .062, .030), (.024, .072, .017),
            (.024, .072, -.039), (.024, .060, -.052), (.024, .025, -.052)],
           .008, "white", n=10)
    _stamp(m, .028, .005, [(-.018, .032), (-.043, -.009), (-.041, -.025),
                           (-.031, -.037), (-.017, -.041), (-.003, -.037),
                           (.007, -.025), (.008, -.009)], TEAL)
    m.box((.030, -.017, -.069), (.004, .097, .009), TEAL)


def security(m):
    _plate(m, "red")
    rim = [(0, -.102), (.047, -.072), (.078, -.037), (.090, .006),
           (.090, .071), (.043, .079), (0, .098), (-.043, .079),
           (-.090, .071), (-.090, .006), (-.078, -.037), (-.047, -.072)]
    _stamp(m, .019, .009, rim, "reflect", .002)
    _stamp(m, .027, .006, [(y*.83, z*.83) for y, z in rim], "red")
    _stamp(m, .032, .006, [(-.065, -.026), (-.046, -.050), (.070, .042),
                           (.070, .063), (.048, .065)], "white")
    for i in range(4):
        m.box((.038, -.025+i*.017, -.014+i*.014), (.002, .003, .024),
              "gunmetal", rot=(39, 0, 0))


def general(m):
    _plate(m, "khaki")
    _stamp(m, .019, .009, [(-.082, -.092), (.082, -.092), (.082, .051),
                           (.042, .091), (-.082, .091)], "white", .002)
    _stamp(m, .027, .005, [(.041, .051), (.080, .051), (.041, .090)], "khaki")
    m.box((.030, -.015, .085), (.010, .064, .031), "steel", .004)
    for i, length in enumerate((.084, .067, .093)):
        z = .036-i*.044
        m.box((.030, -.051, z), (.006, .021, .021), "black", .002)
        m.box((.030, -.029+length/2, z), (.006, length, .011), "gunmetal", .002)


def trade(m):
    _plate(m, "meg_trim")
    _stamp(m, .019, .010, [
        (-.109, -.064), (.109, -.064), (.109, -.022), (.095, -.016),
        (.089, 0), (.095, .016), (.109, .022), (.109, .064),
        (-.109, .064), (-.109, .022), (-.095, .016), (-.089, 0),
        (-.095, -.016), (-.109, -.022)], "meg_trim", .002)
    for i in range(6):
        m.rod((.028, .046, -.050+i*.020), (.031, .046, -.050+i*.020),
              .0055, "black", n=10)
    for z in (-.048, .048):
        m.box((.030, -.026, z), (.004, .112, .006), "leather", .001)
    m.box((.031, -.026, 0), (.006, .050, .050), "black", .002, rot=(45, 0, 0))
    m.box((.035, -.026, 0), (.005, .026, .026), "brass", .002, rot=(45, 0, 0))


def _flask(m, x, y):
    # Pinch two patches of the spun shell, leaving the rolled rims round.
    profile = [(.128, .083), (.143, .099), (.169, .100), (.198, .096),
               (.244, .095), (.294, .096), (.330, .096), (.362, .096),
               (.392, .096), (.424, .096), (.465, .096), (.490, .095),
               (.509, .089), (.535, .067), (.552, .065)]
    points, faces = [], []
    n = 36
    for i, (z, radius) in enumerate(profile):
        for j in range(n):
            a = tau*j/n
            dent = .023*exp(-((z-.363)/.046)**2 - 12*(1-cos(a-.48)))
            dent += .012*exp(-((z-.265)/.034)**2 - 18*(1-cos(a+.73)))
            r = radius-dent
            points.append((x+r*cos(a), y+r*sin(a), z))
            if i:
                p, q = (i-1)*n+j, (i-1)*n+(j+1)%n
                faces.append((p, q, q+n, p+n))
    faces.extend([tuple(reversed(range(n))), tuple(range(len(points)-n, len(points)))])
    m._surface("steel", points, faces)
    for z, h, r, color in ((.131, .038, .102, "rubber"), (.176, .009, .101, "brass"),
                            (.456, .033, .098, TEAL), (.495, .009, .097, "reflect"),
                            (.535, .037, .070, "black"), (.562, .081, .080, TEAL),
                            (.565, .009, .082, "steel"), (.641, .009, .074, "rubber")):
        m.rod((x, y, z), (x, y, z+h), r, color, n=32)
    for i in range(16):
        a = tau*i/16
        u, v = x+.080*cos(a), y+.080*sin(a)
        m.rod((u, v, .587), (u, v, .630), .003, "rubber", n=7)
    m.tube([(x, y+.083, .450), (x, y+.119, .450), (x, y+.139, .430),
            (x, y+.139, .286), (x, y+.117, .267), (x, y+.084, .267)],
           .012, "rubber", n=12)


def _stock(m):
    m.box((0, 0, .105), (.485, .927, .082), "rubber", .016)
    m.box((.001, -.108, .222), (.464, .027, .168), "black", .008)
    _flask(m, -.051, -.309)
    # A folded field dressing bound twice in waxed cord.
    m.box((.143, -.295, .227), (.149, .289, .168), "khaki", .034)
    for y in (-.375, -.215):
        m.box((.143, y, .230), (.154, .022, .174), "leather", .009)
        m.box((.143, y, .319), (.049, .032, .009), "brass", .003)
    m.box((.143, -.295, .312), (.102, .081, .005), "white", .002)

    # Two strapped paper cartons behind an open, scalloped brass-tip tray.
    for y, color in ((.052, "bntg_trim"), (.313, "canvas")):
        m.box((-.107, y, .255), (.226, .241, .235), color, .012)
        m.box((-.107, y, .351), (.235, .249, .054), "khaki", .008)
        m.box((-.107, y-.042, .262), (.239, .036, .239), "black", .005)
        m.box((-.107, y+.050, .379), (.155, .066, .005), "white", .002)
        for x in (-.156, -.128, -.100):
            m.box((x, y+.050, .382), (.011, .044, .003), "rust")
    m.box((.134, .188, .225), (.202, .524, .173), "leather", .009)
    m.box((.134, .188, .311), (.190, .510, .018), "black", .005)
    for row, x in enumerate((.086, .182)):
        for j in range(7):
            y = -.026+j*.071
            m.rod((x, y, .317), (x, y, .326), .031, "rubber", n=16)
            if (row, j) in ((0, 4), (1, 1), (1, 6)):
                continue
            m.loft([(x, y, z, r, r) for z, r in (
                (.321, .024), (.349, .024), (.356, .021), (.377, .019),
                (.388, .014), (.394, .007))], "brass", n=16)
            m.rod((x, y, .346), (x, y, .352), .025, "rust", n=16)


def _lid(m):
    m.box((-.300, 0, .628), (.092, 1.026, .686), TEAL, .038)
    m.box((-.254, 0, .627), (.025, .966, .623), "black", .012)
    m.box((-.241, 0, .625), (.018, .922, .584), "rubber", .008)
    for i in range(9):
        m.box((-.231, -.404+i*.101, .616), (.026, .068, .460), "gunmetal", .012)
    # The worn stripe continues around the case even with the lid raised.
    for x in (-.3445, -.231):
        m.box((x, 0, .878), (.008, .916, .063), "meg_trim", .003)
        m.box((x, 0, .888), (.011, .906, .021), "amber", .002)
    for y, z, w in ((-.384, .884, .038), (-.142, .897, .051), (.281, .870, .080)):
        m.box((-.225, y, z), (.004, w, .009), "rubber", rot=(14, 0, 0))
    for s in (-1, 1):
        y = s*.297
        m.rod((-.248, y-.094, .313), (-.248, y+.094, .313), .031, "steel")
        m.rod((-.248, y-.048, .313), (-.248, y+.048, .313), .034, "black")
        m.box((-.228, y, .941), (.055, .103, .066), "gunmetal", .010)
        m.box((-.198, y, .946), (.008, .067, .020), "steel", .003)
        m.tube([(-.241, s*.447, .698), (-.213, s*.447, .659),
                (-.016, s*.447, .338), (.012, s*.447, .277)], .013, "leather")
        _fastener(m, -.221, s*.447, .681)
    # Soft packets held upright behind crossing elastic straps.
    for y, color in ((-.183, "canvas"), (.161, "khaki")):
        m.box((-.189, y, .617), (.073, .292, .317), color, .034)
        m.box((-.179, y, .772), (.060, .284, .026), "leather", .009)
        m.box((-.151, y, .706), (.012, .171, .065), "white", .005)
        for s in (-1, 1):
            m.tube([(-.228, y+s*.163, .519), (-.154, y+s*.135, .546),
                    (-.140, y-s*.130, .643), (-.225, y-s*.161, .659)],
                   .009, "black")


def ration_case(m):
    m.box((-.024, 0, .052), (.635, 1.034, .088), "black", .034)
    for s in (-1, 1):
        m.box((-.024, s*.492, .176), (.638, .066, .288), TEAL, .024)
        m.box((-.024, s*.492, .319), (.630, .058, .025), "gunmetal", .010)
        for x in (-.276, .242):
            m.box((x, s*.452, .022), (.100, .128, .044), "rubber", .012)
        for x in (-.139, .080):
            m.box((x, s*.514, .174), (.064, .019, .215), "rubber", .008)
    for x in (-.283, .263):
        m.box((x, 0, .174), (.068, .975, .279), TEAL, .022)
        m.box((x, 0, .313), (.070, .979, .030), "gunmetal", .010)
    m.box((.298, 0, .207), (.009, .941, .059), "meg_trim", .004)
    m.box((.303, 0, .218), (.005, .923, .017), "amber", .002)
    for s in (-1, 1):
        y = s*.297
        m.box((.305, y, .235), (.029, .118, .175), "black", .012)
        m.box((.322, y, .242), (.019, .087, .123), "steel", .007)
        m.box((.333, y, .236), (.012, .059, .068), "gunmetal", .005)
        m.rod((.335, y-.049, .285), (.335, y+.049, .285), .009, "brass")
        _fastener(m, .339, y, .221)
        m.box((.305, s*.131, .166), (.039, .055, .099), "gunmetal", .009)
    m.tube([(.307, -.131, .173), (.330, -.131, .147), (.330, -.111, .110),
            (.330, .111, .110), (.330, .131, .147), (.307, .131, .173)],
           .014, "steel", n=12)
    m.rod((.330, -.096, .110), (.330, .096, .110), .020, "rubber", n=20)
    m.rod((.329, .018, .110), (.329, .060, .110), .021, "white", n=24)
    _lid(m)
    _stock(m)


def ration_stand(m):
    # Riveted folding trolley. Keep the deck flat at the case pivot.
    for s in (-1, 1):
        for x in (-.364, .364):
            m.box((x,s*.58,.365), (.053,.053,.65), "steel", .008)
            m.box((x,s*.58,.043), (.075,.075,.086), "rubber", .012)
            m.box((x,s*.58,.12), (.06,.06,.036), TEAL, .004)
        m.box((0,s*.58,.16),(.77,.06,.061),"gunmetal",.006)
        m.rod((-.355,s*.584,.18),(.356,s*.584,.648),.016,"steel")
        m.rod((.355,s*.545,.18),(-.356,s*.545,.648),.016,"steel")
        m.box((0,0,.17 if s<0 else .69),(.882,1.31,.060),TEAL,.016)
        m.box((.401*s,0,.607),(.023,1.225,.116),"gunmetal",.009)
        m.box((.414*s,0,.61),(.006,.84,.08),"black",.002)
        for i in range(3):
            m.box((.414,s*(.45+.044*i),.607),(.008,.023,.068),"amber",.002,(-19,0,0))
        for z in (.566,.644):
            _fastener(m,.414,s*.592,z)
        m.box((-.08,s*.283,.31),(.53,.46,.216),"canvas",.023)
        m.box((-.08,s*.283,.42),(.562,.486,.062),"khaki",.021)
        for k in (-1,1):
            m.box((-.08,s*.283+k*.13,.327),(.576,.032,.264),"leather",.008)
            m.box((.207,s*.283+k*.13,.35),(.009,.045,.042),"brass",.003)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build in (("RationStand", ration_stand), ("RationCase", ration_case), ("TagWater", water),
                        ("TagSecurity", security), ("TagGeneral", general),
                        ("TagTrade", trade)):
        model = Model()
        build(model)
        model.export("SM_LD_" + name)


if __name__ == "__main__":
    main()

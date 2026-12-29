"""Field-station service pistol. Exterior art only, in camera-local meters."""


def _shell(m):
    # The shallow crown rolls into broad, flat cheeks. Keep the parting line
    # dark so the edges still read under the corridor's overhead strips.
    m.box((.446, .143, -.085), (.284, .060, .054), "gunmetal", bevel=.009)
    m.loft([
        (.303, .143, -.071, .0170, .0080),
        (.310, .143, -.069, .0240, .0130),
        (.325, .143, -.068, .0270, .0155),
        (.505, .143, -.068, .0270, .0155),
        (.556, .143, -.068, .0250, .0150),
        (.580, .143, -.070, .0220, .0120),
        (.589, .143, -.073, .0160, .0090),
    ], "gunmetal", axis="x", n=32)
    m.box((.448, .143, -.111), (.263, .056, .006), "black", bevel=.002)
    m.box((.451, .143, -.115), (.245, .053, .005), "steel", bevel=.0016)

    _spine(m)


def _nose(m):
    # Flush, opaque face just behind the existing flash point.
    m.loft([
        (.572, .143, -.088, .0260, .0255),
        (.584, .143, -.088, .0270, .0260),
        (.590, .143, -.088, .0240, .0225),
        (.598, .143, -.088, .0200, .0190),
        (.601, .143, -.088, .0170, .0160),
    ], "black", axis="x", n=32)
    m.rod((.599, .143, -.088), (.603, .143, -.088), .015, "steel", r2=.0135, n=28)
    m.rod((.602, .143, -.088), (.604, .143, -.088), .011, "black", n=28)


def _spine(m):
    # Thin dark spine, stamped center panel, and paired polished shoulders.
    m.box((.447, .143, -.0536), (.213, .013, .0042), "black", bevel=.0017)
    m.box((.435, .143, -.0520), (.068, .010, .0024), "gunmetal", bevel=.001)
    for x in (.410, .416, .422):
        m.box((x, .143, -.0509), (.0025, .007, .0010), "black", bevel=.0004)
    for sign in (-1, 1):
        y = .143 + sign * .018
        m.tube([(.322, y, -.0578), (.348, y, -.0566), (.502, y, -.0566),
                (.543, y, -.0579), (.565, y, -.0597)], .00085, "steel", n=8)


def _cheeks(m):
    for sign in (-1, 1):
        y = .143 + sign * .030
        # Raked dark flutes with narrow polished lips on the exposed side.
        for i in range(7):
            x = .331 + .010 * i
            m.box((x, y, -.085), (.0058, .0034, .030), "black",
                  bevel=.0015, rot=(0, 17, 0))
            if sign < 0:
                m.box((x - .0031, y - .0005, -.085), (.0014, .0017, .027),
                      "steel", bevel=.0006, rot=(0, 17, 0))

        m.box((.471, y, -.081), (.121, .0028, .018), "black", bevel=.0013)
        m.box((.470, y + sign * .001, -.081), (.116, .0024, .014),
              "gunmetal", bevel=.0011)
        m.box((.495, y + sign * .0022, -.078), (.060, .0012, .0032),
              "brass", bevel=.0005)
        for x in (.422, .432, .442):
            m.box((x, y + sign * .002, -.081), (.004, .0016, .009),
                  "steel", bevel=.0007, rot=(0, 27, 0))

        # A chipped pair of depot stripes, not a continuous bright band.
        for x, width in ((.545, .010), (.559, .004)):
            m.box((x, y, -.085), (width, .0025, .032), "brass",
                  bevel=.001, rot=(0, 17, 0))
        m.box((.542, y + sign * .0012, -.091), (.008, .0012, .004),
              "rust", bevel=.0005, rot=(0, -16, 0))

    # Uneven breaks in the finish catch the light on the camera side.
    for x, z, length, tilt in ((.321, -.080, .008, -22), (.399, -.093, .009, 32),
                                (.454, -.098, .017, -9), (.480, -.095, .005, -9),
                                (.522, -.069, .012, 14), (.572, -.086, .009, 22)):
        m.box((x, .1129, z), (length, .0011, .0013), "steel",
              bevel=.0004, rot=(0, tilt, 0))
    m.tube([(.467, .1099, -.0786), (.470, .1099, -.0777), (.476, .1099, -.0783)],
           .00075, "gunmetal", n=7)


def _backplate(m):
    # Layered rim and a small cast three-ridge station seal. This face is
    # unusually prominent from the first-person camera.
    m.box((.308, .143, -.084), (.017, .053, .046), "gunmetal", bevel=.007)
    m.box((.300, .143, -.084), (.006, .045, .037), "black", bevel=.0028)
    m.box((.297, .143, -.084), (.004, .039, .032), "steel", bevel=.0019)
    m.box((.295, .143, -.084), (.003, .036, .029), "gunmetal", bevel=.0014)
    m.rod((.294, .143, -.083), (.292, .143, -.083), .011, "black", r2=.0098, n=32)
    m.rod((.2925, .143, -.083), (.2915, .143, -.083), .0086, "gunmetal", n=28)
    for y, height in ((.139, .006), (.143, .011), (.147, .008)):
        m.box((.2913, y, -.083), (.0012, .0022, height),
              "brass", bevel=.0005, rot=(-12, 0, 0))
    for y in (.1295, .1565):
        m.rod((.294, y, -.092), (.2925, y, -.092), .0023, "black", n=12)
        m.rod((.293, y, -.092), (.2921, y, -.092), .0016, "steel", n=10)
    # An exposed corner and two mismatched scratches, away from the seal.
    m.tube([(.298, .121, -.076), (.297, .122, -.069), (.297, .126, -.067)],
           .00085, "steel", n=8)
    for y, z, tilt in ((.131, -.076, 24), (.155, -.086, -31)):
        m.box((.2934, y, z), (.001, .005, .0009), "steel", bevel=.00035,
              rot=(tilt, 0, 0))


def _sights(m):
    m.box((.332, .143, -.054), (.038, .049, .012), "black", bevel=.004)
    for sign in (-1, 1):
        y = .143 + sign * .0165
        m.loft([
            (.332, y, -.054, .018, .0095),
            (.330, y, -.047, .017, .0090),
            (.328, y, -.041, .014, .0078),
            (.328, y, -.039, .011, .0060),
        ], "black", n=20)
        m.rod((.316, y, -.045), (.312, y, -.045), .0047, "gunmetal", n=20)
        m.rod((.3125, y, -.045), (.3115, y, -.045), .0032, "reflect", n=20)
        m.ell((.324, y + sign * .0025, -.0392), (.005, .0013, .0006), "steel", n=10)
    m.box((.564, .143, -.055), (.031, .017, .010), "gunmetal", bevel=.0035)
    m.box((.567, .143, -.046), (.022, .010, .017), "black",
          bevel=.003, rot=(0, 10, 0))
    m.rod((.560, .143, -.043), (.554, .143, -.043), .0038, "steel", n=20)
    m.rod((.555, .143, -.043), (.5535, .143, -.043), .0027, "mint", n=20)


def _frame(m):
    m.loft([
        (.299, .143, -.115, .011, .004),
        (.310, .143, -.116, .023, .009),
        (.329, .143, -.120, .028, .012),
        (.369, .143, -.125, .029, .016),
        (.404, .143, -.123, .029, .015),
        (.446, .143, -.120, .026, .011),
        (.513, .143, -.120, .025, .010),
        (.550, .143, -.119, .023, .009),
        (.574, .143, -.117, .019, .006),
        (.580, .143, -.116, .012, .003),
    ], "black", axis="x")
    for sign in (-1, 1):
        y = .143 + sign * .026
        m.box((.400, y, -.117), (.156, .004, .009), "gunmetal", bevel=.0018)
        m.rod((.409, y, -.119), (.409, y + sign * .004, -.119),
              .006, "steel", r2=.005, n=18)
        m.rod((.409, y + sign * .003, -.119), (.409, y + sign * .0045, -.119),
              .003, "black", n=12)

    # Curved trigger silhouette, with a worn edge catching the inspection light.
    m.loft([
        (.457, .143, -.166, .002, .004),
        (.456, .143, -.164, .004, .007),
        (.450, .143, -.158, .004, .007),
        (.446, .143, -.150, .004, .007),
        (.445, .143, -.142, .005, .007),
        (.446, .143, -.134, .008, .008),
        (.447, .143, -.126, .011, .009),
    ], "gunmetal", n=16)
    for side in (-1, 1):
        y = .143 + side * .006
        m.tube([(.457, y, -.164), (.452, y, -.158), (.448, y, -.150),
                (.447, y, -.142), (.449, y, -.134)], .0008, "steel", n=6)

    # Swept exterior bow with a raised lip along the visible cheek.
    m.loft([
        (.394, .143, -.169, .015, .009),
        (.417, .143, -.174, .014, .008),
        (.453, .143, -.179, .012, .006),
        (.486, .143, -.179, .012, .006),
        (.501, .143, -.175, .012, .007),
        (.510, .143, -.166, .012, .008),
    ], "gunmetal", axis="x")
    m.loft([
        (.503, .143, -.176, .006, .009),
        (.510, .143, -.169, .008, .012),
        (.516, .143, -.158, .007, .012),
        (.520, .143, -.142, .007, .013),
        (.522, .143, -.133, .009, .014),
        (.526, .143, -.123, .018, .016),
    ], "gunmetal")
    m.tube([(.408, .130, -.173), (.451, .1315, -.179), (.485, .1315, -.179),
            (.501, .1315, -.175), (.510, .1315, -.167), (.516, .1315, -.157),
            (.521, .130, -.135)], .0012, "steel", n=8)


def _checkering(m, y, side):
    """Seat shallow facets in the curved leather rather than on a flat decal."""
    from math import cos, radians, sin, sqrt, tau
    c, s = cos(radians(12)), sin(radians(12))

    def point(x, z, lift):
        depth = .007 * sqrt(1 - (x/.027)**2 - (z/.044)**2)
        return (.366+c*x+s*z, y+side*(depth+lift), -.188+c*z-s*x)

    # Follow the leather dome so the pressed border catches grazing light.
    for scale, material, radius in ((.91, "black", .00065), (.855, "leather", .00048)):
        border = []
        for i in range(65):
            t = tau*i/64
            border.append(point(.027*scale*cos(t), .044*scale*sin(t), .00012))
        m.tube(border, radius, material, n=6)

    # Leave a round uncut island at each fastener.
    for row in range(-14, 15):
        for column in range(-7, 8):
            x = (column + .5*(row%2))*.0034
            z = row*.00225
            if (x/.0205)**2 + (z/.033)**2 > 1 or x*x+(abs(z)-.0337)**2 < .007**2:
                continue
            outline = ((-.0016,0), (0,.00205), (.0016,0), (0,-.00205))
            verts = [point(x+dx, z+dz, -.00024) for dx,dz in outline]
            verts.append(point(x, z, .00064))
            faces = [(i,(i+1)%4,4) for i in range(4)] + [(3,2,1,0)]
            if side < 0:
                faces = [face[::-1] for face in faces]
            m._surface("rubber", verts, faces, smooth=False)


def _grip(m):
    # A narrow waist, flared heel and inset leather swells under the glove.
    m.loft([
        (.359, .143, -.239, .037, .024),
        (.359, .143, -.232, .041, .028),
        (.359, .143, -.220, .039, .027),
        (.363, .143, -.197, .038, .027),
        (.369, .143, -.175, .037, .027),
        (.375, .143, -.154, .036, .026),
        (.376, .143, -.144, .037, .025),
        (.370, .143, -.133, .042, .027),
        (.367, .143, -.120, .044, .028),
    ], "rubber", n=32)
    m.loft([
        (.359, .143, -.243, .038, .025),
        (.359, .143, -.241, .043, .029),
        (.359, .143, -.235, .044, .030),
        (.359, .143, -.232, .041, .028),
    ], "gunmetal", n=32)
    for sign in (-1, 1):
        y = .143 + sign * .0248
        m.ell((.366, y, -.188), (.027, .007, .044), "leather",
              rot=(0, 12, 0), n=24)
        _checkering(m, y, sign)
        for x, z in ((.373, -.155), (.359, -.221)):
            for offset, radius, finish in ((.0056,.0048,"black"), (.0059,.0041,"steel"),
                                           (.0061,.0036,"black"), (.0064,.003,"brass")):
                m.rod((x, y+sign*(offset-.0018), z), (x, y+sign*offset, z),
                      radius, finish, n=20)
            m.box((x,y+sign*.0064,z),(.0053,.0004,.00085),"black",
                  bevel=.00015, rot=(0, 32 if z < -.19 else -19, 0))


def magazine(m):
    """Closed cosmetic reload prop. Local origin is the top of the sleeve."""
    m.box((0,0,-.045), (.033,.019,.09), "gunmetal", bevel=.0025)
    m.box((0,0,-.091), (.038,.024,.008), "rubber", bevel=.002)
    for side in (-1,1):
        for x in (-.011,.011):
            m.box((x,side*.0095,-.047),(.003,.001,.072),"gunmetal",bevel=.00045)
        for k in range(5):
            y = side*.0095
            z = -.021-k*.012
            m.rod((0,y,z),(0,y*1.05,z),.0016,"rubber",n=12)


def slide(m):
    _shell(m)
    _cheeks(m)
    _backplate(m)
    _sights(m)


def frame(m):
    _nose(m)
    _frame(m)
    _grip(m)


def build(m):
    """Racks and floor drops use the combined mesh at rest."""
    slide(m)
    frame(m)


if __name__ == "__main__":
    from expedition_mesh import Model, bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import sys
    for name, author in (("PistolFrame", frame), ("PistolSlide", slide), ("ServicePistol", build)):
        if name == "PistolSlide" and "--keep-slide" in sys.argv:
            continue
        part = Model()
        author(part)
        part.export("SM_LD_" + name)

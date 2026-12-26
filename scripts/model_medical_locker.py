"""Enamel field dispensary, metres, floor-centred, front -X.

Run py -3.13 scripts/model_medical_locker.py to rebuild SM_LD_MedicalLocker.fbx.
"""

import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from model_service_props import export_assets


TEAL = "clippers_trim"


def _screw(m, x, y, z):
    m.rod((x+.001, y, z), (x-.003, y, z), .006, "steel", r2=.0048, n=12)
    m.box((x-.003, y, z), (.0007, .007, .0014), "gunmetal", rot=(35, 0, 0))


def _stand(m):
    """Steel pipe stand with gland nuts, flanged sockets and rubber levellers."""
    for x in (-.238, .327):
        for y in (-.536, .536):
            def section(low, high, r, finish, n=16):
                m.rod((x, y, low), (x, y, high), r, finish, n=n)

            section(0, .021, .065, "rubber", 24)
            m.loft([(x, y, z, r, r) for z, r in (
                (.017, .063), (.026, .063), (.033, .057), (.041, .032),
                (.048, .024), (.084, .024))], "steel", n=24)
            section(.048, .065, .036, "gunmetal", 6)
            section(.072, .226, .032, "steel")
            section(.081, .127, .041, "gunmetal")
            section(.180, .205, .044, "gunmetal", 8)
            section(.201, .219, .066, "steel", 24)
            for z in (.075, .127, .171):
                section(z, z+.007, .039, "steel")
        m.rod((x, -.536, .104), (x, .536, .104), .017, "steel")
    for s in (-1, 1):
        y = s*.536
        m.rod((-.238, y, .104), (.327, y, .104), .020, "steel")
        for x in (-.238, .327):
            d = .056 if x < 0 else -.056
            m.rod((x, y, .104), (x+d, y, .104), .028, "gunmetal")
            m.rod((x, y, .104), (x, y-s*.054, .104), .026, "gunmetal")


def _case(m):
    m.box((.035, 0, .245), (.770, 1.286, .065), "white", .018)
    m.box((.046, 0, .287), (.735, 1.249, .029), "steel", .007)
    m.box((.396, 0, 1.173), (.050, 1.245, 1.840), "white", .010)
    m.box((.035, 0, 2.110), (.780, 1.300, .080), "white", .024)
    m.box((.030, 0, 2.064), (.753, 1.265, .021), TEAL, .005)
    m.box((.035, 0, .887), (.763, 1.277, .062), "white", .012)
    for s in (-1, 1):
        m.box((.050, s*.610, 1.171), (.733, .062, 1.812), "white", .014)
        m.box((-.316, s*.611, 1.176), (.057, .062, 1.788), "white", .012)
        m.box((.410, s*.585, 1.161), (.030, .069, 1.714), "steel", .006)
        for z in (.321, 2.014):
            m.box((.052, s*.641, z), (.652, .005, .017), TEAL, .002)
        for z in (.365, .840, 1.972):
            for x in (-.245, .350):
                m.rod((x, s*.639, z), (x, s*.646, z), .006, "steel", r2=.005, n=8)
        # Rolled ventilation slots in the cupboard, below the clean shelves.
        for i in range(5):
            z = .414 + i*.038
            m.box((.148, s*.641, z), (.302, .003, .014), "gunmetal")
            m.box((.148, s*.644, z+.008), (.316, .008, .014), "white", .003)


def _cupboard(m):
    m.box((-.291, 0, .578), (.025, 1.185, .575), "rubber", .006)
    for s in (-1, 1):
        y = s*.292
        m.box((-.316, y, .578), (.041, .576, .556), "white", .012)
        m.box((-.337, y, .578), (.009, .503, .475), "reflect", .004)
        m.box((-.341, y, .578), (.008, .486, .458), "white", .004)
        for z in (.395, .755):
            m.box((-.343, s*.574, z), (.009, .072, .111), "steel", .004)
            m.rod((-.353, s*.581, z-.059), (-.353, s*.581, z+.059), .006, "gunmetal")
            for i in (-1, 0, 1):
                h = z+i*.036
                m.rod((-.353, s*.581, h-.017), (-.353, s*.581, h+.017),
                      .011, "steel" if i else "gunmetal")
            for h in (-.033, .033):
                _screw(m, -.348, s*.551, z+h)

    # Red over-centre paddle with a polished pivot and separate cylinder lock.
    m.box((-.350, .064, .680), (.018, .180, .115), "steel", .008)
    for y in (-.006, .134):
        for z in (.643, .717):
            _screw(m, -.359, y, z)
    m.rod((-.358, .062, .680), (-.380, .062, .680), .050, "rubber", n=28)
    m.rod((-.375, .062, .680), (-.404, .062, .680), .042, "red", r2=.039, n=28)
    m.loft([(x, y, .680, r, h) for x, y, r, h in (
        (-.390, .056, .012, .022), (-.394, .082, .017, .030),
        (-.402, .129, .018, .020), (-.404, .178, .021, .022),
        (-.404, .249, .021, .026), (-.404, .269, .017, .021),
        (-.404, .278, .009, .012), (-.404, .281, .003, .004))],
        "red", axis="y", n=24)
    m.rod((-.401, .062, .680), (-.412, .062, .680), .014, "steel", r2=.010)
    m.rod((-.343, .078, .550), (-.358, .078, .550), .024, "steel", n=24)
    m.rod((-.358, .078, .550), (-.362, .078, .550), .016, "gunmetal")
    m.box((-.362, .078, .550), (.002, .004, .021), "black", rot=(18, 0, 0))


def _bottle(m, x, y, z, r, height, body, cap, pump=False):
    def band(lo, hi, radius, color):
        m.rod((x, y, z+lo*height), (x, y, z+hi*height), radius*r, color, n=16)

    m.loft([(x, y, z+h*height, a*r, a*r) for h, a in (
        (0, .86), (.026, .97), (.062, 1), (.655, 1), (.708, .97),
        (.760, .86), (.817, .53), (.843, .43), (.924, .43))], body, n=20)
    band(.176, .596, 1.015, "white")
    band(.522, .592, 1.026, TEAL)
    for i, width in enumerate((1.08, .74, .90)):
        m.box((x-r*1.016, y, z+height*(.436-i*.070)),
              (.0016, width*r, .0032), "gunmetal")
    band(.855, .896, .54, "steel")
    band(.898, .987, .57, cap)
    band(.987, 1, .53, cap)
    if pump:
        band(1, 1.101, .18, "steel")
        m.box((x-.018, y, z+1.12*height), (.066, .031, .013), "white", .005)
        m.rod((x-.046, y, z+1.12*height), (x-.053, y, z+1.066*height), .006, "white")


def _stock(m):
    # The visible bay is on the positive Y side of the sliding doors.
    for i in range(4):
        z = .936 + i*.278
        m.box((.066, 0, z-.011), (.603, 1.165, .022), "white", .006)
        m.box((-.234, 0, z-.008), (.012, 1.154, .021), "steel", .004)
        for y in (.144, .553):
            m.rod((-.221, y, z-.006), (-.221, y, z+.042), .005, "steel", n=10)
        m.rod((-.221, .144, z+.042), (-.221, .553, z+.042), .004, "steel", n=10)
        for j in range(3):
            y = .214 + .138*j
            h = .164 + .021*((i+j) % 3)
            m.box((.047, y, z+h/2), (.158, .127, h), "khaki" if j == 1 else "white", .004)
            m.box((-.033, y, z+h*.78), (.003, .126, .018), TEAL)
            m.box((.047, y, z+h), (.156, .026, .002), "reflect")
    for j in range(4):
        _bottle(m, -.144, .190+.104*j, .936, .047, .213, "glass", "white")
        _bottle(m, -.139, .182+.107*j, 1.492, .042, .175 if j < 2 else .148,
                "white", TEAL if j < 2 else "red")
    for j in range(3):
        _bottle(m, -.137, .214+.134*j, 1.770, .055, .216, "white", TEAL, pump=True)
    # Rolled dressings with exposed cardboard cores and folded sterile packs.
    for y, z in ((.209, 1.267), (.323, 1.267), (.266, 1.365)):
        for x, radius, color in ((-.184, .055, "white"), (-.186, .018, "khaki"),
                                 (-.187, .012, "gunmetal")):
            m.rod((-.067, y, z), (x, y, z), radius, color, n=20)
        m.rod((-.123, y, z), (-.102, y, z), .056, TEAL, n=20)
    for i in range(5):
        m.box((-.133, .469, 1.230+i*.036), (.155, .152, .036), "white", .010,
              rot=(0, 0, (i*7)%11-5))
        m.box((-.209, .463, 1.230+i*.036), (.012, .039, .021), TEAL, .003)


def _glazing(m):
    # M_Field_glass is opaque. Slide the rear pane left behind the fixed
    # cross panel so the stocked shelves are visible through an actual gap.
    for x, y in ((-.266, -.168), (-.319, -.294)):
        for z in (.927, 2.045):
            m.box((x, 0, z), (.038, 1.182, .017), "steel", .004)
            m.box((x, 0, z), (.021, 1.185, .020), "rubber", .003)
        m.box((x, y, 1.486), (.011, .567, 1.066), "glass", .004)
        for s in (-1, 1):
            m.box((x, y+s*.288, 1.486), (.036, .033, 1.106), "white", .008)
            m.box((x-.008, y+s*.270, 1.486), (.010, .010, 1.061), "rubber", .003)
            m.box((x, y, 1.486+s*.536), (.035, .565, .036), "white", .006)
            m.box((x-.008, y, 1.486+s*.515), (.012, .545, .010), "rubber", .003)
    for z in (1.282, 1.506):
        m.rod((-.279, .118, z), (-.313, .118, z), .016, "steel", r2=.009)
    m.tube([(-.310, .118, 1.282), (-.326, .118, 1.282), (-.336, .118, 1.289),
            (-.340, .118, 1.303), (-.340, .118, 1.485), (-.336, .118, 1.499),
            (-.326, .118, 1.506), (-.310, .118, 1.506)], .009, "steel", n=14)
    m.rod((-.340, .118, 1.314), (-.340, .118, 1.474), .013, "rubber")

    m.box((-.329, -.294, 1.552), (.012, .450, .451), "white", .005)
    m.box((-.337, -.294, 1.552), (.006, .124, .364), TEAL, .002)
    for s in (-1, 1):
        m.box((-.337, -.294+s*.122, 1.552), (.006, .121, .124), TEAL, .002)
        for h in (-.197, .197):
            _screw(m, -.335, -.294+s*.197, 1.552+h)


def build(m):
    _case(m)
    _stand(m)
    _cupboard(m)
    _stock(m)
    _glazing(m)


if __name__ == "__main__":
    export_assets((("SM_LD_MedicalLocker", build, (.85, 1.30, 2.15)),))

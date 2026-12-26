"""Service Halls furnishings. Metres, floor pivots, front -X, up +Z.

Run with py -3.13 scripts/model_service_props.py using Saved/ModelTools.
"""

import ast
from math import atan2, degrees, hypot
from pathlib import Path
import sys


def _number(m, digits, x, y, z, height, color):
    """Broken strokes on the -X face, with gaps for the stencil bridges."""
    strokes = {"0": "abcdef", "1": "bc", "7": "abc", "8": "abcdefg"}
    segments = ((0, .44), (.25, .22), (.25, -.22), (0, -.44),
                (-.25, -.22), (-.25, .22), (0, 0))
    for i, digit in enumerate(digits):
        offset = (i - (len(digits)-1)/2) * .76
        for key, (u, v) in zip("abcdefg", segments):
            if key in strokes[digit]:
                w, h = (.12, .37) if u else (.44, .12)
                m.box((x, y + (offset+u)*height, z+v*height),
                      (.0016, w*height, h*height), color)


def _stud(m, x, y, z, radius=.005, color="steel"):
    m.rod((x+.002, y, z), (x-.003, y, z), radius, color, r2=radius*.84, n=8)


def _barrel(m, x, y, z, width):
    """Rolled hinge knuckles around a continuous pin with peened ends."""
    m.rod((x,y-width,z), (x,y+width,z), .003, "steel", n=12)
    for i in range(-2, 3):
        cy = y + i*width*.39
        m.rod((x,cy-width*.18,z), (x,cy+width*.18,z), .006,
              "steel" if i%2 else "gunmetal", n=12)
    for s in (-1, 1):
        m.ell((x,y+s*width,z), (.004,.002,.004), "steel", n=10)


def _door(m, y, side):
    # Rolled edges, a dark reveal and two fields of stamped louvres.
    m.box((-.257, y, .976), (.017, .371, 1.735), "black", .004)
    m.box((-.267, y, .976), (.019, .360, 1.722), "neutral_trim", .006)
    for sign in (-1, 1):
        m.box((-.276, y+sign*.152, .957), (.007, .009, 1.607), "bntg", .003)
    for base, count in ((.207, 5), (1.545, 7)):
        for i in range(count):
            z = base + .034*i
            m.box((-.277, y, z), (.004, .227, .014), "black")
            m.loft([(-.276, y, z-.002, .003, .119),
                    (-.284, y, z+.002, .007, .115),
                    (-.282, y, z+.009, .006, .113),
                    (-.276, y, z+.017, .003, .106)], "neutral_trim", n=14)

    m.box((-.277, y, 1.405), (.003, .294, .173), "bntg")
    m.box((-.279, y, 1.470), (.002, .294, .019), "patch")
    # Leave this plate clear: the scene builder assigns each door a unique ID.
    # Riveted name card holder with an old slip behind its rolled edges.
    m.box((-.279, y, 1.232), (.008, .190, .057), "gunmetal", .003)
    m.box((-.283, y, 1.232), (.003, .149, .038), "khaki")
    for sign in (-1, 1):
        m.box((-.284, y, 1.232+sign*.020), (.005, .158, .006), "steel", .001)
        _stud(m, -.283, y+sign*.085, 1.232, .0035)
    for i, width in enumerate((.063, .095, .046)):
        m.box((-.285, y-.061+width/2, 1.241-i*.008), (.0015, width, .003), "bntg")

    # Knuckle hinges on the outside jamb, recessed pull on the inside edge.
    for z in (.235, .924, 1.707):
        edge = y+side*.177
        m.box((-.277, edge-side*.010, z), (.006, .038, .087), "gunmetal", .002)
        m.rod((-.281,edge,z-.047), (-.281,edge,z+.047), .004, "steel", n=12)
        for i in (-1, 0, 1):
            h = z+i*.030
            m.rod((-.281, edge, h-.014), (-.281, edge, h+.014), .008,
                  "steel" if i == 0 else "gunmetal", n=10)
        for sign in (-1, 1):
            _stud(m, -.280, edge-side*.020, z+sign*.026, .004)
            m.ell((-.281,edge,z+sign*.045), (.008,.008,.004), "gunmetal", n=12)
    pull = y - side*.103
    m.box((-.278, pull, .968), (.010, .081, .231), "gunmetal", .004)
    m.box((-.283, pull, .977), (.006, .064, .152), "black", .002)
    m.tube([(-.282, pull, .915), (-.300, pull, .915), (-.306, pull, .922),
            (-.306, pull, 1.026), (-.301, pull, 1.034), (-.282, pull, 1.034)],
           .009, "steel", n=12)
    m.rod((-.306, pull, .941), (-.306, pull, 1.007), .010, "gunmetal", n=16)
    for z in (.915, 1.034):
        m.rod((-.283,pull,z), (-.293,pull,z), .017, "steel", r2=.010)
    for z in (.939, .945, 1.003, 1.009):
        m.rod((-.306,pull,z-.001), (-.306,pull,z+.001), .0099, "steel")
    for z in (.854, 1.082):
        m.box((-.284,pull,z), (.006,.072,.006), "steel", .002)
    for sign in (-1, 1):
        m.box((-.283,pull+sign*.037,.967), (.004,.004,.182), "steel", .001)
    _stud(m, -.284, pull, .879, .015)
    m.box((-.287, pull, .879), (.002, .003, .015), "black", rot=(side*16, 0, 0))
    for sign in (-1, 1):
        _stud(m, -.283, pull+sign*.026, 1.065, .004)
    if side > 0:
        m.box((-.291, pull, .903), (.026, .008, .016), "steel", .002)
        m.tube([(-.298, pull-.016, .878), (-.298, pull-.016, .907),
                (-.298, pull-.010, .916), (-.298, pull+.009, .916),
                (-.298, pull+.016, .907), (-.298, pull+.016, .878)], .004, "steel")
        m.box((-.299, pull, .865), (.026, .052, .043), "brass", .004)
        m.box((-.312, pull, .857), (.002, .051, .008), "rust")
        for sign in (-1, 1):
            _stud(m, -.311, pull+sign*.017, .875, .0026)
            m.rod((-.298,pull+sign*.016,.885), (-.298,pull+sign*.016,.890),
                  .007, "gunmetal")
        for i in range(3):
            m.box((-.312, pull, .865+.002*i), (.002,.045,.0008), "steel")

    # Scratches collect around the lower hem and along the latch edge.
    for u, z, length, angle in ((.107, .122, .059, 4), (-.142, .153, .026, -64),
                                (-.136, .183, .019, 79), (.133, 1.521, .027, -29),
                                (-.093, 1.106, .032, -12), (.102, .643, .043, 48)):
        m.box((-.277, y+side*u, z+side*.002), (.002, length, .004), "rust",
              rot=(angle*side, 0, 0))


def build_locker(m):
    """Paired steel changing-room lockers on a recessed kick plinth."""
    m.box((.014, 0, .047), (.529, .723, .094), "gunmetal", .007)
    m.box((.018, 0, .976), (.559, .782, 1.776), "bntg", .009)
    m.box((.017, 0, 1.867), (.598, .794, .032), "neutral_trim", .008)
    m.box((-.267, 0, .097), (.033, .777, .020), "steel", .004)
    m.box((-.263, 0, .972), (.019, .012, 1.754), "bntg", .003)
    for side in (-1, 1):
        _door(m, .191*side, side)
        m.box((-.262, .381*side, .975), (.023, .019, 1.753), "neutral_trim", .004)
        for x in (-.210, .242):
            m.box((x, side*.392, .965), (.019, .008, 1.609), "neutral_trim", .003)
        for y in (.074, .312):
            m.box((.300, y*side, .966), (.010, .027, 1.686), "gunmetal", .004)
        for z in (.149, 1.813):
            for x in (-.227, .259):
                m.rod((x, side*.388, z), (x, side*.395, z), .005, "steel", n=8)
    for i in range(-3, 4):
        m.box((-.251, i*.071, .043), (.003, .051, .016), "black")
        m.box((-.253, i*.071, .051), (.008, .055, .005), "steel", .002, (0,25,0))
    for side in (-1, 1):
        for z in (.112, 1.826):
            m.box((.014,side*.391,z), (.498,.009,.026), "neutral_trim", .004)
            for x in (-.192, .221):
                m.rod((x,side*.392,z), (x,side*.397,z), .005, "steel", r2=.004, n=8)


def _arrows(m, x, y, z, color):
    for offset in (-.029, .029):
        m.box((x, y+offset, z), (.002, .010, .069), color)
        for sign in (-1, 1):
            m.box((x, y+offset+sign*.010, z+.023), (.002, .009, .032),
                  color, rot=(sign*39, 0, 0))
    m.box((x, y, z-.038), (.002, .104, .009), color)


def _crate_face(m, side, bottom, diagonal, wood):
    # A quarter-turn about Z maps the same joinery onto each wall.
    nx, ny = ((-1, 0), (0, -1), (1, 0), (0, 1))[side]

    def at(depth, across, height):
        return (nx*depth+ny*across, ny*depth-nx*across, bottom+height)

    def board(depth, u, h, size, color, tilt=0, bevel=.002):
        m.box(at(depth, u, h), size, color, bevel=bevel, rot=(tilt, 0, side*90))

    for i in range(4):
        color = "neutral" if (i+side+diagonal) % 4 == 0 else wood
        board(.366, 0, .042+.084*i, (.023, .728, .081), color)
    for sign in (-1, 1):
        board(.389, sign*.335, .168, (.025, .074, .336), "khaki")
        board(.389, 0, .168+sign*.139, (.025, .597, .058), "khaki")
        for h in (.026, .310):
            for u in (.277, .332):
                m.rod(at(.399, u*sign, h), at(.404, u*sign, h), .005,
                      "gunmetal" if sign < 0 else "rust", n=8)
    # Leave a clean bay for the waybill on the front.
    if side == 2:
        angle = diagonal * degrees(atan2(.168, .574))
        board(.388, 0, .168, (.023, hypot(.574, .168), .053), "khaki", tilt=angle)
    elif side in (1, 3):
        # Two cut battens flank the recessed stamped-steel carrying cup.
        for s in (-1, 1):
            board(.388, s*.212, .168+s*diagonal*.062, (.023,.157,.053),
                  "khaki", tilt=diagonal*16)
        board(.384, 0, .168, (.015,.282,.165), "gunmetal", bevel=.007)
        board(.392, 0, .166, (.003,.212,.110), "leather", bevel=.001)
        for s in (-1, 1):
            board(.393, 0, .168+s*.072, (.007,.258,.008), "steel", bevel=.003)
            for h in (.114,.222):
                m.rod(at(.391,s*.124,h), at(.397,s*.124,h), .007, "steel", r2=.005, n=6)
            board(.396, s*.095, .206, (.016,.033,.040), "gunmetal", bevel=.006)
            m.rod(at(.399,s*.073,.206), at(.399,s*.112,.206), .007,"steel",n=12)
        m.tube([at(.399,u,h) for u,h in ((-.090,.206),(-.090,.150),(-.086,.137),
                (-.077,.130),(-.065,.128),(.065,.128),(.077,.130),(.086,.137),
                (.090,.150),(.090,.206))], .0055, "steel", n=12)
        m.rod(at(.398,-.058,.128), at(.398,.058,.128), .009, "gunmetal", n=16)
        for u in (-.054,-.047,.011,.043,.052):
            m.rod(at(.398,u,.128), at(.398,u+.002,.128), .0093, "steel", n=12)
    else:
        board(.379, .026, .162, (.005, .396, .124), "white", bevel=0)
        _arrows(m, -.382, -.104, bottom+.164, "leather")
        _number(m, "07", -.382, .042, bottom+.168, .069, "leather")
        board(.382, .046, .119, (.002, .110, .006), "rust", bevel=0)
        for i, width in enumerate((.002, .006, .004, .002, .010, .003, .006, .003)):
            board(.382, .136+.011*i, .160, (.002, width, .052), "leather", bevel=0)
    # Grain splits and old handling scuffs, inset from the frame.
    for h, u, w in ((.071, -.152, .179), (.259, .121, .126), (.233, -.180, .097)):
        board(.378, u, h, (.002, w, .003), "leather", tilt=diagonal*1.1, bevel=0)


def build_crate(m):
    """Two short battened shipping cases strapped to the same fork skids."""
    for y in (-.324, 0, .324):
        m.box((0, y, .036), (.789, .093, .072), "leather", .005)
    for i in range(7):
        m.box(((i-3)*.115, 0, .081), (.112, .812, .028), "khaki", .002)
    for level, z in enumerate((.094, .436)):
        m.box((0, 0, z+.168), (.721, .721, .331), "leather", .002)
        for side in range(4):
            _crate_face(m, side, z, 1 if level else -1, "khaki")
        for i in range(7):
            m.box(((i-3)*.102, 0, z+.332), (.099, .718, .018),
                  "neutral" if i in (1, 4) else "khaki", .002)
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.box((sx*.383, sy*.383, z+.168), (.036, .036, .334), "khaki", .002)
                for h in (.035, .301):
                    m.box((sx*.403, sy*.367, z+h), (.006, .081, .050), "gunmetal", .001)
                    m.box((sx*.367, sy*.403, z+h), (.081, .006, .050), "gunmetal", .001)
                    m.rod((sx*.403, sy*.367, z+h), (sx*.409, sy*.367, z+h),
                          .006, "steel", n=8)
    for y in (-.245, .245):
        m.box((0, y, .779), (.811, .031, .006), "gunmetal", .001)
        m.box((0, y, .069), (.812, .031, .006), "gunmetal", .001)
        for sign in (-1, 1):
            m.box((sign*.404, y, .424), (.006, .031, .715), "gunmetal", .001)
            z = .315 if y < 0 else .681
            m.box((sign*.410, y, z), (.009, .043, .062), "steel", .002)
            for delta in (-.014, .014):
                m.box((sign*.415, y, z+delta), (.004, .030, .005), "gunmetal")
            for h in (.16,.54,.765):
                m.box((sign*.407,y-.009,h), (.002,.002,.023), "rust", rot=(11,0,0))
        for h in (.398,.740):
            m.box((.404,y*.60,h), (.009,.109,.050), "gunmetal", .003)
            _barrel(m, .410, y*.60, h+.020, .054)
            for u in (-.035, .035):
                m.rod((.408,y*.60+u,h-.009), (.412,y*.60+u,h-.009), .005, "steel", n=6)
    for level in (.094, .436):
        for s in (-1, 1):
            for h in (.035,.301):
                for x in (-.350,.350):
                    m.rod((x,s*.402,level+h), (x,s*.407,level+h), .006, "steel", n=6)
    for s in (-1, 1):
        for x in (-.183,.112):
            m.box((x,s*.116,.777), (.084,.002,.002), "leather", rot=(0,0,4*s))


def _clasp(m, y):
    m.box((-.210, y, .274), (.014, .082, .140), "gunmetal", .004)
    m.box((-.223, y, .321), (.022, .063, .026), "steel", .003)
    m.box((-.225, y, .241), (.024, .056, .089), "steel", .004, rot=(0, 6, 0))
    m.box((-.238, y, .220), (.012, .053, .026), "rubber", .004)
    m.rod((-.232, y-.038, .267), (-.232, y+.038, .267), .008, "gunmetal", n=12)
    m.tube([(-.232, y-.031, .267), (-.237, y-.031, .318),
            (-.235, y-.023, .331), (-.235, y+.023, .331),
            (-.237, y+.031, .318), (-.232, y+.031, .267)], .0045, "gunmetal")
    for s in (-1, 1):
        _stud(m, -.218, y+s*.030, .335, .004)
    _stud(m, -.235, y, .244, .006, "gunmetal")
    for s in (-1, 1):
        m.rod((-.232,y+s*.036,.267), (-.232,y+s*.042,.267), .006,"steel",r2=.004,n=12)
        m.box((-.217,y+s*.038,.267), (.011,.007,.105),"steel",.003)
        _stud(m,-.218,y+s*.032,.221,.004)


def build_supply_box(m):
    """Sealed field case with a raised lid, wraparound bumpers and folding bails."""
    m.box((0, 0, .151), (.414, .551, .261), "meg", .024)
    m.box((0, 0, .269), (.436, .568, .020), "trim", .006)
    m.box((0, 0, .284), (.436, .567, .011), "rubber", .003)
    m.box((0, 0, .329), (.422, .558, .081), "bntg_trim", .014)
    m.box((0, 0, .370), (.373, .507, .041), "bntg_trim", .013)
    for s in (-1, 1):
        _clasp(m, s*.143)
        # Two rear hinge leaves and a captured pin.
        m.box((.214, s*.143, .283), (.022, .110, .128), "gunmetal", .005)
        for i in (-1, 0, 1):
            y = s*.143 + .036*i
            m.rod((.231, y-.017, .284), (.231, y+.017, .284), .013,
                  "steel" if not i else "gunmetal", n=16)
        # Recessed handles with a rubber-covered steel loop at either end.
        m.box((0, s*.277, .170), (.243, .014, .134), "rubber", .006)
        for sign in (-1, 1):
            m.box((sign*.086, s*.290, .206), (.035, .037, .050), "gunmetal", .005)
            m.rod((sign*.062, s*.300, .207), (sign*.111, s*.300, .207),
                  .009, "steel", n=12)
        m.tube([(x,s*y,z) for x,y,z in ((-.080,.302,.207),(-.080,.309,.148),
                (-.078,.310,.138),(-.070,.310,.130),(-.060,.310,.126),
                (.060,.310,.126),(.070,.310,.130),(.078,.310,.138),
                (.080,.309,.148),(.080,.302,.207))], .008, "steel", n=14)
        m.rod((-.057, s*.310, .126), (.057, s*.310, .126), .012, "rubber", n=14)
        for i in range(-6,7):
            x = i*.008
            m.rod((x-.001,s*.310,.126), (x+.001,s*.310,.126), .013,
                  "steel" if abs(i)==6 else "rubber", n=14)
        for sign in (-1,1):
            m.box((0,s*.285,.170+sign*.060), (.223,.009,.010), "trim", .004)
            for z in (.121,.225):
                m.rod((sign*.109,s*.282,z), (sign*.109,s*.289,z), .005, "steel", n=6)
            for z in (.239,.327):
                m.rod((.224,s*.143+sign*.037,z), (.229,s*.143+sign*.037,z),
                      .006, "steel", r2=.004, n=8)
        _barrel(m, .226, s*.143, .310, .048)
        for sign in (-1, 1):
            x, y = sign*.178, s*.245
            m.box((x, y, .024), (.086, .091, .048), "rubber", .009)
            m.box((x, y, .152), (.080, .084, .240), "trim", .012)
            m.box((x, y, .339), (.080, .084, .098), "rubber", .014)
            m.box((x, y, .391), (.073, .077, .022), "gunmetal", .006)
            m.box((sign*.209, s*.080, .139), (.026, .025, .204), "trim", .006)
        m.box((s*.145, 0, .392), (.031, .433, .034), "rubber", .007)
        m.box((.002, s*.185, .392), (.224, .034, .021), "bntg_trim", .008)
    # Repeated depot ID and paired diagonal transfer marks on the lid.
    m.box((-.208, 0, .167), (.005, .128, .079), "white", .002)
    _number(m, "01", -.211, -.004, .167, .054, "gunmetal")
    for y in (-.058, 0, .058):
        m.box((0, y, .391), (.164, .034, .003), "white", rot=(0, 0, -21))
    for x in (-.045, 0, .045):
        m.box((x, .278, .334), (.026, .005, .019), "white")
        m.box((x, -.278, .334), (.026, .005, .019), "white")
    # Laminated padlock through the left toggle, inside the clasp envelope.
    y = -.143
    m.box((-.223,y,.199), (.029,.010,.018), "gunmetal", .003)
    m.tube([(-.229,y+u,z) for u,z in ((-.014,.173),(-.014,.194),(-.010,.202),
            (0,.205),(.010,.202),(.014,.194),(.014,.173))], .0038, "steel", n=12)
    m.box((-.229,y,.158), (.024,.049,.041), "gunmetal", .006)
    for z in (.144,.149,.154,.169,.174):
        m.box((-.229,y,z), (.025,.048,.002), "steel", .0008)
    for s in (-1,1):
        _stud(m, -.240,y+s*.016,.162,.003)
        for x in (-.178,.178):
            for z in (.071,.242,.340):
                m.rod((x,s*.285,z),(x,s*.292,z),.006,"steel",r2=.005,n=6)


ASSETS = (
    ("SM_LD_Locker", build_locker, (.64, .80, 1.90)),
    ("SM_LD_Crate", build_crate, (.85, .85, .80)),
    ("SM_LD_SupplyBox", build_supply_box, (.50, .65, .42)),
)


def export_assets(assets):
    from expedition_mesh import Model, bpy

    # Read the importer's slot contract without importing Unreal.
    importer = Path(__file__).with_name("unreal_expedition_models.py")
    statements = ast.parse(importer.read_text(encoding="utf-8-sig")).body
    finishes = next(ast.literal_eval(node.value) for node in statements
                    if isinstance(node, ast.Assign) and any(
                        isinstance(t, ast.Name) and t.id == "FINISHES" for t in node.targets))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, author, limits in assets:
        model = Model()
        author(model)
        unknown = model.slots.keys() - finishes.keys()
        if unknown:
            raise ValueError(f"{name}: unknown finish keys {unknown}")
        bounds = [(min(axis), max(axis)) for axis in zip(*(v.co for v in model.bm.verts))]
        for (lo, hi), limit in zip(bounds[:2], limits):
            if abs(lo+hi) > 1e-6 or hi-lo > limit + 1e-6:
                raise ValueError(f"{name}: pivot or footprint out of bounds {bounds}")
        if abs(bounds[2][0]) > 1e-6 or bounds[2][1] > limits[2] + 1e-6:
            raise ValueError(f"{name}: invalid floor or height {bounds}")
        print(name, "dimensions (m)", tuple(round(hi-lo, 4) for lo, hi in bounds))
        model.export(name)


def main():
    export_assets(ASSETS)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()

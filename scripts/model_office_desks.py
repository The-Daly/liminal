"""Three unoccupied office desks. Run py -3.13 -B scripts/model_office_desks.py.

Same datum as OfficeDesk: floor pivot near the working edge, viewer at +X.
Each fits a single .90 x 1.96 m footprint centred at (-.43, 0).
"""
from math import cos, pi, radians, sin
from random import Random

from expedition_mesh import Model, ROOT, Vector, bpy, rotate
from model_office_desk import _shell


def _pull(m, x, y, z, span):
    for sign in (-1, 1):
        v = y+sign*span/2
        m.rod((x-.006, v, z), (x+.009, v, z), .017, "gunmetal", n=12)
    path = [(x, y-span/2, z)]
    for i in range(5):
        a = pi*i/8
        path.append((x+.014+.017*sin(a), y-span/2+.017*(1-cos(a)), z))
    for i in range(5):
        a = pi*i/8
        path.append((x+.014+.017*cos(a), y+span/2-.017*(1-sin(a)), z))
    path.append((x, y+span/2, z))
    m.tube(path, .007, "steel")


def _files(m, x, y, base, count, seed):
    rng = Random(seed)
    for i in range(count):
        angle = rng.uniform(-6, 6)
        u, v = x+rng.uniform(-.012, .012), y+rng.uniform(-.015, .015)
        z = base+i*.013
        m.box((u, v, z+.002), (.316, .233, .005), "khaki", .002, rot=(0, 0, angle))
        m.box((u, v, z+.008), (.297, .210, .009), "white", .002, rot=(0, 0, angle))
        m.box((u+.005, v, z+.012), (.308, .227, .003), "canvas" if i == 1 else "khaki",
              rot=(0, 0, angle))
    m.box((u-.082, v, z+.014), (.051, .135, .002), "white", rot=(0, 0, angle))
    m.box((u-.082, v-.047, z+.015), (.032, .018, .0015), "rust", rot=(0, 0, angle))


def _nicks(m, x, y, z, seed):
    # Paint worn through at the pull or elbow, not along every edge.
    rng = Random(seed)
    for i in range(7):
        m.box((x, y+.029*i, z+rng.uniform(-.004, .004)),
              (.002, rng.uniform(.006, .023), rng.uniform(.0015, .004)),
              rng.choice(("neutral", "rust")), rot=(rng.uniform(-14, 14), 0, 0))


def _pedestal(m, y, heights):
    for u in (-.767, -.144):
        for v in (y-.154, y+.154):
            m.rod((u, v, 0), (u, v, .046), .032, "rubber", n=12)
    m.box((-.454, y, .069), (.716, .397, .078), "gunmetal", .013)
    m.box((-.453, y, .397), (.766, .451, .621), "neutral_trim", .016)
    m.box((-.072, y, .391), (.021, .419, .571), "rubber", .008)
    z = .115
    for i, h in enumerate(heights):
        face = z+h/2
        m.box((-.05, y, face), (.042, .402, h-.009), "neutral", .008)
        m.box((-.03, y, face), (.006, .373, h-.035), "neutral_trim", .002)
        _pull(m, -.027, y, face+.009, .131)
        m.box((-.026, y-.128, face+.009), (.008, .085, .039), "steel", .003)
        m.box((-.022, y-.128, face+.009), (.003, .071, .026), "khaki")
        for k in range(i+1):
            m.box((-.0206, y-.15+k*.012, face+.009), (.002, .005, .012), "leather")
        z += h
    m.rod((-.03, y+.14, .601), (-.018, y+.14, .601), .015, "brass")
    m.box((-.018, y+.14, .601), (.002, .003, .015), "gunmetal")
    for direction in (-1, 1):
        for i in range(5):
            m.box((-.627, y+direction*.225, .481+.023*i),
                  (.215, .006, .010), "gunmetal", .002)


def _adding_machine(m):
    x, y = -.282, .465
    _shell(m, (x, y, .749), [(0, .153, .107, .012), (.014, .159, .111, .015),
           (.047, .151, .109, .014), (.055, .142, .10, .013)], "neutral_trim")
    m.box((x+.048, y, .805), (.158, .166, .009), "rubber", .004)
    for row in range(4):
        for col in range(5):
            u, v = x-.006+row*.036, y-.060+.03*col
            m.rod((u, v, .807), (u, v, .821), .012, "gunmetal", n=12)
            m.rod((u, v, .820), (u, v, .825), .0098,
                  "rust" if col == 4 else "white", n=12)
    m.box((x-.092, y, .824), (.088, .189, .079), "khaki", .011)
    m.box((x-.046, y, .836), (.009, .156, .024), "rubber", .003)
    for i in range(8):
        m.box((x-.041, y-.06+i*.017, .836), (.003, .007, .012), "neutral")
    for s in (-1, 1):
        m.box((x-.108, y+s*.046, .885), (.025, .009, .068), "steel", .004)
    m.rod((x-.108, y-.055, .902), (x-.108, y+.055, .902), .009, "gunmetal")
    m.rod((x-.108, y-.037, .902), (x-.108, y+.037, .902), .032, "white", n=28)
    m.box((x-.081, y, .878), (.003, .071, .046), "white", rot=(0, 17, 0))
    m.rod((x-.003, y+.103, .783), (x-.003, y+.136, .783), .020, "steel")
    m.rod((x-.003, y+.13, .783), (x+.062, y+.13, .894), .008, "steel")
    m.rod((x+.062, y+.117, .894), (x+.062, y+.185, .894), .015, "leather")


def secretary():
    m = Model()
    for y, heights in ((-.679, (.237, .169, .151)), (.679, (.361, .196))):
        _pedestal(m, y, heights)
    m.box((-.807, 0, .465), (.043, 1.12, .434), "neutral_trim", .008)
    m.box((-.798, 0, .261), (.062, .976, .031), "gunmetal", .005)
    m.box((-.371, 0, .659), (.588, .83, .085), "neutral_trim", .007)
    _pull(m, -.077, 0, .651, .188)
    _shell(m, (-.43, 0, 0), [(.695, .421, .947, .048), (.701, .444, .974, .056),
           (.717, .449, .978, .061), (.738, .449, .978, .061),
           (.748, .435, .964, .046)], "steel", steps=6)
    _shell(m, (-.43, 0, 0), [(.745, .431, .958, .044),
           (.751, .423, .951, .038)], "canvas")
    _nicks(m, .0187, -.317, .729, 18)
    # A steel sorting bridge with open letter slots and a row of worn ledgers.
    m.box((-.835, 0, .952), (.036, 1.73, .412), "neutral_trim", .009)
    m.box((-.725, 0, 1.165), (.301, 1.776, .045), "neutral_trim", .012)
    m.box((-.576, 0, 1.167), (.010, 1.706, .018), "steel", .004)
    for y in (-.854, -.503, -.15, .193, .854):
        m.box((-.716, y, .949), (.241, .023, .409), "neutral_trim", .005)
    for i in range(3):
        z = .837+.092*i
        m.box((-.713, -.33, z), (.234, 1.047, .012), "neutral", .003)
        m.box((-.598, -.33, z+.007), (.012, 1.035, .023), "neutral_trim", .003)
    for i, (y, z, h) in enumerate(((-.678, .843, .019), (-.673, .935, .042),
                                    (-.327, .751, .046), (.024, 1.027, .018))):
        m.box((-.703, y, z+h/2-.001), (.211, .277+i*.004, h), "khaki", .002)
        m.box((-.700, y, z+h), (.214, .282, .004), "white", rot=(0, 0, i-2))
    for i, height in enumerate((.311, .328, .292, .334, .331, .307, .303)):
        y = .254+.078*i
        m.box((-.701, y, .750+height/2), (.205, .074, height),
              ("leather", "canvas", "fabric")[i % 3], .008)
        m.box((-.597, y, .948), (.008, .049, .085), "khaki", .002)
        m.rod((-.605, y, .809), (-.589, y, .809), .014, "steel")
        m.rod((-.59, y, .809), (-.587, y, .809), .009, "rubber")
    _adding_machine(m)
    _files(m, -.295, -.609, .751, 3, 19)
    m.box((-.243, -.075, .753), (.383, .531, .006), "leather", .002)
    m.box((-.258, -.113, .757), (.292, .213, .003), "white", rot=(0, 0, -9))
    m.rod((-.303, .068, .760), (-.145, .031, .760), .0045, "gunmetal", n=10)
    return m


def _drawing(m):
    # Board-local coordinates; tilt the board, plan, clips and straightedge
    # together before adding the stationary ironwork.
    m.box((0, 0, -.012), (.856, 1.943, .041), "leather", .009)
    m.box((0, 0, .009), (.840, 1.928, .012), "khaki", .005)
    m.box((-.012, -.081, .016), (.618, 1.067, .004), "white")
    for y in (-.569, .405):
        m.box((-.291, y, .022), (.028, .076, .012), "gunmetal", .003)
        m.tube([(-.302, y-.024, .024), (-.343, y-.016, .035),
                (-.343, y+.016, .035), (-.302, y+.024, .024)], .003, "steel", n=8)
    # Interrupted linework on an unfinished building survey.
    for x, y, w, d in ((-.239, -.11, .004, .807), (.063, -.213, .006, .596),
                       (-.086, -.511, .301, .005), (-.150, .292, .172, .006),
                       (-.154, -.264, .164, .005), (-.025, -.264, .066, .005),
                       (-.095, -.089, .006, .339), (-.075, .078, .032, .005),
                       (.016, .078, .085, .005), (-.06, .21, .006, .171)):
        m.box((x, y, .0183), (w, d, .0012), "neutral_trim")
    for i in range(9):
        m.box((-.212+i*.019, -.424, .0182), (.002, .121, .001), "neutral")
    for x in (-.33, -.14, .05, .278):
        m.box((x, .615, .018), (.091, .151, .009), "canvas", .003)
        m.box((x, .615, .023), (.083, .143, .004), "neutral_trim")
    # A sliding parallel rule on wire guides with two end rollers.
    for y in (-.932, .932):
        m.rod((-.384, y, .021), (.369, y, .021), .003, "gunmetal", n=8)
        for x in (-.383, .188, .368):
            m.rod((x, y, .013), (x, y, .039), .024, "steel", n=20)
            m.rod((x, y, .036), (x, y, .046), .010, "gunmetal", n=8)
    m.box((.188, 0, .030), (.063, 1.863, .012), "neutral_trim", .003)
    m.box((.157, 0, .029), (.012, 1.775, .006), "steel", .002)
    for i in range(71):
        m.box((.164, -.84+i*.024, .036), (.017 if i % 5 == 0 else .008,
              .002, .0017), "khaki")
    m.box((.403, 0, .038), (.023, 1.792, .053), "leather", .004)
    m.box((.389, 0, .059), (.011, 1.759, .013), "steel", .003)
    for i, y in enumerate((-.654, -.235, .264)):
        m.rod((.379, y, .021), (.379, y+.171, .021), .007,
              ("rust", "gunmetal", "canvas")[i], n=6)
        m.rod((.379, y+.17, .021), (.379, y+.187, .021), .006, "khaki", r2=.001, n=8)
    # Rolled tracings tied across the outboard margin.
    for y, r in ((-.796, .043), (-.704, .032)):
        m.rod((-.34, y, r+.014), (.134, y, r+.014), r, "white", n=24)
        for x in (-.241, .035):
            m.rod((x, y, r+.014), (x+.025, y, r+.014), r+.003, "canvas", n=24)
        m.rod((.133, y, r+.014), (.136, y, r+.014), r*.71, "neutral", n=24)
        m.rod((.135, y, r+.014), (.138, y, r+.014), r*.54, "leather", n=24)
    turn = rotate((0, 24, 0))
    for v in m.bm.verts:
        v.co = turn @ v.co + Vector((-.438, 0, .959))


def drafting():
    m = Model()
    _drawing(m)
    for sign in (-1, 1):
        y = sign*.731
        m.box((-.44, y, .051), (.798, .083, .062), "neutral_trim", .011)
        for x in (-.785, -.095):
            m.rod((x, y, 0), (x, y, .037), .041, "rubber")
            m.rod((x, y, .065), (-.47, y, .703), .036, "neutral_trim", r2=.047)
        m.box((-.469, y, .695), (.125, .119, .224), "neutral_trim", .012)
        m.box((-.469, y, .79), (.083, .081, .226), "steel", .006)
        m.box((-.46, y, .902), (.624, .10, .058), "neutral_trim", .007,
              rot=(0, 24, 0))
        # Part of the elevation quadrant is visible below the board.
        arc = [(-.469+.177*cos(a), y+sign*.073, .875+.177*sin(a))
               for a in (radians(-164+i*5) for i in range(29))]
        m.tube(arc, .012, "steel", n=10)
        for p in (arc[0], arc[-1]):
            m.rod(p, (-.469, y+.078*sign, .875), .012, "steel", n=10)
        for offset, span, r, key in ((.029, .078, .064, "gunmetal"),
                                      (.101, .031, .022, "steel"),
                                      (.123, .041, .051, "rubber")):
            m.rod((-.469, y+offset*sign, .875), (-.469, y+(offset+span)*sign, .875),
                  r, key, n=20)
        for i in range(6):
            a = i*pi/3
            m.ell((-.469+.05*sin(a), y+sign*.148, .875+.05*cos(a)),
                  (.013, .018, .013), "rubber", n=10)
    m.rod((-.469, -.767, .618), (-.469, .767, .618), .042, "gunmetal", n=20)
    m.rod((-.707, -.755, .211), (-.707, .755, .211), .024, "steel")
    m.tube([(-.469, -.731, .645), (-.707, -.185, .211), (-.707, .185, .211),
            (-.469, .731, .645)], .016, "neutral_trim")
    return m


def _typewriter(m):
    y = -.104
    # A stepped enamel casting, declined key bed and thumb-width space bar.
    _shell(m, (-.354, y, .736), [(0, .175, .193, .033), (.018, .189, .21, .042),
           (.042, .193, .214, .041), (.049, .189, .209, .035)], "rubber")
    _shell(m, (-.354, y, .78), [(0, .19, .212, .032), (.024, .19, .211, .037),
           (.032, .181, .205, .031)], "neutral_trim")
    _shell(m, (-.447, y, .803), [(0, .106, .206, .026), (.069, .102, .202, .038),
           (.083, .088, .193, .028)], "neutral_trim")
    m.box((-.258, y, .82), (.163, .353, .021), "gunmetal", .006, rot=(0, 10, 0))
    for row, count in enumerate((12, 11, 11, 10)):
        x = -.321+.031*row
        z = .87-row*.010
        for i in range(count):
            v = y+(i-(count-1)/2)*.028
            m.rod((x, v, .812), (x, v, z), .004, "steel", n=8)
            m.rod((x, v, z-.006), (x, v, z+.003), .0124, "rubber", n=12)
            m.rod((x, v, z+.002), (x, v, z+.005), .010, "khaki", n=12)
    m.box((-.198, y, .828), (.022, .195, .022), "leather", .005)
    for side in (-1, 1):
        v = y+side*.127
        m.rod((-.416, v, .883), (-.416, v, .901), .047, "rubber", n=32)
        m.rod((-.416, v, .90), (-.416, v, .904), .04, "gunmetal", n=32)
        m.rod((-.416, v, .902), (-.416, v, .912), .011, "steel")
        m.box((-.508, y+side*.162, .896), (.063, .032, .081), "neutral_trim", .008)
        m.rod((-.508, y+side*.193, .919), (-.508, y+side*.229, .919),
              .034, "rubber", n=20)
    m.rod((-.508, y-.213, .919), (-.508, y+.213, .919), .021, "steel", n=24)
    m.rod((-.508, y-.155, .919), (-.508, y+.155, .919), .032, "rubber", n=32)
    m.rod((-.478, y-.171, .918), (-.478, y+.171, .918), .006, "steel")
    # Thin folded sheet: follow the platen, then bow over the rear paper rest.
    section = [(-.49, .887), (-.474, .907), (-.474, .929), (-.492, .95),
               (-.531, .997), (-.551, 1.048), (-.562, 1.089)]
    verts, faces = [], []
    for i, (x, z) in enumerate(section):
        verts.extend((x+dx, y+dy, z) for dx, dy in
                     ((0, -.105), (.002, -.105), (.002, .105), (0, .105)))
        if i:
            for j in range(4):
                a, b = i*4+j, i*4+(j+1)%4
                faces.append((a-4, b-4, b, a))
    faces += [(3, 2, 1, 0), tuple(range(len(verts)-4, len(verts)))]
    m._surface("white", verts, faces, smooth=False)
    for i, length in enumerate((.083, .146, .138, .121, .056)):
        m.box((-.556+.00242*i, y-.08+length/2, 1.074-.009*i),
              (.002, length, .002), "neutral", rot=(0, -15, 0))
    m.tube([(-.516, y-.176, .926), (-.539, y-.194, .956),
            (-.522, y-.242, .964), (-.386, y-.26, .964)], .006, "steel")
    m.box((-.383, y-.26, .964), (.052, .022, .017), "rubber", .006)


def typing():
    m = Model()
    # Continuous chromed runners rather than a pair of storage pedestals.
    for y in (-.864, .864):
        path = []
        for x, z, a in ((-.733, .613, 90), (-.733, .121, 180),
                        (-.133, .121, 270), (-.133, .613, 360)):
            for i in range(6):
                angle = radians(a+18*i)
                path.append((x+.074*cos(angle), y, z+.074*sin(angle)))
        m.tube(path, .023, "steel", n=14)
        m.rod((-.752, y, .687), (-.122, y, .687), .026, "steel")
        for x in (-.693, -.173):
            m.box((x, y, .026), (.122, .068, .052), "rubber", .011)
        m.box((-.432, y, .693), (.724, .066, .026), "gunmetal", .006)
    m.box((-.77, 0, .489), (.042, 1.721, .318), "canvas", .008)
    for z in (.333, .644):
        m.box((-.763, 0, z), (.064, 1.748, .027), "leather", .006)
    for i in range(29):
        y = (i-14)*.053
        m.box((-.748, y, .497), (.009, .018, .197), "trim", .004)
        m.box((-.791, y, .497), (.005, .018, .197), "trim", .002)
    _shell(m, (-.43, 0, 0), [(.696, .424, .944, .033), (.704, .441, .966, .04),
           (.724, .441, .966, .04), (.733, .428, .952, .034)], "leather")
    _shell(m, (-.43, 0, 0), [(.732, .425, .949, .033),
           (.738, .421, .945, .032)], "neutral")
    _nicks(m, .011, -.086, .717, 11)
    m.box((-.328, .599, .641), (.525, .373, .121), "leather", .009)
    m.box((-.061, .599, .64), (.021, .361, .109), "khaki", .005)
    _pull(m, -.051, .599, .641, .109)
    _typewriter(m)
    _files(m, -.336, .487, .738, 2, 9)
    # Staggered wire letter rack with two remaining bundles.
    for i in range(3):
        x = -.353-i*.039
        z = .744+i*.082
        m.box((x, -.647, z), (.356, .261, .015), "neutral_trim", .004)
        for s in (-1, 1):
            v = -.647+s*.128
            m.box((x, v, z+.021), (.357, .009, .041), "neutral_trim", .004)
            if i < 2:
                for u in (x-.141, x+.095):
                    m.rod((u, v, z+.005), (u-.039, v, z+.085), .006, "steel", n=10)
        if i != 1:
            _files(m, x, -.647, z+.007, 1, 72+i)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for suffix, make, limit in (("Secretary", secretary, 1.20),
                                ("Drafting", drafting, 1.30), ("Typing", typing, 1.10)):
        desk = make()
        bounds = [(min(v.co[i] for v in desk.bm.verts), max(v.co[i] for v in desk.bm.verts))
                  for i in range(3)]
        print(suffix, "UE metres:", bounds)
        (x0, x1), (y0, y1), (z0, z1) = bounds
        if not (-.88001 <= x0 < x1 <= .02001 and -.98001 <= y0 < y1 <= .98001
                and z0 == 0 and z1 <= limit):
            raise ValueError(bounds)
        for slot in desk.slots:
            path = ROOT / "Content/Expedition/Models" / f"M_Field_{slot}.uasset"
            if not path.is_file():
                raise FileNotFoundError(path)
        desk.export("SM_LD_Office" + suffix)

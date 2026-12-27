"""Depth-three overlap. UE metres: floor at zero, wall at Y=0, front toward -Y.

The intact and claimed versions share their wall pivot and outer silhouette.
Importing FINISHES from the editor does not require Blender.
"""
from math import cos, radians, sin
from random import Random


# Linear RGB, roughness, metallic. Other slots use existing M_Field finishes.
FINISHES = {
    "ov_core": (.111, .104, .088, .97, 0.),
    "ov_enamel": (.099, .162, .166, .52, .21),
    "ov_scuff": (.207, .256, .239, .58, .31),
    "ov_well": (.006, .008, .009, .98, 0.),
}

FRONT = -.411
HINGE = -.351


def prism(m, outline, y, depth, finish):
    """Thin closed cutout on an XZ face."""
    n = len(outline)
    verts = [(x, d, z) for d in (y, y-depth) for x, z in outline]
    faces = [(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]
    faces.extend((tuple(range(n)), tuple(range(n, 2*n))))
    m._surface(finish, verts, faces, smooth=False)


def intrusion(m):
    """The partition folds across the steel rather than breaking like masonry."""
    # Each section sweeps from inside the wall to a rounded paper-covered lip.
    # Only the inside edge drifts. The latch and the moving door stay clear.
    def return_wall(rows, material, trim=0.):
        points, faces = [], []
        outer = .715 + trim
        for i, (z, edge, depth) in enumerate(rows):
            depth += trim
            ring = [(outer, .012), (outer, -depth+.023),
                    (outer-.006, -depth+.007), (outer-.023, -depth),
                    (edge+.026, -depth), (edge+.009, -depth+.006),
                    (edge, -depth+.024), (edge, .012)]
            points.extend((x, y, z) for x, y in ring)
            if i:
                for j in range(8):
                    a, b = (i-1)*8+j, (i-1)*8+(j+1)%8
                    faces.append((a, b, b+8, a+8))
        faces.extend((tuple(reversed(range(8))), tuple(range(len(points)-8, len(points)))))
        m._surface(material, points, faces, smooth=False)

    return_wall([(0, .098, .474), (.11, .098, .474), (.30, .117, .472),
                 (.52, .155, .467), (.86, .179, .464), (1.24, .177, .465),
                 (1.47, .159, .467), (1.62, .132, .469), (1.74, .084, .47),
                 (1.82, .021, .472), (1.88, -.066, .473), (1.91, -.175, .474),
                 (1.92, -.368, .474), (1.94, -.411, .474), (1.98, -.433, .474),
                 (2.05, -.439, .474), (2.78, -.439, .474)], "wallpaper")
    return_wall([(.001, .084, .474), (.108, .084, .474)], "skirting", .015)
    # Shallow jamb behind the free edge: the open leaf turns into the locker.
    m.box((-.428, -.196, .968), (.071, .414, 1.936), "wallpaper", .005)
    m.box((-.437, -.204, .054), (.084, .428, .108), "skirting", .002)


def blade(m, x, z, index, damaged):
    """Drawn louver with flared ends, a shadowed throat and a crushed lip."""
    m.box((x, FRONT-.0005, z-.004), (.227, .002, .016), "ov_well", .0009)
    points, faces = [], []
    for i, (u, scale) in enumerate(((-.12, .16), (-.113, .75), (-.098, 1),
                                     (.033, 1), (.061, 1), (.101, 1), (.115, .69), (.12, .16))):
        dent = .009 if damaged and i == 4 else 0
        for d, h in ((-.001, .014), (.008, .012), (.017, .003), (.018, -.003),
                     (.014, -.002), (.012, .002), (-.001, .009)):
            points.append((x+u, FRONT-d*scale+dent*max(d, 0)/.021, z+h+dent*.49))
        if i:
            for j in range(7):
                p, q = (i-1)*7+j, (i-1)*7+(j+1) % 7
                faces.append((p, q, q+7, p+7))
    faces.extend((tuple(range(7)), tuple(range(49, 56))))
    m._surface("ov_enamel", points, faces, smooth=False)
    if index % 3 != 1:
        u = x - (.064 if index % 2 else .022)
        m.rod((u-.033, FRONT-.0174, z-.001), (u+.016, FRONT-.0174, z-.001),
              .0013, "rust" if damaged else "ov_scuff", r2=.0005, n=6)


def escutcheon(m, x):
    # The user sees the inside handle through the missing lock cup. Its two
    # bolts come through the door towards the viewer, not the handle itself.
    for s in (-1, 1):
        m.box((x+.049*s, FRONT-.003, .987), (.01, .012, .266), "gunmetal", .002)
        m.box((x, FRONT-.003, .987+s*.125), (.097, .012, .019), "gunmetal", .002)
        for u in (-.036, .036):
            z = .987+s*.125
            m.rod((x+u, FRONT-.007, z), (x+u, FRONT-.013, z), .005, "steel", n=8)
        z = .987+s*.119
        m.rod((x, FRONT-.006, z), (x, FRONT-.014, z), .013, "brass", n=16)
        m.box((x, FRONT-.014, z), (.017, .002, .002), "black", rot=(0, -27*s, 0))
    m.tube([(x, FRONT+.007, .868), (x, -.363, .868), (x, -.349, .879),
            (x, -.346, .901), (x, -.346, 1.072), (x, -.349, 1.095),
            (x, -.363, 1.106), (x, FRONT+.007, 1.106)], .011, "brass", n=16)
    for z in (.907, .916, 1.064, 1.073):
        m.rod((x, -.346, z), (x, -.346, z+.004), .014, "steel", n=14)
    m.rod((x, -.346, .92), (x, -.346, 1.064), .0135, "brass", n=16)
    m.rod((x, FRONT, .795), (x, FRONT-.009, .795), .022, "steel", n=18)
    m.rod((x, FRONT-.008, .795), (x, FRONT-.011, .795), .015, "brass", n=18)
    m.box((x, FRONT-.012, .795), (.004, .003, .021), "ov_well", rot=(0, 16, 0))


def leaf(m, x, active):
    center = x+.17
    if active:
        rings = []
        for y in (FRONT, FRONT+.015):
            for left, right, low, high in ((x, x+.34, .137, 1.827),
                                            (x+.221, x+.309, .872, 1.102)):
                rings.extend(((left, y, low), (right, y, low), (right, y, high), (left, y, high)))
        faces = []
        for a, b in ((0, 4), (4, 12), (12, 8), (8, 0)):
            for i in range(4):
                j = (i+1) % 4
                faces.append((a+i, a+j, b+j, b+i))
        m._surface("ov_enamel", rings, faces, smooth=False)
        escutcheon(m, x+.265)
    else:
        m.box((center, FRONT+.008, .982), (.34, .016, 1.69), "ov_enamel", .003)
    for s in (-1, 1):
        m.box((center+s*.16, FRONT-.001, .982), (.009, .006, 1.676), "bntg", .002)
        m.box((center, FRONT-.002, .982+s*.833), (.31, .005, .009), "bntg", .002)
    for base, count in ((.208, 5), (1.546, 7)):
        for i in range(count):
            blade(m, center, base+i*.034, i, i == (2 if base < 1 else 5))
    # Riveted channel for a water-stained, mostly torn-away name card.
    z = 1.318
    m.box((center, -.414, z), (.211, .009, .071), "gunmetal", .004)
    m.box((center, -.419, z), (.179, .004, .049), "ov_core")
    if active:
        prism(m, [(x+.082, z-.023), (x+.204, z-.024), (x+.189, z-.017),
                  (x+.213, z-.01), (x+.186, z+.002), (x+.18, z+.023), (x+.082, z+.022)],
              -.42, .003, "khaki")
    else:
        prism(m, [(x+.146, z-.023), (x+.26, z-.023), (x+.26, z+.022),
                  (x+.24, z+.021), (x+.207, z-.009), (x+.192, z-.006)],
              -.42, .003, "khaki")
        m.box((x+.132, -.423, z+.003), (.058, .003, .008), "rust", rot=(0, 7, 0))
    for s in (-1, 1):
        m.box((center, -.423, z+.026*s), (.187, .009, .008), "steel", .002)
        m.rod((center+.097*s, -.414, z), (center+.097*s, -.424, z), .004, "steel", n=8)
    for u, v, length in ((.085, 1.527, .089), (.14, 1.298, .042), (.286, .761, .104),
                         (.074, .381, .028), (.025, .771, .118), (.112, .193, .045)):
        prism(m, [(x+u, v), (x+u+.009, v+.002), (x+u+.004, v-length*.36),
                  (x+u+.002, v-length)], FRONT+.001, .002, "rust")
    rng = Random(241 if active else 438)
    for i in range(17):
        u = .058+rng.uniform(-.009, .012)
        v = .208+i%5*.034-.009 if i < 11 else 1.546+(i-11)*.034-.011
        if not active:
            u = .34-u
        h = rng.uniform(.007, .027)
        prism(m, [(x+u-.004, v), (x+u+.005, v+.004), (x+u+.002, v-h*.28),
                  (x+u-.001, v-h)], FRONT+.001, .0023, rng.choice(("rust", "ov_scuff")))
    for _ in range(40):
        u = rng.uniform(.015, .318)
        v = rng.uniform(.146, .187) if u > .05 else rng.uniform(.153, 1.819)
        r = rng.uniform(.002, .011)
        prism(m, [(x+u-r, v), (x+u, v-r*.25), (x+u+r, v+r*.48), (x+u+.002, v+r*.69)],
              FRONT+.001, .0025, rng.choice(("rust", "ov_scuff", "gunmetal")))


def locker(m, opened):
    m.box((0, -.187, .048), (.745, .347, .096), "gunmetal", .007)
    m.box((0, -.211, .106), (.79, .394, .037), "bntg", .004)
    m.box((0, -.203, 1.862), (.801, .406, .058), "bntg", .005)
    m.box((0, -.213, 1.897), (.814, .416, .02), "ov_enamel", .004)
    m.box((0, -.018, .979), (.78, .034, 1.74), "ov_well", .004)
    for x in (-.376, .004, .376):
        m.box((x, -.208, .978), (.024, .393, 1.729), "bntg", .004)
        m.box((x, -.401, .978), (.026, .02, 1.728), "gunmetal", .003)
        m.box((x, -.413, .978), (.013, .01, 1.725), "ov_scuff", .002)
    for z in (.131, 1.823):
        m.box((-.392, -.208, z), (.017, .358, .021), "ov_enamel", .003)
    for x in (-.32, -.262, -.204, -.146, -.088, -.03, .028):
        m.box((x, -.361, .049), (.042, .004, .017), "ov_well")
        m.box((x, -.365, .057), (.046, .011, .004), "steel", rot=(22, 0, 0))
    for z in (.237, .925, 1.711):
        m.box((HINGE-.013, FRONT, z), (.027, .017, .101), "gunmetal", .003)
        m.rod((HINGE, FRONT, z-.058), (HINGE, FRONT, z+.058), .006, "rust", n=10)
        for i in (-1, 0, 1):
            h = z+.036*i
            m.rod((HINGE, FRONT, h-.016), (HINGE, FRONT, h+.016),
                  .01, "steel" if i else "gunmetal", n=12)
    # Short shelves and an empty rubber-lined cradle behind the sprung leaf.
    for z in (.361, 1.544):
        m.box((-.104, -.155, z), (.2, .266, .014), "bntg", .003)
        m.box((-.104, -.287, z-.01), (.202, .016, .026), "ov_scuff", .003)
        for x in (-.184, -.027):
            m.rod((x, -.29, z-.009), (x, -.298, z-.009), .004, "steel", n=8)
    for x in (-.181, -.052):
        m.box((x, -.043, .951), (.022, .024, 1.084), "gunmetal", .003)
        for i in range(13):
            m.box((x, -.056, .49+i*.075), (.009, .003, .02), "ov_well")
        for z in (.53, 1.308):
            m.tube([(x, -.052, z+.04), (x, -.083, z-.013), (x, -.159, z-.013),
                    (x, -.176, z+.012), (x, -.176, z+.041)], .006, "ov_scuff", n=9)
            m.rod((x, -.176, z+.01), (x, -.176, z+.046), .009, "black", n=10)
    leaf(m, .021, False)
    start = len(m.bm.verts)
    leaf(m, HINGE, True)
    if opened:
        a = radians(74)
        m.bm.verts.ensure_lookup_table()
        for i in range(start, len(m.bm.verts)):
            v = m.bm.verts[i].co
            x, y = v.x-HINGE, v.y-FRONT
            v.x, v.y = HINGE+x*cos(a)-y*sin(a), FRONT+x*sin(a)+y*cos(a)


def build(m, opened=False):
    intrusion(m)
    locker(m, opened)


if __name__ == "__main__":
    from expedition_mesh import Model, bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name in ("SM_LD_Overlap", "SM_LD_OverlapOpen"):
        model = Model()
        build(model, name.endswith("Open"))
        bounds = [(min(v.co[k] for v in model.bm.verts), max(v.co[k] for v in model.bm.verts))
                  for k in range(3)]
        print(name, "UE bounds (m)", [(round(lo, 5), round(hi, 5)) for lo, hi in bounds])
        model.export(name)

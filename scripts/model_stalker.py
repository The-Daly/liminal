"""Original Flicker silhouette, aligned with the existing invisible hit zones."""

from math import cos, pi, sin
from random import Random


def _mantle(m, side, rear, rng):
    """Pleated hide with a solid return edge and a ragged, split lower hem."""
    direction = 1 if rear else -1
    for strip in range(5):
        start = .022 + strip*.070
        width = .105 - .006*strip
        length = (.26, .39, .33, .46, .28)[strip] + rng.uniform(-.06, .06)
        if rear:
            length += .13
        tips = [rng.uniform(.46, .84) for _ in range(9)]
        tips[rng.randrange(2, 7)] = 1.
        tips[rng.choice((1, 4, 7))] = .30
        sweep = rng.uniform(-.021, .027)
        points, faces = [], []
        rows = (0, .16, .36, .59, .80, 1.)
        cols = len(tips)
        for i, t in enumerate(rows):
            for j, tip in enumerate(tips):
                u = j/(cols-1)
                lateral = start + width*u
                drop = length*(t*.24 + t**2*(tip-.24))
                fold = .010*sin(3*pi*u + 4*t + strip) + .004*cos(7*pi*u - t)
                y = lateral + sweep*t + .010*sin(6*t+strip)*t
                z = 2.105 - .115*(lateral/.40)**1.4 - drop
                if rear:
                    x = .057 + .136*sin(1.75*t) + .045*t - .066*(lateral/.4)**2
                else:
                    x = -.177 + .149*lateral - .053*sin(pi*t) + .119*t
                points.append((x + direction*fold, side*y, z))
                if i and j:
                    k = i*cols+j
                    faces.append((k-cols-1, k-cols, k, k-1))

        # Close the back of each fold rather than relying on two-sided materials.
        n = len(points)
        points += [(x-direction*.004, y, z) for x, y, z in points]
        faces += [tuple(n+k for k in reversed(f)) for f in faces]
        rim = (list(range(cols)) + list(range(2*cols-1, n, cols)) +
               list(range(n-2, n-cols-1, -1)) + list(range(n-2*cols, 0, -cols)))
        for a, b in zip(rim, rim[1:]+rim[:1]):
            faces.append((a, a+n, b+n, b))
        m._surface("shroud", points, faces)

        # Loose warp threads follow the actual creases down to individual tears.
        for j in (1, 4, 7):
            line = points[j:n:cols]
            x, y, z = line[-1]
            line.extend([(x-.011, y+.009*side, z-.041),
                         (x-.015, y-.008*side, z-rng.uniform(.075, .175))])
            m.tube(line, rng.uniform(.0017, .0033), "strand", n=6)


def _sinews(m, start, end, r0, r1, side, rng, count):
    # Wind from one joint into the next. Vary the pitch and sink both ends.
    for i in range(count):
        angle = 2*pi*i/count + rng.uniform(-.17, .17)
        turn = rng.uniform(.54, 1.26)*side
        path = []
        for j in range(10):
            t = j/9
            a = angle + turn*t + .045*sin(11*t+i)
            r = (r0 + (r1-r0)*t)*(.83 + .21*sin(pi*t)**.45)
            x, y, z = (p + (q-p)*t for p, q in zip(start, end))
            path.append((x+r*cos(a), y+r*sin(a), z))
        material = "tendon" if i % 4 == 0 else "strand"
        m.tube(path, .006 if i % 4 == 0 else rng.uniform(.002, .004), material, n=7)


def _cowl(m, side, rng):
    # Scalloped brow and a blind fan of creases. Nothing crosses the mint slit.
    m.tube([(-.451, side*.012, 2.345), (-.447, side*.054, 2.342),
            (-.426, side*.104, 2.330), (-.385, side*.123, 2.304),
            (-.339, side*.136, 2.257), (-.308, side*.119, 2.217)],
           .012, "shell", n=12)
    m.tube([(-.431, side*.008, 2.253), (-.430, side*.071, 2.260),
            (-.401, side*.099, 2.273), (-.343, side*.134, 2.264)],
           .007, "tendon", n=10)
    for i in range(8):
        a = (i+.35)*.222 + rng.uniform(-.07, .07)
        # Follow the cross sections of the original head, crown to temple.
        path = []
        for x, z, rx, ry in ((-.256, 2.446, .080, .083),
                             (-.264, 2.427, .134, .114),
                             (-.270, 2.401, .157, .137),
                             (-.278, 2.375, .164, .141),
                             (-.288, 2.349, .169, .140),
                             (-.310, 2.328, .145, .129)):
            path.append((x-rx*cos(a), side*ry*sin(a), z))
            a += .032 + side*.027
        if i % 3 == 1:
            path = path[:-1]
        m.tube(path, .008 if i % 3 == 0 else .003, "shell" if i % 3 == 0 else "strand", n=8)
    # Unequal whiskers are almost lost against the dangling veil.
    for i in range(10):
        y = .012+i*.009
        dz = rng.uniform(.07, .25)
        m.tube([(-.404+i*.006, side*y, 2.241),
                (-.428+i*.008, side*(y+.009), 2.194),
                (-.420+i*.009, side*(y+.017), 2.152),
                (-.411+i*.010, side*(y+.011), 2.128-dz*.37),
                (-.374+i*.009, side*(y+.021), 2.121-dz)],
               rng.uniform(.0016, .0035), "strand", n=6)


def _detail(m, side, knee, ankle, shoulder, elbow, wrist):
    rng = Random(4917 + side)
    _mantle(m, side, False, rng)
    _mantle(m, side, True, rng)
    _cowl(m, side, rng)
    _sinews(m, shoulder, elbow, .098, .049, side, rng, 12)
    _sinews(m, elbow, wrist, .069, .042, -side, rng, 11)
    _sinews(m, (.03, side*.148, 1.14), knee, .071, .071, -side, rng, 8)
    _sinews(m, knee, ankle, .065, .032, side, rng, 9)

    # Taut cords fan out from the lowest ridge, then unravel over the hips.
    for i in range(9):
        t = i/9
        x = -.109+.061*t*t
        y = side*(.019+.150*t)
        end = rng.uniform(.88, 1.135)
        m.tube([(.012, side*(.031+.045*t), 1.555),
                (-.029, side*(.020+.066*t), 1.441),
                (-.071+.023*t*t, side*(.015+.116*t), 1.331),
                (x, y, 1.239), (x+.024, y+side*.010, 1.186),
                (x+.048, y+side*.021, end+.033),
                (x+.051, y+side*.018, end)],
               rng.uniform(.002, .006), "strand" if i % 3 else "tendon", n=7)
    for i in range(6):
        a = .20+i*.34
        m.tube([(-.027, side*.254, 2.021),
                (-.014-.105*cos(a), side*.288, 1.984+.112*sin(a)),
                (-.014-.107*cos(a), side*.348, 1.984+.122*sin(a)),
                (-.014-.084*cos(a), side*.412, 1.984+.096*sin(a)),
                (-.005-.043*cos(a), side*.451, 1.982+.045*sin(a)),
                (0, side*.427, 1.923)], .006, "shell", n=7)

    # Delaminated joint shells, with a line of tiny sealed impressions.
    for (x, y, z), radius in ((knee, .074), (elbow, .063), (wrist, .073)):
        m.loft([(x-radius*k, y+side*dy, z+dz, depth, width) for k, dy, dz, depth, width in (
            (.62, -.009, -.070, .011, .014), (.86, -.004, -.037, .018, .035),
            (.94,  .000, -.009, .019, .041), (.89,  .004,  .024, .018, .037),
            (.63,  .006,  .064, .013, .022), (.49,  .008,  .080, .007, .009))],
            "shell", n=14)
        for i in range(4):
            m.ell((x-radius*.94-.017, y+side*(i-1.5)*.009, z-.015+.005*i),
                  (.004, .003, .005), "black", n=8)

    # Narrow bridges at the ribs leave the long central negative spaces open.
    for i in range(5):
        x, y, z = -.095+i*.018, side*(.136-i*.008), 1.96-i*.067
        m.tube([(x, y, z), (x-.011, y+side*.008, z-.024),
                (x+.003, y+side*.013, z-.050), (x+.018, y-side*.008, z-.067)],
               .005, "tendon", n=7)
    # A few strands have snagged between the original hooked digits.
    x, y, z = wrist
    for i in range(3):
        a = y+(i-1.5)*.026
        m.tube([(x-.06, a, .395), (x-.095, a+.011, .369),
                (x-.129, a+.014, .344-rng.uniform(.008, .034)),
                (x-.159, a+.026, .368)], .002, "strand", n=6)


def build(m):
    m.loft([(0,0,1.15,.064,.103),(.02,0,1.24,.122,.205),
            (.07,0,1.44,.095,.123),(.12,0,1.66,.103,.129),
            (.07,0,1.86,.153,.238),(0,0,1.99,.181,.341),
            (-.043,0,2.09,.13,.242),(-.12,0,2.17,.109,.145)],"black")
    m.loft([(-.336,0,2.09,.069,.045),(-.325,0,2.17,.112,.095),
            (-.296,0,2.28,.174,.139),(-.26,0,2.4,.152,.131),
            (-.256,0,2.45,.098,.09),(-.25,0,2.47,.051,.046)], "rubber")
    limbs = []
    for s in (-1,1):
        knee = (.016+s*.09,s*.158,.67)
        ankle = (.064+s*.10,s*.177,.115)
        m.tube([(.022,s*.135,1.30),(.03,s*.148,1.14),knee],.071,"black")
        m.rod(knee,ankle,.065,"black",r2=.032)
        m.ell(knee,(.074,.07,.095),"rubber")
        m.ell((ankle[0]-.092,ankle[1],.074),(.195,.072,.072),"black")
        shoulder = (-.014,s*.34,1.984)
        elbow = (.082+s*.067,s*.428,1.165)
        wrist = (-.165+s*.054,s*.393,.475)
        limbs.append((s, knee, ankle, shoulder, elbow, wrist))
        m.ell(shoulder,(.102,.114,.118),"black")
        m.rod(shoulder,elbow,.098,"black",r2=.049)
        m.ell(elbow,(.063,.062,.097),"rubber")
        m.rod(elbow,wrist,.069,"black",r2=.042)
        m.ell(wrist,(.073,.052,.084),"black")
        for i in range(4):
            x,y,z = wrist
            y += (i-1.5)*.026
            m.tube([(x,y,z),(x-.06,y,.395),(x-.159,y,.368),
                    (x-.205+.009*i,y,.406),(x-.224+.009*i,y,.444+.012*i)],.012,"khaki")
        for i in range(7):
            m.tube([(-.094+i*.019,0,1.932-i*.064),
                    (-.095+i*.018,s*(.136-i*.008),1.96-i*.067),
                    (.05,s*(.222-i*.014),1.977-i*.07),
                    (.19,s*.07,1.936-i*.069)],.019,"rubber")
        for i in range(4):
            m.tube([(-.27,s*.125,2.3),(-.29+i*.019,s*.136,2.14),
                    (-.23+i*.035,s*.164,1.986),(-.164+i*.032,s*.201,1.869)],.011,"black")
    m.ell((-.454,0,2.286),(.021,.108,.015),"mint")
    m.ell((-.434,0,2.323),(.032,.133,.024),"black")
    for limb in limbs:
        _detail(m, *limb)


if __name__ == "__main__":
    from expedition_mesh import Model, bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    flicker = Model()
    build(flicker)
    flicker.export("SM_LD_Flicker")

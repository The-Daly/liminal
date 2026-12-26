"""Freestanding cinema rows, in metres relative to the dressing anchor (7, 7)."""

from math import cos, exp, sin
from random import Random

from expedition_mesh import Model, bpy


# Local copy of _seats' layout so the asset can be rebuilt after the boxes retire.
ROWS = (5.4, 7., 8.6)
MISSING = (1, 3)
CHANNELS = (-.6, -.2, .2, .6)
BACK_RIPS = {0: (-.4, 7), 3: (0., 4), 6: (.4, 8), 9: (-.4, 3),
             12: (.4, 6), 14: (0., 8)}
PAN_RIPS = {1: (0., 4), 4: (-.4, 3), 7: (.4, 4), 10: (0., 6), 13: (-.4, 4)}


def _cushion(m, x, y, number, back):
    """A rolled velvet face, returned around a rigid upholstered shell."""
    rng = Random(2*number + int(back))
    rip = (BACK_RIPS if back else PAN_RIPS).get(number)
    sag = rng.uniform(.006, .025)
    us = [-1., -.96, -.87, -.76, -.4, 0., .4, .76, .87, .96, 1.]
    if back:
        us.extend(c + du for c in CHANNELS for du in (-.044, 0., .044))
    else:
        us.extend((-.61, -.21, .21, .61))
    us.sort()
    vs = (-1., -.96, -.87, -.75, -.63, -.51, -.39, -.27, -.15, -.03,
          .09, .21, .33, .45, .57, .69, .81, .91, .97, 1.)

    def point(u, v, depth):
        # Depth is measured outwards: towards -Y on the back, +Z on the pan.
        side = .34*u*(1. - .14*abs(v)**9)
        if back:
            z = .88 + .36*v - .046*u*u*(1+v)*.5 + .018*abs(u)**6*(1-v)*.5
            return x+side, y+.26+.009*v-depth, z
        return x+side, y+.34*v*(1. - .14*abs(u)**9), .44+depth

    def pile(u, v):
        roll = (1-u**12)*(1-v**12)
        if back:
            # Five vertical flutes cinched into four recessed covered buttons.
            groove = min(abs(u-c) for c in CHANNELS)
            tuck = exp(-(groove/.048)**2)
            button = exp(-((v-.21)/.115)**2 - (groove/.085)**2)
            depth = .066 + .014*u*u - .018*tuck - .015*button
            depth += .004*cos(5*u*3.14159) - sag*.3*(1-v*v)
        else:
            depth = .078 - sag*(1-u*u)*(1-v*v) - .006*v
        return .01 + roll*depth

    pts, faces, materials = [], [], []
    welt = {}
    frays = []
    velvet = "rust" if number in (2, 11) and not back else "red"
    width = len(us) + (4 if rip else 0)
    for j, v in enumerate(vs):
        section = [(u, 0.) for u in us]
        torn = False
        if rip:
            at, first = rip
            k = us.index(at)
            t = j-first
            torn = 0 <= t <= 5
            # Keep the same vertex count through the split and its intact ends.
            span = (.006, .034, .048, .031, .043, .006)[t] if torn else .014
            mid = at + (.021*(t-2.5) + rng.uniform(-.026, .026) if torn else 0.)
            lift = rng.uniform(.005, .014) if torn else 0.
            section[k:k+1] = [(mid-span-.023, 0.), (mid-span, lift),
                              (mid, -lift*.85), (mid+span, lift*.45),
                              (mid+span+.023, 0.)]
            if torn and 0 < t < 5:
                frays.append((mid, span, v, lift))
        for i, (u, lift) in enumerate(section):
            pts.append(point(u, v, pile(u, v)+lift))
            if i in (0, width-1) or j in (0, len(vs)-1):
                # Seat the cord just inside the edge of the rolled face.
                a, b = .984*u, .984*v
                welt[len(pts)-1] = point(a, b, pile(a, b)-.0015)
            if not i or not j:
                continue
            p = len(pts)-1
            faces.append((p-width-1, p-width, p, p-1))
            color = velvet
            if torn and t and i in (k+2, k+3):
                color = "khaki" if i == k+2 or t == 3 else "leather"
            elif torn and i in (k+1, k+4):
                color = "rust"
            elif max(abs(v), abs(u)) >= .87 and rng.random() < .16:
                color = "rust"
            materials.append(color)

    end = width*(len(vs)-1)
    rim = (list(range(width-1)) + list(range(width-1, end, width)) +
           list(range(end+width-1, end, -1)) + list(range(end, 0, -width)))
    # Turn the edge underneath, then close with a flat leather back panel.
    outline = [pts[i] for i in rim]
    cord = [welt[i] for i in rim[::2]]
    shell = -.064 if back else -.071
    for scale, depth, finish in ((1., -.035, "rust"), (.93, shell, "leather")):
        start = len(pts)
        for i, (px, py, pz) in enumerate(outline):
            if back:
                pts.append((x+(px-x)*scale, y+.26+.014*(pz-.88)*scale-depth,
                            .88+(pz-.88)*scale))
            else:
                pts.append((x+(px-x)*scale, y+(py-y)*scale, .44+depth))
            a = (i+1) % len(rim)
            faces.append((rim[a], rim[i], start+i, start+a))
            materials.append(finish)
        rim = list(range(start, len(pts)))
    center = len(pts)
    pts.append(point(0., 0., shell))
    for i, p in enumerate(rim):
        faces.append((p, rim[i-1], center))
        materials.append("leather")
    start = len(m.bm.faces)
    m._surface(velvet, pts, faces)
    m.bm.faces.ensure_lookup_table()
    for i, color in enumerate(materials, start):
        m.bm.faces[i].material_index = m.slots.setdefault(color, len(m.slots))

    # Rolled welt, loose threads spanning the rip, and tufts of exposed batting.
    m.tube(cord+[cord[0]], .005, "leather", n=5)
    for mid, span, v, lift in frays:
        depth = pile(mid, v)
        m.ell(point(mid, v, depth-.003), (.34*span, .009, .021) if back
              else (.34*span, .021, .009), "khaki", n=7)
        if rng.random() < .8:
            m.tube([point(mid-span, v, depth+lift*.9),
                    point(mid, v+.018, depth+.016),
                    point(mid+span, v, depth+lift*.35)], .0016, "khaki", n=4)
    if back:
        for u in CHANNELS:
            m.ell(point(u, .21, pile(u, .21)+.005), (.012, .008, .012),
                  "leather", n=8)


def _chair(m, x, y, number):
    _cushion(m, x, y, number, False)
    _cushion(m, x, y, number, True)
    # A pressed rear border and small stepped fan on the aisle-facing shell.
    def rear(dx, z):
        return x+dx, y+.325+.014*(z-.88), z

    m.tube([rear(dx, z) for dx, z in
            ((-.267, .614), (-.267, 1.093), (-.253, 1.128), (-.216, 1.15),
             (0., 1.181), (.216, 1.15), (.253, 1.128), (.267, 1.093), (.267, .614))],
           .008, "rust", n=6)
    for i in range(-2, 3):
        m.rod(rear(.009*i, 1.016), rear(.029*i, 1.114-.017*abs(i)),
              .003, "brass", r2=.006, n=6)
    m.ell(rear(0., 1.015), (.029, .008, .014), "brass", n=8)
    for s in (-1, 1):
        sx = x+s*.294
        m.tube([(sx, y-.22, .37), (sx, y+.119, .37), (sx, y+.217, .415),
                (sx, y+.265, .515), (sx, y+.272, .73)], .021, "gunmetal", n=8)


def _standard(m, x, y, end):
    """Shared cast-iron arm frame with splayed feet and a polished wooden cap."""
    m.loft([(x, y, z, rx, ry) for z, rx, ry in
            ((0., .05, .20), (.022, .05, .20), (.039, .042, .142),
             (.095, .029, .091), (.285, .025, .054), (.42, .038, .102),
             (.56, .033, .081), (.644, .035, .143), (.663, .04, .168))],
           "gunmetal", n=12)
    for s in (-1, 1):
        m.rod((x, y+s*.162, .02), (x, y+s*.162, .038), .014, "rust", n=6)
    m.rod((x-.045, y, .439), (x+.045, y, .439), .068, "leather", n=14)
    for s in (-1, 1):
        m.rod((x+s*.044, y, .439), (x+s*.048, y, .439), .039, "brass", n=12)
    m.loft([(x, y, z, rx, ry) for z, rx, ry in
            ((.65, .039, .168), (.667, .05, .20), (.701, .05, .20),
             (.716, .042, .18), (.72, .024, .139))], "leather", n=16)
    m.loft([(x, y, .664, .05, .199), (x, y, .674, .05, .20)], "brass", n=16)
    if end:
        # Sunburst relief on the visible aisle ends.
        sx = x+end*.033
        for i in range(-2, 3):
            m.rod((sx, y+.008*i, .505), (sx, y+.043*i, .646),
                  .004, "brass", r2=.008, n=6)
        m.rod((sx, y, .439), (x+end*.05, y, .439), .017, "gunmetal", n=8)


def build(m):
    for row, world_y in enumerate(ROWS):
        y = world_y-7
        m.box((0., y, .298), (4., .14, .124), "gunmetal", .012)
        m.box((0., y-.07, .30), (4., .009, .019), "rust")
        for i in range(6):
            x = 5+.8*i-7
            _standard(m, x, y, -1 if i == 0 else 1 if i == 5 else 0)
        for i in range(5):
            x = 5.4+.8*i-7
            if (row, i) != MISSING:
                _chair(m, x, y, row*5+i)
                continue
            # The rail survives the missing chair, down to the sheared stubs.
            for s in (-1, 1):
                sx = x+s*.294
                m.box((sx, y, .363), (.074, .136, .019), "rust", .004)
                for dy in (-.045, .045):
                    m.rod((sx, y+dy, .37), (sx, y+dy, .387), .011, "gunmetal", n=6)
                m.rod((sx, y, .364), (sx-.018, y+s*.034, .418+.024*s),
                      .019, "rust", r2=.011, n=8)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cinema = Model()
    build(cinema)
    cinema.export("SM_LD_Cinema")

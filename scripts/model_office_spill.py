"""Level 0 partition spill. Run py -3.13 -B scripts/model_office_spill.py.

All three pivots are on the floor at the wallpaper, room on the -Y side.
Place Spill and exactly one contents mesh; hide only the latter on claim.
"""
from math import copysign, cos, exp, pi, sin, tau
from random import Random


# Linear R, G, B, roughness, metallic. Importable without Blender for binding.
FINISHES = {
    "spill_denim": (.069, .154, .210, .89, 0.),
    "spill_selvedge": (.157, .259, .292, .90, 0.),
    "spill_enamel": (.235, .322, .287, .39, .34),
    "spill_teal": (.031, .137, .142, .54, .04),
    "spill_paper": (.659, .560, .352, .80, 0.),
}


def v(x, y, z):
    from mathutils import Vector
    return Vector((x, y, z))


def smooth(points, passes=2):
    for _ in range(passes):
        points = [points[0], *(a.lerp(b, t) for a, b in zip(points, points[1:])
                               for t in (.25, .75)), points[-1]]
    return points


def skin(m, rows, mat, inside=None):
    """Join closed, non-circular sections, including the folded rim of the bag."""
    n = len(rows[0])
    verts = [p for row in rows for p in row]
    faces = [tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))]
    for k in range(0, len(verts)-n, n):
        for j in range(n):
            a, b = k+j, k+(j+1) % n
            faces.append((a, b, b+n, a+n))
    start = len(m.bm.faces)
    m._surface(mat, verts, faces)
    if inside is not None:
        slot = m.slots.setdefault("sole", len(m.slots))
        m.bm.faces.ensure_lookup_table()
        m.bm.faces[start+1].material_index = slot
        for index in range(start+2+inside*n, len(m.bm.faces)):
            m.bm.faces[index].material_index = slot


def stitches(m, points, mat="khaki", pitch=.011):
    left = .002
    for a, b in zip(points, points[1:]):
        length = (b-a).length
        while left < length:
            p = a.lerp(b, left/length)
            m.rod(p, p+(b-a).normalized()*pitch*.52, .00062, mat, n=5)
            left += pitch
        left -= length


def cloth(m, surface, mat, depth, nx=32, ny=14):
    rows = []
    for i in range(ny+1):
        front = [surface(2*j/nx-1, i/ny) for j in range(nx+1)]
        rows.append(front + [p+v(0, depth, 0) for p in reversed(front)])
    skin(m, rows, mat)


def web(m, path, width, side=None, mat="spill_denim", edge="spill_selvedge",
        slide=False, fray=False):
    """Rolled edges, transverse weave and a line of abraded yarn on each side."""
    path = smooth(path)
    rows, seams = [], [[], []]
    for i, p in enumerate(path):
        tangent = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized()
        if side is None:
            across = v(tangent.y, -tangent.x, 0).normalized()
        else:
            axis = side(i/(len(path)-1)) if callable(side) else side
            across = (axis-tangent*axis.dot(tangent)).normalized()
        normal = across.cross(tangent)
        across *= width*.5
        rows.append([p+across*x+normal*z for x, z in (
            (-1., 0.), (-.96, .0018), (0., .0023), (.96, .0018), (1., 0.),
            (.96, -.0018), (0., -.0023), (-.96, -.0018))])
        for j, sign in enumerate((-1, 1)):
            seams[j].append(p+sign*across*.91)
        if slide and i == len(path)//5:
            # The slide follows the tilt of the folded strap, not a world plane.
            u, w = across.normalized()*(width/2+.004), tangent*.016
            for sign in (-1, 1):
                m.rod(p+u*sign-w, p+u*sign+w, .004, "gunmetal")
                m.rod(p-u+w*sign, p+u+w*sign, .004, "gunmetal")
            m.rod(p-u+normal*.004, p+u+normal*.004, .0036, "steel")
    skin(m, rows, mat)
    for seam in seams:
        m.tube(seam, .002, edge, n=6)
    for i in range(2, len(rows)-1, 3):
        m.rod(rows[i][1], rows[i][3], .00077, edge, n=5)
    if fray:
        rng = Random(47)
        for i in range(16):
            p = path[-1]+across*(i/8-.94)
            tip = p+tangent*rng.uniform(.006, .019)+across*rng.uniform(-.17, .17)
            m.tube([p, p.lerp(tip, .55)+v(0, 0, .002), tip],
                   .00072, edge if i%3 else mat, n=5)


def body(a, t):
    """A soft box crushed into the wall, with the right end emptied out."""
    x = copysign(abs(cos(a))**.62, cos(a))
    y = copysign(abs(sin(a))**.61, sin(a))
    pressure = sin(t*pi)**.6
    fold = (.010*sin(5*a+2*t) + .006*cos(9*a-4*t)
            + .008*sin(24*t+4*x+sin(6*a)) + .004*sin(36*t-8*x))
    pinch = .024*exp(-((t-.27-.12*x)/.068)**2)
    rx = .300 + .029*pressure + .012*cos(a*4+t*3)*t - .023*t
    ry = .166 + .035*pressure - .067*t*t
    rim = .292-.102*x+.032*y+.020*sin(5*a+.5)+.012*cos(9*a)
    return v(-.087+rx*x-.040*t+x*fold*pressure,
             -.142+y*(ry+fold*pressure-pinch)+.014*t*cos(4*a)+.114*t*max(y, 0)*max(-x, 0),
             .005+t*rim+.009*sin(2*a+12*t)*pressure)


def shell(m):
    n = 96
    angles = [tau*i/n for i in range(n)]
    rows = [[body(a, i/32) for a in angles] for i in range(33)]
    rows.insert(0, [v(-.09+(p.x+.09)*.91, -.14+(p.y+.14)*.91, 0) for p in rows[0]])
    # Turn the fabric into the mouth instead of capping the opening flat.
    rim = rows[-1]
    def lining_at(p, t):
        return v(p.x+(-.124-p.x)*t, p.y+(-.14-p.y)*t,
                 p.z+(.055-p.z)*min(1, t*1.6))

    lining = [[lining_at(p, t) for p in rim] for t in (.036, .11, .28, .43, .56, .68)]
    skin(m, rows+lining, "canvas", inside=len(rows)-1)

    # The viewer normally looks down into the bag. Sag the empty slip pocket
    # away from the back panel and put the binding on the exposed edge.
    def slip(u, t):
        p = lining_at(body(pi/2-.82*u, 1), .54-.335*t)
        rolled = (1-u**4)*t
        return p-v(0, .005+rolled*(.025+.008*cos(9*u)), rolled*.019)

    cloth(m, slip, "glove", .011, ny=8)
    m.tube([slip(i/24-1, 1) for i in range(49)], .004, "leather", n=7)
    stitches(m, [slip(i/24-1, .91) for i in range(49)], "canvas")
    for u in (-.92, .92):
        m.tube([slip(u, i/10) for i in range(11)], .0035, "sole", n=6)
    p = slip(-.28, 1)
    web(m, [p+v(0, .016, -.029), p+v(.003, .011, .018),
            p+v(.007, -.009, .024), p+v(.009, -.013, -.029)],
        .022, v(1, 0, 0), "trim", "canvas")
    for t, r, mat in ((.085, .008, "glove"), (.93, .006, "leather"), (1, .006, "sole")):
        edge = [body(a, t) for a in angles]
        m.tube(edge+[edge[0]], r, mat, n=8)
    for t in (.115, .89):
        stitches(m, [body(tau*j/160, t) for j in range(161)])
    for i in range(164):
        a = tau*i/164
        if 41 < i < 65 or i in (89, 90, 117, 135):
            continue
        p = body(a, 1)
        m.rod(p, p+v(-.009*cos(a), -.009*sin(a), .005), .0027, "gunmetal", n=6)
    for a in (2.90, 3.83, 5.55, 6.09):
        m.tube([body(a, j/32) for j in range(33)], .0045, "glove", n=7)
    p = body(4.78, 1)
    m.box(p, (.029, .018, .012), "gunmetal", .003)
    m.tube([p+v(x, y, z) for x, y, z in ((0, 0, .006), (.015, -.025, .004),
            (.032, -.036, -.025), (.022, -.04, -.029), (-.005, -.015, .004))], .0026, "steel")


def pocket(m, a0, a1, high, sag):
    def face(u, t):
        a = a0+(a1-a0)*(.5+u*.5)
        p = body(a, .115+(high-.115)*t)
        puff = (1-u**6)*sin(pi*t)**.35
        ridge = .008*sin(16*t+2*u)+.004*sin(29*t-5*u)
        return p+v(.008*u*puff, -.009-puff*(.053+ridge),
                   -.01*cos(u*pi/2)*t+sag*u*t)

    def flap(u, t):
        p = face(u, .57+.43*t)
        return p+v(0, -.016-.008*(1-t)*cos(4*u), .009*(abs(u)**4-t*.6))

    cloth(m, face, "trim", .029, ny=24)
    cloth(m, flap, "canvas", .018, ny=12)
    edge = [flap(i/20-1, 0) for i in range(41)]
    m.tube(edge, .004, "glove", n=8)
    stitches(m, [flap(i/20-1, .14) for i in range(41)])
    for u in (-.94, .94):
        m.tube([face(u, i/24) for i in range(25)], .003, "glove", n=6)
    def tape(u, t):
        at = face(u*.165, .055+.485*t) if t < 1 else flap(u*.165, t-1)
        return at-v(0, .006, 0)
    cloth(m, lambda u, t: tape(u, 2*t), "glove", .007, nx=6, ny=32)
    for u in (-.82,.82):
        stitches(m, [tape(u, i/16) for i in range(33)], "trim", .008)
    p = tape(0, 1)-v(0, .008, .004)
    m.box(p, (.049, .019, .036), "black", .006)
    m.box(p-v(0, .009, .002), (.030, .007, .021), "rubber", .003)
    for s in (-1, 1):
        m.box(p+v(.023*s, -.003, -.005), (.008, .015, .016), "gunmetal", .003)
        m.box(p+v(0, 0, .023*s), (.044, .012, .006), "rubber", .002)
        for dx in (-.019, .019):
            m.box(p+v(dx, 0, .019*s), (.006, .012, .013), "black", .002)


def spill(m):
    shell(m)
    pocket(m, 3.59, 4.55, .79, -.007)
    pocket(m, 4.69, 5.62, .74, .004)
    # The shoulder loop comes through the wallpaper, sags back into the bag.
    web(m, [v(*p) for p in [
        (-.497, .030, .307), (-.510, -.086, .296), (-.532, -.195, .216),
        (-.525, -.274, .157), (-.486, -.310, .141), (-.434, -.304, .156),
        (-.384, -.273, .189), (-.360, -.209, .217)]],
        .061, lambda t: v(1-t, -.25, .25+t*1.5), slide=True)
    p = v(-.39, -.287, .178)
    m.tube([p+v(.028*cos(a), 0, .034*sin(a)) for a in (tau*i/28 for i in range(29))],
           .0045, "steel")
    web(m, [v(-.362, -.268, .145), p, v(-.391, -.287, .228), v(-.342, -.245, .308)],
        .038, v(1, -.4, .1), "leather", "glove")
    # Creased tail on the carpet. Its return fold stops inside the scene.
    web(m, [v(*p) for p in [
        (-.297, -.295, .096), (-.322, -.389, .038), (-.34, -.427, .006),
        (-.319, -.481, .005), (-.259, -.555, .008), (-.201, -.545, .041),
        (-.163, -.542, .017), (-.133, -.584, .004), (-.078, -.611, .005),
        (-.034, -.59, .006), (-.035, -.535, .006), (-.090, -.491, .005)]],
        .045, fray=True)
    # A flattened, empty sling remains when the contents are taken.
    web(m, [v(*p) for p in [
        (.178, -.155, .104), (.238, -.163, .083), (.277, -.181, .027),
        (.293, -.20, .008), (.334, -.223, .004), (.416, -.206, .005),
        (.451, -.156, .015), (.497, -.145, .009), (.516, -.10, .005),
        (.51, -.055, .005), (.467, -.012, .017), (.405, .023, .056)]],
        .057, mat="glove", edge="trim", slide=True)
    # Soft collapsed grab loop above the left pocket.
    web(m, [body(3.88, .91), body(3.95, 1)+v(0, -.043, .048),
            body(4.30, 1)+v(0, -.069, .092), body(4.68, 1)+v(0, -.063, .061),
            body(4.86, .89)], .031, v(0, -1, 0), "glove", "leather")
    # Keep the impossible intersection shallow even on thin partitions.
    for vert in m.bm.verts:
        co = vert.co
        if co.y > 0:
            co.y = .018*(1-exp(-co.y/.018))
        co.z = max(co.z, 0)


def water(m):
    flask(m)
    rounds(m)


def flask(m):
    # Sideways enamel flask; raised tamper ring, crimped foot and paper sleeve.
    origin = v(.258, -.327, .046)
    along = v(.82, -.572, 0).normalized()
    across = v(-along.y, along.x, 0)
    up = v(0, 0, 1)

    def turn(mat, profile):
        m._sweep([(origin+along*z, across*r, up*r) for z, r in profile], 40, mat)

    turn("spill_enamel", [(0,.038), (.004,.045), (.009,.046), (.014,.043), (.018,.045),
                          (.028,.044), (.153,.044), (.159,.045), (.164,.044),
                          (.172,.04), (.181,.032), (.189,.022), (.20,.021)])
    turn("steel", [(.011,.0455), (.014,.0455)])
    turn("spill_paper", [(.035,.0446), (.149,.0446)])
    for start, height in ((.036,.017), (.057,.002), (.124,.002), (.13,.018)):
        turn("spill_teal", [(start,.045), (start+height,.045)])
    turn("spill_teal", [(.193,.023), (.20,.023), (.201,.025), (.227,.025), (.23,.022)])
    turn("white", [(.197,.0235), (.200,.024)])
    for i in range(36):
        a = tau*i/36
        p = origin+.0249*(across*cos(a)+up*sin(a))
        m.rod(p+.203*along, p+.225*along, .00115, "spill_teal", n=6)
    # Two almond-shaped leaves curve around the label, facing up and forward.
    for s, mat in ((-1, "leather"), (1, "spill_teal")):
        rings = []
        for i in range(13):
            t = i/12
            a = -.37+s*(.032+.38*t)
            normal = across*sin(a)+up*cos(a)
            p = origin+(.071+.04*t)*along+.0447*normal
            r = .0085*sin(pi*t)**.7+.00035
            rings.append((p, (across*cos(a)-up*sin(a))*r, normal*.0011))
        m._sweep(rings, 10, mat)


def rounds(m):
    # Shared by the original spilled bag and loose ammunition.
    for x, y, a in ((.125,-.468,.31), (.202,-.456,-.29), (.236,-.482,.15),
                    (.192,-.509,-.49), (.317,-.560,.65), (.26,-.534,-.28)):
        p, d = v(x,y,.006), v(cos(a), sin(a), 0)
        m.rod(p-.023*d, p+.009*d, .0056, "brass")
        m.rod(p-.025*d, p-.022*d, .006, "brass")
        m.rod(p-.0254*d, p-.025*d, .0028, "gunmetal")
        m.rod(p+.009*d, p+.014*d, .0056, "brass", .0039)
        m.rod(p+.014*d, p+.019*d, .0039, "brass")
        m.rod(p+.019*d, p+.032*d, .0038, "rust", .0008)


def light(m):
    # Use the actual field attachment and clamp, not a hand torch.
    from expedition_mesh import rotate
    from model_display_carbine import field_light
    field_light(m)
    rotation = rotate((65, 0, -41))
    for vertex in m.bm.verts:
        vertex.co = rotation @ ((vertex.co-v(213, -50, -18))*.001)
    floor = min(vertex.co.z for vertex in m.bm.verts)
    for vertex in m.bm.verts:
        vertex.co += v(.289, -.443, -floor)


if __name__ == "__main__":
    from expedition_mesh import Model, bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for suffix, author in (("", spill), ("Water", water), ("Light", light)):
        model = Model()
        author(model)
        bounds = [(round(min(c), 5), round(max(c), 5))
                  for c in zip(*(vertex.co for vertex in model.bm.verts))]
        print("UE bounds (m):", bounds)
        model.export("SM_LD_Spill"+suffix)

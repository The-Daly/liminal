"""Instanced service entrance. Metres; wall at X=0, corridor towards +X."""

from math import atan2, degrees, hypot

from expedition_mesh import Model, bpy


def _outline(x, y, z, w, h, cut):
    a, b = w/2, h/2
    return [(x, y+u, z+v) for u, v in (
        (-a+cut, -b), (a-cut, -b), (a, -b+cut), (a, b-cut),
        (a-cut, b), (-a+cut, b), (-a, b-cut), (-a, -b+cut))]


def _press(m, y, z, profile, color, *, hollow=False):
    """Fold a sheet through octagonal sections, optionally back to its inner lip."""
    points = [p for section in profile for p in _outline(section[0], y, z, *section[1:])]
    faces = []
    for i in range(len(profile) if hollow else len(profile)-1):
        a, b = 8*i, 8*((i+1) % len(profile))
        for j in range(8):
            k = (j+1) % 8
            faces.append((a+j, a+k, b+k, b+j))
    if not hollow:
        faces.extend((tuple(reversed(range(8))), tuple(range(len(points)-8, len(points)))))
    m._surface(color, points, faces, smooth=False)


def _plate(m, x0, x1, y, z, w, h, color, cut=.015, bevel=.004):
    _press(m, y, z, [(x0, w, h, cut), (x1-bevel, w, h, cut),
                     (x1, w-2*bevel, h-2*bevel, cut*.7)], color)


def _stud(m, x, y, z, radius=.009, color="gunmetal"):
    m.rod((x-.002, y, z), (x+.004, y, z), radius, color, r2=radius*.82, n=6)


def _frame(m):
    # A dark continuous reveal remains visible in the narrow gaps between leaves.
    m.box((.046, 0., 1.30), (.092, 1.68, 2.60), "black")
    for side in (-1, 1):
        y = side*.881
        _plate(m, 0., .21, y, 1.47, .138, 2.94, "gunmetal", .014, .01)
        m.box((.211, side*.837, 1.295), (.008, .012, 2.55), "steel")
        for z in (.138, 1.53, 2.475, 2.78):
            _stud(m, .21, side*.902, z, .013, "steel")
    _plate(m, .001, .202, 0., 2.758, 1.638, .364, "gunmetal", .023, .012)
    m.box((.204, 0., 2.603), (.008, 1.63, .014), "steel")
    m.box((.205, 0., 2.891), (.009, 1.56, .01), "black")
    m.box((.125, 0., .016), (.25, 1.63, .032), "steel")
    for x in (.185, .212, .239):
        m.box((x, 0., .032), (.008, 1.615, .002), "black")


def _light(m):
    z = 2.752
    _plate(m, .197, .235, 0., z, .75, .239, "black", .044, .009)
    _plate(m, .23, .249, 0., z, .70, .211, "steel", .032, .007)
    # A recessed amber cylinder, end sockets and a bent guard under the rain hood.
    m.rod((.254, -.269, z), (.254, .269, z), .069, "amber", n=12)
    for s in (-1, 1):
        m.rod((.253, s*.259, z), (.253, s*.303, z), .084, "gunmetal", r2=.076, n=12)
        _stud(m, .249, s*.322, z)
    for y in (-.21, -.07, .07, .21):
        m.tube([(.246, y, z-.081), (.296, y, z-.077), (.334, y, z-.042),
                (.334, y, z+.042), (.296, y, z+.077), (.246, y, z+.081)],
               .005, "gunmetal", n=5)
    m.rod((.334, -.27, z), (.334, .27, z), .005, "gunmetal", n=6)
    m.box((.28, 0., 2.88), (.16, .81, .019), "gunmetal")
    m.box((.355, 0., 2.865), (.01, .81, .015), "steel")


def _window(m, y, z):
    _plate(m, .151, .169, y, z, .477, .61, "black", .052)
    m.box((.17, y, z), (.007, .392, .514), "glass")
    # Clip both families of diagonals to the aperture, underneath the glazing bead.
    a, b = .19, .25
    for slope in (-1, 1):
        for i in range(-5, 6):
            d = i*.076
            u0, u1 = max(-a, -b-d), min(a, b-d)
            m.rod((.175, y+u0, z+slope*(u0+d)), (.175, y+u1, z+slope*(u1+d)),
                  .0022, "steel", n=4)
    _press(m, y, z, [(.165, .46, .593, .044), (.191, .44, .573, .04),
                     (.191, .395, .515, .033), (.173, .367, .487, .028),
                     (.165, .367, .487, .028)], "steel", hollow=True)
    for dy in (-.204, .204):
        for dz in (-.238, 0., .238):
            _stud(m, .191, y+dy, z+dz, .006)


def _hinge(m, side, z):
    y = side*.804
    _plate(m, .154, .182, side*.735, z, .129, .126, "steel", .013)
    m.box((.193, side*.791, z), (.04, .037, .112), "gunmetal")
    m.box((.21, side*.839, z), (.016, .072, .169), "gunmetal")
    m.rod((.222, y, z-.108), (.222, y, z+.108), .021, "black", n=8)
    for offset, length in ((-.077, .048), (0., .097), (.077, .048)):
        m.rod((.222, y, z+offset-length/2), (.222, y, z+offset+length/2),
              .029, "steel", n=9)
    for dz in (-.034, .034):
        _stud(m, .182, side*.698, z+dz)


def _pull(m, y, lock):
    _plate(m, .155, .176, y, 1.115, .131, .818, "steel", .026)
    _plate(m, .174, .188, y, 1.115, .113, .799, "black", .023)
    for z in (.737, 1.493):
        _stud(m, .188, y, z, .008, "steel")
    for z in (.976, 1.393):
        m.rod((.186, y, z), (.214, y, z), .041, "gunmetal", r2=.029, n=10)
    m.tube([(.204, y, .976), (.257, y, .976), (.281, y, .984),
            (.299, y, 1.004), (.305, y, 1.035), (.305, y, 1.334),
            (.299, y, 1.365), (.281, y, 1.385), (.257, y, 1.393),
            (.204, y, 1.393)], .021, "steel", n=8)
    if lock:
        m.rod((.187, y, .829), (.23, y, .829), .051, "gunmetal", r2=.026, n=12)
        m.ell((.254, y, .829), (.048, .056, .056), "steel", n=12)
        m.rod((.296, y, .829), (.302, y, .829), .019, "gunmetal", n=10)
        m.box((.303, y, .828), (.003, .006, .022), "black")


def _closer(m):
    _plate(m, .154, .253, -.491, 2.408, .37, .118, "black", .014, .009)
    _plate(m, .247, .26, -.491, 2.408, .322, .087, "gunmetal", .012)
    for y in (-.624, -.358):
        _stud(m, .26, y, 2.408, color="steel")
    m.box((.226, -.105, 2.636), (.062, .11, .062), "black")
    # Folded flat-bar arms connect the closer body to the lintel bracket.
    pivots = ((.221, -.55, 2.458, 2.531), (.313, -.282, 2.492, 2.553),
              (.233, -.105, 2.518, 2.614))
    for x, y, bottom, top in pivots:
        m.rod((x, y, bottom), (x, y, top), .021, "steel", n=8)
    for i, (a, b) in enumerate(zip(pivots, pivots[1:])):
        dx, dy = b[0]-a[0], b[1]-a[1]
        m.box(((a[0]+b[0])/2, (a[1]+b[1])/2, 2.509+i*.024),
              (hypot(dx, dy), .032, .018), "gunmetal", rot=(0, 0, degrees(atan2(dy, dx))))


def _placard(m, y, z):
    _plate(m, .155, .17, y, z, .385, .209, "black", .025)
    _plate(m, .168, .177, y, z, .369, .193, "khaki", .021, .002)
    for side in (-1, 1):
        _stud(m, .177, y+side*.159, z+.069, .007)
        _stud(m, .177, y+side*.159, z-.069, .007)
    # Stamped caution glyph and abraded bands on an old enamel plate.
    cy = y-.084
    m.tube([(.179, cy-.067, z-.052), (.179, cy, z+.063),
            (.179, cy+.067, z-.052), (.179, cy-.067, z-.052)],
           .007, "black", n=4)
    m.box((.179, cy, z+.004), (.005, .012, .041), "black")
    _stud(m, .178, cy, z-.033, .008, "black")
    for dz, length in ((.039, .119), (.009, .082), (-.011, .109), (-.04, .057)):
        m.box((.178, y+.023+length/2, z+dz), (.004, length, .014 if dz>.03 else .007),
              "gunmetal")
    for dy, dz, tilt in ((.076, .038, 21), (.052, -.006, -32), (-.123, -.052, 37)):
        m.box((.181, y+dy, z+dz), (.003, .005, .026), "khaki", rot=(tilt, 0, 0))


def build(m):
    _frame(m)
    _light(m)
    for side, y, width in ((-1, -.305, .986), (1, .502, .592)):
        _plate(m, .085, .157, y, 1.303, width, 2.51, "gunmetal", .018, .009)
        _plate(m, .156, .17, y, .273, width-.065, .365, "steel", .022)
        for dy in (-width/2+.067, width/2-.067):
            for z in (.121, .424):
                _stud(m, .17, y+dy, z)
        for z in (.355, 1.273, 2.242):
            _hinge(m, side, z)
        _pull(m, .197+side*.128, side < 0)
    _window(m, -.342, 1.817)
    _placard(m, .495, 1.817)
    _closer(m)
    for i in range(5):
        z = .61+i*.056
        m.box((.158, -.342, z), (.006, .50, .03), "black")
        m.box((.169, -.342, z+.015), (.033, .519, .011), "gunmetal", rot=(0, 26, 0))


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    door = Model()
    build(door)
    triangles = sum(len(f.verts)-2 for f in door.bm.faces)
    if triangles > 5500 or len(door.slots) > 6:
        raise ValueError(f"Service door over budget: {triangles} tris, {len(door.slots)} slots")
    door.export("SM_LD_ServiceDoor")

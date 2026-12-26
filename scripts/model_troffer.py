"""Twin-lens lay-in troffer. Run from the repo: py -3 -B scripts/model_troffer.py"""

from expedition_mesh import Model, bpy


def _press(m, slot, rings):
    """Close matching section loops; keep the stamped edges crisp."""
    n = len(rings[0])
    points = [p for ring in rings for p in ring]
    faces = [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    for base in range(0, len(points) - n, n):
        for i in range(n):
            a, b = base + i, base + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    m._surface(slot, points, faces, smooth=False)


def _rim(x, y, cut, z):
    return [(u, v, z) for u, v in (
        (x-cut, y), (-x+cut, y), (-x, y-cut), (-x, -y+cut),
        (-x+cut, -y), (x-cut, -y), (x, -y+cut), (x, y-cut),
    )]


def troffer():
    """UE metres: X along lamps, A on -Y, B on +Y, ceiling at Z=0."""
    m = Model()
    # Fold the outer flange back up into the shallow reflector recess.
    _press(m, "frame", [
        _rim(.594, .294, .006, 0),
        _rim(.594, .294, .006, -.014),
        _rim(.591, .291, .005, -.0185),
        _rim(.564, .276, .006, -.0185),
        _rim(.560, .272, .005, -.010),
    ])

    for side in (-1, 1):
        # Tapered end retainers and exposed hex-head fasteners.
        _press(m, "hardware", [
            [(side*x, y, z) for x, z in (
                (.566, -.018), (.566, -.021), (.569, -.023),
                (.585, -.023), (.588, -.021), (.588, -.018),
            )] for y in (-.244, .244)
        ])
        for y in (-.264, .264):
            m.rod((side*.577, y, -.022), (side*.577, y, -.018),
                  .0045, "hardware", r2=.0065, n=6)

    # A slim rolled spine, not a full-width dark partition between lamps.
    _press(m, "frame", [
        [(x, y, z) for y, z in (
            (-.004, -.009), (-.004, -.022), (-.002, -.024),
            (.002, -.024), (.004, -.022), (.004, -.009),
        )] for x in (-.560, .560)
    ])

    # Crown each lens across its width. Shortening both ends as the lens
    # drops also slopes the end faces, keeping their caps planar.
    profile = (
        (-.132, -.009), (-.132, -.015), (-.127, -.021),
        (-.108, -.024), (-.068, -.026), (.068, -.026),
        (.108, -.024), (.127, -.021), (.132, -.015), (.132, -.009),
    )
    for slot, center in (("bank_a", -.137), ("bank_b", .137)):
        _press(m, slot, [
            [(side*(.558 + .35*(z + .009)), center + y, z) for y, z in profile]
            for side in (-1, 1)
        ])
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    troffer().export("SM_LD_Troffer")

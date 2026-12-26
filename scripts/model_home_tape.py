"""Two continuous, creased warning strips. Positive length is the way home."""

from math import cos, sin

from expedition_mesh import Model, bpy


_ROWS = (-1., -.95, -.89, -.78, -.62, -.43, -.21, 0., .21, .43, .62, .78, .89, .95, 1.)


def _bands():
    """Each boundary has a longitudinal offset, slash slope and arrow depth.

    The material at a boundary applies up to the next boundary. Coordinates
    are fractions of the half-length and half-width of the finished tape.
    """
    yield -1., 0., 0., "patch"
    for i in range(8):
        yield -.905 + i*.077, .070, 0., "black" if i % 2 == 0 else "patch"
    for x in (-.240, -.080, .080):
        yield x, 0., .090, "black"
        yield x+.070, 0., .090, "patch"
    for i in range(8):
        yield .366 + i*.077, .070, 0., "black" if i % 2 == 0 else "patch"
    yield 1., 0., 0., "patch"


def _edge(boundary, v):
    x, slope, arrow, _ = boundary
    return x + slope*v + arrow*max(0., 1.-abs(v)/.78)


def _columns(wall):
    # Keep the print continuous across each shallow, oblique buckle.
    folds = {2: .0025, 6: .0038, 16: .0028, 20: .0042}
    # Band -> (first row, last row, scratch width as a fraction of the band).
    scuffs = {1: (1, 4, .09), 3: (8, 12, .06), 5: (3, 6, .17),
              7: (9, 14, .10), 9: (2, 5, .065), 13: (8, 10, .075),
              15: (1, 5, .12), 17: (10, 13, .18), 19: (4, 8, .06),
              21: (0, 4, .10)}
    bands = list(_bands())
    for i, (a, b) in enumerate(zip(bands, bands[1:])):
        yield [_edge(a, v) for v in _ROWS], 0., a, None
        if i in folds:
            for shift, lift in ((-.18, 0.), (-.04, .8), (0., 1.), (.12, 0.)):
                xs = []
                for v in _ROWS:
                    u = .49 + shift + .23*v*cos(i) + .05*sin(i+v*3)
                    xs.append(_edge(a, v)*(1-u) + _edge(b, v)*u)
                yield xs, lift*folds[i], a, None
        elif i in scuffs:
            lo, hi, width = scuffs[i]
            if wall:
                lo, hi = len(_ROWS)-1-hi, len(_ROWS)-1-lo
            for edge in (-1, 1):
                xs = []
                for j, v in enumerate(_ROWS):
                    taper = .20 if j in (lo, hi) else .8 + .2*sin(5*j+i)
                    u = .5 + .24*v*sin(i) + .085*sin(j*4+i) + edge*width*taper*.5
                    xs.append(_edge(a, v)*(1-u) + _edge(b, v)*u)
                yield xs, 0., a, (lo, hi) if edge < 0 else None
    yield [1.]*len(_ROWS), 0., bands[-1], None


def build(m, *, wall=False):
    """Create a floor strip (+X, normal +Z) or wall strip (+Y, normal +X)."""
    half_length, half_width = (.70, .07) if wall else (1., .095)

    def point(u, v, height):
        along, across = u*half_length, v*half_width
        return (height, along, across) if wall else (along, across, height)

    points, faces, colors = [], [], []
    columns = list(_columns(wall))
    n = len(_ROWS)
    for i, (xs, lift, band, scratch) in enumerate(columns):
        for j, (u, v) in enumerate(zip(xs, _ROWS)):
            z = .0046 + .00035*sin(29*u+v) + .00022*cos(63*u-4*v)
            z += lift*(.68+.32*sin(7*u+2*v))
            if abs(v) == 1.:
                z -= .0008
            points.append(point(u, v, z))
            if i == len(columns)-1 or j == n-1:
                continue
            mid = abs((v+_ROWS[j+1])*.5)
            color = band[3]
            if mid > .95:
                color = "black"
            elif mid > .89 or (band[2] and mid > .78):
                color = "patch"
            if scratch and scratch[0] <= j < scratch[1]:
                color = "khaki"
            k = i*n+j
            faces.append((k, k+n, k+n+1, k+1))
            colors.append(color)

    # One perimeter and a flat adhesive backing: no piled decals or z-fighting.
    end = (len(columns)-1)*n
    rim = (list(range(0, end, n)) + list(range(end, end+n-1)) +
           list(range(end+n-1, n-1, -n)) + list(range(n-1, 0, -1)))
    bottom = len(points)
    for k in rim:
        x, y, z = points[k]
        points.append((0., y, z) if wall else (x, y, 0.))
    center = len(points)
    points.append((0., 0., 0.))
    for i, a in enumerate(rim):
        j = (i+1) % len(rim)
        faces.append((a, bottom+i, bottom+j, rim[j]))
        faces.append((center, bottom+j, bottom+i))
        colors.extend(("khaki", "black"))

    # Assign the print per face so adjacent inks share the fold vertices.
    for color in ("black", "patch", "khaki"):
        m.slots.setdefault(color, len(m.slots))
    start = len(m.bm.faces)
    m._surface("black", points, faces, smooth=False)
    m.bm.faces.ensure_lookup_table()
    for i, color in enumerate(colors, start):
        m.bm.faces[i].material_index = m.slots[color]


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, wall in (("SM_LD_HomeTape", False), ("SM_LD_WallTape", True)):
        tape = Model()
        build(tape, wall=wall)
        tape.export(name)

"""Hotel atrium lining, looking into +X. The entrance, backing walls and floor are external."""

from math import cos, sin, tau
from random import Random

from expedition_mesh import Model, bpy


FAR = (-8, -4, 0, 4)
SIDES = (2, 6, 10, 14, 18, 22, 26)
LIT = {(-8, 4), (4, 2), (0, 1)}  # (Y, zero-based row from the floor)
PLASTER = "hotel_plaster"
SEAM = "hotel_seam"
BLACK = "hotel_black"
SILVER = "hotel_silver"
COVE = "hotel_cove"


def _point(side, u, depth, z):
    """Depth is measured inwards from the solid wall, u along it."""
    if side:
        return u, side*(10-depth), z
    return 30-depth, u, z


def _strip(m, side, a, b, z0, z1, front, color, back=0.):
    middle = _point(side, (a+b)/2, (back+front)/2, (z0+z1)/2)
    size = (b-a, front-back, z1-z0) if side else (front-back, b-a, z1-z0)
    m.box(middle, size, color)


def _frame(m, side, u, z):
    # A single rebated frame: square plaster return, rolled lip, deep shadow stop.
    sections = ((.029, 1.004, .754), (.165, 1.004, .754), (.182, .992, .742),
                (.182, .935, .685), (.17, .922, .672), (.118, .922, .672),
                (.118, .902, .652), (.029, .902, .652))
    points, faces = [], []
    for i, (d, w, h) in enumerate(sections):
        points.extend(_point(side, u+du, d, z+dz)
                      for du, dz in ((-w,-h), (w,-h), (w,h), (-w,h)))
        a, b = 4*i, 4*((i+1) % len(sections))
        for j in range(4):
            k = (j+1) % 4
            faces.append((a+j, a+k, b+k, b+j))
    m._surface(BLACK, points, faces, smooth=False)
    _strip(m, side, u-.931, u+.931, z-.674, z+.674, .026, BLACK)


def _drape(m, side, u, z, row, rng):
    lit = not side and (u,row) in LIT
    color = "hotel_lit" if lit else "hotel_curtain"
    count = rng.randint(23, 28)
    phase = rng.uniform(0, tau)
    # Each gather has a narrow crease, round shoulder and a broader lit face.
    # The lower edge wanders relative to the fixed track, not in lockstep.
    points, faces = [], []
    for i in range(count):
        amplitude = rng.uniform(.029,.049)
        for fraction, relief in ((0.,0.), (.15,.75), (.46,1.), (.91,.13)):
            t = (i+fraction)/count
            across = u-.924+1.848*t
            drift = .021*sin(phase+13*t)*sin(t*tau/2)
            d = .043+amplitude*relief+.005*sin(phase+i)
            points.extend((_point(side, across, d, z+.666),
                           _point(side, across+drift, d+.008*cos(i+phase), z-.666),
                           _point(side, across, .022, z-.666),
                           _point(side, across, .022, z+.666)))
    for i in range(4*count-1):
        for j in range(4):
            a, b = 4*i+j, 4*i+(j+1)%4
            faces.append((a, b, b+4, a+4))
    faces.extend(((3,2,1,0), tuple(range(len(points)-4,len(points)))))
    start = len(m.bm.faces)
    m._surface(color, points, faces)
    if lit:
        # Keep a hairline of shadow even where emission suppresses normal shading.
        m.slots.setdefault("hotel_curtain", len(m.slots))
        m.bm.faces.ensure_lookup_table()
        for i in range(count-1):
            m.bm.faces[start+16*i+12].material_index = m.slots["hotel_curtain"]
    if side and rng.random() < .13:
        _strip(m, side, u-.019, u+.019, z-.675, z+.675, .147, BLACK, .10)


def _wall(m, side):
    rng = Random(143+side)
    centers = SIDES if side else FAR
    first, last = (0., 29.80) if side else (-10., 10.)
    # The plaster has actual openings. Construction joints run around corners,
    # but the top of the far wall remains a full storey of uninterrupted render.
    bottom = -6.
    for row in range(6 if side else 5):
        z = -4.15+3.1*row
        _strip(m, side, first, last, bottom, z-.75, .20, PLASTER)
        left = first
        for u in centers:
            _strip(m, side, left, u-1., z-.75, z+.75, .20, PLASTER)
            _frame(m, side, u, z)
            _drape(m, side, u, z, row, rng)
            left = u+1.
        _strip(m, side, left, last, z-.75, z+.75, .20, PLASTER)
        joint = z+1.122
        _strip(m, side, first, last, z+.75, joint, .20, PLASTER)
        _strip(m, side, first, last, joint, joint+.013, .193, SEAM)
        bottom = joint+.013
    _strip(m, side, first, last, bottom, 13., .20, PLASTER)


def _ceiling(m):
    # Dark substrate seen only through the four-millimetre open joints.
    m.box((15.,0.,12.993), (30.,20.,.014), SEAM)
    for i in range(50):
        for j in range(-16, 17):
            m.box((.3+.6*i, .6*j, 12.977), (.596,.596,.022), "hotel_ceiling")
    # Two stepped coves, butted at the rear corners. No strip across the entry.
    for low, high, outer, inner, color in (
            (12.61,12.652,.194,.232,SEAM), (12.646,12.77,.194,.282,COVE),
            (12.76,12.807,.194,.322,PLASTER), (12.806,12.886,.194,.289,SEAM),
            (12.865,12.951,.194,.391,COVE), (12.94,12.975,.194,.485,PLASTER)):
        _strip(m, 0, -10+outer, 10-outer, low, high, inner, color, outer)
        for side in (-1,1):
            _strip(m, side, 0., 30-inner, low, high, inner, color, outer)


def _fan(m, x, y, z):
    m.rod((x+.035,y,z), (x-.018,y,z), .408, SEAM, n=40)
    m.rod((x-.015,y,z), (x-.024,y,z), .384, BLACK, n=40)
    for i in range(5):
        angle = tau*i/5
        m.ell((x-.04, y+.192*cos(angle), z+.192*sin(angle)),
              (.023,.167,.076), SEAM, rot=(angle*360/tau+24,0,0), n=12)
    for i in range(8):
        a = tau*i/8
        m.rod((x-.086,y,z), (x-.053,y+.405*cos(a),z+.405*sin(a)), .007, SILVER, n=6)
    for r in (.119,.184,.246,.302,.353,.399):
        m.tube([(x-.086+r*.078,y+r*cos(j*tau/36),z+r*sin(j*tau/36))
                for j in range(37)], .0065, SILVER, n=5)
    m.rod((x-.029,y,z), (x-.098,y,z), .092, SILVER, .078, n=20)
    m.rod((x-.096,y,z), (x-.103,y,z), .052, SEAM, n=16)


def _condenser(m):
    # A single low, twin-fan package on rubber isolators in the empty rear bay.
    x, y, z = 28.91, 7.77, -5.139
    m.box((x+.394,y,z), (.788,2.71,1.22), SILVER, .038)
    m.box((x+.39,y,z+.611), (.825,2.76,.058), COVE, .013)
    m.box((x+.39,y,z-.59), (.811,2.732,.054), SEAM, .009)
    for s in (-1,1):
        cy = y+s*1.03
        m.box((x+.39,cy,-5.897), (.693,.086,.206), SILVER, .007)
        m.box((x+.39,cy,-5.98), (.761,.149,.04), BLACK, .006)
        m.box((x+.39,cy,-5.777), (.796,.181,.075), SILVER, .008)
        _fan(m, x, y+s*.658, z+.043)
        for off in (-.535,.535):
            m.box((x-.001,y+s*.658+off,z), (.01,.012,1.103), SEAM)
            for dz in (-.514,.514):
                m.rod((x,y+s*.658+off,z+dz), (x-.013,y+s*.658+off,z+dz),
                      .014, BLACK, n=6)
        for j in range(17):
            height = z-.396+j*.049
            m.box((x+.39,y+s*1.356,height), (.581,.008,.027), BLACK)
            m.box((x+.39,y+s*1.369,height+.015), (.592,.04,.01),
                  SILVER, rot=(-s*21,0,0))
        m.tube([(x+.62,cy,z+.528), (x+.62,cy,z+.781), (x+.659,cy,z+.84),
                (x+.737,cy,z+.883), (29.854,cy,z+.883)], .054, SEAM, n=12)
        m.rod((29.757,cy,z+.883), (29.804,cy,z+.883), .102, SILVER, n=16)
    m.box((x-.014,y-.74,z-.463), (.025,.254,.081), SEAM, .008)
    for i in range(4):
        m.box((x-.029,y-.826+i*.037,z-.463), (.009,.021,.04), SILVER)


def build(m):
    for side in (0, -1, 1):
        _wall(m, side)
    _ceiling(m)
    _condenser(m)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    atrium = Model()
    build(atrium)
    atrium.export("SM_LD_Atrium")

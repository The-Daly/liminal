"""Atrium floor in UE metres. Run py -3.13 -B scripts/model_atrium_floor.py."""
from math import cos, sin, tau
from random import Random

from expedition_mesh import Model, bpy


WOOD, DARK, LIGHT = "hotel_wood", "hotel_wood_dark", "hotel_wood_light"
GREEN, TILE, JOINT = "hotel_green", "hotel_tile", "hotel_joint"
CENTER = (14., -.75)
RADIUS = 2.08
FIELD = [(1.2,-8.65),(28.7,-8.65),(28.7,8.78),(1.2,8.78)]


def cut(poly, a, b, limit):
    """Keep ax+by <= limit, including a shared intersection on each cut edge."""
    result = []
    for i,(x,y) in enumerate(poly):
        u,v = poly[i-1]
        d = a*x+b*y-limit
        e = a*u+b*v-limit
        if d*e < 0:
            result.append((x+(u-x)*d/(d-e), y+(v-y)*d/(d-e)))
        if d <= 0:
            result.append((x,y))
    return result


def slab(m, poly, z, depth, color, bevel=0):
    # Thin closed pieces. A small eased arris picks up grazing window light.
    poly = [(x,y) for i,(x,y) in enumerate(poly)
            if abs(x-poly[i-1][0])+abs(y-poly[i-1][1]) > .00001]
    n = len(poly)
    if n < 3:
        return
    points = [(x,y,z-depth) for x,y in poly]
    points.extend((x,y,z-bevel) for x,y in poly)
    faces = [tuple(reversed(range(n)))]
    if bevel:
        for i,(x,y) in enumerate(poly):
            for j in (i-1,(i+1)%n):
                u,v = poly[j]
                f = min(.2,bevel/((x-u)**2+(y-v)**2)**.5)
                x0,y0 = (u-x)*f,(v-y)*f
                if j == i-1:
                    dx,dy = x0,y0
                else:
                    points.append((x+dx+x0,y+dy+y0,z))
    top = 2*n if bevel else n
    for start in range(0,top,n):
        for i in range(n):
            p,q = start+i,start+(i+1)%n
            faces.append((p,q,q+n,p+n))
    faces.append(tuple(range(top,top+n)))
    m._surface(color,points,faces,smooth=False)


def stone(m):
    m.box((15,0,-6.014),(30,20,.012),JOINT)
    for i in range(60):
        for j in range(40):
            x,y = .5*i+.002,-10+.5*j+.002
            slab(m,[(x,y),(x+.496,y),(x+.496,y+.496),(x,y+.496)],
                 -6.005,.006,TILE,.0009)


def parquet(m, boundary, angle, rng):
    # Clip each run to the actual outline, including the round centre inlay.
    slab(m,boundary,-6.0028,.006,DARK)
    a,b = cos(angle),sin(angle)
    rows = [a*x+b*y for x,y in boundary]
    y = min(rows)
    while y < max(rows):
        strip = cut(cut(boundary,-a,-b,-y-.001),a,b,y+.152)
        y += .153
        if len(strip) < 3:
            continue
        ends = [-b*x+a*y for x,y in strip]
        u = min(ends)-rng.uniform(.04,1.42)
        while u < max(ends):
            end = u+rng.choice((1.07,1.37,1.68,1.98))
            board = cut(cut(strip,b,-a,-u-.001),-b,a,end-.001)
            color = rng.choice((LIGHT,DARK,WOOD,WOOD,WOOD,WOOD,WOOD))
            slab(m,board,-6.,.004,color,.00065)
            u = end


def build(m):
    stone(m)
    rng = Random(3918)
    # The left bank reaches the perimeter. The near-right corner is clipped
    # across the diagonal, leaving a stone return to the foreground timber.
    meadow = cut(cut(cut(FIELD,1,1,18.67),-1,-1,-6.12),-1,1,.14)
    cx,cy = CENTER
    for i in (-1,1):
        for j in (-1,1):
            quadrant = cut(meadow,i,i,i*(cx+cy)-.80)
            quadrant = cut(quadrant,j,-j,j*(cx-cy)-.80)
            slab(m,quadrant,-6.0037,.005,JOINT)
            slab(m,quadrant,-6.0033,.004,GREEN,.0012)

    # Concentric quarter circles form the curved walk in the far corner.
    corner = (28.7,8.78)
    def arc(radius):
        return [(corner[0]-radius*cos(tau*k/256),corner[1]-radius*sin(tau*k/256))
                for k in range(65)]

    slab(m,[corner]+arc(5.66),-6.002,.005,GREEN,.001)
    # Run the boards along X: each transverse cut of this concave bay
    # gives one connected strip, including along the curved stone edge.
    outline = cut(FIELD,-1,-1,-20.31)
    curve = arc(6.91)
    index = outline.index(corner)
    outline[index:index+1] = reversed(curve)
    parquet(m,outline,tau/4,rng)
    parquet(m,cut(cut(FIELD,1,1,4.46),0,1,1.68),0,rng)
    parquet(m,cut(FIELD,1,-1,-1.76),tau/4,rng)

    circle = [(cx+RADIUS*cos(tau*i/160),cy+RADIUS*sin(tau*i/160)) for i in range(160)]
    parquet(m,circle,tau/8,rng)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    floor = Model()
    build(floor)
    assert set(floor.slots) == {WOOD,DARK,LIGHT,GREEN,TILE,JOINT}
    print("UE XYZ bounds",[(min(v.co[i] for v in floor.bm.verts),
                            max(v.co[i] for v in floor.bm.verts)) for i in range(3)])
    floor.export("SM_LD_AtriumFloor")

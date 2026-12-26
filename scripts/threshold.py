"""Level 0: a seeded, connected office floor south of the field station.

Coordinates in meters. Local grid row zero touches the station at Y=-84.
Full-width walls never cross an open graph edge. Partial returns, soffits
and piers sit outside the walk line between cell centers.
"""
from collections import deque
from functools import lru_cache
import math
from random import Random

STEP = 6.
EDGE = -84.
START = (0,-123)
COLUMNS = range(-9,10)
ROWS = range(24)
CELLS = frozenset((x,j) for j in ROWS for x in COLUMNS)
LANDING = (0,0)
ORIGIN = (0,6)
HEIGHT = 2.78
SHAFTS = ((4,6),(7,8))
HALF_X, HALF_Y = 1.3, 1.55
DEPTH = 5.
FADE_DEPTH = 3.75
BRIDGE_Y = -123.
BRIDGE_WIDTH = .60
# Opening bounds: west, east, south, north. Both slabs and the fall test use
# these exact outlines. Only the two original shafts have return ladders.
PITS = ((27.65,38.35,-131.1,BRIDGE_Y-BRIDGE_WIDTH/2),
        (27.65,38.35,BRIDGE_Y+BRIDGE_WIDTH/2,-114.9))
SMALL = tuple((x-.94,x+.94,y-.94,y+.94)
              for x in (18.65,21.,23.35) for y in (-139.15,-136.8,-134.45))
BREAKAWAY = SMALL[len(SMALL)//2]
YIELD_TIME = .30
RELEASE_TIME = .40
COLLAPSE_TIME = .82
# The legible path from spawn bends out of sight before meeting the station.
HOME = (ORIGIN,(0,5),(0,4),(1,4),(1,3),(1,2),(0,2),(0,1),LANDING)


def center(p):
    i,j = p
    return STEP*i, EDGE-3-STEP*j


OPENINGS = tuple((x-HALF_X,x+HALF_X,y-HALF_Y,y+HALF_Y)
                 for x,y in map(center,SHAFTS)) + PITS + SMALL


@lru_cache(maxsize=None)
def cuts(cell):
    x,y = center(cell)
    return tuple((max(x-3,w),min(x+3,e),max(y-3,s),min(y+3,n))
                 for w,e,s,n in OPENINGS if w<x+3 and e>x-3 and s<y+3 and n>y-3)


def patch(i,j):
    if -8<=i<=-3 and 5<=j<=10:
        return "tangle"
    if 3<=i<=8 and 3<=j<=9:
        return "pillars"
    if -7<=i<=-2 and 15<=j<=20:
        return "basin"
    if j in (12,13) or i in (-9,9):
        return "long"
    return "suites"


@lru_cache(maxsize=1)
def layout():
    rng = Random(11739)
    graph = {p:set() for p in sorted(CELLS)}

    def link(a,b):
        graph[a].add(b)
        graph[b].add(a)

    # Keep the entrance dogleg closed to the south.
    forced = {frozenset(((0,3),(0,4))),frozenset(((0,2),(0,3)))}
    pairs = []
    for p in graph:
        i,j = p
        for q in ((i+1,j),(i,j+1)):
            if q not in graph or frozenset((p,q)) in forced:
                continue
            pairs.append((p,q))
            a,b = patch(*p),patch(*q)
            rate = {"pillars":1., "basin":.89, "long":.89, "tangle":.26, "suites":.45}[a]
            if rng.random() < (rate if a==b else .32):
                link(p,q)

    for a,b in zip(HOME,HOME[1:]):
        link(a,b)
    for i in range(4):
        link((i,6),(i+1,6))
    # Long interrupted sightlines, with one clear east/west traverse.
    for i in range(-9,9):
        link((i,12),(i+1,12))
    for i in (-9,9):
        for j in range(23):
            link((i,j),(i,j+1))

    def visit():
        seen = {LANDING}
        todo = [LANDING]
        while todo:
            for q in sorted(graph[todo.pop()]):
                if q not in seen:
                    seen.add(q)
                    todo.append(q)
        return seen

    rng.shuffle(pairs)
    seen = visit()
    while len(seen) < len(graph):
        a,b = next((a,b) for a,b in pairs if (a in seen)!=(b in seen))
        link(a,b)
        seen = visit()
    return {p:frozenset(v) for p,v in graph.items()}


@lru_cache(maxsize=1)
def route_home():
    parent = {LANDING:None}
    todo = deque([LANDING])
    while todo:
        p = todo.popleft()
        for q in sorted(layout()[p]):
            if q not in parent and not cuts(q):
                parent[q] = p
                todo.append(q)
    return parent


def heading(x,y,yaw):
    import math
    here = (round(x/STEP),round((EDGE-3-y)/STEP))
    if here not in CELLS:
        return "Follow the warm light to the station"
    if cuts(here):
        return "Skirt the floor opening"
    tx,ty = center(here)
    node = route_home()[here]
    gx,gy = center(node) if node else (0,EDGE+2)
    # Align with the next opening before turning past a partition return.
    if (gx==tx and abs(x-tx)<.5) or (gy==ty and abs(y-ty)<.5):
        tx,ty = gx,gy
    angle = (math.degrees(math.atan2(ty-y,tx-x))-yaw+180)%360-180
    return ("Ahead" if abs(angle)<28 else "Turn around" if abs(angle)>145
            else "Right" if angle>0 else "Left")


def partition(x,y,w,d):
    yield x,y,HEIGHT/2,w,d,HEIGHT,"wallpaper"
    yield x,y,.054,w+.029,d+.029,.108,"skirting"
    yield x,y,.11,w+.035,d+.035,.013,"trim_zero"
    yield x,y,HEIGHT-.029,w+.026,d+.026,.058,"trim_zero"


def walls():
    rng = Random(5101)
    for (i,j),neighbors in layout().items():
        x,y = center((i,j))
        if j==0:
            if i==0:
                for k in (-1,1):
                    yield from partition(k*2.55,EDGE,2.92,.19)
                yield 0,EDGE,3.39,8.03,.24,2.04,"wallpaper"
                yield 0,EDGE,1.36+1.02,2.32,.24,.03,"trim_zero"
            else:
                yield from partition(x,EDGE,6.16,.16)
        if i==-9:
            yield from partition(x-3,y,.16,6.16)
        for a,b in ((1,0),(0,1)):
            if (i,j,a)==(9,11,1) or (i,j,b)==(0,23,1):
                continue
            if (i+a,j+b) not in neighbors:
                yield from partition(x+3*a,y-3*b,.16 if a else 6.16,6.16 if a else .16)
            elif patch(i,j) in ("tangle","suites") and rng.random()<.63:
                k = rng.choice((-1,1))
                span = rng.choice((1.2,1.72,2.03))
                yield from partition(x+3*a+k*b*(3-span*.5),y-3*b+k*a*(3-span*.5),
                                     .21 if a else span,span if a else .21)
        if patch(i,j)=="pillars" or (patch(i,j)!="long" and rng.random()<.29):
            width = .72 if patch(i,j)=="pillars" else rng.choice((.44,1.12,1.65))
            if not cuts((i,j)):
                yield from partition(x+1.76,y-1.84,width,.61)
        if patch(i,j)=="basin" or rng.random()<.11:
            yield x,y,2.59,6,.44,.38,"wallpaper"
            yield x,y,2.395,6,.46,.018,"trim_zero"


def fall_target(x,y):
    # Test the feet, then ease the camera inward for 35 cm collision clearance.
    # Do not give the narrow bridge an invisible shoulder.
    for w,e,s,n in OPENINGS:
        if w<x<e and s<y<n:
            return min(e-.4,max(w+.58,x)),min(n-.4,max(s+.4,y))


def slab(cell,z,h,finish):
    x,y = center(cell)
    pieces = [(x-3,x+3,y-3,y+3)]
    for w,e,s,n in cuts(cell):
        remaining = []
        for a,b,c,d in pieces:
            if e<=a or w>=b or n<=c or s>=d:
                remaining.append((a,b,c,d))
                continue
            left,right = max(a,w),min(b,e)
            if left>a:
                remaining.append((a,left,c,d))
            if right<b:
                remaining.append((right,b,c,d))
            if s>c:
                remaining.append((left,right,c,s))
            if n<d:
                remaining.append((left,right,n,d))
        pieces = remaining
    for a,b,c,d in pieces:
        yield (a+b)/2,(c+d)/2,z,b-a,d-c,h,finish


def darkness():
    """Non-colliding shaft lining. The material fades out before the bottom."""
    for w,e,s,n in OPENINGS:
        x,y = (w+e)/2,(s+n)/2
        bottom = FADE_DEPTH+.12
        yield x,y,-bottom,e-w+.02,n-s+.02,.04
        for a in (w,e):
            yield a,y,-bottom/2-.004,.032,n-s+.01,bottom
        for b in (s,n):
            yield x,b,-bottom/2-.004,e-w+.01,.032,bottom


def pit_exposure(x,y,layer):
    """Blend before the void fills the frame. No exposure jump at the lip."""
    if layer >= len(OFFSETS):
        return 0.
    x -= OFFSETS[layer]
    distance = max(0.,15-x,x-46,-143-y,y+111)
    return max(0.,1.-distance/8)


OFFSETS = (0.,-60.,0.)
LAYERS = range(4)


def weak_floor(x,y,layer):
    if layer not in range(len(OFFSETS)):
        return False
    w,e,s,n = BREAKAWAY
    return w<x-OFFSETS[layer]<e and s<y<n


def panel_parts(layer,elapsed):
    """Carpet splits along the centre, hinges at the walls, then tears free."""
    w,e,s,n = BREAKAWAY
    width = (e-w)/2-.022
    bend = min(1.,elapsed/YIELD_TIME)
    drop = min(1.,max(0.,elapsed-YIELD_TIME)/(COLLAPSE_TIME-YIELD_TIME))
    for side in (-1,1):
        swing = min(1.,drop*(1.38 if side<0 else 1.14))
        pitch = 6*bend*bend + 77*swing*swing*(3-2*swing)
        angle = math.radians(pitch)
        x = (w+e)/2+OFFSETS[layer]+side*((e-w)/2-.018-width/2*math.cos(angle))
        z = -DEPTH*layer-.04-width/2*math.sin(angle)-2.65*drop**3
        yield f"LD_Collapse_{layer}_{side}",x,(s+n)/2,z,width,n-s-.04,.08,side*pitch


def ladders(layer):
    # Layer is the landing floor, not the floor we are looking down from.
    if layer:
        for x,y in map(center,SHAFTS):
            yield x+OFFSETS[layer-1],y


def undercroft():
    for i in range(3,9):
        for j in range(5,10):
            yield from slab((i,j),-.595,.81,"roof")


def scenery():
    yield from walls()
    yield from undercroft()
    for side in (-1,1):
        yield from partition(57,-153+side*2.25,.2,1.5)
    import threshold_maze
    from threshold_stack import landing
    for layer in LAYERS:
        for x,y,z,w,d,h,key in threshold_maze.scenery(layer):
            yield x,y,z-DEPTH*layer,w,d,h,key
        if layer:
            yield from landing(layer)
    for i,j in sorted(CELLS):
        x,y = center((i,j))
        yield from slab((i,j),-.095,.19,"carpet")
        yield x,y,HEIGHT+.07,6,6,.14,"acoustic"
        # Recessed fluorescent troffers in a 600 x 1200 mm suspended grid.
        for n in range(10):
            yield x-3+n*.6,y,HEIGHT-.009,.019,6,.018,"trim_zero"
        for n in range(5):
            yield x,y-3+n*1.2,HEIGHT-.01,6,.021,.021,"trim_zero"
        for k in (-1,1):
            u,v = x+.9*k,y+1.2*k
            n = (i*83+j*29+k*19)%31
            color = "acoustic" if n==3 else "ballast_dim" if n in (2,7,8) else "ballast"
            yield u,v,2.747,.61,1.202,.04,"trim_zero"
            yield u,v,2.724,.559,1.153,.012,color
            yield u,v,2.715,.008,1.152,.007,"trim_zero"


def lights():
    for i,j in sorted(CELLS):
        x,y = center((i,j))
        strength = (285,355,420,460,335)[(i*3+j*7)%5]
        if patch(i,j)=="basin":
            strength *= .53
        yield x,y,2.48,strength

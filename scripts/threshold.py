"""Level 0: a seeded, connected office floor south of the field station.

Coordinates in meters. Local grid row zero touches the station at Y=-84.
Full-width walls never cross an open graph edge. Partial returns, soffits
and piers sit outside the walk line between cell centers.
"""
from collections import deque
from functools import lru_cache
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
SHAFTS = ((3,5),(8,8))
HALF_X, HALF_Y = 1.3, 1.55
DEPTH = 5.
FADE_DEPTH = 3.75
BRIDGE_Y = -123.
BRIDGE_WIDTH = .60
BRIDGE_LENGTH = 21.4
BRIDGE_START = 33 - BRIDGE_LENGTH/2
BRIDGE_END = 33 + BRIDGE_LENGTH/2
# Opening bounds: west, east, south, north. Both slabs and the fall test use
# these exact outlines. The return hatches are separate from all drop sites.
PITS = ((BRIDGE_START,BRIDGE_END,-131.89,BRIDGE_Y-BRIDGE_WIDTH/2),
        (BRIDGE_START,BRIDGE_END,BRIDGE_Y+BRIDGE_WIDTH/2,-114.11))
GRID_STRIP = .47


def grid_gaps(start):
    # Cut the room all the way to each wall. Only two crossing strips survive.
    half = GRID_STRIP / 2
    return ((start,start+4-half), (start+4+half,start+8-half), (start+8+half,start+12))


SMALL = tuple((w,e,s,n) for w,e in grid_gaps(15.) for s,n in grid_gaps(-144.))
# Inclusive cell rectangles and the only traversable edges of each pit room.
ROOMS = (
    (3,5,3,5,(((3,5),(3,6)),)),
    (8,8,8,8,(((8,8),(8,7)),)),
    (4,5,7,7,(((4,6),(3,6)),((7,6),(8,6)))),
    (3,8,4,9,(((3,8),(3,7)),((4,9),(4,10)))),
)


def room(cell):
    i,j = cell
    return next((r for r in ROOMS if r[0]<=i<=r[2] and r[1]<=j<=r[3]),None)


DOORS = {frozenset(edge) for *_,doors in ROOMS for edge in doors}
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
def _original_layout():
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
            if room(p)!=room(q) and frozenset((p,q)) not in DOORS:
                continue
            pairs.append((p,q))
            a,b = patch(*p),patch(*q)
            rate = {"pillars":1., "basin":.89, "long":.89, "tangle":.26, "suites":.45}[a]
            if rng.random() < (rate if a==b else .32):
                link(p,q)

    for a,b in zip(HOME,HOME[1:]):
        link(a,b)
    for i in range(9):
        link((i,6),(i+1,6))
    # Keep the walking tour independent of the seed's optional partitions.
    tour = ((0,6),(0,12),(7,12),(7,14),(6,14),(6,15),(7,15),(7,20),
            (6,20),(6,22),(4,22),(4,23),(0,23))
    for (i,j),(a,b) in zip(tour,tour[1:]):
        while (i,j) != (a,b):
            p = (i,j)
            i += (a>i)-(a<i)
            j += (b>j)-(b<j)
            link(p,(i,j))
    for *_,doors in ROOMS:
        for a,b in doors:
            link(a,b)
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


# In wall-emission order within each pair: east or south from the first cell.
# Detour west of the desk and east of the taped bend, not through the pit rooms.
_STATION_LINKS = (
    ((-1,0),(-1,1)), ((-2,1),(-1,1)), ((-3,3),(-3,4)), ((-1,6),(-1,7)),
    ((0,0),(1,0)), ((3,2),(3,3)), ((2,3),(2,4)), ((2,5),(2,6)),
)


@lru_cache(maxsize=1)
def layout():
    graph = _original_layout().copy()
    for a,b in _STATION_LINKS:
        graph[a] = graph[a] | {b}
        graph[b] = graph[b] | {a}
    return graph


@lru_cache(maxsize=1)
def route_home():
    # Keep the signed return via the original dogleg; the new loops are optional.
    parent = {LANDING:None}
    todo = deque([LANDING])
    while todo:
        p = todo.popleft()
        for q in sorted(_original_layout()[p]):
            if q not in parent and not cuts(q):
                parent[q] = p
                todo.append(q)
    return parent


def heading(x,y,yaw):
    import math
    from threshold_return import waypoint
    if x >= 76 and -140 < y < -118:
        return "Return up the stairs beside the right wall"
    if x > 57 and abs(y+123) <= STEP/2:
        return "Back through the west passage"
    target = waypoint(x,y)
    if target is not None:
        tx,ty = target
    else:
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


def _bay(p,q):
    x,y = center(p)
    u,v = center(q)
    return (x+u)/2, (y+v)/2, .16 if x!=u else 6.16, .16 if y!=v else 6.16


def removed_bays():
    """Original full wall bays (centre X, centre Y, width, depth), world metres."""
    for p,q in _STATION_LINKS:
        yield _bay(p,q)


def removed_walls():
    """Exact (x,y,z,w,d,h,finish) instances to retire from the upper floor only."""
    for bay in removed_bays():
        yield from partition(*bay)


def walls():
    rng = Random(5101)
    # Branch on the original topology: treating a cut as an old opening would
    # roll a random partial return and shift every subsequent decoration.
    for (i,j),neighbors in _original_layout().items():
        x,y = center((i,j))
        if j==0:
            if i==0:
                for k in (-1,1):
                    yield from partition(k*2.55,EDGE,2.92,.19)
                yield 0,EDGE,3.39,8.03,.24,2.04,"wallpaper"
                yield 0,EDGE,1.36+1.02,2.32,.24,.03,"trim_zero"
            elif abs(i)==1:
                # Two metres of clear width, matching the station shell.
                yield from partition(4.5*i,EDGE,1.,.16)
                yield from partition(8.04*i,EDGE,2.08,.16)
                yield x,EDGE,2.52,2.,.16,.52,"paper_pale"
            else:
                yield from partition(x,EDGE,6.16,.16)
        if i==-9:
            yield from partition(x-3,y,.16,6.16)
        for a,b in ((1,0),(0,1)):
            if room((i,j)) or room((i+a,j+b)):
                continue  # The room perimeter owns both sides of the wall.
            if (i,j,a) in ((9,11,1),(9,6,1)) or (i,j,b)==(0,23,1):
                continue
            p,q = (i,j),(i+a,j+b)
            if q not in neighbors:
                if (p,q) not in _STATION_LINKS:
                    yield from partition(*_bay(p,q))
            elif patch(i,j) in ("tangle","suites") and rng.random()<.63:
                k = rng.choice((-1,1))
                span = rng.choice((1.2,1.72,2.03))
                yield from partition(x+3*a+k*b*(3-span*.5),y-3*b+k*a*(3-span*.5),
                                     .21 if a else span,span if a else .21)
        if room((i,j)):
            continue
        if patch(i,j)=="pillars" or (patch(i,j)!="long" and rng.random()<.29):
            width = .72 if patch(i,j)=="pillars" else rng.choice((.44,1.12,1.65))
            if not cuts((i,j)):
                yield from partition(x+1.76,y-1.84,width,.61)
        if patch(i,j)=="basin" or rng.random()<.11:
            yield x,y,2.59,6,.44,.38,"wallpaper"
            yield x,y,2.395,6,.46,.018,"trim_zero"
    yield from pit_walls()


def pit_walls():
    for i,j in sorted(CELLS):
        if not room((i,j)):
            continue
        x,y = center((i,j))
        for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
            other = i+a,j+b
            if room(other)==room((i,j)) or (room(other) and other<(i,j)):
                continue
            door = frozenset(((i,j),other)) in DOORS
            if door and room((i,j))==ROOMS[3]:
                # Centre the two thresholds on different strips, so the player
                # must turn inside the grid. Keep the cell-centre sweep clear.
                delta = 1 if i==3 else -1
                edges = ((-3,delta-1.55),(delta+1.55,3))
            else:
                edges = ((-3,-1.08),(1.08,3)) if door else ((-3,3),)
            for low,high in edges:
                shift = (low+high)/2 * (b if b else a)
                span = high-low
                yield from partition(x+3*a+shift*b,y-3*b+shift*a,
                                     .16 if a else span,span if a else .16)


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
        # Inner wall faces project 1 mm past the slab's cut, never on its top.
        # The outer half of each panel is buried in the surrounding floor.
        for a in (w-.009,e+.009):
            yield a,y,-bottom/2,.020,n-s,bottom
        for b in (s-.009,n+.009):
            yield x,b,-bottom/2,e-w,.020,bottom


def pit_exposure(x,y,layer):
    """Blend before the void fills the frame. No exposure jump at the lip."""
    if layer >= len(OFFSETS):
        return 0.
    x -= OFFSETS[layer]
    distance = max(0.,15-x,x-51,-143-y,y+111)
    return max(0.,1.-distance/8)


OFFSETS = (0.,-60.,0.)
LAYERS = range(4)


RETURNS = (((-24.,-171.),(30.,-201.)),
           ((30.,-171.),(-30.,-201.)),
           ((-30.,-183.),(30.,-213.)))


def ladders(layer):
    if layer in (1,2,3):
        yield from RETURNS[layer-1]


def soffits(layer):
    """Receding tile wells above each ceiling cut, never under the player's feet."""
    for w,e,s,n in OPENINGS:
        yield ((w+e)*.5+OFFSETS[layer-1], (s+n)*.5, HEIGHT+.045-layer*DEPTH,
               e-w+.04, n-s+.04, .04)


def undercroft():
    for i in range(3,9):
        for j in range(5,10):
            yield from slab((i,j),-.595,.81,"roof")


def scenery():
    yield from walls()
    from threshold_atrium import structure
    yield from structure()
    yield from undercroft()
    for side in (-1,1):
        yield from partition(57,-153+side*2.25,.2,1.5)
    import threshold_maze
    import threshold_ceiling
    from threshold_stack import landing
    for layer in LAYERS:
        for x,y,z,w,d,h,key in threshold_maze.scenery(layer):
            yield x,y,z-DEPTH*layer,w,d,h,key
        if layer:
            yield from landing(layer)
    for i,j in sorted(CELLS):
        x,y = center((i,j))
        yield from slab((i,j),-.095,.19,"carpet")
        yield from threshold_ceiling.fixtures(i,j,x,y)


def lights():
    from threshold_fluorescence import bulb
    for i,j in sorted(CELLS):
        x,y = center((i,j))
        # Shadowless fill above the tile plane keeps the hot spot off its underside.
        yield x,y,HEIGHT+.10,*bulb(i,j,patch(i,j))

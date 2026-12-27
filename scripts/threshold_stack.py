"""Level 0 landings, office supplies, service entries and descending returns."""
import math
import threshold as t
import threshold_furniture
import threshold_maze
from office_traces import TRACES
from ingress_sites import FINDS

# Each descending corridor exits the east side, drops 5 m over 8 m, then
# doubles back on the deeper layer through the next opening to the north.
RAMPS = (-153.,-171.,-189.)
PITCH = -math.degrees(math.atan2(t.DEPTH,8))
LENGTH = math.hypot(8,t.DEPTH)
CACHE = ((8,-126),(-42,-161),(41,-204))
GATES = ((-50,-120),(47,-182),(-38,-219))


def fixtures(layer):
    if not layer:
        return
    for i,(x,y) in enumerate(CACHE):
        yield "case", f"zero-{layer}-{i}", x,y
    for j in range(4):
        for i in range(4):
            key = f"annex-{layer}-{i}-{j}"
            site = TRACES.get(key) or FINDS.get(key)
            x,y = site.target if site else threshold_maze.center((3+i*8,3+j*8))
            yield "case", key, x,y
    for i,(x,y) in enumerate(GATES[:layer]):
        yield "gate", str(i), x,y


def ramp_parts():
    # Pitch in Unreal: positive local X points up for a positive pitch.
    run = 8.
    c, s = run/LENGTH, t.DEPTH/LENGTH
    reveal = .09
    # A pitched slab's vertical half-depth at fixed X is half-height / cos.
    # Start the visible top edge on the flat sill and bury the toe 12 mm.
    carpet = -.11+.09/c
    sill = .096
    crest = sill+reveal*s/c
    height = (crest-carpet+.012)*c
    # Translate from the top edge midpoint to the centre along its normal.
    skirt_x = 61+(reveal-height*s)/2
    skirt_z = (sill+crest-height*c)/2
    for layer,y in enumerate(RAMPS):
        base = -layer*t.DEPTH
        mid = base-t.DEPTH/2
        for z,key in ((-.11,"carpet"),(2.95,"acoustic")):
            yield 61,y,mid+z,LENGTH+.15,3.4,.18,key,PITCH
        for k in (-1,1):
            # Vertical paper ends at the jambs, not on a tilted plane. The
            # carpet and ceiling hide the unused triangles of the rectangle.
            bottom, top = base-t.DEPTH-.03, base+2.95
            yield 61,y+k*1.6,(bottom+top)/2,run,.16,top-bottom,"wallpaper",0.
            yield skirt_x,y+k*1.516,mid+skirt_z,LENGTH-reveal/c,.052,height,"skirting",PITCH
            # Project the flat ends 3 mm past the sloped face. Both cut
            # planes fit inside these returns without coincident faces.
            yield 57+reveal/2,y+k*1.5035,base+(sill-reveal)/2,reveal,.033,sill+reveal,"skirting",0.
            yield (65-reveal/2,y+k*1.5035,base-t.DEPTH+(crest-.02)/2,
                   reveal,.033,crest+.02,"skirting",0.)
        # All the cross-tees follow the slope. Measure the reveal normal to
        # the ceiling, not along world Z, to keep the lenses flush.
        tile = LENGTH / 16
        face = mid + 2.95 - .09*LENGTH/8
        for i in range(-7,8):
            yield 61+i*.5,y,face-i*t.DEPTH/16-.004,.012,3.04,.006,"trim_zero",PITCH
        for k in (-2,-1,1,2):
            yield 61,y+k*.60,face-.010,LENGTH,.012,.005,"trim_zero",PITCH
        for i in (-4.5,.5,4.5):
            yield (61+i*.5,y,face-i*t.DEPTH/16-.004,tile-.012,1.188,.005,
                   "ballast_dim" if i==.5 else "ballast",PITCH)


def landing(layer):
    base = -layer*t.DEPTH
    up = RAMPS[layer-1]
    down = RAMPS[layer] if layer<len(RAMPS) else None
    # The return rungs are in separate service bays, not inside the drops.
    for x in range(-54,55,6):
        for y in range(-87,-228,-6):
            shifted = x-t.OFFSETS[layer] if down else x
            cell = int(shifted/6),int((-87-y)/6)
            if down and t.cuts(cell):
                for a,b,z,w,d,h,key in t.slab(cell,-.095,.19,"carpet"):
                    yield a+t.OFFSETS[layer],b,base+z,w,d,h,key
            else:
                yield x,y,base-.095,6,6,.19,"carpet"
            above = int((x-t.OFFSETS[layer-1])/6),cell[1]
            if t.cuts(above):
                for a,b,z,w,d,h,key in t.slab(above,2.85,.14,"acoustic"):
                    yield a+t.OFFSETS[layer-1],b,base+z,w,d,h,key
                continue
            if (x,y) in t.RETURNS[layer-1]:
                # A recessed service hatch at the top of the steel rails.
                yield x-1.86,y,base+2.85,2.28,6,.14,"acoustic"
                yield x+1.86,y,base+2.85,2.28,6,.14,"acoustic"
                for side in (-1,1):
                    yield x,y+side*1.79,base+2.85,1.44,2.42,.14,"acoustic"
                    yield x,y+side*.60,base+2.77,1.52,.055,.045,"metal"
                    yield x+side*.74,y,base+2.77,.055,1.18,.045,"metal"
                yield x,y,base+2.98,1.54,1.26,.04,"ink"
                yield x+1.75,y,base+2.75,1.21,.59,.06,"ballast"
                continue
            yield x,y,base+2.85,6,6,.14,"acoustic"
            yield x,y,base+2.75,1.21,.59,.06,"ballast_dim" if (x-y+layer)%5==1 else "ballast"
            yield x,y,base+2.77,.017,6,.018,"trim_zero"
            yield x,y,base+2.77,6,.017,.018,"trim_zero"
    if down:
        for x,y,z,w,d,h,key in t.undercroft():
            yield x+t.OFFSETS[layer],y,base+z,w,d,h,key
        for x,y,z,w,d,h,key in t.pit_walls():
            yield x+t.OFFSETS[layer],y,base+z,w,d,h,key
    for x,y in t.ladders(layer):
        for k in (-1,1):
            yield x,y+k*1.16,base+.007,2.6,.05,.014,"amber"
    for k in (-1,1):
        yield k*29.5,-228,base+1.39,55,.19,2.78,"wallpaper"
    yield 0,-84,base+1.39,114,.19,2.78,"wallpaper"
    yield -57,-156,base+1.39,.19,144,2.78,"wallpaper"
    for y in range(-87,-228,-6):
        if y in (up+6,down):
            continue
        yield 57,y,base+1.39,.18,6,2.78,"wallpaper"
    # The open 6 m side wall bays narrow into 3 m portals.
    for y in (up+6,down):
        if y is not None:
            for side in (-1,1):
                yield 57,y+side*2.25,base+1.39,.2,1.5,2.78,"wallpaper"
    for x in range(-48,49,12):
        for y in (-93,-105,-147,-159,-177,-195,-213):
            if x==0 or y==-147 and x>36:
                continue
            width = (2,5,8)[(x//12+y+layer)%3]
            yield x,y,base+1.39,width,.55,2.78,"wallpaper"
            yield x,y,base+.06,width+.03,.58,.12,"skirting"
    for x,y,z,w,d,h,key in threshold_furniture.scenery():
        yield x,y-113,base+z,w,d,h,key
    # Level landing, return corridor and outside walls of the switchback.
    for z,key in ((-.1,"carpet"),(2.9,"acoustic")):
        yield 67,up+3,base+z,4,9.2,.2,key
        yield 61,up+6,base+z,8,3.2,.2,key
    for x,y,w,d in ((69,up+3,.18,9.3),(67,up-1.6,4,.18),(63,up+7.6,12,.18),
                    (61,up+4.4,8,.18),(65,up+3,.18,2.82)):
        yield x,y,base+1.4,w,d,2.8,"wallpaper"
    yield 67,up+3,base+2.74,1.2,.62,.04,"ballast"
    for kind,key,x,y in fixtures(layer):
        if kind=="gate":
            yield x,y,base+1.23,.21,2.1,2.46,"metal"
            yield x+.12,y,base+1.12,.06,1.65,2.24,"blue"
            yield x+.16,y,base+2.18,.04,1.55,.052,"amber"


def ramp_at(x,y,layer):
    if not 57<=x<=65:
        return None
    for index,mid in enumerate(RAMPS):
        if abs(y-mid)<1.6 and layer in (index,index+1):
            return index+(x-57)/8

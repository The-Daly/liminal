"""Editor-independent blocking. Coordinates and box dimensions are in meters."""
from collections import Counter
from dataclasses import dataclass

from expedition_dressing import scenery
from expedition_posts import scenery as post
import expedition_range as annex
from expedition_wings import scenery as wing
from foothold_cast import cast
from service_halls_plan import CELL, WINGS, build_plan
import threshold


HUB = (0, -72)
COOLER = (-3.59, -70.58)
START = threshold.START
DOOR_Y = -60
RANGE_CALL = (2.62, DOOR_Y-.43)
RECEIVING_ENTRY = (0., -5.)
EYE = 1.58
ZONES = {name: (x*CELL, y*CELL) for name, (x, y) in build_plan()[1].items()}
ZONES.update({name: (x*CELL, y*CELL) for name, (x, y) in WINGS.items()})
ZONES["hub"] = HUB
GATE = "hub_arrival_gate"
STABLE = "stable_extraction"
BOOTH = "hidden_ticket_booth_exit"
FLICKER = "flicker_corridor"
SMILER_CELL = (85,36)
EXIT_OFFSET = 5
TRADER = "npc_roster_the_turnstile"

LABELS = {
    "range": "TRAINING / BLUE COUNTER",
    GATE: "01 / RECEIVING",
    "main_service_spine": "02 / MAIN SPINE",
    "service_hall_north": "03 / NORTH",
    "fogged_storage_bay": "04 / STORES",
    "meg_archive_office": "05 / M.E.G.   ARCHIVE",
    FLICKER: "06 / FLICKER",
    "utility_room_cluster": "07 / UTILITIES",
    "bntg_broken_trader_kiosk": "08 / B.N.T.G.   EXCHANGE",
    "abandoned_theater_corner": "09 / THEATER",
    "crawlspace_route": "10 / CRAWLSPACE",
    "clippers_route_wall": "11 / CLIPPERS   ROUTE WALL",
    STABLE: "12 / SERVICE RETURN",
    BOOTH: "13 / TICKET BOOTH",
    "hub": "00   /   FIELD STATION",
    **{name: "BAY / " + name.upper() for name in WINGS},
}


@dataclass(frozen=True)
class Station:
    action: str
    key: str
    x: float
    y: float
    prompt: str
    detail: str = ""


def stations():
    yield Station("practice", "range", *annex.BENCH, "Borrow range pistol / 16 practice rounds")
    yield Station("deploy", "gate", 0, DOOR_Y, "Cycle bulkhead / deploy")
    yield Station("deploy", "training", *RANGE_CALL, "Deploy to training range")
    yield Station("deposit", "locker", -8, -75, "Deposit carried items")
    yield Station("refill", "cooler", *COOLER, "Refill bottle")
    yield Station("contribute", "board", -5, -65, "Fund Signal Lamp from storage")
    for zone, (x, y) in ZONES.items():
        if zone in (STABLE, BOOTH):
            yield Station("extract", zone, x+EXIT_OFFSET, y+7, "Return / Movie Ticket" if zone == BOOTH else "Stable return")
        elif zone not in ("hub", FLICKER):
            prompt = {
                "fogged_storage_bay": "Search storage cabinet",
                "utility_room_cluster": "Search security locker",
            }.get(zone, "Search cache")
            yield Station("loot", "arrival" if zone == GATE else zone, x-2, y-2, prompt)
    # Basic supplies along the long return corridor, away from room entrances.
    for index, (x, y) in enumerate([(-21, -26), (-30, -6), (-11, 17), (12, 30), (74, -8), (45, -28)]):
        yield Station("loot", f"side_{index}", x*CELL+2, y*CELL+2, "Search side locker")
    for row, x, y in residents():
        yield Station("talk", row["id"], x, y, row["name"], row["line"])


def residents():
    count = Counter()
    for row in cast():
        zone = row["zone"]
        x, y = ZONES[zone]
        slot = count[zone]
        count[zone] += 1
        offset = (-4, 4) if zone == "hub" else (-8, -5.7, -3.4, 2, 4.3, 6.6, 8.9)
        yield row, x + (6 if zone == "hub" else 2.7), y + offset[slot]


def floor():
    cells, _ = build_plan()
    cells.update((i, j) for i in (-1, 0, 1) for j in (-10, -9, -8))
    return cells


def strip_outage(i,j):
    return j == SMILER_CELL[1] and abs(i-SMILER_CELL[0]) <= 2


def door_site(i, j, a, b):
    return ((i*23 + j*43) % 19 + a - b) % 5 == 1


OPENINGS = {(-1,-10,0,-1), (0,-10,0,-1), (1,-10,0,-1), (-1,-9,-1,0)}


def service_doors():
    cells = floor()
    for i, j in sorted(cells):
        for a,b,yaw in ((1,0,180),(-1,0,0),(0,1,-90),(0,-1,90)):
            if (i+a,j+b) in cells or (i,j,a,b) in OPENINGS:
                continue
            if door_site(i,j,a,b):
                yield i*CELL + a*3.88, j*CELL + b*3.88, yaw


def shell(*, collision_only=False):
    cells = floor()
    for i, j in sorted(cells):
        x, y = i*CELL, j*CELL
        pattern = (i*23 + j*43) % 19
        yield x,y,-.1, CELL,CELL,.2, "concrete"
        yield x,y,4.5, CELL,CELL,.2, "roof"
        yield x,y-3.98,.003, CELL,.04,.006, "metal"
        yield x-3.98,y,.003, .04,CELL,.006, "metal"
        # Pools of light, drop beams and a continuous overhead cable tray.
        yield x,y,4.29, 2.6,.48,.19, "ink"
        for side in (-1, 1):
            tube = "amber" if pattern == 5 else "glow"
            if strip_outage(i,j):
                tube = "metal"
            yield x,y+.124*side,4.17, 2.4,.078,.06, "metal" if pattern == 7 and side < 0 else tube
            yield x+1.24*side,y,4.16, .08,.46,.082,"metal"
        yield x+2.9,y,4.16, .22,8,.22, "rust"
        yield x+3.2,y,4.16, .13,8,.13, "metal"
        if pattern % 3 == 0:
            yield x,y+3.78,4.10, 8,.34,.58, "concrete"
        for a,b in ((1,0),(-1,0),(0,-1),(0,1)):
            if (i,j,a,b) in OPENINGS:
                continue  # The adjoining room supplies its own partition.
            if (i+a,j+b) in cells:
                continue
            def panel(depth,z,width,thick,height,color):
                return (x+a*depth,y+b*depth,z,thick if a else width,width if a else thick,height,color)
            yield panel(4.1,2.2,8.2,.2,4.4,"bone" if pattern < 6 else "cement")
            yield panel(3.97,.54,8,.06,1.08,"olive")
            yield panel(3.935,1.15,8,.04,.09,"ochre")
            yield panel(3.93,.1,8,.09,.2,"ink")
            if door_site(i,j,a,b):
                yield panel(3.78,1.29,1.9,.20,2.58,"SetCollision" if collision_only else "metal")
        if all((i+a,j+b) in cells for a,b in ((1,0),(0,1),(1,1))):
            yield x+4,y+4,2.2,.62,.62,4.4,"cement"
            yield x+4,y+4,.54,.69,.69,1.08,"olive"
            yield x+4,y+4,1.21,.7,.7,.16,"ochre"


# Sealed inspection bay beyond the playable hub, never a walkable destination.
FITTING = (318, -252)
PRESETS = ("Patrol","Worker","Scout")


def fitting_bay():
    x,y = FITTING
    yield x-2,y,-.1,10,8,.2,"concrete"
    yield x-2,y,3.4,10,8,.2,"roof"
    yield x-7,y,1.7,.2,8,3.5,"ink"
    yield x+1.7,y,1.7,.2,8,3.5,"cement"
    yield x+1.56,y,.53,.08,8,1.06,"olive"
    yield x+1.5,y,1.06,.04,8,.04,"ochre"
    yield x+1.5,y,.08,.05,8,.16,"ink"
    for side in (-1,1):
        yield x-2,y+side*4,1.7,10,.2,3.5,"metal"
        yield x+1.4,y+side*1.72,1.57,.24,.26,3.24,"metal"
        yield x+1.27,y+side*1.72,1.5,.03,.052,1.86,"glow"
        yield x,y+side*.64,.004,1.32,.026,.008,"ochre"
        yield x+side*.64,y,.004,.026,1.32,.008,"ochre"
    for i in range(21):
        yield x+1.45,y-.92,i*.1+.01,.026,.14 if i%5==0 else .07,.011,"bone"


def structure(*, collision_only=False):
    import room_layout
    yield from room_layout.shell()
    yield from fitting_bay()
    yield from shell(collision_only=collision_only)
    for x,y,z,w,d,h,key in annex.scenery():
        yield x,y,z,w,d,h,"SetCollision" if collision_only else key
    # A sealed deployment throat and a separate storage alcove.
    for sign in (-1, 1):
        yield sign*2.8,DOOR_Y,2.2,2.4,.6,4.4,"metal"
        yield sign*1.7,DOOR_Y-.34,1.55,.18,.08,3.1,"amber"
        yield sign*1.38,-55,.012,.08,15,.02,"ochre"
    yield 0,DOOR_Y,3.75,3.2,.6,1.3,"ink"
    x,y = RANGE_CALL
    yield x,y+.05,1.53,.66,.14,.98,"ink"
    yield x,y-.03,1.54,.58,.04,.88,"blue"
    yield x,y-.06,1.69,.42,.025,.085,"mint"
    yield x,y-.07,1.42,.19,.042,.14,"metal"
    # Concrete backs to the two wallpapered side exits. Keep the outer
    # doorways in line with the office aisles, not the wider concourse grid.
    for side in (-1, 1):
        yield side*8,-83.96,3.33,8,.16,2.14,"cement"
        yield side*4.5,-83.96,1.13,1,.16,2.26,"cement"
        yield side*9.5,-83.96,1.13,5,.16,2.26,"cement"
    yield -4,-79.45,2.2,.2,2.9,4.4,"blue"
    yield -4,-71,2.2,.2,3,4.4,"blue"
    yield -5,-65,1.45,3,.38,2.9,"ink"
    for n in range(5):
        yield -6+n*.49,-65.22,1.5,.4,.05,.76 if n%2 else 1.2,"bone"
    for zone, (x,y) in ZONES.items():
        if zone not in ("hub", "crawlspace_route"):
            yield x,y,3.3,6,.16,.75,"ink"
            for dx in (-2.6,2.6):
                yield x+dx,y,4,.06,.06,.8,"metal"
        decor = wing(zone) if zone in WINGS else post(zone) + scenery(zone)
        for dx,dy,z,w,d,h,color in decor:
            yield x+dx,y+dy,z,w,d,h,"SetCollision" if collision_only else color
        if zone in (STABLE, BOOTH):
            x += EXIT_OFFSET
            for side in (-1,1):
                yield x+side*2,y+8,2.2,.4,6,4.4,"metal"
                yield x+side*1.75,y+5,1.8,.12,.14,3.6,"amber" if zone == BOOTH else "mint"
            yield x,y+10.8,2.2,4,.4,4.4,"teal"
            yield x,y+5,3.93,4,.4,.94,"ink"
            yield x,y+8,1.05,1.3,.7,2.1,"metal"
            yield x,y+7.62,1.46,.93,.08,.43,"mint"
        if zone == "crawlspace_route":
            yield x,y,3.48,22,22,1.84,"metal"
            yield x,y,2.51,1.1,.28,.08,"amber"
    for obj in stations():
        if obj.action == "loot":
            height = 1.94 if cabinet(obj.key) else .84
            yield obj.x,obj.y,height,.53,.18,.05,"amber"


def cabinet(key):
    return key in ("fogged_storage_bay","utility_room_cluster") or key.startswith("side_")


def service_props():
    """Name, model, floor position, yaw. Multiple pieces can share one inventory."""
    for i in range(6):
        yield f"range_{i}","Locker",annex.FIRING_LINE[0]+i*.82,42,90
    for obj in stations():
        x,y = obj.x,obj.y
        if obj.action == "deposit":
            for i in (-1,0,1):
                yield f"storage_{i}","Locker",x+i*.82,y,-90
        elif obj.action == "loot":
            if cabinet(obj.key):
                yield obj.key,"Locker",x,y,90
            else:
                yield obj.key,"Crate",x,y,90
                yield obj.key+"_case","SupplyBox",x+.78,y-.12,90


def furnished(signs):
    yield from threshold.scenery()
    yield from structure(collision_only=True)
    for x,y,z,yaw,_,color in signs:
        w,d = (.045,4) if yaw % 180 == 0 else (4,.045)
        yield x,y,z+.12,w,d,.65,"ink"
        yield x,y,z-.19,w,d,.055,color

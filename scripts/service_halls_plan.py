"""Deterministic Level 1 floor in 8 m cells. North is positive Y."""

import json
from pathlib import Path


CELL = 8.0
_SEED = Path(__file__).resolve().parents[1] / "data/seed/level_layouts.seed.json"
Point = tuple[int, int]

# Security training annex, outside the seed and optional wing registries.
RANGE: Point = (5, 4)

# Optional landmarks for the atlas and dressing, not gameplay zone IDs.
WINGS: dict[str, Point] = {
    "Sump Gallery": (-49, -10),
    "Lost Parcel Bay": (61, -47),
    "Relay Choir": (89, 30),
    "Condensate Court": (53, 10),
}

# Intermediate corners only. Each route starts and ends at its seed centers.
_BENDS = {
    "route_gate_to_spine": (
        (9, 0), (9, 6), (17, 6), (17, 1), (23, 1), (23, 9),
    ),
    "route_spine_to_north": (
        (28, 16), (22, 16), (22, 23), (34, 23), (34, 29), (30, 29),
    ),
    "route_north_to_archive": (
        (30, 42), (21, 42), (21, 48), (25, 48), (25, 55), (15, 55), (15, 59),
    ),
    "route_north_to_flicker": (
        (40, 34), (40, 40), (47, 40), (47, 32), (54, 32), (54, 42),
    ),
    "route_flicker_to_utility": (
        (68, 42), (68, 32), (74, 32), (74, 25), (70, 25), (70, 17), (78, 17),
    ),
    "route_utility_to_bntg": (
        (78, 0), (71, 0), (71, -8), (78, -8), (78, -17), (68, -17),
    ),
    "route_spine_to_theater": (
        (34, 9), (34, -2), (27, -2), (27, -14), (20, -14), (20, -20), (18, -20),
    ),
    "route_theater_to_crawlspace": (
        (18, -34), (24, -34), (24, -41), (19, -41), (19, -47), (28, -47),
    ),
    "route_crawlspace_to_clippers": (
        (38, -52), (38, -59), (46, -59), (46, -54), (54, -54), (54, -65),
    ),
    "route_crawlspace_to_hidden_exit": (
        (23, -52), (23, -55), (18, -55), (18, -60), (10, -60), (10, -66), (5, -66),
    ),
    # Fold the approach back north without touching the storage return.
    "route_gate_to_stable_extract": (
        (-6, 0), (-6, 3), (-9, 3), (-9, -9), (-16, -9), (-16, -26), (-26, -26),
        (-26, -14), (-34, -14), (-34, -6), (-23, -6), (-23, 1),
        (-14, 1), (-14, 10), (-5, 10), (-5, 17), (-20, 17),
        (-20, 11),
    ),
    "route_storage_to_stable_extract": (
        (-18, 31), (-18, 26), (-26, 26), (-26, 33), (-33, 33),
        (-33, 22), (-30, 22),
    ),
    "route_storage_to_north": (
        (-3, 31), (-3, 36), (7, 36), (7, 30), (18, 30), (18, 37), (25, 37), (25, 34),
    ),
}

# Local bypasses rejoin the same hall on the far side of a sight break.
_LOOPS = (
    ((-16, -16), (-10, -16), (-10, -23), (-16, -23)),
    ((-11, 31), (-11, 39), (-3, 39), (-3, 36)),
    ((22, 19), (16, 19), (16, 26), (25, 26), (25, 23)),
    ((58, 42), (58, 48), (65, 48), (65, 42)),
    ((78, 9), (69, 9), (69, 4), (78, 4)),
    ((18, -21), (11, -21), (11, -30), (18, -30)),
    ((38, -56), (33, -56), (33, -63), (42, -63), (42, -59)),
)

# Leave and rejoin one short stretch of the same hall. The room lies between
# the two arms, so neither entrance is a dead end or a cross-map shortcut.
_WING_LOOPS = (
    # Stable approach: the gallery runs north-south along the outer wall.
    ((-34, -13), (-39, -13), (-39, -18), (-45, -18), (-45, -14),
     (-49, -14), WINGS["Sump Gallery"], (-49, -4), (-42, -4), (-42, -7), (-34, -7)),
    # Southern circuit: enter from the loading aisle, leave through a side door.
    ((57, -31), (57, -36), (53, -36), (53, -43), (61, -43),
     WINGS["Lost Parcel Bay"], (67, -47), (67, -39), (62, -39), (62, -31)),
    # Flicker to utilities: a stepped outer run around a shorter return aisle.
    ((74, 31), (79, 31), (79, 36), (88, 36), (88, 34), (93, 34), (93, 30),
     WINGS["Relay Choir"], (84, 30), (84, 23), (80, 23), (80, 26), (74, 26)),
    # Off the spine-to-theater hall: stagger the approaches so the north
    # intake and east return meet at right angles inside the court.
    ((34, 7), (40, 7), (40, 13), (46, 13), (46, 18), (53, 18),
     WINGS["Condensate Court"], (60, 10), (60, 5), (53, 5), (53, 2),
     (46, 2), (46, -5), (39, -5), (39, 1), (34, 1)),
)

# Half-extents, in cells, for the less compact rooms and intermediate bays.
_ROOMS = {
    "main_service_spine": (4, 1),
    "service_hall_north": (2, 2),
    "fogged_storage_bay": (3, 2),
    "flicker_corridor": (4, 1),
    "utility_room_cluster": (2, 2),
    "abandoned_theater_corner": (3, 2),
    "Sump Gallery": (1, 2),
    "Lost Parcel Bay": (2, 1),
}
_BAYS = (
    ((-21, -26), 2, 1), ((-30, -6), 1, 1), ((-11, 17), 2, 1),
    ((-33, 27), 1, 1), ((12, 30), 1, 1), ((21, 45), 1, 1),
    ((69, 6), 1, 1), ((74, -8), 1, 1), ((45, -28), 1, 2),
    ((33, -60), 1, 1),
)


def _hall(cells: set[Point], *points: Point) -> None:
    for (x, y), (u, v) in zip(points, points[1:]):
        if x != u and y != v:
            raise ValueError(f"Non-cardinal hall: {(x, y)} to {(u, v)}")
        cells.update((i, j) for i in range(min(x, u), max(x, u) + 1)
                     for j in range(min(y, v), max(y, v) + 1))


def _room(cells: set[Point], center: Point, rx: int, ry: int) -> None:
    x, y = center
    cells.update((i, j) for i in range(x - rx, x + rx + 1)
                 for j in range(y - ry, y + ry + 1))


# Two parallel throats north of Receiving rejoin on the same side of the
# expedition. Preserve all existing journeys rather than linking distant hubs.
DECK = frozenset((x,y) for x in range(-3,20) for y in range(10,17))
APRON = frozenset((x,y) for x in range(1,14) for y in range(17,25))
INTAKES = frozenset((x,y) for x in (-3,-1) for y in range(1,10)) - {(-1,1)}
GALLERY = DECK | APRON | INTAKES


def _base_plan() -> tuple[set[Point], dict[str, Point]]:
    """Build the original corridors and hub stem independently of optional wings."""
    layouts = json.loads(_SEED.read_text(encoding="utf-8"))
    layout = next(row for row in layouts if row["level_id"] == "level1_service_halls")
    zones = {}
    cells = set()
    for zone in layout["zones"]:
        name, pos = zone["zone_id"], zone["center_meters"]
        zones[name] = (round(pos["x"] / CELL), round(pos["y"] / CELL))
        _room(cells, zones[name], *_ROOMS.get(name, (1, 1)))

    for route in layout["routes"]:
        _hall(cells, zones[route["from_zone_id"]], *_BENDS[route["route_id"]],
              zones[route["to_zone_id"]])

    # Southern loop in the layout guide; keep the two hidden branches separate.
    _hall(cells, zones["abandoned_theater_corner"], (28, -26), (28, -19),
          (36, -19), (36, -35), (45, -35), (45, -24), (48, -24), (48, -16), (56, -16),
          (56, -31), (63, -31), (63, -24), zones["bntg_broken_trader_kiosk"])
    for loop in _LOOPS:
        _hall(cells, *loop)
    for center, rx, ry in _BAYS:
        _room(cells, center, rx, ry)

    # The hub owns the space south of this isolated six-cell stem.
    x, y = zones["hub_arrival_gate"]
    _hall(cells, (x, y), (x, y - 7))
    if cells & GALLERY:
        raise ValueError("Receiving gallery overlaps the existing halls")
    cells.update(GALLERY)
    return cells, zones


def build_plan() -> tuple[set[Point], dict[str, Point]]:
    """Return the complete walkable floor and only the original seed centers."""
    cells, zones = _base_plan()
    for loop in _WING_LOOPS:
        _hall(cells, *loop)
    for name, center in WINGS.items():
        _room(cells, center, *_ROOMS.get(name, (1, 1)))

    # One northbound entrance from Receiving's first eastbound straight.
    # Enter behind the firing line, not across the practice lanes.
    x, y = RANGE
    _hall(cells, (x - 2, 0), (x - 2, y - 1))
    _room(cells, RANGE, 2, 1)
    return cells, zones

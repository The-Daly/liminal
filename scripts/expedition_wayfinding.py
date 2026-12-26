"""Wall-mounted transit arrows, in world meters, for the Service Halls."""

from collections import defaultdict, deque

import expedition_scene as scene
from service_halls_plan import CELL, GALLERY, WINGS, build_plan


_NAMES = {
    "hub_arrival_gate": "RECEIVING",
    "main_service_spine": "SPINE",
    "service_hall_north": "NORTH",
    "fogged_storage_bay": "STORES",
    "meg_archive_office": "ARCHIVE",
    "flicker_corridor": "FLICKER",
    "utility_room_cluster": "UTILITIES",
    "bntg_broken_trader_kiosk": "EXCHANGE",
    "abandoned_theater_corner": "THEATER",
    "crawlspace_route": "CRAWLSPACE",
    "clippers_route_wall": "ROUTE WALL",
    "stable_extraction": "STABLE",
}
_YAW = {(1, 0): 0, (0, 1): 90, (-1, 0): 180, (0, -1): -90}
_LIMIT = 125


def _distances(graph, start):
    distance = {start: 0}
    queue = deque([start])
    while queue:
        here = queue.popleft()
        for neighbor in graph[here]:
            if neighbor not in distance:
                distance[neighbor] = distance[here] + 1
                queue.append(neighbor)
    return distance


def _walls(cells):
    # Index the eye-height solids by cell so closed door inserts, not a copy
    # of the shell's pattern formula, decide which walls are usable.
    walls = []
    solids = defaultdict(list)
    for x, y, z, w, d, h, color in scene.structure():
        if z + h / 2 < 1.25 or z - h / 2 > 2.35:
            continue
        if h == 4.4 and max(w, d) >= CELL and color in ("bone", "cement"):
            walls.append((x, y, w, d))
            continue
        for i in range(round((x - w / 2) / CELL), round((x + w / 2) / CELL) + 1):
            for j in range(round((y - d / 2) / CELL), round((y + d / 2) / CELL) + 1):
                solids[i, j].append((x, y, w, d))

    for x, y, w, d in walls:
        for nx, ny in _YAW:
            if bool(nx) != (w < d):
                continue
            i = round((x + nx * (CELL + w) / 2) / CELL)
            j = round((y + ny * (CELL + d) / 2) / CELL)
            if (i, j) not in cells or (i - nx, j - ny) in cells:
                continue
            # Keep a full panel-width clear from the wall to the viewer.
            cx, cy = i * CELL - nx * 2, j * CELL - ny * 2
            if any(abs(a - cx) < 2.2 + aw / 2 and abs(b - cy) < 2.2 + bd / 2
                   for a, b, aw, bd in solids[i, j]):
                continue
            yield (i, j), (nx, ny), (x + nx * (w / 2 + .025), y + ny * (d / 2 + .025))


def _legend(left, right, priority):
    # Prefer a named landmark at its approach, otherwise show Stable whenever
    # possible. Never shorten a wing name to squeeze in a second destination.
    def choose(options):
        return next((key for key in (priority, "STABLE") if key in options),
                    next(iter(options), ""))

    a, b = choose(left), choose(right)
    if a and b and a != b:
        for text in (f"< {a} | {b} >", f"<{a}  {b}>"):
            if len(text) <= 20:
                return text
    if not b or a == priority or (b != priority and a == "STABLE"):
        return f"< {a}"
    return f"{b} >"


def signs() -> list[tuple]:
    """Return (x, y, z, outward yaw, text, palette key) for each clear wall."""
    cells, zones = build_plan()
    graph = {(x, y): [(x + a, y + b) for a, b in _YAW if (x + a, y + b) in cells]
             for x, y in cells}
    goals = {label: zones[key] for key, label in _NAMES.items()}
    wings = {name.upper(): point for name, point in WINGS.items()}
    goals.update(wings)
    routes = {label: _distances(graph, goal) for label, goal in goals.items()}

    # Interior room grids aren't hundreds of intersections. Sign the narrow
    # throats instead, plus the wall across from the first entry at Receiving.
    wide = {(x, y) for x, y in cells for a in (-1, 1) for b in (-1, 1)
            if (x + a, y) in cells and (x, y + b) in cells and (x + a, y + b) in cells}
    first = (0, 1)
    faces = defaultdict(list)
    for point, normal, xy in _walls(cells):
        if point in wide and point != first and point not in GALLERY:
            continue
        if point[0] == 0 and point[1] <= -6:
            continue  # No plates beside the resealing deployment bulkhead.
        x, y = point
        nx, ny = normal
        # Viewer looks along -normal. In UE camera-right is +90 degrees
        # from forward, so the right step is (ny, -nx), not (-ny, nx).
        def destinations(step):
            return sorted((name for name, dist in routes.items()
                           if dist.get(step, float("inf")) < dist[point]),
                          key=lambda name: routes[name][point])

        left = destinations((x - ny, y + nx))
        right = destinations((x + ny, y - nx))
        if left or right:
            faces[point].append((left, right, xy, _YAW[normal]))

    result = []
    gap = dict.fromkeys(cells, len(cells))

    def place(point, priority=None):
        def rank(face):
            left, right = face[:2]
            return (priority in left + right, "STABLE" in left + right, bool(left and right))

        left, right, (x, y), yaw = max(faces.pop(point), key=rank)
        text = _legend(left, right, priority)
        color = "amber" if any(name in text for name in wings) else "glow"
        if "STABLE" in text:
            color = "mint"
        result.append((x, y, 1.85, yaw, text, color))
        # Incremental multi-source distance: only flood newly closer cells.
        gap[point] = 0
        queue = deque([point])
        while queue:
            here = queue.popleft()
            for neighbor in graph[here]:
                if gap[neighbor] > gap[here] + 1:
                    gap[neighbor] = gap[here] + 1
                    queue.append(neighbor)

    if first in faces:
        place(first)
    for name, dist in routes.items():
        approaches = [p for p in faces if gap[p] >= 3 and dist[p] <= 9
                      and any(name in a + b for a, b, *_ in faces[p])]
        if approaches:
            place(min(approaches, key=lambda p: (abs(dist[p] - 5), p)), name)

    # Give every narrow fork a plate, moving down the hall past closed doors.
    # The unnamed booth also gets a way back, never an inbound arrow.
    forks = sorted(p for p in cells - wide if len(graph[p]) >= 3)
    for fork in [zones[scene.BOOTH]] + forks:
        if gap[fork] <= 2:
            continue
        distance = _distances(graph, fork)
        near = min(faces, key=lambda p: (distance[p], p))
        place(near)

    # Just inside each wing entrance, identify the detour without replacing
    # the recovery plate at the junction itself.
    for name in wings:
        route = routes[name]
        for fork in sorted(forks, key=route.get)[:2]:
            distance = _distances(graph, fork)
            entry = [p for p in faces if 2 <= distance[p] <= 5 and gap[p] >= 2
                     and route[p] + distance[p] == route[fork]
                     and any(name in a + b for a, b, *_ in faces[p])]
            if entry:
                place(min(entry, key=distance.get), name)

    for p in sorted(faces):
        if gap[p] >= 6 and any(q in wide for q in graph[p]):
            place(p)

    # Fill the longest remaining unsigned walking intervals, not aerial gaps.
    while faces and len(result) < _LIMIT:
        p = max(faces, key=lambda cell: gap[cell])
        if gap[p] < 6:
            break
        place(p)
    return result

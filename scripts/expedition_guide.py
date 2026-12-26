"""Tester-only directions on the Service Halls floor. No Unreal dependencies."""

import math
from collections import deque

if __package__:
    from .service_halls_plan import CELL, RANGE, WINGS, Point, build_plan
else:
    from service_halls_plan import CELL, RANGE, WINGS, Point, build_plan


# Follow the southern circuit, then the north halls back to the stable door.
_TOUR = (
    "hub_arrival_gate", "main_service_spine", "abandoned_theater_corner",
    "crawlspace_route", "clippers_route_wall", "hidden_ticket_booth_exit",
    "bntg_broken_trader_kiosk", "utility_room_cluster", "flicker_corridor",
    "service_hall_north", "meg_archive_office", "fogged_storage_bay",
    "stable_extraction",
)
_LOOKAHEAD = 3
_ARRIVAL = 0.75 * CELL


class Guide:
    """Reuse one guide per tester so routes and steering remain stable across ticks."""

    def __init__(self, markers=None):
        self._floor, self._zones = build_plan()
        self._zones.update(WINGS)
        self._tour = [name for name in _TOUR if name in self._zones]
        self._tour.extend(name for name in self._zones if name not in _TOUR)
        self._zones["range"] = (RANGE[0] - 2, RANGE[1])
        if markers:
            self._zones.update(markers)
        self._routes = {}
        self._last = None
        self._approach = None

    def next_target(self, target: str) -> str:
        """Start at arrival for an unset or obsolete marker."""
        if target not in self._tour:
            return self._tour[0]
        return self._tour[(self._tour.index(target) + 1) % len(self._tour)]

    def _route(self, goal: Point) -> dict[Point, tuple[Point, int]]:
        # Reverse BFS: every cell gets a stable next step and remaining edge count.
        if goal not in self._routes:
            route = {goal: (goal, 0)}
            queue = deque([goal])
            while queue:
                x, y = here = queue.popleft()
                steps = route[here][1] + 1
                for cell in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if cell in self._floor and cell not in route:
                        route[cell] = (here, steps)
                        queue.append(cell)
            self._routes[goal] = route
        return self._routes[goal]

    def _lookahead(self, start: Point, route: dict[Point, tuple[Point, int]]) -> Point:
        # Require the entire small rectangle to be floor. This covers off-center
        # players too, and rejects diagonals grazing the inside of an L bend.
        aim = start
        for _ in range(min(_LOOKAHEAD, route[start][1])):
            candidate = route[aim][0]
            left, right = sorted((start[0], candidate[0]))
            bottom, top = sorted((start[1], candidate[1]))
            if any((i, j) not in self._floor for i in range(left, right + 1)
                   for j in range(bottom, top + 1)):
                break
            aim = candidate
        return aim

    def hint(self, x: float, y: float, yaw: float, target: str) -> str:
        """Return relative steering and remaining walk in meters, using UE yaw."""
        if target not in self._zones:
            return "Unknown target"
        if not all(map(math.isfinite, (x, y, yaw))):
            return "Position unavailable"

        goal = self._zones[target]
        route = self._route(goal)

        def distance(cell):
            return math.hypot(cell[0] * CELL - x, cell[1] * CELL - y)

        start = (math.floor(x / CELL + 0.5), math.floor(y / CELL + 0.5))
        approach = self._approach
        self._approach = None
        if start not in self._floor:
            # Recover onto floor first; don't steer through walls to a later bend.
            aim = min(self._floor, key=lambda p: (distance(p), p))
            if aim not in route:
                return "No route"
            meters = distance(aim) + route[aim][1] * CELL
        elif start not in route:
            return "No route"
        elif distance(goal) <= _ARRIVAL:
            self._last = None
            return "On site"
        else:
            first, steps = route[start]
            meters = distance(first) + (steps - 1) * CELL
            aim = self._lookahead(start, route)
            # Commit to a blind turn only after clearing the entry edge.
            # A wobble on that edge should not alternate "Ahead" and "Turn".
            if approach == (target, start) and distance(start) > CELL * 0.4:
                aim = start
            self._approach = (target, aim)

        bearing = math.degrees(math.atan2(aim[1] * CELL - y, aim[0] * CELL - x))
        delta = (bearing - yaw + 180) % 360 - 180
        # Hysteresis prevents small camera movements from toggling the label.
        ahead = 25 + (5 if self._last == (target, "Ahead") else 0)
        behind = 155 - (5 if self._last == (target, "Turn around") else 0)
        if abs(delta) <= ahead:
            label = "Ahead"
        elif abs(delta) >= behind:
            label = "Turn around"
        else:
            # UE positive yaw rotates from +X toward camera-right (+Y).
            label = "Turn right" if delta > 0 else "Turn left"
        self._last = (target, label)
        return f"{label} | {round(meters)} m"

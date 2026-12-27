"""Optional Convergence stops on the upper office floor. World units are metres."""
from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from math import dist

if __package__:
    from . import threshold
else:
    import threshold


@dataclass(frozen=True)
class Site:
    name: str
    x: float
    y: float
    approach: tuple[float, float]
    cell: tuple[int, int]


# Each approach looks straight at the backing wall, off the through aisle.
SITES = (
    Site("Blind Bay", -13.1, -119.1, (-13.1, -117.5), (-2, 5)),
    Site("Square Lights", 14.1, -97.9, (12.5, -97.9), (2, 2)),
    Site("Long Turn", -8.1, -154.1, (-6.5, -154.1), (-1, 11)),
)
RETURN = (0., -87.)


@lru_cache(maxsize=4)
def _routes(goal):
    """One reverse search per destination. Never route across a cut floor."""
    graph = threshold.layout()
    toward = {goal: None}
    queue = deque([goal])
    while queue:
        cell = queue.popleft()
        for other in sorted(graph[cell]):
            if other not in toward and not threshold.cuts(other):
                toward[other] = cell
                queue.append(other)
    return toward


# Key directions to physical features, not to an assumed camera heading.
_CUES = {
    ((0, 6), (0, 5)): "Keep the desk on your right until the T.",
    ((0, 5), (0, 4)): "Walk away from the desk to the T.",
    ((0, 4), (-1, 4)): "With the desk behind you, go right at the T.",
    ((-1, 4), (-2, 4)): "Take the second right counting from the T.",
    ((-2, 4), (-2, 5)): "Enter the second recess from the desk aisle.",
    ((-2, 5), (-2, 4)): "Leave the recess and turn left.",
    ((-2, 4), (-1, 4)): "Pass the other recess on your left.",
    ((-1, 4), (0, 4)): "Head back to the desk junction.",
    ((0, 4), (1, 4)): "With the desk behind you, go left at the T.",
    ((1, 4), (1, 3)): "Take the first right from the desk junction.",
    ((1, 3), (1, 2)): "Cross the junction to the wall by the tape.",
    ((1, 2), (2, 2)): "Take the short bay opposite the striped tape.",
    ((2, 2), (1, 2)): "Leave the square lights toward the striped tape.",
    ((1, 2), (0, 2)): "Take the arm with the striped tape.",
    ((0, 2), (0, 1)): "Follow the striped tape toward the station.",
    ((0, 1), (0, 0)): "Stop just before the station doorway.",
    ((0, 0), (0, 1)): "Walk back against the floor arrows.",
    ((0, 2), (1, 2)): "Turn away from the tape at the bend.",
    ((1, 2), (1, 3)): "Take the gap between the tape and square lights.",
    ((1, 3), (1, 4)): "Cross the junction toward the desk aisle.",
    ((1, 4), (0, 4)): "Turn toward the desk junction, past the pier.",
    ((0, 4), (0, 5)): "Take the stem of the T toward the desk.",
    ((0, 5), (0, 6)): "Head for the desk and filing cabinet.",
    ((0, 11), (-1, 11)): "Sofa behind you, take the left before the long hall.",
    ((-1, 11), (0, 11)): "Leave the bend and turn toward the sofa.",
}


def route_hint(x, y, site):
    """Describe the next leg on foot; None selects the station return."""
    goal = site.cell if site else threshold.LANDING
    here = (round(x / threshold.STEP), round((RETURN[1] - y) / threshold.STEP))
    if here == goal:
        if site:
            return f"Look for the beacon by the wall in {site.name}."
        if dist((x, y), RETURN) <= 1.6:
            return "Field station return."
        return "Stop on the carpet just before the station doorway."

    toward = _routes(goal)
    if here not in toward:
        if here in threshold.CELLS and threshold.cuts(here):
            return "Return to solid carpet before following the route."
        return "Return to the upper office bays."

    step = toward[here]
    if (here, step) in _CUES:
        return _CUES[here, step]
    i, j = here
    if i == 0 and step == (0, j + 1) and 6 <= j <= 10:
        if j < 8:
            return "Keep the desk on your left and walk toward the sofa."
        return "From the sofa, take the last left before the long hall."
    if i == 0 and step == (0, j - 1) and 7 <= j <= 11:
        return "Follow the sofa aisle back to the filing cabinet."

    # Away from the familiar bays, describe the shape of the next passage.
    dx, dy = step[0] - i, step[1] - j
    end = step
    while toward[end] == (end[0] + dx, end[1] + dy):
        end = toward[end]
    metres = round(dist((x, y), threshold.center(end)))
    if end == goal:
        name = site.name if site else "the station"
        return f"Follow this aisle to {name}, about {metres} m."
    a, b = toward[end]
    # Grid rows increase opposite world Y.
    turn = "left" if dx * (b - end[1]) > dy * (a - end[0]) else "right"
    return f"Take the aisle that turns {turn} in about {metres} m."

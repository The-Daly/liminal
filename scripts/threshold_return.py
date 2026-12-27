"""Optional station bearings for the upper Level 0 annex only, in world metres."""
from collections import deque
from functools import lru_cache
from random import Random

import threshold_maze as maze


@lru_cache(maxsize=1)
def _parents():
    graph, _, _ = maze._plan(0, Random(maze._SEEDS[0]))
    parents = {maze.ENTRY: None}
    queue = deque([maze.ENTRY])
    while queue:
        cell = queue.popleft()
        for other in sorted(graph[cell]):
            if other not in parents:
                parents[other] = cell
                queue.append(other)
    return parents


def waypoint(x, y):
    """Give control back to the small-office guide after crossing the north seam."""
    if not (maze.WEST < x < maze.EAST and maze.SOUTH < y <= maze.NORTH):
        return None
    cell = (int((x-maze.WEST)/maze.STEP), int((maze.NORTH-y)/maze.STEP))
    cx, cy = maze.center(cell)
    if cell == maze.ENTRY:
        # The court occupies the east side of the x=1.25 partition. Line up
        # with its only gap before crossing it, then clear the jamb before turning.
        if x >= 1.25 and abs(y-cy) >= .45:
            return x, cy
        if abs(x-cx) >= .45:
            return cx, cy
        # Aim just beyond the exit so the bearing is defined on the seam too.
        return cx, maze.NORTH+1

    gx, gy = maze.center(_parents()[cell])
    if (gx == cx and abs(x-cx) < .45) or (gy == cy and abs(y-cy) < .45):
        return gx, gy
    return cx, cy

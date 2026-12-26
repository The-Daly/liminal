"""Shared contact resolver for the Patrol bench, range dummy and warned Stalker strikes.

Callers supply independent health and coverage. The CLI comparison uses fresh
fixtures, not player saves or crew targets.
"""
from math import isfinite
from typing import NamedTuple

from character_coverage import VOLUMES, gear_contacts
from character_health import Health, ZONE_TO_POOL
from character_regions import region_contacts


# Deliberately dimensionless test fixtures, not equipment ratings or balance.
HARD = {"front", "extended_front", "back", "side_l", "side_r", "helmet"}
SOFT = {"soft_front", "soft_back", "soft_l", "soft_r", "neck", "groin", "visor"}
COST = {**dict.fromkeys(HARD, 2), **dict.fromkeys(SOFT, 1)}


class Contact(NamedTuple):
    zone: str
    layers: tuple[str, ...]
    lost: float


def resolve(health: Health, start, end, equipped, *, points, budget, friendly, squad):
    """Merge geometry by entry fraction and emit at most one record per HP pool.

    A fixture token pays for crossing a soft surface or continuing beyond a
    pool. A rigid surface needs two. A stopped contact has no continuation.
    """
    if type(friendly) is not bool or type(squad) is not bool:
        raise ValueError("Explicit team flags required")
    if friendly or squad:
        return []
    if type(points) not in (int, float) or not isfinite(points) or points < 0:
        raise ValueError("Invalid test points")
    if type(budget) is not int or budget < 0:
        raise ValueError("Invalid fixture budget")
    if not equipped <= VOLUMES.keys() or {"front","extended_front"} <= equipped:
        raise ValueError("Unknown or conflicting equipment")

    layers = iter(gear_contacts(start,end,equipped))
    layer = next(layers,None)
    seen, results = set(), []
    for t, zone in region_contacts(start,end):
        pool = ZONE_TO_POOL[zone]
        if pool in seen:
            continue
        seen.add(pool)
        crossed = []
        stopped = False
        while layer and layer[0] <= t:
            key = layer[1]
            crossed.append(key)
            if budget < COST[key]:
                points = 0 if key in HARD else points * .2
                stopped = True
                break
            budget -= COST[key]
            points *= .75
            layer = next(layers,None)
        lost = health.apply(zone,points,friendly=friendly,squad=squad)
        results.append(Contact(zone,tuple(crossed),lost))
        if stopped or not budget or not points:
            break
        budget -= 1
        points *= .5
    return results


def compare():
    """Repeat a synthetic probe with independent fixtures, never a player save."""
    for kit in (set(), {"soft_front"}, {"soft_front","front"}, {"soft_front","extended_front"}):
        yield resolve(Health(),(-.5,0,1.07),(.5,0,1.07),kit,points=20,budget=0,
                      friendly=False,squad=False)[0]


if __name__ == "__main__":
    for result in compare():
        print(result)

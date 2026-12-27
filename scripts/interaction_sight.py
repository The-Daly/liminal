"""Aim volumes in metres. Distance is measured along the camera's unit ray."""
from math import inf


def entry(eye, forward, center, half):
    """First point in front of the lens inside the box, or infinity on a miss."""
    near, far = 0., inf
    for origin, delta, midpoint, radius in zip(eye, forward, center, half):
        offset = midpoint - origin
        if abs(delta) < 1e-7:
            if abs(offset) > radius:
                return inf
            continue
        a, b = (offset-radius)/delta, (offset+radius)/delta
        near, far = max(near, min(a, b)), min(far, max(a, b))
        if near > far:
            return inf
    return near


def station_boxes(p, cabinet):
    """Match the service prop and crew proxies, not the floating signage."""
    x, y = p.x, p.y
    if p.action == "suite":
        yield p.center, p.half
    elif p.key.startswith("hq_"):
        from meg_plan import SITES
        _, center, half, _ = SITES[p.key]
        yield center, half
    elif p.action == "talk":
        # The 49 cm crew cylinder reaches 1.66 m. At eye height its front
        # must be part of the target, not an occluder in front of the face.
        yield (x, y, .83), (.25, .25, .83)
        yield (x, y, 1.63), (.16, .16, .17)
    elif p.action == "deposit":
        for offset in (-.82, 0., .82):
            yield (x+offset, y, .94), (.39, .29, .94)
    elif p.action == "loot":
        if cabinet(p.key):
            yield (x, y, .94), (.39, .29, .94)
        else:
            yield (x, y, .39), (.405, .41, .39)
            yield (x+.78, y-.12, .20), (.30, .215, .20)
    elif p.action == "resupply":
        yield (x, y, .92), (.56, .42, .23)
    elif p.action == "deploy" and p.key == "training":
        yield (x, y, 1.53), (.33, .10, .49)
    elif p.action == "deploy":
        yield (x, y, 1.55), (1.60, .20, 1.55)
    elif p.action == "refill":
        yield (x, y, .88), (.25, .24, .88)
    elif p.action == "contribute":
        yield (x, y, 1.45), (1.5, .29, 1.45)
    elif p.action == "extract":
        yield (x, y+1., 1.05), (.65, .48, 1.05)
    elif p.action == "practice":
        yield (x, y+1.50, .62), (2.6, .70, .62)
    elif p.action == "dispatch":
        yield (x, y, 1.), (.56, 1.75, 1.)


def nearest(eye, forward, candidates, cabinet):
    """Resolve overlapping targets by depth under the reticle, not by pawn distance."""
    closest, distance = None, inf
    for place in candidates:
        for center, half in station_boxes(place, cabinet):
            hit = entry(eye, forward, center, half)
            if hit < distance:
                closest, distance = place, hit
    return closest, distance

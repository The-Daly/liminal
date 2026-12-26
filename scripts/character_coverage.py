"""Synthetic Patrol fitting lab only. No anatomy, protection ratings or gameplay.

All coordinates are character-local meters, feet at Z=0, forward -X, wearer
left +Y. VOLUMES maps removable gear IDs to unions of closed convex prisms.
Prism.axis is the extrusion index (0=X, 1=Y, 2=Z); lo/hi are absolute bounds.
The outline is counterclockwise in the remaining coordinates in XYZ order.
For mesh previews, rings() gives corresponding XYZ vertices at lo and hi;
both rings preserve outline order (not outward cap winding).

gear_contacts(start_xyz, end_xyz, equipped) takes a finite segment and a set
of IDs. It returns (t, gear_id) pairs, where contact = start + t * (end - start)
and 0 <= t <= 1. coverage(...) returns just the IDs in that same order.
Each intersected ID appears once, by first contact from start, then registry
order on ties. Boundary touches, endpoints and starts inside (t=0) count.
A zero-length segment is a point query. Unknown IDs are ignored. Both front
variants can be queried together for comparisons; no loadout rules apply.
"""

from math import hypot, isfinite
from typing import NamedTuple


Point = tuple[float, float, float]


class Prism(NamedTuple):
    axis: int
    lo: float
    hi: float
    outline: tuple[tuple[float, float], ...]

    def rings(self):
        return tuple(tuple(p[:self.axis] + (depth,) + p[self.axis:] for p in self.outline)
                     for depth in (self.lo, self.hi))


def _panel(axis, lo, hi, *rows):
    """Symmetric silhouette from ascending (height, half-width) rows."""
    return Prism(axis, lo, hi, tuple((w, z) for z, w in rows)
                 + tuple((-w, z) for z, w in reversed(rows)))


# Patrol coat, webbing bib, belt and pack pad are the visual anchors. The
# larger backing panels deliberately remain visible around the rigid cuts.
_SIDE = ((1.105, .062), (1.135, .082), (1.235, .082), (1.275, .048))
_WRAP = ((1.045, .082), (1.10, .114), (1.275, .114), (1.325, .065))
_COLLAR = ((1.415, .102), (1.49, .102), (1.53, .077))
_EAR = ((1.645, .044), (1.686, .078), (1.728, .09), (1.765, .055))
_LENS_LEFT = ((-.13, .03), (-.106, .03), (-.044, .074), (-.044, .09), (-.09, .076))

VOLUMES: dict[str, tuple[Prism, ...]] = {
    "front": (_panel(0, -.184, -.161, (1.125, .105), (1.15, .126),
                     (1.305, .126), (1.38, .076)),),
    "extended_front": (_panel(0, -.184, -.161, (1.015, .085), (1.085, .135),
                              (1.29, .135), (1.38, .076)),),
    "back": (_panel(0, .153, .178, (1.085, .112), (1.115, .132),
                    (1.33, .132), (1.397, .085)),),
    "side_l": (_panel(1, .202, .222, *_SIDE),),
    "side_r": (_panel(1, -.222, -.202, *_SIDE),),
    "soft_front": (_panel(0, -.161, -.136, (1.045, .135), (1.09, .16),
                          (1.29, .16), (1.355, .137), (1.40, .095)),),
    "soft_back": (_panel(0, .13, .153, (1.055, .138), (1.10, .158),
                         (1.32, .158), (1.415, .095)),),
    "soft_l": (_panel(1, .179, .202, *_WRAP),),
    "soft_r": (_panel(1, -.202, -.179, *_WRAP),),
    "neck": (
        _panel(0, -.119, -.092, *_COLLAR),
        _panel(0, .092, .119, *_COLLAR),
        _panel(1, .088, .116, *_COLLAR),
        _panel(1, -.116, -.088, *_COLLAR),
    ),
    "groin": (_panel(0, -.19, -.15, (.785, .045), (.942, .115), (1.03, .115)),),
    # Swept crown, nape and ear returns follow model_respirator's Patrol
    # silhouette. Do not fill the open face below the brow.
    "helmet": (
        _panel(1, -.093, .093, (1.696, .124), (1.73, .118),
               (1.775, .092), (1.806, .032)),
        _panel(0, .079, .115, (1.636, .062), (1.69, .092), (1.735, .092)),
        _panel(1, .082, .107, *_EAR),
        _panel(1, -.107, -.082, *_EAR),
    ),
    "visor": (
        _panel(0, -.13, -.106, (1.632, .03), (1.704, .03)),
        Prism(2, 1.64, 1.70, _LENS_LEFT),
        Prism(2, 1.64, 1.70, tuple((x, -y) for x, y in reversed(_LENS_LEFT))),
    ),
}


def _margins(prism, point):
    """Signed inward distance to each cap and polygon edge plane."""
    axis = prism.axis
    yield point[axis] - prism.lo
    yield prism.hi - point[axis]
    u, v = point[:axis] + point[axis + 1:]
    a, b = prism.outline[-1]
    for c, d in prism.outline:
        yield ((c - a) * (v - b) - (d - b) * (u - a)) / hypot(c - a, d - b)
        a, b = c, d


def _entry(prism, start, end):
    # Clip a single parameter interval against all half-spaces. A projected
    # silhouette hit alone need not coincide with the slab in depth.
    enter, leave = 0.0, 1.0
    for a, b in zip(_margins(prism, start), _margins(prism, end)):
        a = 0.0 if abs(a) < 1e-12 else a
        b = 0.0 if abs(b) < 1e-12 else b
        if a < 0 and b < 0:
            return None
        if a < 0:
            enter = max(enter, a / (a - b))
        elif b < 0:
            leave = min(leave, a / (a - b))
        if enter > leave + 1e-14:
            return None
    return enter


def gear_contacts(start_xyz: Point, end_xyz: Point, equipped: set[str]) -> list[tuple[float, str]]:
    """Return first entry fractions and equipped IDs, nearest contact first."""
    start, end = tuple(start_xyz), tuple(end_xyz)
    if len(start) != 3 or len(end) != 3 or not all(map(isfinite, start + end)):
        raise ValueError("Expected two finite XYZ points")
    hits = {}
    for gear, pieces in VOLUMES.items():
        if gear in equipped:
            for piece in pieces:
                t = _entry(piece, start, end)
                if t is not None:
                    hits[gear] = min(t, hits.get(gear, t))
    return [(hits[gear], gear) for gear in sorted(hits, key=hits.get)]


def coverage(start_xyz: Point, end_xyz: Point, equipped: set[str]) -> list[str]:
    """Report only equipped geometry touched along the closed segment."""
    return [gear for _, gear in gear_contacts(start_xyz, end_xyz, equipped)]

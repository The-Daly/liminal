"""Fictional Patrol rest-pose fitting lab. Metres, -X forward, +Y left, +Z up.

VOLUMES maps each label to a union of axis-aligned ellipsoids. For a preview,
scale a unit sphere by radii, then translate by center. Earlier labels take
precedence in overlaps. These proxies exclude clothing and equipment.
"""

from math import hypot, isfinite, sqrt
from typing import NamedTuple


Point = tuple[float, float, float]


class Ellipsoid(NamedTuple):
    center: Point
    radii: Point


def _span(a, b, ra, rb, steps):
    """Overlapping sections follow the bend of a Patrol limb."""
    for i in range(steps + 1):
        t = i / steps
        center = tuple(x + (y - x) * t for x, y in zip(a, b))
        yield Ellipsoid(center, (ra + (rb - ra) * t,) * 3)


# model_respirator._head and the Patrol shield's lateral stations.
VOLUMES: dict[str, tuple[Ellipsoid, ...]] = {
    "crown": (Ellipsoid((.010, 0, 1.734), (.087, .073, .039)),),
    "nape": (Ellipsoid((.063, 0, 1.594), (.033, .055, .054)),),
    "ears": tuple(Ellipsoid((.008, s*.079, 1.651), (.025, .013, .035))
                  for s in (1, -1)),
    "eyes": (Ellipsoid((-.079, 0, 1.668), (.019, .064, .022)),),
    "jaws": (Ellipsoid((-.046, 0, 1.588), (.046, .062, .044)),),
    "throat": (Ellipsoid((-.031, 0, 1.509), (.024, .041, .046)),),
    "neck": (Ellipsoid((.012, 0, 1.515), (.057, .054, .079)),),
    "head": (Ellipsoid((.007, 0, 1.658), (.098, .079, .108)),),
    "shoulder_l": (Ellipsoid((.004, .202, 1.369), (.082, .082, .068)),),
    "shoulder_r": (Ellipsoid((.004, -.202, 1.369), (.082, .082, .068)),),
    "armpit_l": (Ellipsoid((.003, .177, 1.273), (.060, .034, .056)),),
    "armpit_r": (Ellipsoid((.003, -.177, 1.273), (.060, .034, .056)),),
    "upper_back": (Ellipsoid((.086, 0, 1.288), (.055, .166, .154)),),
    "lower_back": (Ellipsoid((.087, 0, 1.063), (.048, .145, .126)),),
    "groin": (Ellipsoid((-.060, 0, .870), (.077, .090, .094)),),
    "buttocks": tuple(Ellipsoid((.079, s*.073, .886), (.074, .096, .095))
                      for s in (1, -1)),
    "thorax": (
        Ellipsoid((-.010, 0, 1.277), (.129, .192, .174)),
        Ellipsoid((-.009, 0, 1.205), (.124, .174, .092)),
    ),
    "stomach": (
        Ellipsoid((-.009, 0, 1.062), (.124, .166, .145)),
        Ellipsoid((.002, 0, .952), (.128, .175, .102)),
    ),
}

# model_uniform._POSES[0], signed in model space. The wrists are asymmetric.
for _side, _s, _elbow, _wrist, _hand, _knee, _ankle in (
    ("l", 1, (.018, .263, 1.108), (-.193, .211, .973), (-.317, .211, .865),
     (-.061, .125, .500), (-.061, .148, .124)),
    ("r", -1, (.032, -.258, 1.106), (-.053, -.274, .851), (-.086, -.274, .687),
     (.006, -.129, .500), (.052, -.155, .124)),
):
    VOLUMES["arm_" + _side] = (
        *_span((.006, _s*.222, 1.329), _elbow, .071, .057, 5),
        *_span(_elbow, _wrist, .057, .041, 6),
        *_span(_wrist, _hand, .040, .024, 5),
    )
    VOLUMES["leg_" + _side] = (
        *_span((.014, _s*.094, .870), _knee, .092, .068, 6),
        *_span(_knee, _ankle, .067, .051, 7),
        Ellipsoid((_ankle[0] - .056, _ankle[1] + _s*.014, .069), (.127, .058, .059)),
    )


def _interval(shape, start, end):
    # Transform to a unit sphere and clip its chord to the closed segment.
    p = tuple((x-c)/r for x, c, r in zip(start, shape.center, shape.radii))
    d = tuple((y-x)/r for x, y, r in zip(start, end, shape.radii))
    length = hypot(*d)
    if not length:
        return (0.0, 0.0) if hypot(*p) <= 1 + 1e-12 else None
    unit = tuple(x / length for x in d)
    along = -sum(x*u for x, u in zip(p, unit))
    offset = sum((x + along*u)**2 for x, u in zip(p, unit))
    if offset > 1 + 1e-12:
        return None
    half = sqrt(max(0.0, 1 - offset))
    if along + half < -1e-12 or along - half > length + 1e-12:
        return None
    return (min(1.0, max(0.0, (along-half)/length)),
            min(1.0, max(0.0, (along+half)/length)))


def region_contacts(start_xyz: Point, end_xyz: Point) -> list[tuple[float, str]]:
    """First visible fraction per zone, including tangencies and point queries."""
    start, end = tuple(start_xyz), tuple(end_xyz)
    if len(start) != 3 or len(end) != 3 or not all(map(isfinite, start + end)):
        raise ValueError("Expected two finite XYZ points")
    spans = []
    for zone, pieces in VOLUMES.items():
        for shape in pieces:
            interval = _interval(shape, start, end)
            if interval is not None:
                spans.append((*interval, zone))

    # A detail can conceal the beginning of a broader region. Visibility is
    # constant between successive boundaries, so no fixed sampling step is needed.
    boundaries = sorted({t for a, b, _ in spans for t in (a, b)})
    first = {}
    for i, t in enumerate(boundaries):
        probes = [t]
        if i + 1 < len(boundaries):
            probes.append((t + boundaries[i+1]) / 2)
        for probe in probes:
            for a, b, zone in spans:
                if a <= probe <= b:
                    first.setdefault(zone, t)
                    break
    return [(t, zone) for zone, t in first.items()]


def regions(start_xyz: Point, end_xyz: Point) -> list[str]:
    return [zone for _, zone in region_contacts(start_xyz, end_xyz)]

"""Fit the original HM08 body group to the Service Halls uniform rest poses.

Input is the already-morphed data in crew_faces.face, before its first yield.
Keep OBJ indexing intact: fitted accessories and eyelids use the source IDs.
"""

from functools import lru_cache
from math import cos, dist, hypot, pi, radians, sin, tanh

from crew_faces import source
from model_uniform import _POSES


@lru_cache(maxsize=1)
def _landmarks():
    # obj('base') reads the helper vertices, but stops before their faces.
    groups = {}
    group = None
    for line in source("base.obj"):
        if line.startswith("g "):
            name = line.split()[1]
            group = groups.setdefault(name[6:], set()) if name.startswith("joint-") else None
        elif group is not None and line.startswith("f "):
            group.update(int(v.split("/")[0])-1 for v in line.split()[1:])
    return groups


def _smooth(lo, hi, x):
    t = min(1., max(0., (x-lo)/(hi-lo)))
    return t*t*(3-2*t)


def _mix(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _unit(a):
    length = hypot(*a)
    return tuple(x/length for x in a)


def _cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def _fit(x, y, rx, ry):
    """Retain surface variation, compressing only the last part of the envelope."""
    r = hypot(x/rx, y/ry)
    if r <= .76:
        return x, y
    scale = (.76 + .24*tanh((r-.76)/.24))/r
    return x*scale, y*scale


def _arm_segment(a, b, start, end, radius, hint=(0, 0, 1)):
    # The source frame is lateral/up/forward. The destination is -X forward.
    axis = _unit(_sub(b, a))
    lateral = _unit(_cross(hint, axis))
    front = _cross(axis, lateral)
    along = _unit(_sub(end, start))
    outward = _unit(_cross(along, (-1, 0, 0)))
    facing = _cross(outward, along)
    length = dist(a, b)
    scale = dist(start, end)/length

    def warp(point):
        delta = _sub(point, a)
        t = _dot(delta, axis)/length
        center = _mix(start, end, t)
        x, y = radius(min(1., max(0., t)))
        f, l = _fit(_dot(delta, front)*scale*.83, _dot(delta, lateral)*scale*.79, x, y)
        return tuple(c + f*u + l*v for c, u, v in zip(center, facing, outward))

    return warp


def _side(points, index, side):
    prefix = "l-" if side > 0 else "r-"

    def joint(name):
        ids = _landmarks()[name]
        x, y, z = (sum(points[i][k] for i in ids)/len(ids) for k in range(3))
        return side*x, y, z

    shoulder, elbow, wrist = (joint(prefix+n) for n in ("shoulder", "elbow", "hand"))
    hip, knee, ankle = (joint(prefix+n) for n in ("upper-leg", "knee", "ankle"))
    floor = joint("ground")[1]
    ax, ay, toe, kx, e, w, angle = _POSES[index][int(side > 0)]
    ky = .094+(ay-.094)*.57
    ct, st = cos(radians(toe)), sin(radians(toe))
    ca, sa = cos(radians(angle)), sin(radians(angle))
    upper = _arm_segment(shoulder, elbow, (.003, .209, 1.360), e,
                         lambda t: (.053-.019*t, .043-.013*t))
    lower = _arm_segment(elbow, wrist, e, w,
                         lambda t: (.038-.008*t, .035-.008*t))
    tip = joint(prefix+"finger-3-4")
    spread = _sub(joint(prefix+"finger-2-4"), joint(prefix+"finger-5-4"))
    palm = _arm_segment(wrist, tip, w, (w[0]-.155*sa, w[1], w[2]-.155*ca),
                        lambda t: (.032, .015), spread)
    elbow_axis = _unit(_sub(wrist, shoulder))
    wrist_axis = _unit(_sub(tip, elbow))

    # Digit stations use the same longitudinal, edge and curl axes as
    # model_uniform._glove. Blend them into the continuous palm at the webs.
    digits = []
    for n, sizes in enumerate(((.041, .034, .062), (.096, .033, .078),
                               (.099, .011, .084), (.096, -.011, .077),
                               (.087, -.032, .063)), 1):
        root = joint(prefix+f"finger-{n}-1")
        end = joint(prefix+f"finger-{n}-4")
        axis = _unit(_sub(end, root))
        normal = _unit(_cross(spread, axis))
        digits.append((root, axis, normal, _cross(axis, normal), dist(root, end), sizes))

    def hand(p):
        base = palm(p)
        if dist(p, wrist) < .32:
            return base
        candidates = []
        for i, (root, axis, normal, across, length, sizes) in enumerate(digits):
            delta = _sub(p, root)
            f = _dot(delta, axis)/length
            residual = _sub(delta, tuple(x*length*min(1., max(0., f)) for x in axis))
            candidates.append((hypot(*residual), i, f, delta))
        _, i, f, delta = min(candidates)
        root, axis, normal, across, length, (start, edge, reach) = digits[i]
        weight = _smooth(.55, 1.02, dist(wrist, p)/dist(wrist, root))
        if not weight:
            return base
        fraction = .025+.84*f
        t = min(1., max(0., fraction))
        radius = .005 if i else .007
        a, b = _fit(.055*_dot(delta, across), .052*_dot(delta, normal), radius, radius)
        if i:
            edge *= 1-.09*t
            curl = .002-(.019+.005*(i-1)+.006*sa)*t**2.35
        else:
            edge += .016*t+.008*sin(pi*t)
            curl = -.013-.023*t
        # Leave room for the rounded end of each glove finger.
        along = start + reach*fraction
        target = (w[0]-sa*along-ca*(edge+a), w[1]+curl+b, w[2]-ca*along+sa*(edge+a))
        return _mix(base, target, weight)

    def arm(p):
        bend = _smooth(-.54, .54, _dot(_sub(p, elbow), elbow_axis))
        cuff = _smooth(-.37, .38, _dot(_sub(p, wrist), wrist_axis))
        if cuff:
            return _mix(lower(p), hand(p), cuff)
        return _mix(upper(p), lower(p), bend)

    def leg(p):
        x, y, z = p
        if y < knee[1]:
            t = (y-ankle[1])/(knee[1]-ankle[1])
            center = _mix(ankle, knee, t)
            height = .126+.374*t
            u, v = _fit((center[2]-z)*.085, (x-center[0])*.085, .049, .041)
            shin = (ax+(kx-ax)*t + .012*sin(t*pi)+u, ay+(ky-ay)*t+v, height)
            if t >= .13:
                return shin
            a = (y-floor)/(ankle[1]-floor)
            forward = (z-ankle[2])*.081
            width = (x-ankle[0])*.072
            foot = (ax-forward*ct+width*st, ay+forward*st+width*ct,
                    .033 + a*(.093-.048*_smooth(.02, .13, forward)))
            return _mix(foot, shin, _smooth(-.045, .085, t))
        t = (y-knee[1])/(hip[1]-knee[1])
        center = _mix(knee, hip, t)
        u, v = _fit((center[2]-z)*.085, (x-center[0])*.085,
                    .049+.035*t, .041+.030*t)
        lateral = ky+(.092-ky)*t+v
        lateral += (x*.085-lateral)*(1-_smooth(0., .68, x))*_smooth(.69, .84, t)
        return kx+(.009-kx)*t+u, lateral, .50+.39*t

    def warp(point, converted):
        x, y, z = p = (side*point[0], point[1], point[2])
        t = (y-hip[1])/(shoulder[1]-hip[1])
        # Blend across the axilla rather than cutting the arm away from the chest.
        sleeve = _smooth(.67, 1.09, x/shoulder[0] - .52*max(0, .82-t))
        # The longest source fingers descend to hip height, far beyond the thigh.
        sleeve *= max(_smooth(-.10, .07, t), _smooth(2.60, 3.30, x))
        if sleeve == 1:
            result = arm(p)
        elif t < -.19:
            result = leg(p)
        else:
            depth, width = _fit((.13-z)*.078, x*.084, .102, .146+.017*t)
            result = (depth, width, .89+.482*t)
            if t < .045:
                result = _mix(leg(p), result, _smooth(-.19, .045, t))
            if sleeve:
                result = _mix(result, arm(p), sleeve)
        result = (result[0], side*result[1], result[2])
        if result[2] > 1.36:
            top = 1.430-.041*_smooth(.060, .206, result[1])
            result = (*result[:2], 1.36+(top-1.36)*tanh((result[2]-1.36)/(top-1.36)))
        collar = _smooth(1.335, 1.445, converted[2]) * (1-_smooth(.066, .123, abs(converted[1])))
        return _mix(result, converted, collar)

    return warp


def foundation(index, points, uv, polys, head, keep):
    """Return the complete posed body without modifying any face-export inputs."""
    sides = (_side(points, index, -1), _side(points, index, 1))
    fixed = {i for face in keep for i, _ in face}
    converted = list(head)
    for i in {i for face in polys for i, _ in face} - fixed:
        converted[i] = sides[int(points[i][0] > 0)](points[i], head[i])
    # Relax the shoulder transition on original edges only. Pin the complete
    # collar subset so the fitted face and its expression loops remain exact.
    neighbors = {}
    for face in polys:
        for (a, _), (b, _) in zip(face, face[1:] + face[:1]):
            for i, j in ((a, b), (b, a)):
                if i not in fixed and converted[i][2] > 1.33:
                    neighbors.setdefault(i, set()).add(j)
    for _ in range(4):
        updated = {}
        for i, adjacent in neighbors.items():
            mean = tuple(sum(converted[j][k] for j in adjacent)/len(adjacent) for k in range(3))
            updated[i] = _mix(converted[i], mean, .55*_smooth(1.33, 1.38, converted[i][2]))
        for i, (x, y, z) in updated.items():
            # Keep the relaxed shoulder beneath the standing collar's flare.
            limit = 1.49 - .062*_smooth(.078, .103, abs(y))
            converted[i] = (x, y, z-.88*max(0., z-limit))
    return converted, polys

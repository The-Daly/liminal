"""Additive identity shapes for joined, centimetre-space crew in their bind pose.

Call add_identities(mesh) after crew_correctives.correctives. Zero preserves the
role's base face; one broadens the jaw, fills the cheeks, lengthens the chin or
projects the nose respectively. All four can be layered with facial animation.
"""
from math import isfinite


MORPHS = ("jaw_width", "cheek_width", "chin_length", "nose_shape")


def _ramp(start, end, x):
    t = min(1., max(0., (x-start)/(end-start)))
    return t*t*(3.-2.*t)


def _bell(t):
    return max(0., 1.-t*t)**2


def _landmarks(mesh, basis):
    # The Face material also covers the body. Use the fitted head's own
    # landmarks rather than subdivision indices or an assumed role height.
    slots = {i for i, mat in enumerate(mesh.data.materials)
             if mat and mat.name.partition(".")[0] in ("Face0", "Face1", "Face2")}
    lids = {g.index for g in mesh.vertex_groups if g.name.startswith("lid_")}
    indices = {i for face in mesh.data.polygons if face.material_index in slots
               for i in face.vertices}
    points = {}
    for i in indices:
        x, y, z = basis[i].co
        if not (151 < z < 164.5 and -13 < x < 0 and abs(y) < 8.5):
            continue
        if any(g.group in lids and g.weight > 0 for g in mesh.data.vertices[i].groups):
            continue
        points[i] = (-x, y, z)
    chin = min((z for f, y, z in points.values() if f > 6 and abs(y) < 1.5), default=None)
    tip = max(((f, z) for f, y, z in points.values() if z > 160.2 and abs(y) < .9),
              default=None)
    if chin is None or tip is None or not (153 < chin < 156 and 160.4 < tip[1] < 163.5):
        raise ValueError("Expected a joined crew face in centimetres facing -X")
    return points, chin, tip[1]


def _sculpt(front, y, z, chin, tip):
    side = 1 if y > 0 else -1
    a = abs(y)
    h = z-chin
    # The angle of the mandible sits higher than the chin. Widen its rear
    # corners without pulling the mouth or the area under the ears sideways.
    jawline = 3.65 - 1.75*_ramp(2., 7., front)
    jaw = (_bell((h-jawline)/4.7) * _ramp(.2, 3., front) *
           _ramp(1.45, 4.65, a) * (1.-.76*_ramp(6., 8.5, front)))
    yield (.055*jaw, side*.565*jaw, -.115*jaw)

    # Taper the malar pad more quickly toward the lower lid than the jaw.
    height = z-161.1
    cheek = (_bell(height/(3.4 if height > 0 else 5.45)) * _ramp(.4, 4., front) *
             _ramp(1.85, 5.25, a) * (1.-_ramp(6.6, 8., a)))
    yield (-.15*cheek, side*.455*cheek, .055*cheek)

    # Extend the underside as well as the point, fading before the lower lip.
    point = _ramp(2., 6., front) * _bell(a/5.8) * _bell(max(0., h)/3.55)
    yield (-.17*point, 0., -.66*point)

    # Blend a longer bridge into a slightly downturned tip. Keep the nostril
    # wings broad and the philtrum stationary instead of scaling the midface.
    dz = z-tip
    nose = _ramp(7.3, 9.6, front) * _ramp(-1.22, -.18, dz) * (1.-_ramp(163., 164.5, z))
    bridge = nose * _bell((dz-1.35)/2.15) * _bell(a/1.95)
    bulb = nose * _bell(dz/1.85) * _bell(a/2.55)
    yield (-.235*bridge-.425*bulb, -.11*y*bridge, -.15*bulb)


def add_identities(mesh):
    """Append four neutral relative keys and return moved vertex counts by key."""
    from mathutils import Vector

    keys = mesh.data.shape_keys
    if not keys or not keys.use_relative:
        raise ValueError("Identity shapes require a relative Basis key")
    if any(name in keys.key_blocks for name in MORPHS):
        raise ValueError("Crew identity keys already exist")
    basis = keys.reference_key.data
    points, chin, tip = _landmarks(mesh, basis)
    targets = {name: {} for name in MORPHS}
    for i, point in points.items():
        for name, offset in zip(MORPHS, _sculpt(*point, chin, tip)):
            delta = Vector(offset)
            if not isfinite(delta.length) or delta.length >= .8:
                raise ValueError(f"Invalid {name} displacement at vertex {i}")
            if delta.length > .001:
                targets[name][i] = delta
    if not all(targets.values()):
        raise ValueError("Empty crew identity shape")
    for name, offsets in targets.items():
        key = mesh.shape_key_add(name=name, from_mix=False)
        key.relative_key = keys.reference_key
        key.slider_min, key.slider_max, key.value = 0., 1., 0.
        for i, delta in offsets.items():
            key.data[i].co = basis[i].co + delta
    return {name: len(offsets) for name, offsets in targets.items()}

"""HM08 facial deltas for the crew builder. No animation or blink controls.

Call expressions(obj, lookup) on the Face object before subdivision, then
apply_expressions(mesh) after joining in centimeters and adding Basis, before
validating skin weights. The temporary groups are not bones.
"""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen


# CC0 MakeHuman expression units, same revision as fetch_field_sources.ps1.
_SOURCE = (
    "https://raw.githubusercontent.com/makehumancommunity/makehuman/"
    "a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/"
    "targets/expression/units/caucasian/"
)
_MODELS = Path(__file__).resolve().parents[1] / "Saved" / "Models"
_TARGETS = {
    "brow_raise_l": ("eyebrows-left-up", .90,
                     "4f770b7281ed9502c2e164850e41265310a445d0534bbc9a8faa949c05677775"),
    "brow_raise_r": ("eyebrows-right-up", .90,
                     "496a446cb77aad463dfd952a8a648e758ee0954c64a96a4e4412f9a042391881"),
    "lip_smile": ("mouth-corner-puller", .62,
                  "75ec1f2356c381aa44065f2b812daafae85c5a918843b978d04cf6d8bc79dbe4"),
    "lip_purse": ("mouth-pursing", .50,
                  "02b08ad99c2345e83cbd4c77819fadef2af8c7fc3111211fc169459eb7f37d10"),
}
MORPHS = (*_TARGETS, "cheek_raise")
_PREFIX = "_hm08_expr_"
_SPAN_CM = 1.0


@lru_cache(maxsize=None)
def _target(name):
    stem, gain, digest = _TARGETS[name]
    filename = stem + ".target"
    local = _MODELS / filename
    if local.is_file():
        data = local.read_bytes()
    else:
        with urlopen(_SOURCE + filename, timeout=12) as response:
            data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected MakeHuman expression source: {filename}")

    offsets = {}
    for line in data.decode("utf-8-sig").splitlines():
        fields = line.partition("#")[0].split()
        if fields:
            index, *delta = fields
            dx, dy, dz = map(float, delta)
            # crew_faces.convert, reflected Y in Blender, then bind's m -> cm.
            offsets[int(index)] = (-10.3*dz*gain, -10.2*dx*gain, 10.3*dy*gain)
    return offsets


def _cheek(co):
    # Stay below the eyelids and clear of the nose, lips and rear of the head.
    x, y, z = co
    r2 = ((abs(y)-.040)/.024)**2 + ((z-1.617)/.026)**2
    if r2 >= 1 or x >= -.035:
        return (0., 0., 0.)
    w = (1-r2)**2 * min(1., (-x-.035)/.022)
    return (-.13*w, (.05 if y > 0 else -.05)*w, .28*w)


def expressions(obj, lookup):
    """Encode deltas on the cropped, meter-scale head using original HM08 IDs."""
    targets = {name: _target(name) for name in _TARGETS}
    groups = {}

    def encode(name, index, delta):
        # Split the signs: zero outside the mask must interpolate to zero.
        for axis, amount in enumerate(delta):
            if not amount:
                continue
            weight = abs(amount) / _SPAN_CM
            if not 0 < weight <= 1:
                raise ValueError(f"Out-of-range expression weight: {name} at {index}")
            channel = f"{_PREFIX}{name}_{axis}{'p' if amount > 0 else 'n'}"
            if channel not in groups:
                groups[channel] = obj.vertex_groups.new(name=channel)
            groups[channel].add([index], weight, "REPLACE")

    for name, offsets in targets.items():
        for original, delta in offsets.items():
            if original in lookup:
                encode(name, lookup[original], delta)
    for vertex in obj.data.vertices:
        encode("cheek_raise", vertex.index, _cheek(vertex.co))


def _fit_brows(mesh, keys):
    """Carry separate fitted brow cards with the subdivided skin, not the hair."""
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform

    data = mesh.data
    skin = {i for i, mat in enumerate(data.materials) if mat and mat.name.startswith("Face")}
    brows = {i for i, mat in enumerate(data.materials) if mat and mat.name.startswith("Brows")}
    if not brows:
        return
    cards = {i for p in data.polygons if p.material_index in brows for i in p.vertices}
    triangles = [tuple(t.vertices) for t in data.loop_triangles if t.material_index in skin]
    basis = data.shape_keys.reference_key.data
    surface = BVHTree.FromPolygons([v.co for v in basis], triangles, all_triangles=True)
    for i in cards:
        point, _, face, _ = surface.find_nearest(basis[i].co)
        indices = triangles[face]
        rest = [basis[j].co for j in indices]
        for name in ("brow_raise_l", "brow_raise_r"):
            target = keys[name].data
            moved = [target[j].co for j in indices]
            if moved == rest:
                continue
            # Preserve the original card-to-skin separation.
            target[i].co = basis[i].co + (barycentric_transform(point, *rest, *moved) - point)


def apply_expressions(mesh):
    """Decode the interpolated channels on the joined Blender object."""
    channels = {}
    for name in MORPHS:
        for axis in range(3):
            for sign, scale in (("p", _SPAN_CM), ("n", -_SPAN_CM)):
                group = mesh.vertex_groups.get(f"{_PREFIX}{name}_{axis}{sign}")
                if group is not None:
                    channels[group.index] = (name, axis, scale)
    if not channels:
        return  # Non-HM08 fitting proof.
    if {name for name, _, _ in channels.values()} != set(MORPHS):
        raise ValueError("Incomplete HM08 expression groups on joined mesh")
    if mesh.data.shape_keys is None:
        raise ValueError("Create Basis before applying crew expressions")

    keys = {name: mesh.shape_key_add(name=name, from_mix=False) for name in MORPHS}
    for key in keys.values():
        key.value = 0.0
    for vertex in mesh.data.vertices:
        for influence in vertex.groups:
            if influence.group in channels:
                name, axis, scale = channels[influence.group]
                keys[name].data[vertex.index].co[axis] += scale * influence.weight
    _fit_brows(mesh, keys)
    # Group indices shift on deletion. Keep all existing skin and lid weights.
    for index in sorted(channels, reverse=True):
        mesh.vertex_groups.remove(mesh.vertex_groups[index])

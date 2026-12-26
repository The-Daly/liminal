"""Relative shape keys for the joined crew mesh in centimeter bind space."""
from math import isfinite


def _bell(t):
    """Compact support with zero slope at both boundaries."""
    return max(0., 1. - t*t)**2


def _weights(mesh):
    groups = {group.index: group.name for group in mesh.vertex_groups}
    result = {}
    for vertex in mesh.data.vertices:
        for group in vertex.groups:
            if group.weight > 0:
                name = groups[group.group].replace("_twist_01", "")
                weights = result.setdefault(name, {})
                weights[vertex.index] = weights.get(vertex.index, 0.) + group.weight
    return result


def _limb(basis, bones, weights, side, leg):
    upper, lower = ("thigh", "calf") if leg else ("upperarm", "lowerarm")
    start = bones[upper+side].head_local
    pivot = bones[lower+side].head_local
    axis = (pivot-start).normalized()
    length = (pivot-start).length
    # The bisector follows the already bent sleeves, especially Scout's raised arm.
    hinge = (axis + bones[lower+side].vector.normalized()).normalized()
    proximal = weights[upper+side]
    distal = weights[lower+side]
    fold, flex = {}, {}
    for index in proximal.keys() | distal.keys():
        point = basis[index].co
        offset = point-pivot
        along = offset.dot(hinge)
        radial = offset - hinge*along
        radius = radial.length
        if 0.01 < radius < 12 and abs(along) < 8:
            direction = radial/radius
            # Elbows close towards -X, knees towards +X. Compress the inside,
            # bunch the adjacent fabric and preserve volume over the outer joint.
            inside = direction.x if leg else -direction.x
            crease = .18*_bell((abs(along)-3.4)/2.6) - .44*_bell(along/2.8)
            volume = .31*_bell(along/7.5)
            amount = max(inside, 0.)**2*crease + max(-inside, 0.)*volume
            weight = proximal.get(index, 0.) + distal.get(index, 0.)
            fold[index] = direction * (amount*weight*min(1., radius/4.))

        if index in proximal:
            offset = point-start
            along = offset.dot(axis)
            radial = offset - axis*along
            if .01 < radial.length < 13:
                direction = radial.normalized()
                belly = _bell((along/length - (.53 if leg else .58))/.38)
                front = max(0., .25-.75*direction.x)
                amount = (.58 if leg else .48)*belly*front*proximal[index]
                flex[index] = direction * (amount*min(1., radial.length/4.))
    return {("knee_bend" if leg else "elbow_crease")+side: fold,
            ("quad_flex" if leg else "bicep_flex")+side: flex}


def _expressions(mesh, basis, weights):
    from mathutils import Vector

    # HM08 lip seam height and corner distance from center, in rig centimeters.
    profiles = {"Face0": (157.9, 2.45), "Face1": (157.75, 2.7), "Face2": (158.85, 2.45)}
    slots = {i: s.material.name.split(".")[0] for i, s in enumerate(mesh.material_slots)
             if s.material and s.material.name.startswith("Face")}
    if not slots:
        return {}
    head = weights.get("head", {})
    keys = {}
    for slot, name in slots.items():
        lip_z, corner = profiles.get(name, (158.2, 2.5))
        indices = {i for poly in mesh.data.polygons if poly.material_index == slot
                   for i in poly.vertices}
        for i in indices:
            x, y, z = basis[i].co
            if x >= -5 or z >= 163.5 or i not in head:
                continue
            # In the mirrored DCC rig, positive Y is the character's right.
            sign, side = (1, "_r") if y > 0 else (-1, "_l")
            depth = _bell(max(0., x+7.5)/2.5)*head[i]
            lip = depth*_bell((abs(y)-corner)/2.1)*_bell((z-lip_z)/1.9)
            cheek = depth*_bell((abs(y)-4.1)/2.8)*_bell((z-lip_z-2.6)/2.4)
            if lip > 0:
                keys.setdefault("lip_corner_pull"+side, {})[i] = Vector((.07, sign*.26, .32))*lip
                keys.setdefault("lip_corner_depress"+side, {})[i] = Vector((0, sign*.06, -.24))*lip
            if cheek > 0:
                keys.setdefault("cheek_raise"+side, {})[i] = Vector((-.14, sign*.06, .23))*cheek
    return keys


def correctives(mesh, arm):
    """Add undriven, neutral 0..1 targets after elbow_fold_r; return moved counts."""
    keys = mesh.data.shape_keys
    if not keys or not keys.use_relative:
        raise ValueError("Crew correctives require a relative Basis key")
    basis = keys.reference_key.data
    weights = _weights(mesh)
    targets = {}
    for side in ("_l", "_r"):
        for leg in (False, True):
            targets.update(_limb(basis, arm.data.bones, weights, side, leg))
    # Face topology order varies by preset; keep export channels in the same order.
    targets.update(sorted(_expressions(mesh, basis, weights).items()))

    # Validate before touching the joined object; never replace existing keys.
    for name, offsets in targets.items():
        if name in keys.key_blocks:
            raise ValueError(f"Duplicate corrective: {name}")
        if not all(isfinite(delta.length) and delta.length < 1. for delta in offsets.values()):
            raise ValueError(f"Invalid corrective displacement: {name}")
        targets[name] = {i: d for i, d in offsets.items() if d.length > .001}
        if not targets[name]:
            raise ValueError(f"Empty corrective: {name}")
    for name, offsets in targets.items():
        key = mesh.shape_key_add(name=name, from_mix=False)
        key.relative_key = keys.reference_key
        key.value = 0.
        for index, delta in offsets.items():
            key.data[index].co = basis[index].co + delta
    return {name: len(offsets) for name, offsets in targets.items()}

"""Fitted crew lashes, in the reflected metre space of crew_faces.heads().

Bind the returned object as a Head layer before the rig's join. No cards,
texture files, armature changes or separate animation are required.
"""
from bisect import bisect_right
from math import cos, pi, sin, tau
from random import Random

from expedition_mesh import Vector, bpy
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

import crew_faces


# HM08 skin loops, from just outside the tear duct to the lateral canthus.
# Each pair is the lid margin and the next row of skin, not the eye socket.
_UPPER = ((60, 57, 54, 1, 0, 6, 9, 12, 15, 18),
          (4867, 4866, 4865, 4847, 4848, 4849, 4850, 4851, 4852, 4853))
_LOWER = ((53, 5080, 50, 47, 44, 41, 36, 33, 30),
          (4864, 5128, 4863, 4862, 4861, 4860, 4859, 4858, 4857))
_LIDS = ("lid_down", "lid_roll")
_RINGS = (0., .17, .39, .62, .83)
_SIDES = 5


def _opposite(i):
    # Indices of the reflected HM08 loops are not a single fixed offset.
    return i + (6784 if i < 100 else 6618 if i < 5000 else 6615)


def _patch(index):
    """Evaluate just the eyelids. Don't call heads(), which also writes textures."""
    _, points, _, faces = next(crew_faces.face(index))
    loops = {i for row in _UPPER + _LOWER for i in row}
    loops.update(map(_opposite, tuple(loops)))
    faces = [[i for i, _ in face] for face in faces]
    for _ in range(2):
        patch = [f for f in faces if not loops.isdisjoint(f)]
        loops = {i for f in patch for i in f}
    lookup = {key: i for i, key in enumerate(sorted(loops))}
    coords = {i: Vector((points[i][0], -points[i][1], points[i][2])) for i in lookup}
    data = bpy.data.meshes.new("Lid fit")
    obj = bpy.data.objects.new("Lid fit", data)
    bpy.context.collection.objects.link(obj)
    try:
        data.from_pydata(list(coords.values()), [], [[lookup[i] for i in f] for f in patch])
        data.update()
        crew_faces.eyelids(obj, lookup)
        obj.modifiers.new("Contour", "SUBSURF").levels = 1
        obj.modifiers.new("Triangles", "TRIANGULATE")
        mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        vertices = [p.co.copy() for p in mesh.vertices]
        triangles = [tuple(f.vertices) for f in mesh.polygons]
        weights = []
        for pt in mesh.vertices:
            groups = {g.group: g.weight for g in pt.groups}
            weights.append(Vector((groups.get(0, 0.), groups.get(1, 0.))))
    finally:
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(data)
    return coords, vertices, triangles, weights


def _roots(patch, tree, side, upper, count, rng):
    coords, vertices, triangles, weights = patch
    row, skin = _UPPER if upper else _LOWER
    rail = [(coords[i], coords[j]) if side > 0 else (coords[_opposite(i)], coords[_opposite(j)])
            for i, j in zip(row, skin)]
    distances = [0.]
    for (a, _), (b, _) in zip(rail, rail[1:]):
        distances.append(distances[-1] + (b-a).length)
    for i in range(count):
        t = (i+rng.uniform(.10, .90))/count
        if not upper:
            # Leave the inner lower punctum clear when the top lid rolls down.
            t = .068+.932*t
        along = distances[-1]*t
        j = bisect_right(distances, along)-1
        f = (along-distances[j])/(distances[j+1]-distances[j])
        inset = rng.uniform(.62, .93) if upper else rng.uniform(1.12, 1.38)
        a, b = rail[j]
        c, d = rail[j+1]
        target = a.lerp(b, inset).lerp(c.lerp(d, inset), f)
        p, _, face, _ = tree.find_nearest(target)
        tri = triangles[face]
        bary = poly_3d_calc([vertices[k] for k in tri], p)
        down, roll = sum((weights[k]*w for k, w in zip(tri, bary)), Vector((0, 0)))
        yield p, down, roll, t


def _strand(root, down, roll, t, upper, side, index, rng):
    # Short, irregular clumps fan outward. The first 0.1 mm enters the skin.
    fullness = sin(pi*t)**.56
    reach = (.50+.50*fullness) * (1+.13*(t-.5)) * rng.uniform(.80, 1.13)
    length = (.0076 if upper else .0041)*reach*(.95, .98, 1.02)[index]
    radius = (.000078 if upper else .000056)*rng.uniform(.77, 1.14)
    fan = -.31+.98*t+.105*sin(18*pi*t)+rng.uniform(-.09, .09)
    base = rng.uniform(-.07, .13) if upper else rng.uniform(-.51, -.28)
    curl = rng.uniform(.62, .94) if upper else rng.uniform(-.32, -.09)
    turn = rng.uniform(-.16, .16)
    direction = Vector((-1., side*fan, base)).normalized()
    bend = Vector((.24 if upper else .05, side*turn, curl))
    # Existing down and roll bones translate by 12.4 and 13 mm. Let tips
    # follow the closing lid's pitch without pulling the roots off the skin.
    # Lower hairs bend away from the closing upper margin; their roots stay put.
    pitch = min(max(0., .995-roll-down), length*.42/.0124) if upper else .13
    for u in (*_RINGS, 1.):
        center = root + direction*(length*u-.00010) + bend*(.5*length*u*u)
        tangent = (direction+bend*u).normalized()
        width = Vector((tangent.y, -tangent.x, 0.)).normalized()
        height = tangent.cross(width)
        r = radius*(1-u**1.45)
        for j in range(_SIDES if u < 1 else 1):
            a = tau*j/_SIDES
            co = center + r*(cos(a)*width+.83*sin(a)*height)
            yield co, down+pitch*(u if upper else u**.55), roll, (j/_SIDES, u)


def lashes(index):
    """Return one unbound Blender mesh for Patrol (0), Worker (1) or Scout (2)."""
    patch = _patch(index)
    tree = BVHTree.FromPolygons(patch[1], patch[2], all_triangles=True)
    rng = Random(34791+index)
    verts, faces, weights, uv = [], [], [], []
    for side in (1, -1):
        for upper, count in ((True, 96), (False, 46)):
            for root in _roots(patch, tree, side, upper, count, rng):
                start = len(verts)
                for p, down, roll, tex in _strand(*root, upper, side, index, rng):
                    verts.append(p)
                    weights.append((down, roll))
                    uv.append(tex)
                tip = len(verts)-1
                for j in range(1, _SIDES-1):
                    faces.append((start, start+j+1, start+j))
                for i in range(start, tip, _SIDES):
                    for j in range(_SIDES):
                        a, b = i+j, i+(j+1) % _SIDES
                        if i+_SIDES == tip:
                            faces.append((a, b, tip))
                        else:
                            faces.extend(((a, b, b+_SIDES), (a, b+_SIDES, a+_SIDES)))
    mesh = bpy.data.meshes.new("Lashes")
    mesh.from_pydata(verts, [], faces)
    material = bpy.data.materials.get("Lashes")
    if material is None:
        material = bpy.data.materials.new("Lashes")
        material.diffuse_color = (.018, .011, .008, 1.)
        material.roughness = .72
    mesh.materials.append(material)
    layer = mesh.uv_layers.new(name="UVMap")
    for face in mesh.polygons:
        face.use_smooth = True
        for k in face.loop_indices:
            layer.data[k].uv = uv[mesh.loops[k].vertex_index]
    mesh.update()
    obj = bpy.data.objects.new("Lashes", mesh)
    bpy.context.collection.objects.link(obj)
    groups = [obj.vertex_groups.new(name=name) for name in _LIDS]
    for i, pair in enumerate(weights):
        for group, weight in zip(groups, pair):
            if weight > 0:
                group.add([i], weight, "REPLACE")
    return obj

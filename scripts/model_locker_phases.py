"""Bake sealed, non-interactive cabinets with no projection into adjacent bays."""
from expedition_mesh import Model, Vector, bmesh, bpy, rotate
from locker_phases import PHASES
from model_office_overlap import locker


def build(pose):
    model = Model()
    locker(model, False)
    # The scenery version cannot open. Two continuous salvage straps
    # and an empty lock distinguish it from the single searchable recess.
    for z in (.84, 1.13):
        model.box((0, -.431, z), (.765, .014, .038), "gunmetal", .003)
        for x in (-.35, .35):
            model.rod((x, -.438, z), (x, -.445, z), .009, "rust", n=8)
    bm = model.bm
    rotation = rotate((pose.pitch, pose.roll, pose.yaw))
    for v in bm.verts:
        v.co = rotation @ (v.co - Vector((0, -.21, .954)))
    offset = Vector((pose.lateral, pose.inset - max(v.co.y for v in bm.verts),
                     pose.rise - min(v.co.z for v in bm.verts)))
    for v in bm.verts:
        v.co += offset
    # Split long panels at the contact plane, then compress only the hidden
    # side into the thickness of the partition. No visible shearing or open caps.
    for axis, normal in ((1, (0, -1, 0)), (2, (0, 0, 1))):
        if axis == 2 and pose.rise >= 0:
            continue
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                               plane_co=(0, 0, 0), plane_no=normal, dist=.000001)
        for v in bm.verts:
            if v.co[axis] * normal[axis] < 0:
                v.co[axis] *= .05
    if any(abs(v.co.x) > 1.15 or v.co.y < -1.1 or v.co.z > 2.75 for v in bm.verts):
        raise ValueError(f"Exceeds reserved corner: {pose.name}")
    return model


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, pose in enumerate(PHASES, 1):
        build(pose).export(f"SM_LD_Phase{i:02d}")

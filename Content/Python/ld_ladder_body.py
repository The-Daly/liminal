"""Retarget a ladder_motion.Pose onto the existing owner-only first-person body.

Call show after (or instead of) the walking tick. The origin is the travelling
floor in world metres, not the camera, and yaw faces the ladder in degrees.
Call hide on dismount or cancellation. The separate gloves own both hands.
"""

import unreal as u


def _component(point, squad):
    """Forward/right/up metres to crew (-X) or squad (+Y) component cm."""
    f, r, z = point
    if squad:
        return u.Vector(-100*r, 100*f, 100*z)
    return u.Vector(-100*f, -100*r, 100*z)


class LadderBody:
    def __init__(self, session):
        self.session = session
        self.body = None

    def _mount(self, body):
        mesh, space = body.mesh, body.space
        if body.squad:
            self.waist, self.chest = "spine01", "spine03"
            segments = ("upperleg01", "lowerleg01", "foot")
            suffixes = ("_L", "_R")
        else:
            self.waist, self.chest = "spine_01", "spine_03"
            segments = ("thigh", "calf", "foot")
            suffixes = ("_l", "_r")
        self.shoulders = tuple("clavicle"+s for s in suffixes)
        legs = [tuple(part+s for part in segments) for s in suffixes]
        bones = ("pelvis", self.waist, self.chest, *legs[0], *legs[1])

        # Save parent before child. A mount can interrupt a stride or start
        # with the weapon already hiding the arms. Neither is a bind pose.
        self.saved = {b: mesh.get_bone_transform_by_name(b, space)
                      for b in (*bones, *self.shoulders)}
        self.origin = body.actor.get_actor_location(), body.actor.get_actor_rotation()
        self.flags = body.visible, body.armed
        self.body = body
        for b in bones:
            mesh.reset_bone_transform_by_name(b)
        self.bind = {b: mesh.get_bone_location_by_name(b, space) for b in bones}
        self.rotation = {b: mesh.get_bone_rotation_by_name(b, space) for b in bones}
        self.scale = {b: mesh.get_bone_scale_by_name(b, space) for b in bones}
        # Assign the physical left leg first, independent of exporter handedness.
        legs.sort(key=lambda leg: -(self.bind[leg[0]].x if body.squad
                                    else self.bind[leg[0]].y))
        self.legs = dict(zip((-1, 1), legs))
        self.midpoint = (self.bind[legs[0][0]] + self.bind[legs[1][0]]) * .5

    def _put(self, bone, point, delta):
        rotation = self.rotation[bone].combine(delta)
        transform = u.Transform(location=point, rotation=rotation, scale=self.scale[bone])
        self.body.mesh.set_bone_transform_by_name(bone, transform, self.body.space)

    def _leg(self, pose, side):
        thigh, shin, boot = self.legs[side]
        joints = pose.joints[side]
        hip, knee, ankle = (_component(joints[j], self.body.squad)
                            for j in ("hip", "knee", "ankle"))
        # The solver keeps the sole level. Register each mesh's actual ankle
        # height over the moving forefoot, not a universal thickness of boot.
        ankle.z = 100*pose.feet[side][2] + self.bind[boot].z
        for a, b, start, end in ((thigh, shin, hip, knee), (shin, boot, knee, ankle)):
            # Rotate the reference segment, not an assumed local bone axis.
            # Embedded twist bones follow; the next joint is pinned explicitly.
            swing = u.MathLibrary.quat_find_between_vectors(self.bind[b]-self.bind[a], end-start)
            self._put(a, start, swing.rotator())
        self._put(boot, ankle, u.Rotator())

    def show(self, pose, x, y, rise, yaw):
        body = self.session.body
        if self.body is not body:
            self.hide()
            if body is not None:
                self._mount(body)
        if body is None:
            return
        body.actor.set_actor_location_and_rotation(
            u.Vector(100*x, 100*y, 100*rise),
            u.Rotator(yaw=yaw+(-90. if body.squad else 180.)), False, True)

        # Pelvis pivots differ between skeletons. Drive both hips and the base
        # of the spine from the same frame, then unwind into the thorax.
        turn = u.Rotator(yaw=pose.pelvis_yaw)
        frame = u.Transform(location=_component(pose.pelvis_xyz, body.squad), rotation=turn)
        lean = u.Rotator(roll=pose.lean) if body.squad else u.Rotator(pitch=pose.lean)
        waist = lean.combine(u.Rotator(yaw=.5*(pose.pelvis_yaw+pose.torso_yaw)))
        for bone, delta in (("pelvis", turn), (self.waist, waist)):
            point = u.MathLibrary.transform_location(frame, self.bind[bone]-self.midpoint)
            self._put(bone, point, delta)
        chest = lean.combine(u.Rotator(yaw=pose.torso_yaw))
        body.mesh.set_bone_rotation_by_name(
            self.chest, self.rotation[self.chest].combine(chest), body.space)
        for side in self.legs:
            self._leg(pose, side)
        if not body.armed:
            for bone in self.shoulders:
                body.mesh.set_bone_scale_by_name(bone, u.Vector(0, 0, 0), body.space)
            body.armed = True
        if not body.visible:
            body.actor.set_actor_hidden_in_game(False)
            body.visible = True

    def hide(self):
        body = self.body
        if body is None:
            return
        self.body = None
        if body is not self.session.body and not u.SystemLibrary.is_valid(body.actor):
            return
        for bone, transform in self.saved.items():
            body.mesh.set_bone_transform_by_name(bone, transform, body.space)
        body.visible, body.armed = self.flags
        body.actor.set_actor_location_and_rotation(*self.origin, False, True)
        body.actor.set_actor_hidden_in_game(not body.visible)

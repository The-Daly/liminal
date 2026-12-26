"""Original in-place crew idles for the centimeter rigs in character_rig.py."""
from math import cos, isfinite, radians, sin, sqrt, tau

from expedition_mesh import OUT, Vector, bpy
from mathutils import Euler


FPS = 30
# Role, seconds, breaths, initial phase, weight transfer (cm). Start off-center
# so Blender's FBX reader doesn't connect the pelvis to the root and lock its travel.
_CLIPS = (
    ("Patrol", 8, 2, .45, .65),
    ("Worker", 10, 2, 1.1, .85),
    ("Scout", 9, 3, 2.4, .50),
)


def _look(t, start, turn, hold, release):
    """Ease into a fixation, dwell, then look back. Times are fractions of a loop."""
    u = max(0., min(1., (t-start)/turn, (release-t)/(release-start-turn-hold)))
    return u*u*u*(10 + u*(6*u-15))


def _gestures(t, variant):
    # Yaw, pitch, ear tilt (degrees), and a one-sided arm adjustment.
    if variant == 0:
        near = _look(t, .09, .12, .12, .49)
        far = _look(t, .54, .10, .13, .93)
        return 15*near-19*far, -3*near+2*far, 2*near, far
    if variant == 1:
        down = _look(t, .06, .14, .16, .51)
        glance = _look(t, .62, .09, .08, .92)
        return -10*down+13*glance, -12*down, -4*down, down
    check = _look(t, .05, .075, .07, .30)
    sweep = _look(t, .34, .10, .15, .71)
    recheck = _look(t, .74, .07, .04, .95)
    return 21*check-23*sweep+12*recheck, 4*sweep-3*check, -2*sweep, check+recheck


def _plant(bones, side, shift, key):
    """Solve hip/knee in the bind bend plane and cancel inherited ankle rotation."""
    hip = bones["thigh"+side].head_local
    knee = bones["calf"+side].head_local
    ankle = bones["foot"+side].head_local
    thigh, shin = knee-hip, ankle-knee
    pole = thigh - thigh.project(ankle-hip)
    reach = ankle - (hip+shift)
    distance = reach.length
    along = (thigh.length_squared - shin.length_squared + distance**2)/(2*distance)
    height = sqrt(thigh.length_squared - along**2)
    bent = reach.normalized()*along + (pole-pole.project(reach)).normalized()*height
    upper = thigh.rotation_difference(bent)
    lower = shin.rotation_difference(reach-bent)
    key("thigh"+side, upper)
    key("calf"+side, upper.inverted() @ lower)
    key("foot"+side, lower.inverted())


def _pose(arm, variant, t, frame, axes):
    def key(name, delta):
        # Author in common armature axes, even on the mirrored, pre-bent limbs.
        bone = arm.pose.bones[name]
        basis = axes[name]
        bone.rotation_quaternion = basis.inverted() @ delta @ basis
        bone.keyframe_insert("rotation_quaternion", frame=frame, group=name)

    def turn(name, x, y, z):
        key(name, Euler(tuple(map(radians, (x, y, z)))).to_quaternion())

    _, seconds, breaths, phase, travel = _CLIPS[variant]
    cycle = tau*t
    air = breaths*cycle + phase
    inhale = sin(air) + .15*sin(2*air)
    sway = sin(cycle + phase)
    yaw, pitch, tilt, adjust = _gestures(t, variant)

    # A slight knee flex leaves room to shift even on the straighter supporting leg.
    shift = Vector((0, travel*sway, -.13))
    pelvis = arm.pose.bones["pelvis"]
    pelvis.location = axes["pelvis"].inverted() @ shift
    pelvis.keyframe_insert("location", frame=frame, group="pelvis")
    turn("spine_01", -1.1*sway, .32*inhale, .55*sway)
    turn("spine_02", .35*sway, .48*inhale, .06*yaw)
    turn("spine_03", .20*tilt, .65*inhale, .09*yaw)
    turn("neck_01", .5*sway, .35*pitch-.5*inhale, .32*yaw)
    turn("head", .8*tilt, .65*pitch-.7*inhale+.45*cos(air), .53*yaw)

    # The gaze leads the head into each fixation. Two quick, asymmetric blinks
    # per idle close the eyelids over the eyes instead of scaling the eye mesh.
    lead_yaw, lead_pitch, _, _ = _gestures(t+.16/seconds, variant)
    blink = max(_look(t,(start+.03*variant),.08/seconds,.035/seconds,start+.03*variant+.24/seconds)
                for start in (.218,.71))
    for name, delta in (("lid_down",(0,0,-1.24)),("lid_roll",(-1.30,0,0))):
        lid = arm.pose.bones[name]
        lid.location = axes[name].inverted() @ (Vector(delta)*blink)
        lid.keyframe_insert("location",frame=frame,group=name)
    for sign, side in ((1, "_r"), (-1, "_l")):
        turn("eye"+side,0,lead_pitch-.8*pitch,lead_yaw-.79*yaw)
        _plant(arm.data.bones, side, shift, key)
        lift = adjust if side == ("_l" if variant == 0 else "_r") else 0.
        lag = sin(air-.5)
        turn("clavicle"+side, sign*(1.6*inhale+.8*lift), 0, sign*.7*lag)
        turn("upperarm"+side, -sign*1.3*lag+.45*sway, -1.1*lag+1.6*lift, -.04*yaw)
        turn("lowerarm"+side, sign*.5*sway, .85*lag+3*lift, sign*.45*lag)
        for segment,twist in (("upperarm",.6*lag), ("lowerarm",1.3*lag+lift),
                              ("thigh",.55*sway), ("calf",-.32*sway)):
            pivot = segment+"_twist_01"+side
            local = arm.pose.bones[pivot]
            local.rotation_quaternion = Euler((0,radians(sign*twist),0)).to_quaternion()
            local.keyframe_insert("rotation_quaternion",frame=frame,group=pivot)
        turn("hand"+side, 0, .75*cos(air)+(-5 if variant == 1 else 1)*lift, sign*lag)


def _validate(arm, scene, end):
    """Check evaluated transforms, not just the values sent to keyframe_insert."""
    poses = {}
    travel = dict.fromkeys(("pelvis", "spine_03", "hand_l", "hand_r"), 0.)
    scan = 0.
    for frame in range(end+1):
        scene.frame_set(frame)
        bones = arm.pose.bones
        if frame in (0, 1, end-1, end):
            poses[frame] = {b.name: b.matrix.copy() for b in bones}
        for name in ("root", "foot_l", "foot_r"):
            delta = bones[name].matrix - arm.data.bones[name].matrix_local
            if not max(row.length for row in delta) < .001:
                raise ValueError(f"{name} moved on frame {frame}")
        for name in travel:
            distance = (bones[name].head - poses[0][name].translation).length
            if not isfinite(distance):
                raise ValueError(f"Invalid {name} on frame {frame}")
            travel[name] = max(travel[name], distance)
        rotation = bones["head"].matrix.to_quaternion()
        scan = max(scan, rotation.rotation_difference(poses[0]["head"].to_quaternion()).angle)

    for name, start in poses[0].items():
        seam = poses[end][name] - start
        velocity_jump = (poses[1][name]-start) - (poses[end][name]-poses[end-1][name])
        if not (max(row.length for row in seam) < .001 and
                max(row.length for row in velocity_jump) < .03):
            raise ValueError(f"Idle seam failed on {name}")
    if scan < radians(10) or min(travel.values()) < .35:
        raise ValueError(f"Insufficient idle motion: {scan=} {travel=}")
    print("Idle validated:", end, "intervals; max displacement (cm)", travel)


def animate(arm, variant):
    """Bake one 30 Hz idle on the freshly exported crew rig and return its FBX path."""
    if variant not in range(len(_CLIPS)):
        raise ValueError(f"Unknown crew variant: {variant}")
    role, seconds, *_ = _CLIPS[variant]
    name = f"A_LD_{role}_Idle"
    path = OUT / (name + ".fbx")
    scene = bpy.context.scene
    scene.render.fps, scene.render.fps_base = FPS, 1.
    end = seconds*FPS
    scene.frame_start, scene.frame_end = 0, end
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    arm.animation_data_create().action = bpy.data.actions.new(name)
    axes = {b.name: b.matrix_local.to_quaternion() for b in arm.data.bones}
    for bone in arm.pose.bones:
        bone.rotation_mode = "QUATERNION"
    for frame in range(end+1):
        _pose(arm, variant, (frame % end)/end, frame, axes)
    _validate(arm, scene, end)
    scene.frame_set(0)
    result = bpy.ops.export_scene.fbx(
        filepath=str(path), use_selection=True, object_types={"ARMATURE"},
        axis_forward="-Y", axis_up="Z", apply_unit_scale=True, add_leaf_bones=False,
        bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_all_actions=False,
        bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
        bake_anim_step=1., bake_anim_simplify_factor=0.)
    if "FINISHED" not in result:
        raise RuntimeError(f"Failed to export {path}")
    return path

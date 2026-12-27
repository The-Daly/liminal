"""Local, cosmetic first-person pose. UE centimetres; crew rigs face local -X."""
import math

import unreal as u

from expedition_scene import EYE, PRESETS
from threshold import DEPTH
from meg_plan import DECK


def _spawn(s):
    # Spawn in the play world, never in the persistent editor level.
    call = u.get_default_object(u.GameplayStatics).call_method
    scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
    origin = u.Transform(location=s.pawn.get_actor_location())
    actor = call("BeginDeferredActorSpawnFromClass", (
        s.world, u.Actor.static_class(), origin,
        u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, s.pawn, scale))
    if not actor:
        raise RuntimeError("Could not spawn local operator body")
    call("FinishSpawningActor", (actor, origin, scale))
    actor.set_actor_hidden_in_game(True)
    actor.set_actor_enable_collision(False)
    mesh = actor.call_method("AddComponentByClass", (
        u.PoseableMeshComponent.static_class(), False, u.Transform(), False))
    mesh.set_mobility(u.ComponentMobility.MOVABLE)
    mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    mesh.set_cast_shadow(False)
    mesh.set_only_owner_see(True)

    role = PRESETS[s.operator.equipped_index(s)]
    source = s.actors["LD_Operator_"+role].get_component_by_class(u.SkeletalMeshComponent)
    mesh.set_skinned_asset_and_update(source.get_skeletal_mesh_asset(), True)
    for i, material in enumerate(source.get_materials()):
        mesh.set_material(i, material)
    # FaceN covers the continuous skin down to the toes, beneath the separate boots.
    skin = mesh.get_material_index("Face"+str(PRESETS.index(role)))
    if skin >= 0:
        mesh.set_material(skin, s.operator.cut)
    # Local +X is backwards. Lean from the waist, keeping pelvis and feet planted.
    space = u.BoneSpaces.COMPONENT_SPACE
    spine = mesh.get_bone_rotation_by_name("spine_01", space)
    mesh.set_bone_rotation_by_name("spine_01", spine.combine(u.Rotator(pitch=-6.)), space)
    # Both are dedicated subtrees. Leave the clavicles, collar and webbing intact.
    for name in ("neck_01", "attach_pack"):
        mesh.set_bone_scale_by_name(name, u.Vector(0, 0, 0), space)
    return actor, mesh


class FirstPersonBody:
    """Create once after OperatorView. Tick even on frames consumed by a menu."""

    def __init__(self, s):
        self.actor, self.mesh = _spawn(s)
        self.visible = False
        self.armed = False
        self.phase = self.forward = self.right = 0.
        self.space = u.BoneSpaces.COMPONENT_SPACE
        self.rest = {bone+side: self.mesh.get_bone_rotation_by_name(bone+side, self.space)
                     for bone in ("thigh", "calf", "foot", "upperarm", "lowerarm")
                     for side in ("_l", "_r")}
        self.ankles = {side: self.mesh.get_bone_location_by_name("foot"+side, self.space)
                       for side in ("_l", "_r")}

    def _rotate(self, bone, pitch, roll=0.):
        rot = self.rest[bone].combine(u.Rotator(pitch=pitch, roll=roll))
        self.mesh.set_bone_rotation_by_name(bone, rot, self.space)

    def _stride(self, s, yaw, dt):
        # The weapon viewmodel supplies both hands. Hide from the clavicles so
        # the sleeve's blended shoulder weights collapse with the rest of the arm.
        if self.armed != s.combat.visible:
            self.armed = s.combat.visible
            for bone in ("clavicle_l", "clavicle_r"):
                if self.armed:
                    self.mesh.set_bone_scale_by_name(bone, u.Vector(0, 0, 0), self.space)
                else:
                    self.mesh.reset_bone_transform_by_name(bone)
        v = s.pawn.get_velocity()
        speed = math.hypot(v.x, v.y)
        c, sn = math.cos(yaw), math.sin(yaw)
        blend = 1. - math.exp(-14.*dt)
        scale = max(225., speed)
        self.forward += ((v.x*c+v.y*sn)/scale-self.forward)*blend
        self.right += ((v.y*c-v.x*sn)/scale-self.right)*blend
        airborne = s.takeoff is not None
        amount = 0. if airborne else math.hypot(self.forward, self.right)
        self.phase = (self.phase + math.tau*dt*min(speed/133., 2.6)) % math.tau
        breath = .65*math.sin(s.time*1.8)
        for side, sign in (("_l", 1.), ("_r", -1.)):
            swing = 0. if airborne else sign*math.sin(self.phase)
            lift = (.56 + .19*sign) if airborne else amount*max(0., sign*math.cos(self.phase))**2
            reach = self.forward*swing
            lateral = self.right*swing
            self._rotate("thigh"+side, -15*reach-12*lift, 9*lateral)
            self._rotate("calf"+side, -15*reach+17*lift, 9*lateral)
            # Restore a level sole on contact. Each kit has its own staggered stance.
            foot = "foot"+side
            ankle = self.ankles[side]
            target = u.Vector(ankle.x-19*reach, ankle.y-12*lateral, ankle.z+7*lift)
            self.mesh.set_bone_location_by_name(foot, target, self.space)
            self._rotate(foot, 5*lift)
            if not self.armed:
                self._rotate("upperarm"+side, -7+9*reach+breath, -sign*2)
                self._rotate("lowerarm"+side, -9+6*reach+breath)

    def tick(self, s, dt):
        camera = s.combat.camera
        view = camera.get_camera_rotation()
        pitch = (view.pitch+180.) % 360. - 180.
        eye = camera.get_camera_location()
        # Exclude crouched links, stepped transitions and lowered review cameras.
        standing = (EYE+s.elevation-s.layer*DEPTH)*100
        blocked = (s.terminal or s.operator.active or s.inspect.active
                   or s.menu.page or s.settings.is_open or s.preferences.is_open or s.return_at
                   or s.transit or s.ramp is not None or s.elevation not in (0., -6., DECK)
                   or (s.takeoff is None and abs(eye.z-standing) > 5.))
        show = not blocked and pitch < (-44. if self.visible else -48.)
        if show:
            yaw = math.radians(view.yaw)
            self._stride(s, yaw, dt)
            # Set the chest behind the eye so the webbing doesn't eclipse the boots.
            floor = eye - u.Vector(31*math.cos(yaw), 31*math.sin(yaw), EYE*100)
            self.actor.set_actor_location_and_rotation(
                floor, u.Rotator(yaw=view.yaw+180.), False, True)
        if show != self.visible:
            self.actor.set_actor_hidden_in_game(not show)
            self.visible = show
            if not show:
                self.forward = self.right = 0.

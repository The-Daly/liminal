"""One transient practice model, only while operating the center lane."""
import unreal as u
from armory_catalog import STUDIES
from expedition_viewmodel import aim_fraction
from ld_office_traces import _scenery
from range_mount import CAPACITY, EXHIBITS, RELOAD, SIGHT_HEIGHT, RangeMount, at_mount, reload_track
from shot_motion import motion


class MountStation:
    def __init__(self):
        self.gun = self.actor = None

    def clear(self):
        if self.actor:
            self.actor.destroy_actor()
        self.gun = self.actor = None

    def update(self, combat, dt, x, y, pressed, panel):
        s = combat.s
        if not combat.loan and not self.gun:
            return False
        view = combat.camera.get_camera_rotation()
        if not combat.loan or panel or not at_mount(x,y,view.yaw,view.pitch):
            if self.gun:
                combat.aim = 0.
                combat.long_view.hide()
            self.clear()
            return False
        if "K" in pressed:
            index = EXHIBITS.index(self.gun.key)+1 if self.gun else 0
            self.clear()
            combat.display(False)
            combat.lower = 0.
            if index < len(EXHIBITS):
                self.gun = RangeMount(EXHIBITS[index])
                self.actor = _scenery(s.world,"Study_"+self.gun.key,combat.camera.get_camera_location())
        gun = self.gun
        if not gun:
            return False
        gun.tick(dt)
        art = STUDIES[gun.key]
        if "L" in pressed and gun.reload():
            combat.sound.play("reload")
        elif "LeftMouseButton" in pressed and not gun.remaining and not gun.cooldown:
            if gun.shoot():
                combat.sound.play("shot", pitch=.72)
                combat.shot += 1
                combat.shot_interval = combat.shot_age if combat.shot_item == gun.key else 1.
                combat.shot_age = 0.
                combat.shot_item = gun.key
                combat.smoke.pending = True
                feedback = combat.resolve_hits([combat.sightline()], True)
                if feedback:
                    combat.hit = .2
                    combat.sound.play("hit")
                    s.notify(feedback)
            else:
                combat.sound.play("dry")
        combat.visible = True
        aiming = "RightMouseButton" in s.held and not gun.remaining
        combat.aim = aim_fraction(combat.aim,aiming,dt)
        push,lift,twist = motion(gun.key,combat.shot_age,combat.aim,combat.shot,combat.shot_interval)
        dip,reach,press,palm,case = reload_track(gun.key,1-gun.remaining/RELOAD)
        sight = SIGHT_HEIGHT.get(gun.key, art.crown+2)
        height = (art.crown+9)*(1-combat.aim) + sight*combat.aim
        local = u.Vector(art.half_span+15-3*push, 12*(1-combat.aim), -height-2*dip)
        base = u.MathLibrary.transform_location(u.Transform(rotation=view,
            location=combat.camera.get_camera_location()),local)
        # Keep the relaxed cant out of the calibrated aperture at full aim.
        cant = 1-combat.aim if gun.key in SIGHT_HEIGHT else 1.
        tilt = u.Rotator(pitch=lift*1.4-4*dip,yaw=twist*.3-9*dip,roll=10*dip-2*press*cant)
        pose = u.MathLibrary.compose_rotators(tilt,view)
        self.actor.set_actor_location_and_rotation(base,pose,False,True)
        combat.long_view.mount_reload(base,pose,palm,reach,press,case)
        muzzle = base+u.MathLibrary.get_forward_vector(pose)*art.half_span
        combat.muzzle_effects(muzzle,pose,gun.key,False)
        s.hud.set(s.hud.reticle, "X" if combat.hit else "+")
        action = "Loading..." if gun.remaining else "L Load   K Next"
        s.hud.set(s.hud.weapon,f"RANGE / {art.label}    {gun.loaded}/{CAPACITY}    {action}")
        return True

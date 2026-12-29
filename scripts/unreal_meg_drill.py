"""Rendered HQ navigation, interaction and progression test on a disposable MEG profile."""
import unreal as u

import expedition_scene as scene
import meg_plan as plan
import threshold
from expedition_run import ExpeditionRun
from room_model import LOFT_COST
from quarters_tour import furnishings
from unreal_play_review import controls, warmup


def exercise(s, command, check):
    settle, key, press, photo = controls(s, command, "MEG")
    yield from warmup(s, command, check)
    check(s.run.team=="meg" and abs(s.pawn.get_actor_location().x/100-plan.X)<.1,
          "HQ spawn in arrival ring")
    check(not s.run.in_office and not s.run.active, "spawn is safe")

    def view(x, y, yaw, pitch=0., expected=None):
        s.move.stop_movement_immediately()
        s.place_depth(plan.X+x,y,0.)
        s.pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
        yield from settle()
        if expected:
            site = s.nearby(plan.X+x,y)
            check(site and site.key==expected, f"aim {expected} (found {site})")

    if "-LDTrainingMounts" in u.SystemLibrary.get_command_line():
        from expedition_range import FIRING_LINE
        from range_mount import EXHIBITS, CAPACITY, RELOAD, SIGHT_HEIGHT
        yield from view(-4.25,-5.97,-90,-22,"hq_range")
        yield from press("F")
        yield from press("F")
        c = s.combat
        check(c.loan and c.loan.reserve==16,"training pistol")
        before = tuple(s.run.pack)
        x,y = FIRING_LINE
        yield from view(x-plan.X,y,0)
        for name in EXHIBITS:
            yield from press("K")
            check(c.station.gun and c.station.gun.key==name,"selected "+name)
            case = c.long_view.parts["TrainingCase"]
            def case_position():
                return case.get_editor_property("relative_location")
            seated = case_position()+u.Vector()
            command("slomo 0.35")
            yield from key("L",True)
            yield from key("L",False)
            check(c.station.gun.remaining>0, "reload began "+name)
            while c.station.gun.remaining > RELOAD*.77:
                yield
            check(c.long_view.active=={"Support","TrainingCase"}, "glove reaches "+name)
            yield from photo("RELOAD_"+name, immediate=True)
            while c.station.gun.remaining > RELOAD*.57:
                yield
            check(case_position().z < seated.z-50,
                  f"case clears {name}: {seated.z} to {case_position().z} at {c.station.gun.remaining}")
            while c.station.gun.remaining > RELOAD*.31:
                yield
            yield from photo("INSERT_"+name, immediate=True)
            command("slomo 1")
            yield from settle(.8)
            check(c.long_view.active=={"TrainingCase"} and (case_position()-seated).length()<.01,
                  "case reseated and glove retracted "+name)
            check(c.station.gun.loaded==CAPACITY,"loaded "+name)
            yield from photo("MOUNT_"+name)
            yield from key("RightMouseButton",True)
            yield from settle(.6)
            check(c.aim==1 and c.trace() in c.plates[1],"aimed "+name)
            if name in SIGHT_HEIGHT:
                ring = u.MathLibrary.transform_location(c.station.actor.get_actor_transform(),
                                                         u.Vector(-28.88,0,SIGHT_HEIGHT[name]))
                offset = ring-c.camera.get_camera_location()
                axis = u.MathLibrary.get_forward_vector(c.camera.get_camera_rotation())
                along = offset.x*axis.x + offset.y*axis.y + offset.z*axis.z
                check(along > 0 and (offset-axis*along).length() < .1,
                      "centered sight "+name)
            yield from photo("MOUNT_AIM_"+name)
            yield from press("LeftMouseButton")
            check(c.down[1] and c.station.gun.loaded==CAPACITY-1,"hit "+name)
            yield from key("RightMouseButton",False)
        yield from view(x-plan.X-2,y,0)
        check(not c.station.actor and c.loan.reserve==16 and tuple(s.run.pack)==before,
              "return to unmodified pistol and field inventory")
        u.log("LD: TRAINING MOUNTS PASSED")
        return

    def climb(direction, capture=False):
        yield from press("F")
        yield from settle(.46)
        check(s.climbing and not s.climbing.progress and s.hands.visible,"mounted, stationary, gloves visible")
        yield from key(direction,True)
        if capture:
            yield from settle(.69)
            yield from key(direction,False)
            progress = s.climbing.progress
            yield from photo("ASCENT")
            check(0 < progress < 1 and s.climbing.progress==progress,"release W to pause")
            yield from key(direction,True)
        end = s.time+14.
        while s.climbing and s.time < end:
            yield
        yield from key(direction,False)
        check(not s.climbing and not s.pc.is_move_input_ignored() and not s.hands.visible,
              "dismount restores control")
        yield from settle(.65)

    for name,x,y,yaw,pitch in (
            ("BRIEFING",-.4,2.,-30,-7), ("SPAWN",.2,2.7,-92,-9),
            ("COMMS",-.6,-5.6,-76,-8), ("RANGE",-5.3,-5.97,-103,-5),
            ("RESEARCH",10.23,-5.63,-124,-9), ("MESS",11.39,1.03,2,-8),
            ("CONTAINMENT",12.92,-6.15,-47,-17), ("QUARTERS",1.65,5.04,177,-4),
            ("STARTER",-3.1,6.4,70,8), ("RANGE_SIGN",-4.65,-2.7,-90,16)):
        yield from view(x,y,yaw,pitch)
        yield from photo(name,show_ui=False)

    for i, cx in enumerate(plan.BEDROOMS):
        yield from view(cx-1.1,5.04,90)
        goal = u.Vector((plan.X+cx-1.1)*100,723.,scene.EYE*100)
        s.pawn.set_actor_location(goal,True,False)
        check(abs(s.pawn.get_actor_location().y-goal.y)<1.,f"enter quarters {'ABCDEF'[i]}")
    yield from view(-6.9,-.3,180,0,"hq_storage")
    yield from press("I")
    check(s.terminal and s.terminal.mode=="locker","personal storage opens")
    yield from press("I")
    yield from view(10.86,-3.1,0,-21,"hq_water")
    yield from view(1.25,-.94,0,-28,"hq_dispatch")
    yield from press("F")
    check(s.anchor.open,"dispatch opens from briefing table")
    yield from press("F")
    yield from view(-2.25,-4.33,180)
    check(not s.nearby(plan.X-2.25,-4.33), "former Receiving threshold has no prompt")
    yield from photo("CROSSING",show_ui=False)
    yield from view(-3.1,7.22,65)
    yield from press("C")
    check(s.terminal and s.terminal.mode=="room","Quarters C customization opens")
    yield from press("C")
    s.run.home.stock.update(LOFT_COST)
    s.run.home.loft_kit=True
    s.run.craft("loft")
    check(ExpeditionRun(s.run._path).home.loft, "installed loft survives reload")
    s.run.home.cooker_tier = s.run.home.storage_tier = 4
    s.run.home.equipped.update(furnishings())
    s.run.home.owned.update(furnishings().values())
    yield from view(-3.1,6.4,70,8)
    yield from photo("WORKSHOP",show_ui=False)
    yield from view(-1.02,6.62,122,4)
    yield from photo("QUARTERS_C",show_ui=False)
    yield from view(-2.61,8.66,180,-18,"task")
    yield from press("F")
    check("Desk" in s.home.unlit,"switch off desk light")
    yield from press("F")
    check("Desk" not in s.home.unlit,"switch on desk light")
    yield from view(-2.61,8.39,180,-32,"log")
    yield from press("F")
    check("02:17" in s.message,"read desk log")
    yield from photo("DESK")
    yield from view(-2.32,10.42,180,-4,"shelf")
    yield from press("F")
    check(s.terminal and s.terminal.mode=="room","shelf opens collection")
    yield from press("C")
    yield from view(-2.32,10.42,180,-38,"bins")
    yield from press("F")
    check(s.terminal and s.terminal.mode=="locker","supply bins access storage")
    yield from press("I")
    yield from view(-1.56,9.53,90,-32,"stove")
    yield from press("F")
    check(s.terminal and s.terminal.rows()[s.terminal.index]=="cook","cook at stove")
    yield from press("C")
    yield from view(-1.90,7.21,90,0,"hq_up")
    yield from press("F")
    yield from press("F")
    yield from settle(.4)
    check(not s.climbing and not s.pc.is_move_input_ignored(),"second F dismounts")
    yield from climb("W",True)
    check(s.elevation==plan.DECK, "climb to the loft")
    s.pc.set_control_rotation(u.Rotator(yaw=154,pitch=-22))
    yield from photo("LOFT",show_ui=False)
    s.pc.set_control_rotation(u.Rotator(yaw=-90,pitch=-48))
    yield from settle()
    yield from climb("S")
    check(s.elevation==0., "return to workshop")
    yield from view(15.45,-11.54,90,-42,"hq_shaft")
    yield from photo("LADDER")
    yield from climb("S")
    check(s.run.in_office and not s.layer and not s.run.active, "shaft enters Level 0")
    yield from photo("THRESHOLD",show_ui=False)
    s.cross(-2.65,-62.,90)
    yield from settle(.65)
    yield from press("F")
    check(abs(s.pawn.get_actor_location().x/100-plan.X)<.1, "enter HQ at station gate")
    yield from view(-13.6,3.,180)
    check(s.run.in_office, "west hallway exits into Level 0")
    yield from view(-4.25,-5.97,-90,-22,"hq_range")
    yield from press("F")
    check(s.run.active and not s.open,"HQ range console deploys")
    yield from press("F")
    check(s.combat.loan and s.combat.loan.reserve==16,"loan counter available")
    x,y = scene.ZONES[scene.STABLE]
    s.cross(x+scene.EXIT_OFFSET,y+6,90)
    yield from settle()
    yield from press("F")
    yield from settle(1.)
    check(not s.run.active and abs(s.pawn.get_actor_location().x/100-plan.X+6.9)<.1,
          "extraction returns to HQ storage")
    u.log("LD: MEG HQ PASSED")

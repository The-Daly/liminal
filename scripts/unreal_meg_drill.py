"""Rendered HQ navigation, interaction and progression test on a disposable MEG profile."""
import unreal as u

import expedition_scene as scene
import meg_plan as plan
import threshold
from expedition_run import ExpeditionRun
from room_model import LOFT_COST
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

    def hold():
        yield from key("F",True)
        yield from settle(1.15)
        yield from key("F",False)
        yield from settle(.65)

    for name,x,y,yaw,pitch in (
            ("BRIEFING",-.4,2.,-30,-7), ("SPAWN",.2,2.7,-92,-9),
            ("COMMS",-.6,-5.6,-76,-8), ("RANGE",-5.3,-5.97,-103,-5),
            ("RESEARCH",10.23,-5.63,-124,-9), ("MESS",11.39,1.03,2,-8),
            ("CONTAINMENT",12.92,-6.15,-47,-17), ("QUARTERS",1.65,5.04,177,-4),
            ("STARTER",-3.1,6.8,64,-12)):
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
    yield from view(-2.25,-4.33,180,0,"hq_halls")
    yield from view(-3.1,7.22,65)
    yield from press("C")
    check(s.terminal and s.terminal.mode=="room","Quarters C customization opens")
    yield from press("C")
    s.run.home.stock.update(LOFT_COST)
    s.run.home.loft_kit=True
    s.run.craft("loft")
    check(ExpeditionRun(s.run._path).home.loft, "installed loft survives reload")
    yield from settle()
    yield from photo("WORKSHOP",show_ui=False)
    yield from view(-1.90,7.21,90,0,"hq_up")
    yield from hold()
    check(s.elevation==plan.DECK, "climb to the loft")
    s.pc.set_control_rotation(u.Rotator(yaw=154,pitch=-22))
    yield from photo("LOFT",show_ui=False)
    s.pc.set_control_rotation(u.Rotator(yaw=-90,pitch=-48))
    yield from settle()
    yield from hold()
    check(s.elevation==0., "return to workshop")
    yield from view(15.45,-11.54,90,-42,"hq_shaft")
    yield from photo("LADDER")
    yield from hold()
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

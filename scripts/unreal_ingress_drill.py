"""Rendered PIE probes for Level 0 remnants and recoverable ground loot."""
import unreal as u

from expedition_run import ExpeditionRun, WATER, BATTERY
from expedition_scene import EYE
from field_attachments import SCOPE
from ingress_sites import LOCKERS, SCENES, FINDS
from locker_phases import phase
from loot_arrangements import arrangement
from office_traces import TRUNK, TRACES
from outpost_site import DOOR_X, LOOSE, SITE
from threshold import DEPTH


def exercise(s, check, view, verify, visible, press, photo, settle):
    traces = s.traces
    for site in SCENES:
        actor, block = traces.landmarks[site.name]
        verify(actor, site.name)
        x, y = site.x, site.y
        far = site.name in ("IngressSedan", "IngressBurnt", "IngressCrossing")
        pitch = -18 if site.name in ("IngressChair", "IngressCouch", "IngressTable") else -9
        yield from view(x-1.6, y-(4.5 if far else 3.45), site.layer, 65, pitch)
        check(not s.hud.context._last[0] and block.get_actor_enable_collision(), site.name+" inert")
        yield from photo(site.name.upper())
        target = block.get_actor_location()
        s.pawn.set_actor_location(target, True, True)
        check((target-s.pawn.get_actor_location()).length() > 35., "solid " + site.name)

    for cycle in range(15):
        traces.arrange(s, cycle)
        for slot, site in enumerate(LOCKERS):
            actor, block = traces.lockers[slot]
            verify(actor, phase(slot, cycle))
            assert block.get_actor_enable_collision()
            if (cycle, slot) in ((0, 0), (0, 2), (0, 4), (1, 1), (2, 4), (3, 3)):
                yield from view(site.x, site.y-2.75, site.layer, 90, -17)
                yield from photo(phase(slot, cycle).upper())
        for slot, key in enumerate(FINDS):
            name, label = arrangement(slot, cycle)
            verify(s.actors["LD_Supply_"+key], name)
            assert traces.labels[key] == label
    traces.arrange(s, s.run.cycle)
    check(traces.cycle == s.run.cycle, "36 cabinet poses and 15 corner finds; restored deployment")

    x, y, layer = SITE.x, SITE.y, SITE.layer
    yield from view(x+DOOR_X, y-8., layer, 90, -12)
    yield from photo("OUTPOST_DOOR")
    target = u.Vector((x+DOOR_X)*100,(y-3.95)*100,(EYE-layer*DEPTH)*100)
    s.pawn.set_actor_location(target, True, True)
    check((target-s.pawn.get_actor_location()).length() < 1, "outpost doorway sweep")
    yield from view(x+.35, y-4.58, layer, 100, -16)
    yield from photo("OUTPOST")
    yield from view(x-1.47, y-1.68, layer, -86, -36)
    yield from photo("TRAIL")

    def count(item):
        return s.run._inventory.carried.quantity(item)

    for key, (dx, dy) in LOOSE.items():
        item = s.run.loose_items[key]
        before = count(item)
        yield from view(x+dx, y+dy-1.19, layer, 90, -53)
        check(s.hud.context._last[0] == "F) Take", "loose prompt "+key)
        yield from photo("LOOSE_"+key.upper())
        yield from press("F")
        check(count(item) == before+1 and key not in s.ground.actors, "take "+key)
        yield from press("F")
        check(count(item) == before+1 and ExpeditionRun(s.run._path).loose_claimed(key), "once "+key)

    yield from view(x, y-3.95, layer, 90, -55)
    before = count(BATTERY)
    yield from press("I")
    menu = s.terminal
    grid = menu.layout
    grid.select(next(i for i, row in enumerate(grid.cells) if row and row.key == BATTERY))
    yield from press("Enter")
    check("Drop stack" in menu.context_actions, "pack offers Drop stack")
    for _ in range(menu.context_actions.index("Drop stack")):
        yield from press("Down")
    yield from press("Enter")
    check(count(BATTERY) < before and len(s.run.drops) == 1, "dropped battery stack: "+s.message)
    drop = s.run.drops[0]
    yield from press("I")
    check(ExpeditionRun(s.run._path).drops == (drop,) and drop.id in s.ground.actors, "drop saved")
    yield from photo("DROPPED")
    yield from press("F")
    check(count(BATTERY) == before and not s.ground.actors and not ExpeditionRun(s.run._path).drops,
          "drop recovered exactly once")

    site = TRACES[TRUNK]
    x, y = site.target
    tag = "LD_Supply_"+TRUNK
    closed, opened = s.actors[tag], traces.remnants[TRUNK]
    verify(closed, "CrashClosed")
    verify(opened, "CrashOpen")
    yield from view(x-2.5, y-4., site.layer, 66, -10)
    yield from photo("WRECK")
    yield from view(x-1.7, y+1., site.layer, -30, -24)
    yield from press("F")
    check(not s.run.office_searched(TRUNK) and not visible(opened), "trunk inaccessible from flank")
    yield from view(x, y-1.42, site.layer, 90, -27)
    check(s.hud.context._last == ("F) Search", site.label), "trunk prompt")
    yield from photo("TRUNK")
    bag = s.run._inventory.carried
    limit = bag.max_slots
    bag.max_slots = 0
    yield from press("F")
    bag.max_slots = limit
    check(visible(closed) and not visible(opened) and not s.run.office_searched(TRUNK), "trunk retry")
    yield from press("F")
    check(count(SCOPE) == 1 and visible(opened) and not visible(closed), "scope from trunk: "+s.message)
    yield from press("F")
    check(count(SCOPE) == 1 and ExpeditionRun(s.run._path).office_searched(TRUNK), "one scope")
    yield from photo("OPEN_TRUNK")
    for slot, (key, site) in enumerate(FINDS.items()):
        x, y = site.target
        for dx, dy, yaw in ((0, 1.5, -90), (1.5*site.side, 0, 180 if site.side == 1 else 0)):
            yield from view(x+dx, y+dy, site.layer, yaw, -35)
            yield from press("F")
            check(not s.hud.context._last[0] and not s.run.office_searched(key), "no through-wall "+key)
        yield from view(x, y-1., site.layer, 90, -49)
        check(s.hud.context._last == ("F) Search", traces.labels[key]), "corner prompt "+key)
        yield from photo("FIND_"+site.name.upper())
        yield from press("F")
        check(s.run.office_searched(key) and not visible(s.actors["LD_Supply_"+key]), "claimed "+key+": "+s.message)
        saved = s.run.pack
        yield from press("F")
        check(saved == s.run.pack and not s.actors["LD_Supply_"+key+"_Footprint"].get_actor_enable_collision(),
              "no duplicate or ghost collision "+key)
    u.log("LD: INGRESS DRILL PASSED")

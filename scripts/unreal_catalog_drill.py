"""Review each silhouette in PIE on a disposable profile, with one drop at a time."""
import unreal as u
import threshold

from armory_catalog import STUDIES, PORTABLE
from armory_models import MESHES, RACK
from expedition_firearm import PISTOL
from expedition_run import RIFLE_AMMO
from field_attachments import REFLEX, LIGHT
from ld_office_traces import _scenery
from meg_plan import X
from unreal_play_review import controls, warmup


def exercise(s, command, check):
    settle, key, press, photo = controls(s, command, "CATALOG")
    yield from warmup(s, command, check)
    x, y = X-1.96, -.24
    s.cross(x,y,90)
    yield from settle(.6)
    gun = s.combat.field
    for item in (PISTOL, REFLEX, LIGHT):
        if not s.run._inventory.carried.quantity(item):
            s.run._inventory.carried.add_item(s.run._registry,item)
    catalog = [(name, "weapon_ld_"+name) for name in STUDIES]
    catalog.extend((MESHES[item][0],item) for item, _, _ in RACK)
    wood_review = "-LDWoodReview" in u.SystemLibrary.get_command_line()
    if wood_review:
        from unreal_armory_finishes import _WOOD
        catalog = [(name,item) for name,item in catalog if name in _WOOD]
        check(len(catalog) == len(_WOOD), "every stained model registered")
    # Capture under the same ceiling lights. Mounted props are not takeable.
    for name, item in catalog:
        pack = s.run._inventory.carried
        if item in MESHES:
            if not pack.quantity(item):
                pack.add_item(s.run._registry,item)
            msg = s.run.drop(item,1,x,y,0.,gun=gun)
            check(msg.startswith("Dropped"), msg)
            s.ground.sync()
            drop = s.run.drops[-1]
            actor = s.ground.actors[drop.id]
        else:
            floor = u.Vector(x*100,y*100,.25)
            actor = _scenery(s.world,"Study_"+name,floor)
            actor.set_actor_rotation(u.Rotator(roll=90),False)
            center, half = actor.get_actor_bounds(False)
            actor.set_actor_location(floor+(floor-center)+u.Vector(0,0,half.z),False,True)
        center, half = actor.get_actor_bounds(False)
        check(abs(center.z-half.z)<1, "grounded "+name)
        height = max(half.x*1.29, half.y*2.35)/100+center.z/100
        s.place_depth(x,y,(1.58-height)/threshold.DEPTH)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-89.8))
        yield from photo(name,show_ui=False)
        if item not in MESHES:
            actor.destroy_actor()
            continue
        s.place_depth(x,y-.40,0.)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-75.4))
        yield from settle(.12)
        check(s.ground.focus(x,y-.4)==drop, "focus "+name)
        s.ground.interact(drop, {"F"})
        check(drop.id not in s.ground.actors and s.run._inventory.carried.quantity(item)==1,
              "pickup "+name)
        if item != PISTOL:
            s.run.discard(item)
    if wood_review:
        u.log(f"LD: WOOD FLOOR PASSED {len(catalog)}")
        return
    u.log("LD: CATALOG FLOOR PASSED")

    s.cross(*threshold.START,90)
    yield from settle(.5)
    for item, entry in PORTABLE.items():
        pack = s.run._inventory.carried
        pack.add_item(s.run._registry, item)
        if not pack.quantity(RIFLE_AMMO):
            pack.add_item(s.run._registry, RIFLE_AMMO, 12)
        gun.equip(item)
        check(gun.item_id == item, "equip "+item)
        if item == "weapon_ld_m4a1":
            yield from press("Tab")
            grid = s.terminal.layout
            grid.select(next(i for i,r in enumerate(grid.cells) if r and r.key == item))
            yield from press("Enter")
            yield from press("Enter")
            check(s.bench.active, "study inspection")
            yield from press("Enter")
            yield from press("F")
            yield from press("Up")
            yield from press("Enter")
            yield from press("F")
            check(gun.light and gun.optic=="Reflex", "fitted study optic and light")
            yield from photo("LOADOUT")
            yield from press("Q")
            yield from photo("PACK")
            yield from press("Tab")
        before = pack.quantity(RIFLE_AMMO)
        gun.reload()
        check(gun.reloading, "reload "+item)
        while gun.reloading:
            yield
        yield from key("RightMouseButton", True)
        yield from settle(.54)
        view = s.combat.long_view
        mesh = MESHES[item][0]
        check(s.combat.aim == 1 and mesh in view.active and
              view.parts[mesh].static_mesh.get_name() == "SM_LD_"+mesh, "aim "+item)
        if item in ("weapon_ld_m4a1", "weapon_ld_ak74", "weapon_ld_m700"):
            yield from photo("ADS_"+entry.label)
        s.combat.fire(*threshold.START)
        check(s.run._inventory.carried.quantity(RIFLE_AMMO) == before-1, "fire "+item)
        yield from key("RightMouseButton", False)
        gun.equip(PISTOL)
        s.run.discard(item)
    u.log("LD: CATALOG COMBAT PASSED")

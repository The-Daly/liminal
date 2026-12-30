"""Disposable PIE field-art check. Real drop and pickup transactions; no save grants."""
import unreal as u

from armory_models import MESHES,PARTS,RACK
from meg_plan import X
from field_attachments import DRIFT, HUSH, REFLEX, LIGHT, SCOPE
import threshold
from unreal_play_review import controls,warmup


def exercise(s, command, check):
    settle,key,press,photo = controls(s,command,"ARMORY")
    yield from warmup(s,command,check)
    s.cross(X-4.952,-3.77,-90,0.,0.)
    yield from settle(.7)
    for item, _, _ in RACK:
        for name in MESHES[item]:
            actor = s.actors["LD_Rack_"+name]
            origin,half = actor.get_actor_bounds(False)
            check(abs(origin.y/100+5.145)<.1,f"{name} displayed at rack")
            materials = actor.get_component_by_class(u.StaticMeshComponent).get_materials()
            finishes = {mat.get_name() for mat in materials if mat}
            check("M_LD_Armory_gunmetal" in finishes, f"{name} rack metal")
            timber = {"PipeShotgun": "walnut", "SawedOff": "cherry"}.get(name)
            if timber:
                check("M_LD_Armory_" + timber in finishes, f"{name} rack timber")
            u.log(f"LD: MESH {name} {origin} {half}")
    yield from photo("RACK",show_ui=False)

    # Clear floor on the approach to HQ. Keep the original FOV and all world lights.
    x,y = X-1.96, -.24
    s.cross(x,y+1.55,-90)
    yield from settle(.6)
    stack = s.run._inventory.carried
    for index,(item,_,_) in enumerate(RACK):
        stack = s.run._inventory.carried
        if not stack.quantity(item):
            stack.add_item(s.run._registry,item)
        message = s.run.drop(item,1,x,y+.55*(index-1.5),0.,gun=s.combat.field)
        check(message.startswith("Dropped"),message)
    s.ground.sync()
    rows = [r for r in s.ground.rows if r.item_id in MESHES]
    check(len(rows)==len(RACK),"all four rack firearms in world")
    for row in rows:
        actor = s.ground.actors[row.id]
        center,half = actor.get_actor_bounds(False)
        check(abs(center.z-half.z)<1 and abs(center.x-row.x*100)<1 and abs(center.y-row.y*100)<1,
              f"{row.item_id} lying on ground, not at viewmodel origin")
        check(len(actor.get_components_by_class(u.StaticMeshComponent))==len(MESHES[row.item_id]),
              "weapon parts remain together")
    def overhead(x,y,height):
        s.move.stop_movement_immediately()
        s.place_depth(x,y,(1.58-height)/5.)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-89.8))
    overhead(x,y,1.92)
    yield from photo("LINEUP",show_ui=False)
    for row in rows:
        part = MESHES[row.item_id][0]
        ext = s.ground.actors[row.id].get_actor_bounds(False)[1]
        overhead(row.x,row.y,max(ext.x*1.32,ext.y*2.35)/100+.055)
        yield from photo(part,show_ui=False)
        s.place_depth(row.x,row.y-.40,0.)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-75.4))
        yield from settle()
        check(s.ground.focus(row.x,row.y-.4)==row, "aim "+part)
        yield from press("F")
        check(row.id not in s.ground.actors and s.run._inventory.carried.quantity(row.item_id),
              "pickup "+part)
    rifle = "weapon_survey_rifle"
    for index,part in enumerate(PARTS):
        s.run._inventory.carried.add_item(s.run._registry, part)
        message = s.run.drop(part,1,x+.24*(index-2),y,0.,gun=s.combat.field)
        check(message.startswith("Dropped"),message)
    s.ground.sync()
    overhead(x,y,1.04)
    yield from photo("PARTS",show_ui=False)
    for row in s.ground.rows:
        if row.item_id not in PARTS:
            continue
        actor = s.ground.actors[row.id]
        name = PARTS[row.item_id]
        center,half = actor.get_actor_bounds(False)
        check(actor.get_component_by_class(u.StaticMeshComponent).static_mesh.get_name()=="SM_LD_"+name
              and abs(center.z-half.z)<1, "resting "+name)
        s.place_depth(row.x,row.y-.4,0.)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-75.4))
        yield from settle(.2)
        check(s.ground.focus(row.x,row.y-.4)==row, "aim "+name)
        yield from press("F")
        check(row.id not in s.ground.actors and s.run._inventory.carried.quantity(row.item_id),
              "pickup "+name)
    s.cross(*threshold.START, 90)
    yield from settle(.6)
    yield from press("One")
    yield from press("Tab")
    for item, _, _ in RACK:
        grid = s.terminal.layout
        grid.select(next(i for i,r in enumerate(grid.cells) if r and r.key == item))
        yield from press("Enter")
        yield from press("Enter")
        check(s.bench.active and s.bench.item == item, "inspect " + item)
        if item == rifle:
            bench = s.bench
            def pick(mount, row=None):
                rect = mount.selector(bench.edge) if row is None else mount.row(bench.edge,row)
                x,y,w,h = rect
                check(bench.click(s,(x+w/2,y+h/2)), "click stayed on bench")

            optic,muzzle,light = bench.mounts
            check(bench.edge == s.hud.CELL_W-s.hud.CELL_GAP, "same edge as pack cells")
            check(bench.click(s,bench.table.anchor(optic)) and bench.menu and bench.selected == optic,
                  "click bare optic marker")
            check(bench.options == (REFLEX,SCOPE), "both carried sights")
            check("Reflex" not in bench.table.names, "opening options keeps bare gun bare")
            yield from press("Down")
            check(bench.table.names[-1] == "Scope" and not s.run.fitted_count(SCOPE),
                  "scope preview does not install")
            yield from photo("PREVIEW")
            yield from press("Escape")
            check(bench.active and "Scope" not in bench.table.names, "cancel restores bare rifle")
            pick(optic)
            yield from photo("OPTICS")
            yield from press("F")
            check(bench.menu and bench.preview and "Reflex" in bench.table.names
                  and not s.run.fitted_count(REFLEX), "first key previews default row")
            yield from press("Enter")
            check(s.combat.field.optic == "Reflex", "installed sight on carried weapon")
            pick(optic)
            yield from press("Down")
            check(bench.table.names[-1] == "Scope", "replacement preview")
            from unittest.mock import patch
            with patch.object(s.hud, "_mouse", return_value=(0., 100.)):
                bench.last_mouse = bench.pins[optic]
                bench.update(s, set())
                check(not bench.preview and bench.table.names[-1] == "Reflex",
                      "pointer exit restores installed sight")
                yield from press("F")
                check(bench.menu and bench.preview and bench.table.names[-1] == "Scope"
                      and s.combat.field.optic == "Reflex" and not s.run.fitted_count(SCOPE),
                      "keyboard restores hovered proposal without installing it")
            # Restoring the real viewport pointer is not player movement.
            bench.last_mouse = s.hud._mouse()
            yield from photo("SWAP_PREVIEW")
            preview_frame = bench.table.center, bench.table.span
            yield from key("SpaceBar",True)
            check((bench.table.center,bench.table.span) == preview_frame, "comparison holds camera frame")
            check(bench.comparing and bench.table.names[-1] == "Reflex" and s.takeoff is None,
                  "compare shows current sight without jumping")
            yield from photo("COMPARE")
            yield from press("Up")
            bench.click(s, bench.pins[muzzle])
            check(bench.comparing and bench.selected == optic and bench.cursor == 1,
                  "comparison locks the preview row and mount")
            yield from press("F")
            pick(optic,1)
            check(bench.menu and s.combat.field.optic == "Reflex" and not s.run.fitted_count(SCOPE),
                  "compare blocks keyboard and mouse commits")
            yield from key("SpaceBar",False)
            check(not bench.comparing and bench.table.names[-1] == "Scope" and bench.cursor == 1,
                  "release restores candidate without installing it")
            pick(optic,1)
            check(s.combat.field.optic == "Scope" and not s.run.fitted_count(REFLEX), "scope replaced sight")
            pick(light)
            pick(light,0)
            check(s.combat.field.light, "installed light")
            pick(muzzle)
            check(bench.options == (HUSH,DRIFT), "both carried muzzle parts")
            pick(muzzle,0)
            yield from photo("FITTED")
            pick(muzzle)
            yield from photo("MUZZLE")
            pick(muzzle,1)
            check(s.run.fitted_count(DRIFT) and not s.run.fitted_count(HUSH), "exclusive muzzle swap")
            yield from photo("BENCH")
            check(bench.table.models[-1].get_component_by_class(u.StaticMeshComponent)
                  .static_mesh.get_name() == "SM_LD_Drift", "preview mesh follows swap")
            yield from press("Right")
            yield from press("RightMouseButton")
            check(s.bench.table.zoom and s.bench.table.yaw == 285, "rotate and zoom")
            yield from photo("DETAIL")
            check(bench.click(s,bench.table.anchor(muzzle)) and bench.menu and bench.selected == muzzle,
                  "click fitted marker after rotation and zoom")
            yield from press("Down")
            check("Drift" not in bench.table.names and s.run.fitted_count(DRIFT)==1,
                  "removal preview leaves fitted part reserved")
            yield from photo("REMOVE_PREVIEW")
            yield from press("F")
            check(not s.run.fitted_count(DRIFT), "removed dampener")
            yield from press("Up")
            yield from press("F")
            yield from press("Down")
            yield from press("F")
            check(s.run.fittings[rifle] == (LIGHT,) and s.run._inventory.carried.quantity(REFLEX) == 1,
                  "removed optic back to pack")
        else:
            yield from photo("INSPECT_"+MESHES[item][0])
        yield from press("Q")
        check(not s.bench.active and s.bench.table is None and s.hud.pack_open, "return to pack")
    grid = s.terminal.layout
    check(grid.cells[grid.mounts["Sidearm"]].key == "weapon_service_pistol" and not any(
        row and row.key == "weapon_service_pistol" for row in grid.cells[:grid.SLOTS]),
        "holstered pistol occupies no pack cells")
    yield from photo("PACK_FIELD_GUNS")
    yield from press("Tab")
    for item, _, _ in RACK:
        if item != rifle:
            s.run.discard(item)
    study = "weapon_ld_m4a1"
    s.run._inventory.carried.add_item(s.run._registry,study)
    s.combat.field.equip(study)
    yield from press("Tab")
    grid = s.terminal.layout
    grid.select(next(i for i,r in enumerate(grid.cells) if r and r.key == study))
    yield from press("Enter")
    yield from press("Enter")
    check(bench.active and bench.item == study, "inspect study")
    pick(optic)
    pick(optic,0)
    pick(muzzle)
    pick(muzzle,0)
    yield from photo("STUDY")
    pick(optic)
    yield from photo("SIGHTS")
    pick(optic,1)
    pick(light)
    if s.run._inventory.carried.quantity(LIGHT) == 1:
        yield from press("Down")
        pick(light,0)
        check(bench.menu and rifle in s.run.attachment_owners(LIGHT), "reserved light stays with owner")
        yield from photo("RESERVED")
        check("FieldLight" not in bench.table.names, "no reserved preview")
        check(LIGHT not in s.run.fittings[study], "no borrowing reserved light")
    yield from press("Q")
    yield from press("Tab")
    yield from settle(.35)
    check("Hush" in s.combat.long_view.active and "Scope" in s.combat.long_view.active,
          "field model matches fitted study")
    yield from photo("FIELD")
    s.run._inventory.carried.add_item(s.run._registry,study)
    yield from press("Tab")
    grid = s.terminal.layout
    def select_copy(number):
        grid.select(next(i for i,r in enumerate(grid.cells) if r and r.key == study and r.copy_index == number))
        # Direct selection bypasses the pointer's dirty event.
        s.hud.show_terminal(s.terminal)

    def pack_parts():
        return tuple(str(s.hud.widgets[title][1].get_text()) for _, _, _, title in s.hud.mount_tiles)

    select_copy(1)
    yield from settle(.35)
    yield from photo("PACK_BARE")
    check(pack_parts() == ("Empty",)*3, "bare second copy shows no fitted parts: "+str(pack_parts()))
    yield from press("Enter")
    yield from press("Enter")
    check(bench.active and bench.copy_index == 1 and not {"Scope","Hush"}.intersection(bench.table.names),
          "second rifle opens bare")
    yield from photo("SECOND_BARE")
    pick(optic)
    pick(optic,0)
    check(s.run.fittings.get(study+"#1") == (REFLEX,), "second rifle has its own reflex")
    yield from photo("SECOND_REFLEX")
    saved = dict(s.run.fittings)
    table = bench.table
    yield from press("Right")
    yaw = table.yaw
    pick(optic)
    yield from press("F")
    check(bench.preview and "Reflex" not in table.names, "preview second sight removal")
    yield from key("SpaceBar", True)
    yield from press("J")
    check(bench.comparing and bench.copy_index == 1, "comparison locks weapon copy")
    yield from key("SpaceBar", False)
    yield from press("J")
    check(bench.table is table and table.yaw == yaw and not bench.menu and
          bench.copy_index == 0 and {"Scope","Hush"} <= set(table.names),
          "switch copy cancels preview without changing angle")
    yield from photo("COPY_SCOPE")
    yield from press("K")
    check(bench.copy_index == 1 and "Reflex" in table.names, "next copy by key")
    left, top, width, height = bench.COPY_SELECTOR
    for fraction, expected in ((.9,0), (.1,1)):
        bench.click(s,(left+width*fraction,top+height/2))
        check(bench.copy_index == expected and grid.cells[grid.cursor].copy_index == expected,
              "header wraps and follows pack selection")
    check(saved == s.run.fittings and s.combat.field.fit_key == study, "no transfer or equip")
    yield from photo("COPY_REFLEX")
    yield from press("Q")
    yield from settle(.35)
    check(pack_parts() == ("Reflex Sight","Empty","Empty"), "second pack copy has reflex only")
    yield from photo("PACK_REFLEX")
    select_copy(0)
    yield from settle(.35)
    check(pack_parts() == ("Survey Scope","Hush Suppressor","Empty"), "first pack copy has both parts")
    yield from photo("PACK_FITTED")
    yield from press("Tab")
    s.combat.field.equip(study,1)
    yield from settle(.4)
    check(s.combat.field.optic == "Reflex" and "Hush" not in s.combat.long_view.active,
          "second field rifle has no borrowed suppressor")
    s.combat.field.equip(study)
    yield from settle(.4)
    check(s.combat.field.optic == "Scope" and "Hush" in s.combat.long_view.active,
          "first rifle retains scope and suppressor")
    gun = s.combat.field
    gun.equip(study,1)
    x,y = threshold.START
    result = s.run.drop(study,1,x,y,0.,gun=gun,copy_index=0)
    check(result.startswith("Dropped"), result)
    s.ground.sync()
    row = s.run.drops[-1]
    check(row.fittings == saved[study] and gun.copy_index == 0 and gun.optic == "Reflex",
          "dropping earlier copy preserves equipped sight")
    s.place_depth(x,y-.4,0.)
    s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-75.4))
    yield from settle(.3)
    check(s.ground.focus(x,y-.4) == row, "aim at dropped copy")
    yield from photo("COPY_DROP")
    yield from press("F")
    check(row.id not in s.ground.actors and s.run.fittings[study] == (REFLEX,)
          and s.run.fittings[study+"#1"] == saved[study] and gun.optic == "Reflex",
          "pickup restores scoped copy separately")
    u.log("LD: ARMORY PASSED")

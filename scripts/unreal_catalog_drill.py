"""Review each silhouette in PIE on a disposable profile, with one drop at a time."""
import unreal as u
from expedition_panel import Row
from armory_catalog import ANIMATED_ACTION, MODERN_ACTION, FIXED_FEED
from ld_ground_loot import _floor_extent
import threshold

from armory_catalog import CASE_CONTACTS, CURVED_CONTACTS, DRUM_CONTACTS, STUDIES, PORTABLE, selected_studies
from armory_models import MESHES, PARTS, RACK, fitting_offset
from long_gun_view import PROFILES, REAR_FEED
from armory_catalog import MAG_CONTACTS
from shot_motion import smoke_profile
from expedition_firearm import PISTOL
from field_attachments import DRIFT, HUSH, REFLEX, LIGHT, OPTICS, compatible_parts, slot_for
from armory_layout import CENTER_Y
from ld_office_traces import _blocker, _scenery
from meg_plan import X
from unreal_play_review import controls, warmup


def inspect_catalog(s, shots, key, photo, check):
    """Exercise every portable assembly in the actual pack and bench on a disposable save."""
    def tap(button):
        yield from key(button, True)
        yield from key(button, False)

    pack = s.run._inventory.carried
    gun = s.combat.field
    for part in PARTS:
        if not pack.quantity(part):
            pack.add_item(s.run._registry, part)
    count = 0
    for item, title in shots:
        # Discard commits a replacement pack after each inspection.
        pack = s.run._inventory.carried
        if not pack.quantity(item):
            pack.add_item(s.run._registry, item)
        gun.equip(item)
        yield from tap("Tab")
        grid = s.terminal.layout
        grid.select(next(i for i, row in enumerate(grid.cells) if row and row.key == item))
        yield from tap("Enter")
        yield from tap("Enter")
        bench = s.bench
        check(bench.active and bench.item == item and bench.table.names == tuple(MESHES[item]),
              "bare inspection " + title)
        parts = compatible_parts(item)
        check({m.key for m in bench.pins} == {slot_for(p) for p in parts}, "pins " + title)
        for mount in bench.mounts:
            options = tuple(p for p in parts if slot_for(p) == mount.key)
            for i, part in enumerate(options):
                bench.click(s, bench.pins[mount])
                check(bench.menu and bench.selected == mount and bench.options == options,
                      f"{title} dropdown {mount.key}")
                before = tuple(s.run.fittings.get(item, ()))
                bench.cursor, bench.preview = i, True
                bench.draw(s)
                check(PARTS[part] in bench.table.names and mount.key in bench.table.part_extents
                      and before == tuple(s.run.fittings.get(item, ())), f"{title} preview {part}")
                if i == 1 and "-LDChoiceReview" in u.SystemLibrary.get_command_line():
                    # Keep the first preview stationary through the cold texture
                    # window. No mouse motion should be needed to resolve detail.
                    for _ in range(600):
                        if bench.table.final_refresh is None:
                            break
                        yield
                    check(bench.table.final_refresh is None, f"{title} settled {mount.key} preview")
                    yield from photo("CHOICE_"+mount.key.upper()+"_"+title)
                    yield from tap("H")
                    check(bench.clean and not bench.pins, "hidden leaders "+title)
                    yield from tap("F")
                    yield from tap("Down")
                    yield from tap("RightMouseButton")
                    check(bench.table.zoom and PARTS[part] in bench.table.names,
                          "clean preview detail "+part)
                    yield from photo("DETAIL_"+mount.key.upper()+"_"+title)
                    frame = bench.table.center, bench.table.span
                    yield from key("SpaceBar", True)
                    check(bench.comparing and PARTS[part] not in bench.table.names
                          and frame == (bench.table.center, bench.table.span),
                          "same-frame installed view "+part)
                    yield from photo("INSTALLED_"+mount.key.upper()+"_"+title)
                    yield from key("SpaceBar", False)
                    check(not bench.comparing and PARTS[part] in bench.table.names
                          and frame == (bench.table.center, bench.table.span),
                          "restored clean preview "+part)
                    yield from tap("RightMouseButton")
                    yield from tap("H")
                    check(bench.menu and bench.preview and bench.cursor == i
                          and before == tuple(s.run.fittings.get(item, ())),
                          f"{title} preserved preview {part}")
                x, y, w, h = mount.row(bench.edge, i)
                bench.click(s, (x+w/2, y+h/2))
                check(not bench.menu and part in s.run.fittings.get(item, ())
                      and PARTS[part] in bench.table.names, f"{title} installed {part}")
                count += 1
        yield from photo("BENCH_"+title)
        if "-LDDetailReview" in u.SystemLibrary.get_command_line():
            if bench.mounts:
                yield from tap("H")
            table = bench.table
            span, yaw = table.span, table.yaw
            yield from tap("RightMouseButton")
            check(table.zoom and table.focus is None and abs(table.span / 1.55 * 3 - span) < .01,
                  "threefold assembly detail "+title)
            yield from key("LeftShift", True)
            from unittest.mock import patch
            # Exercise press, movement and release without moving the desktop cursor.
            with patch.object(s.hud, "_mouse", return_value=(0, 0)) as mouse:
                with patch.object(s, "held", s.held | {"LeftMouseButton"}):
                    bench.update(s, {"LeftMouseButton"})
                    mouse.return_value = (-160, -80)
                    bench.update(s, set())
                mouse.return_value = (-180, -90)
                bench.update(s, set())
            check(bench.drag_point is None and table.pan == (-160,-80) and (table.yaw-yaw) % 360 == 0,
                  f"detail pan without rotation {title} pan={table.pan} yaw={table.yaw}/{yaw} held={s.held}")
            yield from photo("DETAIL_"+title)
            yield from key("LeftShift", False)
            yield from tap("RightMouseButton")
            check(not table.zoom and table.pan == (0,0) and abs(table.span-span)<.01,
                  "detail reset "+title)
            if bench.mounts:
                yield from tap("H")
                check(bench.pins and table.focus == bench.selected, "detail restores mounts "+title)
        if bench.mounts and "-LDCleanReview" in u.SystemLibrary.get_command_line():
            full_span = bench.table.span
            yield from tap("H")
            check(bench.clean and not bench.pins, "unobstructed assembly "+title)
            check(bench.table.clean and bench.table.span <= full_span, "clean framing "+title)
            yield from photo("CLEAN_"+title)
            if "-LDTiltReview" in u.SystemLibrary.get_command_line():
                bench._turn(s, 45, 30)
                yield from photo("TILTED_"+title)
                bench._turn(s, -45, -30)
            yield from tap("Escape")
            check(not bench.table.clean and abs(bench.table.span-full_span)<.01,
                  "restored fitting frame "+title)
            check(bench.active and not bench.clean and bench.pins, "mounts restored "+title)
        if "-LDSideReview" in u.SystemLibrary.get_command_line():
            fitted = tuple(bench.table.names)
            yield from tap("RightBracket")
            yield from tap("RightMouseButton")
            yield from tap("V")
            check(bench.table.yaw == 90 and not bench.table.roll and not bench.table.zoom,
                  "opposite broadside " + title)
            yield from photo("REVERSE_"+title)
            if LIGHT in parts:
                light = next(m for m in bench.mounts if m.key == "light")
                check(light not in bench.pins, "no light marker through body " + title)
                bench.click(s, (bench.positions[light].x, light.y))
                check(bench.selected == light and bench.menu, "far side selector " + title)
                yield from tap("Escape")
                yield from tap("RightMouseButton")
                check(bench.table.zoom and light in bench.pins and bench.table.yaw == 270,
                      "zoom reveals far side light " + title)
                yield from photo("LIGHT_DETAIL_"+title)
                yield from tap("V")
            yield from tap("V")
            check(bench.table.yaw == 270 and tuple(bench.table.names) == fitted,
                  "return to fitted broadside " + title)
        yield from tap("Q")
        yield from tap("Tab")
        for part in tuple(s.run.fittings.get(item, ())):
            s.run.set_attachment(item, part, False)
        gun.equip(PISTOL)
        if item != PISTOL:
            s.run.discard(item)
    u.log(f"LD: INSPECTION PASSED {len(shots)} weapons, {count} fittings")


def exercise(s, command, check):
    def check_assembly(actor, item, parts=()):
        actual = [c.static_mesh.get_name() for c in actor.get_components_by_class(u.StaticMeshComponent)
                  if c.static_mesh]
        meshes = (PARTS[item],) if item in PARTS else MESHES[item]
        expected = ["SM_LD_"+name for name in meshes]
        for part in parts:
            mesh = PARTS[part]
            name = "SM_LD_"+mesh
            expected.append(name)
            component = next(c for c in actor.get_components_by_class(u.StaticMeshComponent)
                             if c.static_mesh and c.static_mesh.get_name() == name)
            offset = u.Vector(*fitting_offset(PROFILES[item],mesh))
            check((component.get_editor_property("relative_location")-offset).length()<.01,
                  "mounted position "+name)
        check(sorted(actual) == sorted(expected), "complete assembly "+item)
        for component in actor.get_components_by_class(u.StaticMeshComponent):
            if item == "weapon_ld_nl545" and component.static_mesh:
                finish = {"SM_LD_Study_nl545": "sand", "SM_LD_Study_nl545_Mag": "amber"}.get(
                    component.static_mesh.get_name())
                if finish:
                    check(any(m and m.get_name() == "M_LD_Armory_"+finish for m in component.get_materials()),
                          "NL545 "+finish+" finish")
            if component.static_mesh and component.static_mesh.get_name() == "SM_LD_Study_vz58":
                check(any(m and m.get_name() == "M_LD_Armory_laminate" for m in component.get_materials()),
                      "Vz58 laminate finish")
            if component.static_mesh and component.static_mesh.get_name().removeprefix("SM_LD_") in PARTS.values():
                check(any(m and m.get_name().startswith("M_LD_Armory_") for m in component.get_materials()),
                      "attachment finish "+component.static_mesh.get_name())

    settle, key, press, photo = controls(s, command, "CATALOG")
    yield from warmup(s, command, check)
    # This disposable review drives camera rotations explicitly, not via desktop input.
    s.pc.set_ignore_look_input(True)
    if "-LDTradeSamples" in u.SystemLibrary.get_command_line():
        from expedition_panel import Terminal
        from expedition_run import BATTERY, SCRAP, TICKET, WATER, RIFLE_AMMO
        for key_id, count in (("weapon_ld_m4a1",1), (PISTOL,1), (REFLEX,1), (WATER,2),
                              (LIGHT,1), (RIFLE_AMMO,12), (BATTERY,2), (SCRAP,2), (TICKET,45)):
            s.run._inventory.carried.add_item(s.run._registry,key_id,count)
        panel = Terminal(s.run, "trade")
        samples = {row.key:i for i,row in enumerate(panel.rows()) if row.key in MESHES or row.key in PARTS}
        check(set(PORTABLE) | set(PARTS) <= samples.keys(), "catalog and parts on counter")
        before = tuple(s.run.pack), dict(s.run.fittings)
        image = None
        for item, index in samples.items():
            panel.index = index
            panel.reveal_offer()
            s.hud.show_terminal(panel)
            image = image or s.hud.trade_image
            check(image and image == s.hud.trade_image and s.hud.trade_key == item,
                  "single counter sample "+item)
            if item in ("weapon_ld_m4a1", "weapon_ld_ak50", HUSH, REFLEX):
                yield from photo("COUNTER_"+item)
            yield
        panel.index = next(i for i,row in enumerate(panel.rows()) if row.key == WATER)
        panel.reveal_offer()
        s.hud.show_terminal(panel)
        check(s.hud.trade_key == WATER and image.is_visible(), "supply replaces weapon sample")
        width, height = s.pc.get_viewport_size()
        scale = u.WidgetLayoutLibrary.get_viewport_scale(s.pc)*s.hud.trade_scale
        from ld_expedition import WHEEL
        s.pc.get_input_analog_key_state(WHEEL)
        def click(x,y):
            keys = s.hud.trade_click(panel, (width/2+x*scale,height/2+y*scale))
            if keys and "E" not in keys:
                panel.handle(keys)
            s.hud.show_terminal(panel)
            return keys
        check(s.pc.show_mouse_cursor and click(310,275)=={"Right"} and panel.quantity==2,
              "pointer increases quantity")
        check(click(110,275)=={"Left"} and panel.quantity==1, "pointer decreases quantity")
        check(click(50,204)=={"E"}, "only explicit confirmation requests purchase")
        click(-164,236)
        check(panel.stock_top == panel.stock_limit(len(panel.rows())), "scrollbar reaches final row")
        click(-164,-215)
        check(panel.stock_top == 0 and panel.scroll_stock(1), "scroll one stock row")
        s.hud.show_terminal(panel)
        click(-525,-185)
        check(panel.index==panel.STOCK_COLUMNS, "pointer selects scrolled stock")
        panel.select_offer("Buy","weapon_ld_m4a1")
        panel.reveal_offer()
        s.hud.show_terminal(panel)
        selection = panel.index
        x,y,w,h,_ = next(t for t in s.hud.trade_targets if t[-1]==("Buy","weapon_ld_m4a1"))
        s.hud.trade_hover(panel,(width/2+(x+w/2)*scale,height/2+(y+h/2)*scale))
        check(s.hud.hovered_weapon=="weapon_ld_m4a1" and panel.index==selection,"weapon hover preserves quote")
        yield from photo("COUNTER_HOVER")
        s.hud.trade_hover(panel,None)
        click(-345,275)
        check(panel.action=="Sell", "pointer opens buyback")
        s.hud.show_terminal(panel)
        yield from photo("COUNTER_SELL")
        click(-520,275)
        click(-375,-165)
        check(panel.browsing_packs and panel.index==1, "pointer selects backpack")
        s.hud.show_terminal(panel)
        check(s.hud.trade_key == s.run.pack_offers[panel.index].role and image.is_visible(),
              "pack preview follows faction offer")
        yield from photo("COUNTER_PACKS")
        panel.handle({"R"})
        panel.index = samples[HUSH]
        s.hud.show_terminal(panel)
        s.hud.show_terminal(None)
        check(not s.pc.show_mouse_cursor and not s.hud.trade_targets, "exchange releases pointer")
        check(not image.is_visible() and not s.hud.trade_key and before == (tuple(s.run.pack), s.run.fittings),
              "counter closes without changing equipment")
        check(all(not tile.is_visible() for tile,_ in s.hud.trade_tiles.values()), "stock tiles released")
        s.portrait.show(s)
        s.hud.show_terminal(Terminal(s.run,"pack",field_gun=s.combat.field))
        yield from settle(.5)
        yield from photo("FIELD_ISSUE")
        s.portrait.hide(s)
        s.hud.show_terminal(None)
        u.log(f"LD: TRADE SAMPLES PASSED {len(samples)}")
        return
    if "-LDOutpostWeapon" in u.SystemLibrary.get_command_line():
        from outpost_site import SITE, RIFLE_SPOT
        x,y = SITE.x+RIFLE_SPOT[0], SITE.y+RIFLE_SPOT[1]
        key_name = "outpost_rifle"
        from field_attachments import ATTACHMENTS, SCOPE
        from expedition_run import ExpeditionRun
        for index, part in enumerate(ATTACHMENTS):
            s.run.cycle = index*4+3
            s.level(SITE.layer)
            s.place_depth(x,y-.85,SITE.layer)
            s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-61.5))
            yield from settle(.6)
            check(key_name not in s.ground.actors, "no rifle on part visit")
            check_assembly(s.ground.actors["outpost_part"], part)
            check(s.ground.focus(x,y-.85).id == "outpost_part", "loose part in reach")
            yield from photo("OUTPOST_"+part)
        before = s.run._inventory.carried.quantity(part)
        yield from press("F")
        saved = ExpeditionRun(s.run._path)
        check("outpost_part" not in s.ground.actors and saved.loose_claimed("outpost_part")
              and saved._inventory.carried.quantity(part) == before+1, "loose part pickup saved")
        u.log("LD: OUTPOST PARTS PASSED")
        pickups = [(42,"mdr",(REFLEX,LIGHT,DRIFT)), (2,"m4a1",(REFLEX,LIGHT))]
        # The final find is the one we take home. Keep the standard gallery
        # and full-kit captures separate so either path can be reviewed.
        full_kit = "-LDOutpostFullKit" in u.SystemLibrary.get_command_line()
        if full_kit:
            pickups.reverse()
        for cycle,model,parts in ((0,None,None),(6,"ak74u",()),(10,"svds",(SCOPE,LIGHT)),
                                  (14,"mosin",()),(18,"sv98",(SCOPE,HUSH)),*pickups):
            s.run.cycle = cycle
            s.level(SITE.layer)
            # Stand back so the player's hands don't cover long stocks.
            s.place_depth(x,y-.85,SITE.layer)
            s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-61.5))
            yield from settle(.6)
            if parts is None:
                check(key_name not in s.ground.actors,"first visit is sparse")
                continue
            item = s.run.loose_items[key_name]
            check(item == "weapon_ld_"+model, "outpost rotation "+model)
            check_assembly(s.ground.actors[key_name],item,parts)
            yield from photo("OUTPOST_"+model,show_ui=False)
            if cycle in (2,6):
                yield from photo("OUTPOST_FITTED" if parts else "OUTPOST_BARE",show_ui=False)
        s.place_depth(x,y-.85,SITE.layer)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-61.5))
        yield from settle(.5)
        check(s.ground.focus(x,y-.85).id==key_name,"outpost rifle in reach")
        check(s.hud.context.fitted == tuple((slot_for(p),s.run._registry.item(p)["display_name"])
                                            for p in parts),
              "pickup identifies fitted parts by inventory name")
        prefix = "OUTPOST_FULL_" if full_kit else "OUTPOST_"
        yield from photo(prefix+"TAKE")
        counts = {p: s.run._inventory.carried.quantity(p) for p in (item,*parts)}
        yield from press("F")
        check(not s.hud.context.fitted, "pickup clears mount list")
        check(key_name not in s.ground.actors and s.run.fittings.get(item)==parts,
              "outpost fitted pickup")
        saved = ExpeditionRun(s.run._path)
        check(saved.loose_claimed(key_name) and saved.fittings.get(item)==parts,
              "outpost fitted save")
        for part, count in counts.items():
            check(saved._inventory.carried.quantity(part) == count+1, "saved one "+part)
        # Follow the actual pickup into the pack, without granting a test loadout.
        yield from press("Tab")
        grid = s.terminal.layout
        grid.select(next(i for i,row in enumerate(grid.cells) if row and row.key == item))
        yield from press("Enter")
        actions = s.terminal.context_actions
        check("Equip" in actions, "outpost rifle can be equipped from pack")
        for _ in range(actions.index("Equip")):
            yield from press("Down")
        yield from press("Enter")
        yield from press("Tab")
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=0))
        yield from settle(.6)
        gun = s.combat.field
        check(gun.item_id == item and gun.optic == "Reflex" and gun.light,
              "outpost pickup keeps its original fittings in hand")
        expected = {PROFILES[item].mesh, "Glove", "Support"} | {PARTS[p] for p in parts}
        check(expected <= s.combat.long_view.active, "outpost field assembly visible")
        yield from photo(prefix+"EQUIPPED", show_ui=False)
        u.log("LD: OUTPOST WEAPON PASSED")
        return
    # Keep long drops and the low camera clear of the arrival ring's floor trim.
    x, y = X-3.25, -.24
    s.cross(x,y,90)
    yield from settle(.6)
    gun = s.combat.field
    boxes = "-LDAmmoBoxReview" in u.SystemLibrary.get_command_line()
    if boxes or "-LDLooseAmmoReview" in u.SystemLibrary.get_command_line():
        from expedition_run import AMMO, AMMO_BOXES, RIFLE_AMMO, SHELLS
        types = ((AMMO,"LoosePistolRounds"), (RIFLE_AMMO,"LooseRifleRounds"), (SHELLS,"LooseShells"))
        if boxes:
            types = (("ammo_box_9mm_small","LooseAmmoCarton"), ("ammo_box_9mm_large","LooseAmmoCase"))
        for i, (item, name) in enumerate(types):
            pack = s.run._inventory.carried
            if not pack.quantity(item):
                pack.add_item(s.run._registry, item, 1 if boxes else 4)
            count = pack.quantity(item)
            result = s.run.drop(item, count, x+.21*(i-(len(types)-1)/2), y, 0., gun=gun)
            check(result.startswith("Dropped"), result)
            s.ground.sync()
            actor = s.ground.actors[s.run.drops[-1].id]
            mesh = actor.get_component_by_class(u.StaticMeshComponent).static_mesh
            check(mesh.get_name() == "SM_LD_"+name, "distinct floor mesh "+item)
            center, half = actor.get_actor_bounds(False)
            check(abs(center.z-half.z)<1., "grounded "+name)
            if boxes:
                check(6 < half.x < 8 and 3 < half.y < 11, "box scale "+name)
        s.place_depth(x,y,(1.58-.51)/threshold.DEPTH)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-89.8))
        yield from photo("AMMO_FLOOR",show_ui=False)
        if boxes:
            s.place_depth(x,y-.43,(1.58-.31)/threshold.DEPTH)
            s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-32))
            yield from photo("AMMO_LABELS",show_ui=False)
        for drop in tuple(s.run.drops):
            if drop.item_id not in dict(types):
                continue
            s.place_depth(drop.x,drop.y-.4,0.)
            s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-75.4))
            yield from settle(.25)
            check(s.ground.focus(drop.x,drop.y-.4)==drop, "focus "+drop.item_id)
            yield from press("F")
            check(s.run._inventory.carried.quantity(drop.item_id)==drop.quantity,
                  "pickup count "+drop.item_id)
        yield from press("Tab")
        yield from settle(.4)
        for item, _ in types:
            check(s.hud.icons[item].get_name()==item, "distinct pack brush "+item)
        yield from photo("AMMO_PACK")
        if boxes:
            yield from press("Tab")
            for item, _ in types:
                before = s.run._inventory.carried.quantity(AMMO)
                result = s.run.unpack_ammo(item)
                check(result.startswith("Unpacked") and not s.run._inventory.carried.quantity(item)
                      and s.run._inventory.carried.quantity(AMMO) == before + AMMO_BOXES[item],
                      "unpack "+item)
        u.log("LD: LOOSE AMMO PASSED")
        return
    for item in (PISTOL, REFLEX, LIGHT):
        if not s.run._inventory.carried.quantity(item):
            s.run._inventory.carried.add_item(s.run._registry,item)
    catalog = [(name, "weapon_ld_"+name) for name in STUDIES if "weapon_ld_"+name in PORTABLE]
    wood_review = "-LDWoodReview" in u.SystemLibrary.get_command_line()
    molded_review = "-LDMoldedReview" in u.SystemLibrary.get_command_line()
    seen_finishes = set()
    selection = next((part.split("=",1)[1] for part in u.SystemLibrary.get_command_line().split()
                      if part.startswith("-LDStudies=")), None)
    chosen = set(selected_studies(selection))
    if selection is not None:
        catalog = [(name,item) for name,item in catalog if name in chosen]
    include_originals = selection is None or "-LDOriginals" in u.SystemLibrary.get_command_line()
    if include_originals:
        catalog.extend((MESHES[item][0],item) for item, _, _ in RACK)
    pistol_only = "-LDServiceReview" in u.SystemLibrary.get_command_line()
    if pistol_only:
        catalog = [(MESHES[PISTOL][0], PISTOL)]
    if wood_review:
        from unreal_armory_finishes import _WOOD
        catalog = [(name,item) for name,item in catalog if name in _WOOD]
        check(len(catalog) == len(_WOOD), "every stained model registered")
    # All weapon captures must exercise the actual drop and pickup path.
    firing_only = any(flag in u.SystemLibrary.get_command_line()
                      for flag in ("-LDFiringOnly", "-LDOpticsOnly"))
    # Grip review needs the firing sequence to check hand clearance during cycling.
    capture_all = any(flag in u.SystemLibrary.get_command_line()
                      for flag in ("-LDAllWeaponViews", "-LDGripReview"))
    part_review = "-LDPartReview" in u.SystemLibrary.get_command_line()
    if part_review:
        # Reuse the real world-stack path for both halves of each comparison.
        if selection is not None and len(chosen) != 1:
            raise ValueError("Select one weapon for the fitted comparison")
        host = "weapon_ld_" + (selection or "m4a1")
        if not set(PARTS).issubset(compatible_parts(host)):
            raise ValueError("Full attachment review requires a host supporting all parts")
        catalog = [(name,item) for part in PARTS for name,item in
                   ((part,part),("fitted_"+part,host))]
        firing_only = False
    floor_angles = "-LDFloorAngles" in u.SystemLibrary.get_command_line()
    for name, item in ([] if firing_only else catalog):
        pack = s.run._inventory.carried
        fitted = ()
        check(item in MESHES or item in PARTS, "portable item "+item)
        if not pack.quantity(item):
            pack.add_item(s.run._registry,item)
        if part_review and item in MESHES:
            part = name.removeprefix("fitted_")
            fitted = (part,)
            s.cross(*threshold.START,90)
            yield from settle(.4)
            s.run.set_attachment(item,part,True)
            check(s.run.fittings.get(item)==fitted, "installed recovered "+part)
            s.cross(x,y,90)
            yield from settle(.4)
        msg = s.run.drop(item,1,x,y,0.,gun=gun)
        check(msg.startswith("Dropped"), msg)
        s.ground.sync()
        drop = s.run.drops[-1]
        actor = s.ground.actors[drop.id]
        check_assembly(actor, item, fitted)
        if molded_review:
            seen_finishes.update(mat.get_name() for mesh in actor.get_components_by_class(u.StaticMeshComponent)
                                 for mat in mesh.get_materials() if mat)
        if wood_review:
            body = next(c for c in actor.get_components_by_class(u.StaticMeshComponent)
                        if c.static_mesh and c.static_mesh.get_name() == "SM_LD_"+MESHES[item][0])
            finishes = {m.get_name() for m in body.get_materials() if m}
            for stain in _WOOD[name].values():
                check("M_LD_Armory_"+stain in finishes, name+" finish "+stain)
        contacts = s.ground.contacts[drop.id]
        check(len(contacts) == 1+len(fitted) and all(u.SystemLibrary.is_valid(c) for c in contacts),
              "floor contacts "+name)
        center, half = actor.get_actor_bounds(False)
        check(abs(center.z-half.z)<1, "grounded "+name)
        if name in ANIMATED_ACTION:
            check(u.MathLibrary.get_right_vector(actor.get_actor_rotation()).z > .99,
                  "bolt faces up "+name)
            check(all(c.get_editor_property("relative_rotation").pitch > 89 for c in contacts),
                  "contact follows flipped rifle "+name)
        height = max(half.x*1.29, half.y*2.35, 19.)/100+center.z/100
        s.place_depth(x,y,(1.58-height)/threshold.DEPTH)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-89.8))
        yield from photo(name,show_ui=False)
        if floor_angles and not part_review:
            # Inspect the same resting assembly from carpet height. Allow extra
            # room for the near end and the depth of a hanging magazine.
            distance = max(1.53*half.x, 2.65*half.y+.5*half.x, 27.)
            direction = u.Rotator(yaw=78, pitch=-43)
            eye = center - u.MathLibrary.get_forward_vector(direction)*distance
            s.place_depth(eye.x/100, eye.y/100, (1.58-eye.z/100)/threshold.DEPTH)
            s.pc.set_control_rotation(direction)
            yield from photo("REST_"+name, show_ui=False)
        s.place_depth(x,y-.40,0.)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-75.4))
        yield from settle(.12)
        check(s.ground.focus(x,y-.4)==drop, "focus "+name)
        check_assembly(actor, item, fitted)
        pieces = actor.get_components_by_class(u.StaticMeshComponent)
        check(all(p.get_editor_property("force_mip_streaming") for p in pieces),
              "focused surface detail "+name)
        s.ground.interact(drop, {"F"})
        check(s.ground._detail_key is None, "released surface detail "+name)
        check(drop.id not in s.ground.contacts and not any(u.SystemLibrary.is_valid(c) for c in contacts),
              "cleared contact "+name)
        check(drop.id not in s.ground.actors and s.run._inventory.carried.quantity(item)==1,
              "pickup "+name)
        if fitted:
            check(s.run.fittings.get(item)==fitted, "retained "+part)
            s.cross(*threshold.START,90)
            yield from settle(.4)
            gun.equip(item)
            yield from key("RightMouseButton",True)
            yield from settle(.6)
            check(s.combat.aim==1 and PARTS[part] in s.combat.long_view.active,
                  "aimed with "+part)
            if gun.optic in ("Scope","Reflex"):
                optic_mesh = s.combat.long_view.parts[gun.optic].static_mesh
                check(optic_mesh.get_name()=="SM_LD_Field"+gun.optic, "open sight mesh "+host)
            check(s.hud.reflex_lit == (gun.optic == "Reflex"), "reticle matches "+part)
            yield from photo("aimed_"+part)
            yield from key("RightMouseButton",False)
            gun.equip(PISTOL)
            s.run.set_attachment(item,part,False)
            check(not s.run.fittings.get(item) and s.run._inventory.carried.quantity(part)==1,
                  "removed "+part)
            s.cross(x,y,90)
            yield from settle(.4)
        if item != PISTOL and item not in PARTS:
            s.run.discard(item)
    if molded_review:
        from unreal_armory_finishes import _POLYMER
        for finish in sorted({*_POLYMER, "rubber"}):
            check("M_LD_Armory_"+finish in seen_finishes, "molded floor finish "+finish)
    if part_review:
        (photo.folder / "attachment-host.txt").write_text(host.removeprefix("weapon_ld_"), encoding="ascii")
        u.log(f"LD: PART REVIEW PASSED {len(PARTS)}")
        return
    if wood_review:
        u.log(f"LD: WOOD FLOOR PASSED {len(catalog)}")
        return
    label = "BATCH" if selection is not None or pistol_only else "CATALOG"
    if not firing_only:
        u.log(f"LD: {label} FLOOR PASSED {len(catalog)}")
        if "-LDFloorOnly" in u.SystemLibrary.get_command_line():
            return

    s.cross(*threshold.START,90)
    yield from settle(.5)
    shots = [(item,entry.label) for item,entry in PORTABLE.items()
             if item.removeprefix("weapon_ld_") in chosen]
    if include_originals:
        shots.extend((item,MESHES[item][0]) for item,_,_ in RACK)
    if pistol_only:
        shots = [(PISTOL, MESHES[PISTOL][0])]
    if "-LDInspectCatalog" in u.SystemLibrary.get_command_line():
        yield from inspect_catalog(s, shots, key, photo, check)
        return

    def glove_point(part, point):
        prop = part.get_editor_property
        local = u.Transform(location=prop("relative_location"),
                            rotation=prop("relative_rotation"),
                            scale=prop("relative_scale3d"))
        return u.MathLibrary.transform_location(local, point)

    def palm_position(part):
        return glove_point(part, u.Vector(36.7,14.3,-18.6))

    def check_light(stage):
        view = s.combat.long_view
        torch = s.field.torch
        lens = u.MathLibrary.transform_location(
            view.actor.get_actor_transform(), u.Vector(31.5, -5., -1.8))
        check(s.field.mounted and s.field.lens.get_editor_property("intensity") > 4300
              and (torch.get_actor_location()-lens).length() < .1
              and (torch.get_actor_forward_vector()-view.actor.get_actor_forward_vector()).length() < .001,
              "beam tracks lens "+stage)

    def wait_for_grip(stage, target, limit):
        # PIE session time can advance before the combat tick on a capture frame.
        for _ in range(180):
            age = s.combat.shot_age
            if age >= target:
                break
            yield
        check(target <= age < limit, f"{title} {stage} sample at {age:.4f}s")

    def check_cycle_grip(stage):
        handle = view.parts["ModernHandle" if model in MODERN_ACTION else "ClassicHandle"]
        cycling_hand = view.parts["CycleGlove"]

        support = view.parts["Support"]
        check(support.is_visible() and
              (palm_position(support)-u.Vector(*PROFILES[item].support)).length()<.01,
              "support stays on fore-end "+stage+" "+title)
        check(palm_position(cycling_hand).y > 4., "cycling hand stays right "+stage+" "+title)
        # A correct local grip can still obscure the action in perspective.
        camera_frame = u.Transform(location=camera.get_camera_location(),
                                   rotation=camera.get_camera_rotation())
        def screen_x(local):
            world = u.MathLibrary.transform_location(view.actor.get_actor_transform(), local)
            point = u.MathLibrary.inverse_transform_location(camera_frame, world)
            check(point.x > 0., "cycling grip in front of camera "+stage+" "+title)
            return point.y / point.x

        receiver = u.Vector(handle.get_editor_property("relative_location").x, 0., 0.)
        check(screen_x(palm_position(cycling_hand)) > screen_x(receiver) + .08,
              "cycling palm clears receiver in camera view "+stage+" "+title)
        # Inner edge of model_glove's widest cuff ring, metres converted to cm.
        cuff = glove_point(cycling_hand, u.Vector(23.7, 18.8-6.2, -18.0))
        check(screen_x(cuff) > screen_x(receiver),
              "cycling cuff clears receiver "+stage+" "+title)
        check(cycling_hand.is_visible() and not view.parts["Glove"].is_visible(),
              "cycling glove visible "+stage+" "+title)

    def review_sights(item, title, initial):
        view = s.combat.long_view
        for part, optic in OPTICS.items():
            if part not in compatible_parts(item):
                continue
            yield from key("RightMouseButton", False)
            carried = s.run._inventory.carried
            if carried.quantity(part) <= s.run.fitted_count(part):
                carried.add_item(s.run._registry,part)
            s.run.set_attachment(item,part,True)
            yield from key("RightMouseButton", True)
            yield from settle(.55)
            check(gun.optic==optic and optic in view.active and s.combat.aim == 1
                  and view.parts[optic].static_mesh.get_name()=="SM_LD_Field"+optic,
                  "mounted "+optic+" "+item)
            check(s.hud.reflex_lit == (optic == "Reflex"), "sight reticle "+title)
            yield from photo(optic.upper()+"_"+title, immediate=True)
            yield from key("RightMouseButton", False)
            s.run.set_attachment(item,part,False)
            yield from key("RightMouseButton", True)
            yield from settle(.55)
            check(optic not in view.active and s.combat.aim == 1, "restore irons "+item)
            check(not s.hud.reflex_lit, "iron reticle restored "+item)
        if initial:
            yield from key("RightMouseButton", False)
            s.run.set_attachment(item, initial, True)
            yield from key("RightMouseButton", True)
            yield from settle(.55)
            check(gun.optic == OPTICS[initial], "restore original optic "+item)
            # The restored optic can change FOV relative to the bare ADS frame.
            yield from photo("PRESHOT_"+title)

    if "-LDOpticsOnly" in u.SystemLibrary.get_command_line():
        count = 0
        for item, title in shots:
            sights = set(compatible_parts(item)).intersection(OPTICS)
            if not sights:
                continue
            pack = s.run._inventory.carried
            if not pack.quantity(item):
                pack.add_item(s.run._registry, item)
            gun.equip(item)
            check(gun.item_id == item, "equipped for optics "+title)
            initial = next((p for p in s.run.fittings.get(item, ()) if p in OPTICS), None)
            if initial:
                s.run.set_attachment(item, initial, False)
            yield from key("RightMouseButton", True)
            yield from settle(.55)
            yield from review_sights(item, title, initial)
            yield from key("RightMouseButton", False)
            gun.equip(PISTOL)
            s.run.discard(item)
            count += len(sights)
        check(count > 0, "compatible sights selected")
        u.log(f"LD: OPTICS PASSED {count}")
        return

    for item, title in shots:
        pack = s.run._inventory.carried
        if not pack.quantity(item):
            pack.add_item(s.run._registry, item)
        gun.equip(item)
        check(gun.item_id == item, "equip "+item)
        if item == "weapon_ld_m4a1":
            s.cross(X-4.952,-3.77,-90,0.,0.)
            yield from settle(.7)
            rack = s.range_display
            check(rack.item == item and rack.model is not None, "equipped study on rack")
            check(len(rack.cradle_shadows)==1 and len(rack.lower_shadows)==3,
                  "four rack silhouettes")
            center, half = rack.model.get_actor_bounds(False)
            check((center-rack.center).length() < 1 and half.x <= 73.1 and half.z <= 17.1,
                  "study fits upper cradle")
            check_assembly(rack.model, item)
            initial_shadows = rack.cradle_shadows + rack.lower_shadows
            yield from photo("RACK_STUDY",show_ui=False)
            if "-LDStationBench" in u.SystemLibrary.get_command_line():
                from expedition_run import ExpeditionRun
                bare_origin = rack.model.get_actor_location()
                for part in (HUSH, LIGHT):
                    if not pack.quantity(part):
                        pack.add_item(s.run._registry, part)
                    s.run.fit_at_bench(item, part, True)
                rack.sync(s)
                check_assembly(rack.model, item, (HUSH, LIGHT))
                center, half = rack.model.get_actor_bounds(False)
                check(abs(center.x-rack.center.x)+half.x <= 73.1 and
                      abs(center.z-rack.center.z)+half.z <= 17.1, "fitted assembly clears frame")
                check((rack.model.get_actor_location()-bare_origin).length()<.05,
                      "light and muzzle leave receiver on hooks")
                yield from photo("RACK_EXTENDED",show_ui=False)
                for part in (LIGHT, HUSH):
                    s.run.fit_at_bench(item, part, False)
                rack.sync(s)
                check_assembly(rack.model, item)
                check((rack.model.get_actor_location()-bare_origin).length()<.05,
                      "restored bare rack origin")
                check(not s.run.active and not s.run.in_office and not gun.controls,
                      "station has stowed the field weapon")
                yield from press("Tab")
                grid = s.terminal.layout
                grid.select(next(i for i,r in enumerate(grid.cells) if r and r.key == item))
                yield from press("Enter")
                yield from press("Enter")
                check(s.bench.active and s.bench.item == item, "station inspection")
                from unittest.mock import patch

                def click_widget(key):
                    # Mobile controls start at viewport centre. Offscreen Slate has no
                    # cached geometry, so sample their actual UMG translations instead.
                    widget = s.hud.widgets[s.bench.cells[key]][0]
                    offset = widget.get_editor_property("render_transform").translation
                    width, height = s.pc.get_viewport_size()
                    dpi = u.WidgetLayoutLibrary.get_viewport_scale(s.pc)
                    pixel = round(width/2 + offset.x*dpi), round(height/2 + offset.y*dpi)
                    u.log(f"LD: BENCH CLICK {key} {pixel}")
                    point = s.hud.pack_point(pixel)
                    check(point is not None, "pack pointer enabled")
                    with patch.object(s.hud, "_mouse", return_value=point):
                        s.bench.update(s, {"LeftMouseButton"})

                yield from settle(.3)
                yield from photo("STATION_EMPTY")
                u.log(f"LD: BENCH VIEWPORT {s.pc.get_viewport_size()} fit={s.hud._fit}")
                click_widget((s.bench.selected, "arrow"))
                check(s.bench.menu and s.bench.options[0] == REFLEX, "station optic options")
                yield from settle(.3)
                yield from photo("STATION_OPTIONS")
                click_widget(("row", 0))
                check(ExpeditionRun(s.run._path).fittings.get(item) == (REFLEX,),
                      "station optic persisted")
                yield from photo("STATION_OPTIC")
                from ld_armory import STAGE
                from armory_layout import WIDTH
                table = s.bench.table
                for _ in range(4):
                    yield from press("RightBracket")
                check(table.roll == 60, "bench tilt through keyboard")
                optic = table.models[table.names.index(PARTS[REFLEX])]
                center = optic.get_actor_bounds(False)[0] - STAGE
                scale = WIDTH/table.span * 180/(180+center.x)
                px, py = table.anchor(s.bench.selected)
                check(abs(px-center.y*scale)<1 and abs(py-CENTER_Y+center.z*scale)<1,
                      "tilted optic pin matches Unreal bounds")
                yield from photo("STATION_TILT")
                # Inject logical pointer samples, not OS input into the user's desktop.
                with patch.object(s.hud, "_mouse", return_value=(0,200)) as mouse:
                    with patch.object(s, "held", {"LeftMouseButton"}):
                        s.bench.update(s, {"LeftMouseButton"})
                        mouse.return_value = (75,-175)
                        s.bench.update(s, set())
                    mouse.return_value = (100,-220)
                    s.bench.update(s, set())
                check(table.roll == -60 and table.yaw % 360 == 294 and s.bench.drag_point is None,
                      "diagonal drag and release")
                yield from photo("STATION_TOP")
                yield from press("Q")
                yield from press("Tab")
                yield from settle(.5)
                check_assembly(rack.model,item,(REFLEX,))
                check(not gun.controls, "station fitting leaves weapon stowed")
                yield from photo("STATION_RACK", show_ui=False)
                s.pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(
                    s.combat.camera.get_camera_location(),rack.center))
                yield from settle(.3)
                before = tuple(s.run.pack), dict(s.run.fittings), gun.fit_key
                expected = (("optic", s.run._registry.item(REFLEX)["display_name"]),)
                check(s.hud.context.fitted == expected, "owned rack lists fitted optic")
                fitted_origin = rack.model.get_actor_location()
                fitted_scale = rack.model.get_actor_scale3d()
                yield from photo("RACK_OWNED")
                yield from press("V")
                check(rack.bare and not rack.fittings and not s.hud.context.fitted,
                      "bare comparison hides fitted prompt")
                check_assembly(rack.model,item)
                check((rack.model.get_actor_location()-fitted_origin).length()<.01 and
                      (rack.model.get_actor_scale3d()-fitted_scale).length()<.001,
                      "bare comparison keeps receiver registered")
                yield from photo("RACK_BARE")
                yield from press("V")
                check_assembly(rack.model,item,(REFLEX,))
                check(not rack.bare and s.hud.context.fitted == expected,
                      "restored fitted prompt")
                yield from press("V")
                yield from press("Period")
                check(rack.preview and not rack.bare, "browsing cancels bare comparison")
                yield from press("F")
                check_assembly(rack.model,item,(REFLEX,))
                check(before == (tuple(s.run.pack), dict(s.run.fittings), gun.fit_key),
                      "rack comparison preserves owned loadout")
                from field_attachments import fit_key
                pack = s.run._inventory.carried
                pack.add_item(s.run._registry, item)
                second_key = fit_key(item, 1)
                s.run.fit_at_bench(second_key, LIGHT, True)
                yield from press("Tab")
                grid = s.terminal.layout
                grid.select(next(i for i,r in enumerate(grid.cells)
                                 if r and r.key == item and r.copy_index == 1))
                yield from press("Enter")
                yield from press("Enter")
                check(s.bench.active and s.bench.fit_key == second_key, "inspect copy two")
                yield from press("Tab")
                yield from settle(.4)
                check(rack.last_fit_key == second_key and rack.fittings == (LIGHT,)
                      and "#2" in rack.focus(s), "rack follows inspected copy")
                check_assembly(rack.model,item,(LIGHT,))
                yield from photo("RACK_SECOND")
                s.run.fit_at_bench(second_key, LIGHT, False)
                pack = s.run._inventory.carried
                pack.remove_item(item)
                rack.sync(s)
                check(not rack.model and not rack.last_fit_key, "removed copy clears cradle")
                for original, *_ in RACK:
                    if not pack.quantity(original):
                        pack.add_item(s.run._registry, original)
                    rack.inspect_owned(s, original)
                    check_assembly(rack.model, original)
                    center, half = rack.model.get_actor_bounds(False)
                    expected = rack.lower[original].get_actor_bounds(False)[0] if original in rack.lower else rack.center
                    check((center-expected).length() < 1 and not gun.controls
                          and gun.fit_key == before[2], "stowed rack "+original)
                    s.pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(
                        s.combat.camera.get_camera_location(), center))
                    yield from settle(.3)
                    check("Your kit" in (rack.focus(s) or ""), "owned row focus "+original)
                    yield from photo("RACK_"+MESHES[original][0],show_ui=False)
                    if original != PISTOL:
                        pack.remove_item(original)
                u.log("LD: STATION BENCH PASSED")
                return
            if "-LDRackCatalog" in u.SystemLibrary.get_command_line():
                from armory_catalog import RACK_MODELS
                args = u.SystemLibrary.get_command_line().split()
                subset = next((a.partition("=")[2] for a in args if a.startswith("-LDRackViews=")), None)
                capture_models = set(PORTABLE) if "-LDRackViews" in args else set()
                if subset is not None:
                    capture_models = {"weapon_ld_"+k for k in selected_studies(subset)}
                    check(capture_models <= PORTABLE.keys(), "rack captures require portable models")
                check(len(rack.supports.pieces)==6, "upper rack hardware located")
                before = tuple(s.run.pack), dict(s.run.fittings), gun.fit_key
                s.pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(
                    s.combat.camera.get_camera_location(), rack.center))
                yield from settle(.3)
                seen = set()
                for family, models in RACK_MODELS.items():
                    for i, model in enumerate(models):
                        direction = "RightBracket" if seen and not i else "Period"
                        # A screenshot can span GC. Never pass a collected wrapper
                        # back to Unreal; resolve the previous component by path.
                        last_path = rack.cradle_shadows[0].get_path_name()
                        yield from press(direction)
                        check(rack.preview == model and rack.item == model and not rack.fittings,
                              f"bare rack model {model}: actual {rack.item}, focus {rack.focus(s)}, "
                              f"position {s.pawn.get_actor_location()}, rotation {s.pc.get_control_rotation()}")
                        check_assembly(rack.model, model)
                        for batch,index,pose,side,y,dz in rack.supports.pieces:
                            actual = batch.get_instance_transform(index, True).translation
                            check((actual-pose.translation).length()<.1 and
                                  (rack.center.x-actual.x)*side>0,
                                  "support tracks silhouette "+model)
                        old = u.find_object(None, last_path)
                        check(len(rack.cradle_shadows)==1 and
                              u.SystemLibrary.is_valid(rack.cradle_shadows[0]) and
                              u.find_object(None, rack.cradle_shadows[0].get_path_name()) == rack.cradle_shadows[0] and
                              (old is None or not u.SystemLibrary.is_valid(old)),
                              "replaced rack contact "+model)
                        center, half = rack.model.get_actor_bounds(False)
                        check((center-rack.center).length()<1 and half.x<=73.1 and half.z<=17.1,
                              "catalog fits cradle "+model)
                        if not i:
                            yield from photo("RACK_"+family)
                        if model in capture_models:
                            yield from photo("RACK_"+model.removeprefix("weapon_ld_"), show_ui=False)
                        seen.add(model)
                check(seen == set(PORTABLE), "all portable rack previews")
                yield from press("LeftBracket")
                yield from press("Comma")
                check(rack.preview == RACK_MODELS[PORTABLE[rack.item].family][-1], "reverse browsing")
                yield from press("F")
                check(not rack.preview and rack.item == item and
                      before == (tuple(s.run.pack), s.run.fittings, gun.fit_key), "rack restores owned item")
                yield from press("Period")
                s.cross(*threshold.START,90)
                yield from settle(.3)
                check(not rack.preview and not rack.model, "walk away retires rack sample")
                from rack_seats import SEATS
                from armory_layout import combined_bounds
                home_center, home_half = combined_bounds([
                    ((c.x,c.y,c.z),(h.x,h.y,h.z))
                    for c,h in (a.get_actor_bounds(False) for a in rack.original)])
                for batch,index,pose,side,y,dz in rack.supports.pieces:
                    x,z = SEATS[RACK[0][0]][int(side > 0)]
                    expected = u.Vector(home_center[0]-2*x*home_half[0], y,
                                        home_center[2]+2*z*home_half[2]+dz)
                    actual = batch.get_instance_transform(index, True).translation
                    check(abs(actual.x-expected.x)<.2 and abs(actual.z-expected.z)<.2,
                          "walk away restores upper rack hardware")
                u.log("LD: RACK CATALOG PASSED")
                return
            if "-LDDisplayReview" in u.SystemLibrary.get_command_line():
                before = tuple(s.run.pack)
                s.pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(
                    s.combat.camera.get_camera_location(),rack.center))
                yield from settle(.3)
                check(bool(rack.focus(s)), "upper cradle in sight")
                yield from press("F")
                check(rack.preview in PORTABLE and rack.item == rack.preview, "browse portable only")
                yield from photo("PORTABLE_DISPLAY")
                yield from press("F")
                check(rack.item==item and tuple(s.run.pack)==before,"display cycle restored loadout")
                yield from press("F")
            s.cross(*threshold.START,90)
            yield from settle(.3)
            check(rack.preview is None,"left rack display")
            check(not rack.near and not any(u.SystemLibrary.is_valid(c) for c in initial_shadows),
                  "rack shadows retired outside station")
            gun.equip(PISTOL)
            yield from settle(.2)
            s.cross(X-4.952,-3.77,-90,0.,0.)
            yield from settle(.3)
            check(all(not a.get_editor_property("hidden") for a in rack.original),
                  "restored complete rack rifle")
            # The player's pistol replaces the authored example on its own hooks.
            check(rack.item == PISTOL and rack.model and not rack.model.get_editor_property("hidden")
                  and rack.lower[PISTOL].get_editor_property("hidden"),
                  "only the owned pistol is visible on the lower row")
            check_assembly(rack.model, PISTOL)
            pistol_center = rack.lower[PISTOL].get_actor_bounds(False)[0]
            check((rack.model.get_actor_bounds(False)[0]-pistol_center).length() < 1,
                  "pistol stays on its own hooks after switching from rifle")
            s.cross(*threshold.START,90)
            yield from settle(.5)
            gun.equip(item)
            check(gun.item_id == item, "re-equipped after safe zone")
            yield from press("Tab")
            grid = s.terminal.layout
            grid.select(next(i for i,r in enumerate(grid.cells) if r and r.key == item))
            yield from press("Enter")
            yield from press("Enter")
            check(s.bench.active, "study inspection")
            yield from press("Enter")
            yield from press("F")
            check(s.bench.preview and gun.optic != "Reflex", "sight preview leaves weapon unchanged")
            yield from press("F")
            yield from press("Up")
            yield from press("Enter")
            yield from press("F")
            check(s.bench.preview and not gun.light, "light preview leaves weapon unchanged")
            yield from press("F")
            check(gun.light and gun.optic=="Reflex", "fitted study optic and light")
            yield from photo("LOADOUT")
            if "-LDReverseReview" in u.SystemLibrary.get_command_line():
                table = s.bench.table
                initial = table.yaw
                for direction in ("Right", "Left"):
                    for _ in range(12):
                        yield from press(direction)
                    if direction == "Right":
                        check((table.yaw-initial) % 360 == 180, "opposite receiver face")
                        yield from photo("REVERSE_"+title)
                check((table.yaw-initial) % 360 == 0, "restored bench angle")
            if "-LDMountReview" in u.SystemLibrary.get_command_line():
                pack = s.run._inventory.carried
                for part in (HUSH, DRIFT):
                    if not pack.quantity(part):
                        pack.add_item(s.run._registry, part)
                yield from press("RightMouseButton")
                yield from press("Up")
                yield from press("F")
                bench = s.bench
                check(bench.selected.key == "muzzle" and bench.options == (HUSH, DRIFT),
                      "both carried muzzle options")
                yield from photo("MUZZLE_OPTIONS")
                empty_span = bench.table.span
                yield from press("Down")
                drift_preview = bench.table.preview_meshes[PARTS[DRIFT]]
                yield from press("Up")
                hush_preview = bench.table.preview_meshes[PARTS[HUSH]]
                check(drift_preview.get_editor_property("hidden") and not hush_preview.get_editor_property("hidden"),
                      "previous preview hidden")
                yield from photo("MUZZLE_HUSH_PREVIEW")
                yield from press("Down")
                check(bench.table.models[-1] == drift_preview and not drift_preview.get_editor_property("hidden")
                      and hush_preview.get_editor_property("hidden"), "reuse previous preview actor")
                yield from photo("MUZZLE_DRIFT_PREVIEW")
                yield from press("F")
                yield from press("Right")
                check(DRIFT in s.run.fittings[item] and bench.table.zoom
                      and bench.table.anchor(bench.selected) == (0, CENTER_Y),
                      "rotated zoom follows selected fitting")
                yield from photo("MUZZLE_DETAIL")
                from ld_armory import STAGE
                model = bench.table.models[bench.table.names.index(PARTS[DRIFT])]
                check((model.get_actor_bounds(False)[0]-STAGE).length() < .1
                      and bench.table.span < empty_span, "detail centers the visible part")
                yield from press("F")
                yield from press("Down")
                yield from press("F")
                check(DRIFT not in s.run.fittings[item], "removed reviewed fitting")
                check("muzzle" not in bench.table.part_extents
                      and bench.table.span == empty_span, "empty socket restores original framing")
            yield from press("Q")
            if "-LDMountReview" in u.SystemLibrary.get_command_line():
                check(not any(u.SystemLibrary.is_valid(a) for a in (drift_preview, hush_preview)),
                      "bench released hidden alternatives")
            yield from photo("PACK")
            yield from press("Tab")
            if "-LDMountReview" in u.SystemLibrary.get_command_line():
                s.run.set_attachment(item,HUSH,True)
                fitted = s.run.fittings[item]
                check(set(fitted)=={REFLEX,LIGHT,HUSH}, "three mounted parts")
                s.cross(X-4.952,-3.77,-90,0.,0.)
                yield from settle(.7)
                check_assembly(rack.model,item,fitted)
                shadows = rack.cradle_shadows + rack.lower_shadows
                check(len(rack.cradle_shadows)==1+len(fitted) and
                      all(u.SystemLibrary.is_valid(c) for c in shadows), "fitted rack shadows")
                yield from photo("FITTED_RACK",show_ui=False)
                s.cross(x,y,90)
                yield from settle(.5)
                gun.equip(PISTOL)
                msg = s.ground.drop(Row(item, title, 1))
                check(msg.startswith("Dropped"), msg)
                drop = s.run.drops[-1]
                s.ground.sync()
                actor = s.ground.actors[drop.id]
                check_assembly(actor,item,fitted)
                center, half = actor.get_actor_bounds(False)
                check(abs(center.z-half.z)<1, "fitted assembly grounded")
                hx, hy = _floor_extent(item,fitted)
                check(hx > _floor_extent(item)[0] and abs(hx*100-half.x-3)<1
                      and abs(hy*100-half.y-3)<1, "placement covers fitted mesh")
                x,y = drop.x,drop.y
                height = max(half.x*1.29, half.y*2.35)/100+center.z/100
                s.place_depth(x,y,(1.58-height)/threshold.DEPTH)
                s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-89.8))
                yield from photo("FITTED_FLOOR",show_ui=False)
                s.place_depth(x,y-.40,0.)
                s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-75.4))
                yield from settle(.12)
                check(s.ground.focus(x,y-.4)==drop,"focus fitted weapon")
                yield from photo("FITTED_PROMPT")
                check_assembly(actor, item, fitted)
                check(s.hud.context.fitted == tuple(
                    (slot_for(p), s.run._registry.item(p)["display_name"]) for p in fitted),
                      "pickup prompt shows all fitted parts")
                s.ground.interact(drop,{"F"})
                check(s.run._inventory.carried.quantity(item)==1 and s.run.fittings.get(item)==fitted
                      and drop.id not in s.ground.actors, "fitted pickup restored")
                s.cross(*threshold.START,90)
                yield from settle(.4)
                gun.equip(item)
                yield from settle(.3)
                check(gun.item_id==item and {PARTS[p] for p in fitted} <= s.combat.long_view.active,
                      "re-equipped all three parts outside HQ")
                s.run.set_attachment(item,HUSH,False)
                pack = s.run._inventory.carried
        review_light = gun.light and "-LDBeamReview" in u.SystemLibrary.get_command_line()
        if review_light:
            yield from press("G")
            check_light("ready")
            yield from photo("BEAM_READY_"+title, show_ui=False)
        ammo = gun._ammo_id
        # The previous study may leave just one round of a shared ammo type.
        # Always exercise the second hand-off on individual-round reloads.
        minimum = 2 if item in FIXED_FEED or item == "weapon_sawed_off" else 1
        available = pack.quantity(ammo)
        if minimum == 2 and "-LDLastRoundReview" in u.SystemLibrary.get_command_line():
            if available > 1:
                pack.remove_item(ammo, available-1)
            elif not available:
                pack.add_item(s.run._registry, ammo, 1)
            available = pack.quantity(ammo)
            check(available == 1 and not gun.loaded, "single spare before review "+item)
        if available < minimum:
            pack.add_item(s.run._registry, ammo, 12 - available)
        before = pack.quantity(ammo)
        check(before >= minimum, "enough ammunition for reload review "+item)
        # Exercise the same reload path as the player, including audio and HUD.
        yield from key("L", True)
        yield from key("L", False)
        check(gun.reloading, "reload "+item)
        if item == PISTOL and "-LDInterruptReview" in u.SystemLibrary.get_command_line():
            while gun.reloading and gun.hand_progress < .42:
                yield
            view = s.combat.long_view
            check("PistolMagazine" in view.active, "pistol reload underway")
            yield from key("L", True)
            yield from key("L", False)
            check(not gun.reloading and view.active == {"Support"}
                  and not view.parts["PistolMagazine"].is_visible()
                  and pack.quantity(ammo) == before, "cancel restores two-hand pose")
            yield from key("L", True)
            yield from key("L", False)
            check(gun.reloading, "pistol reload restarted")
        check(s.message != "Reload required." or s.until <= s.time,
              "cleared empty weapon prompt "+item)
        recorded = False
        second = False
        double = item == "weapon_sawed_off" and not gun.loaded and gun.reserve >= 2
        sequential = item in FIXED_FEED and not gun.loaded and gun.reserve >= 2
        review_pouch = sequential and "-LDGripReview" in u.SystemLibrary.get_command_line()
        pouch_seen = False
        case = CASE_CONTACTS.get(item.removeprefix("weapon_ld_"))
        rear = item in PROFILES and PROFILES[item].mesh in REAR_FEED
        anchor = MAG_CONTACTS[item.removeprefix("weapon_ld_")] if rear else case
        tracked_insert = set()
        if anchor:
            command("slomo 0.25")
        while gun.reloading:
            if anchor and .28 <= gun.hand_progress <= .71:
                pieces = s.combat.long_view.parts
                box = pieces[MESHES[item][1]]
                side = PROFILES[item].support[1] - (4.6 if case else 0.)
                contact = glove_point(box, u.Vector(anchor[0], side, anchor[1]))
                if (palm_position(pieces["Support"])-contact).length() > .05:
                    raise AssertionError(f"Insert slipped from palm {item} at {gun.hand_progress}")
                tracked_insert.add("out" if gun.hand_progress < .43 else
                                 "in" if gun.hand_progress > .55 else "held")
            if not recorded and gun.hand_progress >= .42:
                check(s.combat.lower > .4, "reload pose "+item)
                if review_light:
                    check_light("reload")
                if item != PISTOL:
                    hands = s.combat.long_view.parts
                    check(hands["Support"].static_mesh.get_name() == "SM_LD_SupportGlove"
                          and hands["Glove"].static_mesh.get_name() == "SM_LD_FieldGlove",
                          "distinct glove pair "+item)
                    palm = hands["Glove"].get_editor_property("relative_location") + u.Vector(36.7,14.3,-18.6)*.83
                    check((palm-u.Vector(*PROFILES[item].grip)).length()<.01,
                          "long model grip aligned "+item)
                if item in FIXED_FEED:
                    check("ReloadRound" in s.combat.long_view.active
                          and hands["ReloadRound"].is_visible(), "round in hand "+item)
                if item in ("weapon_pipe_shotgun","weapon_sawed_off"):
                    check("ReloadShell" in s.combat.long_view.active
                          and s.combat.long_view.parts["ReloadShell"].is_visible(),
                          "held shell "+item)
                for name in MESHES[item][1:]:
                    mag = s.combat.long_view.parts[name]
                    check(mag.static_mesh.get_name() == "SM_LD_"+name and mag.is_visible()
                          and mag.get_editor_property("relative_location").z < -8, "withdraw "+item)
                    angle = mag.get_editor_property("relative_rotation").pitch
                    study = item.removeprefix("weapon_ld_")
                    expected = -9 if case else 17 if study in CURVED_CONTACTS else -13 if study in DRUM_CONTACTS else 0
                    check(abs(angle-expected) < 2, "magazine pitch "+item)
                    wrist = hands["Support"].get_editor_property("relative_rotation")
                    base = 40 if case else 38 if rear else 34 if study in DRUM_CONTACTS else 4
                    check(abs(wrist.pitch - (base + angle)) < 1, "wrist follows insert "+item)
                recorded = True
                if item == PISTOL:
                    check(s.combat.long_view.active == {"Support","PistolMagazine"}, "pistol exchange")
                yield from photo("RELOAD_"+title,immediate=True)
            elif review_pouch and not pouch_seen and gun.loaded == 1 and .07 <= gun.hand_progress < .17:
                view = s.combat.long_view
                palm = (view.parts["Support"].get_editor_property("relative_location")
                        + view._hand_offsets["Support"])
                check(palm.z < -25 and "ReloadRound" not in view.active,
                      "empty support hand reaches pouch "+item)
                pouch_seen = True
                yield from photo("POUCH_"+title, immediate=True)
            elif sequential and not second and gun.loaded == 1 and .42 <= gun.hand_progress < .65:
                check("ReloadRound" in s.combat.long_view.active and s.combat.lower > .4,
                      "second cartridge in hand with one seated "+item)
                second = True
                if "-LDInterruptReview" in u.SystemLibrary.get_command_line():
                    # Screenshot readback can advance past the next seat before input.
                    yield from key("L", True)
                    yield from key("L", False)
                    check(not gun.reloading and gun.loaded == 1 and gun.reserve == before-1,
                          "cancel preserved seated round "+item)
                    check("ReloadRound" not in s.combat.long_view.active, "cancel cleared hand "+item)
                    yield from photo("CANCEL_"+title,immediate=True)
                    yield from key("L", True)
                    yield from key("L", False)
                    check(gun.reloading and gun.loaded == 1, "resumed partial load "+item)
                else:
                    yield from photo("SECOND_"+title,immediate=True)
            elif double and not second and gun.reload_progress > .5 and gun.hand_progress >= .42:
                check(gun.loaded == 1 and "ReloadShell" in s.combat.long_view.active,
                      "second shell in hand with one seated")
                second = True
                yield from photo("SECOND_"+title,immediate=True)
            yield
        if anchor:
            command("slomo 1")
            check(tracked_insert == {"out","held","in"}, "insert stays in hand throughout exchange "+item)
        if sequential:
            check(second and gun.loaded == min(gun.capacity, before) and pack.quantity(ammo) == before,
                  "individual cartridge count "+item)
        if double:
            check(second and gun.loaded == 2 and pack.quantity(ammo) == before, "two shells seated")
        check(recorded and s.combat.lower == 0., "reload recovered "+item)
        check("PistolMagazine" not in s.combat.long_view.active, "pistol insert hidden "+item)
        if item == PISTOL:
            check(s.combat.long_view.active == {"Support"}, "pistol support returned")
        check("ReloadShell" not in s.combat.long_view.active, "no loose shell after reload "+item)
        if review_pouch:
            check(pouch_seen, "captured loose round recovery "+item)
        check("ReloadRound" not in s.combat.long_view.active, "no loose round after reload "+item)
        for name in MESHES[item][1:]:
            mag = s.combat.long_view.parts[name]
            support = s.combat.long_view.parts["Support"]
            wrist = support.get_editor_property("relative_rotation")
            ready = (23., 8., -3.) if item == "weapon_ld_aug_a3" else (22., 12., -22.)
            check(all(abs(a-b) < .01 for a,b in zip((wrist.pitch, wrist.yaw, wrist.roll), ready)),
                  "support wrist recovered "+item)
            check((palm_position(support)-u.Vector(*PROFILES[item].support)).length() < .01,
                  "support grip recovered "+item)
            check(mag.get_editor_property("relative_location").length() < .01
                  and abs(mag.get_editor_property("relative_rotation").pitch) < .01, "reseat "+item)
        flags = u.SystemLibrary.get_command_line()
        if "-LDGripReview" in flags:
            yield from settle(.4)
            yield from photo("READY_"+title, show_ui=False)
        review_optics = "-LDAllOptics" in flags or (
            "-LDSupportOptics" in flags and item in PORTABLE and PORTABLE[item].family == "Support")
        initial = next((p for p in s.run.fittings.get(item, ()) if p in OPTICS), None)
        if review_optics and initial:
            s.run.set_attachment(item, initial, False)
        yield from key("RightMouseButton", True)
        yield from settle(.54)
        view = s.combat.long_view
        mesh = MESHES[item][0]
        shotgun = mesh in ("PipeShotgun","SawedOff")
        asset = mesh+"Body" if shotgun else mesh
        model = mesh.removeprefix("Study_")
        handle_x = ANIMATED_ACTION.get(model)
        if handle_x is not None:
            asset += "_Body"
            # The knob is the furthest lateral point on these seven rifles.
            # Compare its resting side on the intact and split meshes.
            intact = u.load_asset("/Game/Expedition/Models/SM_LD_"+mesh).get_bounds()
            knob = view.parts["ModernHandle" if model in MODERN_ACTION else "ClassicHandle"]
            local = knob.static_mesh.get_bounds()
            side = knob.get_editor_property("relative_scale3d").y
            check(intact.origin.y > 0 and local.origin.y*side > 0 and
                  abs(intact.origin.y + intact.box_extent.y -
                      (local.origin.y*side + local.box_extent.y)) < .1,
                  "matching right-side handle "+model)
        visible = s.combat.pistol_visible if item == PISTOL else (
            mesh in view.active and view.parts[mesh].static_mesh.get_name() == "SM_LD_"+asset)
        check(s.combat.aim == 1 and visible, "aim "+item)
        if review_light:
            check_light("aimed")
            yield from photo("BEAM_ADS_"+title, show_ui=False)
            panel = _blocker(s.world)
            try:
                collision = panel.get_component_by_class(u.StaticMeshComponent)
                collision.set_collision_response_to_channel(
                    u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_IGNORE)
                collision.set_collision_response_to_channel(
                    u.CollisionChannel.ECC_VISIBILITY, u.CollisionResponseType.ECR_BLOCK)
                panel.set_actor_scale3d(u.Vector(.15, .15, .15))
                eye = s.combat.camera.get_camera_location()
                panel.set_actor_location((eye+s.field.torch.get_actor_location())*.5, False, True)
                yield from settle(.15)
                check((s.field.torch.get_actor_location()-eye).length() < .1,
                      "beam stays on player side of obstruction")
            finally:
                panel.destroy_actor()
            yield from settle(.15)
            check_light("clear of obstruction")
            yield from press("G")
            check(s.field.lens.get_editor_property("intensity") == 0., "beam switched off")
        if capture_all or item in ("weapon_ld_m4a1", "weapon_ld_ak74", "weapon_ld_m700", PISTOL):
            yield from photo("ADS_"+title)
        if review_optics:
            yield from review_sights(item, title, initial)
        capture_fire = capture_all or shotgun or item in ("weapon_ld_m4a1",PISTOL)
        if shotgun:
            # Snapshot by value; Unreal's property wrapper can follow the live component.
            start = view.parts["Support"].get_editor_property("relative_location")
            palm = u.Vector(start.x,start.y,start.z)
        if capture_fire:
            # Separate the viewport readbacks and sample inside the short flash.
            yield from settle(.32)
            command("slomo 0.1")
            yield from settle(.06)
        cursor = s.combat.smoke.cursor
        origin = s.combat.camera.get_camera_location()
        direction = u.MathLibrary.get_forward_vector(s.combat.camera.get_camera_rotation())
        cards = tuple(obj for obj,_,_ in s.combat.smoke.pool)
        s.combat.fire(*threshold.START)
        # Office shots commit a new pack, invalidating the pre-shot reference.
        pack = s.run._inventory.carried
        check(pack.quantity(ammo) == before-1, "fire "+item)
        yield from settle(.007 if capture_fire else .04)
        check(s.combat.smoke.cursor == (cursor+2)%10 and s.combat.shot_item == item,
              "smoke "+item)
        if capture_fire:
            if item == "weapon_ld_m4a1":
                yield from settle(max(0., .014-s.combat.shot_age))
                yield from photo("ONSET_"+title, show_ui=False, immediate=True)
                current = u.MathLibrary.get_forward_vector(s.combat.camera.get_camera_rotation())
                check((direction-current).length() < .01 and s.combat.shot_age < .042,
                      "steady aim during flash "+item)
            # Allow the newly visible flash and smoke proxies to reach the render thread.
            yield from settle(max(0., .021-s.combat.shot_age))
            yield from photo("FIRE_"+title, show_ui=False, immediate=True)
            camera = s.combat.camera
            facing = u.MathLibrary.get_forward_vector(camera.get_camera_rotation())
            barrel = s.combat.muzzle - camera.get_camera_location()
            check((direction-facing).length() < .01 and barrel.length() > 0
                  and (barrel/barrel.length()-facing).length() < .45,
                  "weapon aligned in firing capture "+item)
            if shotgun:
                yield from settle(max(0., .165-s.combat.shot_age))
                forearm = view.parts[mesh+"Forearm"]
                offset = forearm.get_editor_property("relative_location")
                hand = view.parts["Support"].get_editor_property("relative_location")
                u.log(f"LD: GRIP {item} age={s.combat.shot_age:.3f} travel={offset.x:.3f} "
                      f"slip={(hand-palm-offset).length():.4f}")
                check(offset.x < -2 and (hand-palm-offset).length() < .01,
                      "hand follows moving grip "+item)
                yield from photo("CYCLE_"+title, show_ui=False, immediate=True)
            if item == PISTOL:
                yield from settle(.022)
                slide = s.combat.slide
                check(slide.static_mesh.get_name() == "SM_LD_PistolSlide" and
                      slide.get_editor_property("relative_location").x < -2,
                      "pistol slide moving independently")
                yield from photo("SLIDE_"+title, show_ui=False, immediate=True)
                yield from settle(.105)
                check(slide.get_editor_property("relative_location").length() < .01,
                      "pistol slide returns to frame")
            check((s.combat.camera.get_camera_location()-origin).length() < 2.,
                  "stable firing camera "+item)
            check(len(cards)==10 and cards==tuple(obj for obj,_,_ in s.combat.smoke.pool),
                  "reused smoke actors "+item)
            if handle_x is not None and "-LDGripReview" in flags:
                yield from wait_for_grip("reach", .12, .175)
                check_cycle_grip("reach")
                yield from photo("REACH_"+title, show_ui=False, immediate=True)
            if item == "weapon_ld_m4a1" or "-LDShotSequence" in flags:
                yield from settle(max(0., .19-s.combat.shot_age))
                check(.18 <= s.combat.shot_age < .26 and s.combat.smoke.pool[cursor][2] is not None,
                      "live smoke in follow-through "+item)
                yield from photo("FOLLOW_"+title, show_ui=False, immediate=True)
            if handle_x is not None:
                yield from wait_for_grip("pull", .255, .30)
                handle = view.parts["ModernHandle" if model in MODERN_ACTION else "ClassicHandle"]
                check(handle.is_visible() and handle.get_editor_property("relative_location").x < handle_x-3,
                      "independent handle travel "+title)
                closed = view.parts["CycleGlove"]
                check_cycle_grip("pull")
                check(abs(closed.get_editor_property("relative_rotation").roll) > 20,
                      "closed hand follows handle "+title)
                yield from photo("ACTION_"+title, show_ui=False, immediate=True)
                if "-LDGripReview" in flags:
                    yield from wait_for_grip("release", .418, .435)
                    check_cycle_grip("release")
                    yield from photo("RELEASE_"+title, show_ui=False, immediate=True)
            command("slomo 1")
            if handle_x is not None:
                yield from settle(.32)
                check(view.parts["Glove"].is_visible() and not closed.is_visible(),
                      "firing grip restored "+title)
                check((palm_position(view.parts["Glove"])-u.Vector(*PROFILES[item].grip)).length()<.01,
                      "palm returned to grip "+title)
                yield from photo("RETURN_"+title, show_ui=False)
                check(abs(handle.get_editor_property("relative_location").x-handle_x)<.01
                      and abs(handle.get_editor_property("relative_rotation").roll)<.01,
                      "handle returned "+title)
            if shotgun:
                yield from settle(.4)
                check(forearm.get_editor_property("relative_location").length() < .01,
                      "grip returned "+item)
        yield from key("RightMouseButton", False)
        if item == "weapon_ld_m4a1":
            yield from settle(.7)
            if "-LDShotSequence" in u.SystemLibrary.get_command_line():
                if gun.loaded < 2:
                    pack.add_item(s.run._registry,ammo,3)
                    gun.reload()
                    while gun.reloading:
                        yield
                yield from photo("HIP_READY",show_ui=False)
                command("slomo 0.2")
                yield from settle(.06)
                start = s.time
                s.combat.fire(*threshold.START)
                for delay, name in ((.008,"FLASH"),(.054,"RISE"),(.17,"WISP"),
                                    (.29,"RECOVERY"),(.72,"CLEAR")):
                    while s.time-start < delay:
                        yield
                    yield from photo("HIP_"+name,show_ui=False,immediate=True)
                command("slomo 1")
                pack = s.run._inventory.carried
        if item == "weapon_ld_m4a1" or ("-LDFlashReview" in flags and HUSH in compatible_parts(item)):
            yield from settle(.7)
            for part in (HUSH, DRIFT):
                pack = s.run._inventory.carried
                if not pack.quantity(part):
                    pack.add_item(s.run._registry,part)
                s.run.set_attachment(item,part,True)
                yield from settle(.35)
                tip = PARTS[part]
                check(view.active.intersection({"Hush","Drift"}) == {tip} and not s.combat.aim,
                      "exclusive field tip "+tip+" "+title)
                if not gun.loaded:
                    if not pack.quantity(ammo):
                        pack.add_item(s.run._registry,ammo)
                    gun.reload()
                    while gun.reloading:
                        yield
                cursor = s.combat.smoke.cursor
                command("slomo 0.1")
                yield from settle(.05)
                s.combat.fire(*threshold.START)
                yield from settle(.014)
                quiet = part == HUSH
                check(s.combat.shot_age < .042 and s.combat.smoke.cursor == (cursor+2)%10,
                      "sample live shot "+tip+" "+title)
                check(s.combat.burst.get_editor_property("hidden") == quiet and
                      (s.combat.flash.get_editor_property("intensity") == 0.) == quiet,
                      "flash card and light match "+tip+" "+title)
                _, density = smoke_profile(item, quiet, 0.)
                for offset, gain in enumerate((.68, 1.)):
                    state = s.combat.smoke.pool[(cursor+offset)%10][2]
                    check(state is not None and abs(state[-1]-density*gain)<1e-6,
                          "smoke density "+tip+" "+title)
                yield from photo(tip.upper()+"_ONSET_"+title,show_ui=False,immediate=True)
                command("slomo 1")
                yield from settle(.055)
                check(s.combat.flash.get_editor_property("intensity") == 0., "no residual light "+tip)
                if quiet and item == "weapon_ld_m4a1":
                    yield from photo("HUSH",show_ui=False,immediate=True)
                yield from settle(.7)
            s.run.set_attachment(item,DRIFT,False)
            gun.unload()
            count = s.combat.shot
            s.combat.fire(*threshold.START)
            yield from settle(.1)
            check(s.combat.shot == count and all(state is None for _,_,state in s.combat.smoke.pool),
                  "dry fire has no recoil or smoke")
        gun.equip(PISTOL)
        if item != PISTOL:
            s.run.discard(item)
    yield from settle(.8)
    check(all(state is None for _,_,state in s.combat.smoke.pool), "smoke faded")
    u.log(f"LD: {label} COMBAT PASSED")

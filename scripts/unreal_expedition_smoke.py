"""Unattended PIE test. Run only with -ExecutePythonScript in a disposable editor."""
import math
import time
import traceback
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import unreal as u
import ld_expedition as live
import expedition_scene as scene
import expedition_range as annex
from expedition_locker import contents
from expedition_run import ExpeditionRun, BATTERY, TICKET
from expedition_wayfinding import signs


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)
    u.log("LD: PASS " + detail)


def command(text):
    s = live.session
    u.SystemLibrary.execute_console_command(s.world, text, s.pc)


def tap(key):
    command(f"Input.+key {key} 1")
    for _ in range(3):
        yield
    command(f"Input.-key {key}")
    for _ in range(3):
        yield


def place(x, y):
    s = live.session
    s.move.stop_movement_immediately()
    s.pawn.set_actor_location(u.Vector(x*100,y*100,scene.EYE*100),False,True)


def walk_graph(s):
    """Sweep the real 35 cm pawn between centers, not just the floor plan."""
    cells = scene.floor()
    edges = defaultdict(set)
    for x,y in cells:
        for end in ((x+1,y),(x,y+1)):
            if end not in cells:
                continue
            place(x*scene.CELL,y*scene.CELL)
            goal = u.Vector(end[0]*scene.CELL*100,end[1]*scene.CELL*100,scene.EYE*100)
            s.pawn.set_actor_location(goal,True,True)
            if (s.pawn.get_actor_location()-goal).length() < 1:
                edges[x,y].add(end)
                edges[end].add((x,y))
    seen = set()
    pending = [(0,-9)]
    while pending:
        current = pending.pop()
        if current not in seen:
            seen.add(current)
            pending.extend(edges[current]-seen)
    missing = [zone for zone,(x,y) in scene.ZONES.items()
               if (x/scene.CELL,y/scene.CELL) not in seen]
    check(not missing, f"pawn sweep: {len(seen)} cells reachable, missing zones: {missing}")
    check(annex.RANGE in seen and (3,4) in seen and (4,4) in seen, "walkable loan counter and firing line")


def walk_to(s, yaw, x, y):
    s.pc.set_control_rotation(u.Rotator(yaw=yaw))
    yield
    yield
    command("Input.+key W 1")
    start = s.time
    goal = u.Vector(x*100,y*100,scene.EYE*100)
    while (s.pawn.get_actor_location()-goal).length() > 24:
        if s.time-start > 18:
            command("Input.-key W")
            raise AssertionError(f"Walk to {goal} blocked at {s.pawn.get_actor_location()}")
        yield
    command("Input.-key W")
    yield
    s.move.stop_movement_immediately()


def check_model(actor, name, hidden=False):
    component = actor.get_component_by_class(u.StaticMeshComponent)
    mesh = component.get_editor_property("static_mesh")
    assert mesh and mesh.get_name() == "SM_LD_" + name, name
    assert actor.get_editor_property("hidden") == hidden, name
    assert component.get_num_materials() >= 4 and all(
        mat and mat.get_name().startswith("M_Field_") for mat in component.get_materials()), name
    return component


def range_drill(s):
    c = s.combat
    before = s.run.pack
    yield from tap("T")
    check(s.target == "range" and "m" in s.guide.hint(0,0,0,s.target), "range directions")
    place(0,0)
    yield from walk_to(s, 0, annex.BENCH[0], 0)
    yield from walk_to(s, 90, *annex.BENCH)
    check(s.nearby(*annex.BENCH).action == "practice", "walked from Receiving to the loan counter")
    yield from tap("E")
    check(c.loan and c.visible and c.loan.reserve == 16, "loan issued, pistol visible")
    check_model(c.gun[0],"ServicePistol")
    check_model(c.gun[1],"FieldGlove")
    check(not any(tag.startswith("LD_Gun_") for tag in s.actors), "original pistol and glove meshes, no box rig")
    x,y = annex.FIRING_LINE
    place(x,y)
    s.pc.set_control_rotation(u.Rotator(yaw=0))
    yield from tap("LeftMouseButton")
    check("Reload required" in s.message, "dry click")
    yield from tap("L")
    check(c.loan.reloading, "reload input")
    while c.loan.reloading:
        yield
    check(c.loan.loaded == 8 and c.loan.reserve == 8, "magazine loaded")
    command("Input.+key RightMouseButton 1")
    start = s.time
    while s.time - start < .46:
        yield
    check(c.aim == 1 and c.trace() in c.plates[1], "iron sights align with the center plate")
    command("Input.-key RightMouseButton")
    yield from tap("I")
    check(c.aim == 0 and all(obj.get_editor_property("hidden") for obj in c.gun),
          "inventory clears ADS and hides both meshes")
    yield from tap("LeftMouseButton")
    check(not c.visible and c.loan.loaded == 8, "inventory blocks shooting")
    yield from tap("I")
    # A point inside the next lane sees a divider before the center plate.
    place(x-2,y-1.46)
    s.pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(1.46,25))))
    yield
    yield
    check(c.trace() not in c.plates[1] and c.trace() is not None, "solid cover in line of sight")
    yield from tap("LeftMouseButton")
    check(not any(c.down) and c.loan.loaded == 7, f"lane barrier stops a single shot, {c.loan.loaded} left")
    place(x,y)
    for i, (px,py,_) in enumerate(annex.TARGETS):
        s.pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(py-y,px-x))))
        if i == 1:
            command("Input.+key RightMouseButton 1")
            start = s.time
            while s.time - start < .38:
                yield
            check(c.aim == 1, "hold RMB to aim after reopening")
        elif i == 2:
            command("Input.-key RightMouseButton")
            start = s.time
            while s.time - start < .38:
                yield
            check(c.aim == 0, "release RMB restores point firing")
        yield
        yield
        yield from tap("LeftMouseButton")
        check(c.down[i] > 0 and c.plates[i][0].get_editor_property("hidden"), f"plate {i+1} hit")
    while any(c.down):
        yield
    check(not any(p[0].get_editor_property("hidden") for p in c.plates), "plates reset")
    place(0,0)
    yield
    yield
    check(c.loan is None and s.run.pack == before and not c.visible, "loan returned without changing pack")


def first_session():
    while live.session is None:
        yield
    s = live.session
    position = s.pawn.get_actor_location
    check(abs(position().y - scene.START[1]*100) < 5, "spawned at field station")
    batches = u.GameplayStatics.get_all_actors_of_class(s.world, batch_class)
    count = sum(b.get_component_by_class(u.InstancedStaticMeshComponent).get_instance_count()
                for b in batches)
    panels = signs()
    check(count == sum(1 for _ in scene.furnished(panels)), f"reloaded {count} instances")
    surfaces = {b.get_component_by_class(u.InstancedStaticMeshComponent).get_material(0).get_name()
                for b in batches}
    check(len([name for name in surfaces if name.startswith("M_Halls_")]) == 9, "nine textured finishes")
    grade = s.actors["LD_Grade"].get_editor_property("settings")
    check(grade.get_editor_property("override_bloom_intensity") and
          grade.get_editor_property("bloom_intensity") > 1, "bloom override survived reload")
    clips = s.combat.sound.clips
    check(len(clips) == 9 and all(w.get_editor_property("duration") > 0 for w in clips.values())
          and clips["hum"].get_editor_property("looping"), "sound assets and looping hum")
    if "-AudioMixer" in u.SystemLibrary.get_command_line():
        check(s.combat.sound.hum and s.combat.sound.hum.is_playing(), "audio mixer playing hum")
    mounted = {}
    for actor in u.GameplayStatics.get_all_actors_of_class(s.world, u.TextRenderActor):
        pos = actor.get_actor_location()
        label = actor.get_component_by_class(u.TextRenderComponent).get_editor_property("text")
        mounted[round(pos.x/100,1),round(pos.y/100,1),str(label)] = pos.z
    for x,y,z,yaw,text,_ in panels:
        angle = math.radians(yaw)
        at = (round(x+.05*math.cos(angle),1),round(y+.05*math.sin(angle),1),text)
        if abs(mounted.get(at,0)-z*100) > 1:
            raise AssertionError(f"Missing transit legend {at} in {len(mounted)} labels")
    check(len(panels) > 0, f"{len(panels)} transit legends loaded in position")
    check(all(s.hud.viewport.is_widget_added(panel) for panel,_ in s.hud.widgets), "HUD attached")
    check(len(list(scene.residents())) == 21, "roster complete")
    check_model(s.actors["LD_FlickerModel"],"Flicker")
    check(all(obj.get_editor_property("hidden") for obj in s.parts), "Stalker mesh with invisible hit zones")
    for row,x,y in scene.residents():
        comp = check_model(s.actors["LD_Crew_"+row["id"]],row["model"])
        assert comp.get_material(comp.get_material_index("fabric")).get_name() == "M_Field_"+row["team"]
    check(len([a for a in s.actors if a.startswith("LD_Crew_")]) == 21, "21 fitted, faction-tinted crew")
    for row,x,y in scene.residents():
        place(x-1,y)
        yield from tap("E")
        check(row["line"] in s.message, "talk to " + row["name"])
    place(0,scene.DOOR_Y-1.6)
    command("Input.+key W 1")
    start = s.time
    while s.time-start < 1.25:
        yield
    command("Input.-key W")
    u.log("LD: Gate position " + str(position()))
    check(-6100 < position().y < -6000, "walk input and solid gate")
    yield from tap("E")
    check(s.run.active and s.open, "deployed by E")
    walk_graph(s)
    place(0,scene.DOOR_Y-.65)
    command("Input.+key W 1")
    start = s.time
    while s.time-start < 1.5:
        yield
    command("Input.-key W")
    check(not s.open and position().y > -5880, "crossed and resealed")
    yield from range_drill(s)
    x,y = scene.ZONES[scene.BOOTH]
    place(x+scene.EXIT_OFFSET,y+6)
    yield from tap("E")
    check(s.run.active and "requires" in s.message, "hidden booth rejects empty pack")
    place(-2,-3.5)
    yield from tap("E")
    check("Tickets 5" in s.run.status and s.run.sanity < 100, "arrival loot and drain")
    yield from tap("E")
    check("already" in s.message, "one loot per cache")
    yield from tap("Q")
    check("Drank" in s.message, "Almond Water")
    yield from tap("N")
    check(s.target != scene.STABLE, "navigation input")
    yield from tap("R")
    check(s.target == scene.STABLE, "return guidance")
    x,y = scene.ZONES[scene.STABLE]
    place(x+scene.EXIT_OFFSET,y+6)
    yield from tap("E")
    check(not s.run.active, "stable return")
    while s.return_at:
        yield
    check(abs(position().x+800) < 5, "safe room after fade")
    yield from tap("E")
    check("deposited" in s.message, "storage")
    yield from tap("I")
    check(s.terminal.mode == "locker", "open locker panel")
    for _ in range(len(s.terminal.rows())):
        if s.terminal.rows()[s.terminal.index].key == TICKET:
            break
        yield from tap("K")
    yield from tap("Right")
    yield from tap("E")
    check("Withdrew" in s.message and "Tickets 2 " in s.run.status, "split stack to pack")
    yield from tap("F")
    yield from tap("Right")
    yield from tap("E")
    check("Stored" in s.message and "Tickets 0 " in s.run.status, "bank partial stack again")
    yield from tap("I")
    place(-5,-66.6)
    yield from tap("E")
    check("Contributed" in s.message, "project board")
    saved = s.run.status
    check(ExpeditionRun(live.save_path).status == saved, "save reload")
    for hidden in (True,False):
        place(0,scene.DOOR_Y-1)
        yield from tap("E")
        place(-2,-3.5)
        yield from tap("E")
        if hidden:
            x,y = scene.ZONES[scene.BOOTH]
            place(x+scene.EXIT_OFFSET,y+6)
            yield from tap("E")
            check(not s.run.active and "Extracted" in s.message, "ticket booth with ticket")
        else:
            trader = next(p for p in s.places if p.key == scene.TRADER)
            place(trader.x-1,trader.y)
            yield from tap("I")
            check(s.terminal.mode == "trade", "Turnstile opens on site")
            yield from tap("E")
            check("Need" in s.message, "no unaffordable purchase")
            balance = s.run._inventory.carried.quantity(TICKET)
            yield from tap("F")
            credit = s.terminal.rows()[0].price
            yield from tap("E")
            check("Sold" in s.message and s.run._inventory.carried.quantity(TICKET) == balance+credit, "sell scrap")
            yield from tap("F")
            yield from tap("K")
            cost = s.terminal.rows()[s.terminal.index].price
            yield from tap("E")
            check("Bought" in s.message and any(row[0]==BATTERY for row in s.run.pack)
                  and s.run._inventory.carried.quantity(TICKET) == balance+credit-cost, "buy battery")
            # Fund the test profile only. Use the actual trader UI and prices for gear.
            purchases = {"weapon_service_pistol":1, "ammo_9mm_crude":8}
            budget = sum(r.price * purchases.get(r.key,0) for r in s.terminal.rows())
            pack = s.run._inventory.carried
            initial = pack.quantity(TICKET)
            pack.add_item(s.run._registry,TICKET,budget)
            for item, qty in purchases.items():
                for _ in s.terminal.rows():
                    if s.terminal.rows()[s.terminal.index].key == item:
                        break
                    yield from tap("K")
                for _ in range(qty - 1):
                    yield from tap("Right")
                yield from tap("E")
                check("Bought" in s.message and s.run._inventory.carried.quantity(item) == qty,
                      "buy via terminal " + item)
            check(s.run._inventory.carried.quantity(TICKET) == initial, "pistol kit debited at seed prices")
            place(0,0)
            yield from tap("E")
            check(s.terminal is None, "cancel when leaving trade range")
            for zone in (*scene.WINGS,"fogged_storage_bay","utility_room_cluster"):
                x,y = scene.ZONES[zone]
                place(x-2,y-3.5)
                yield from tap("E")
                check("Looted" in s.message, "loot " + zone)
                yield from tap("E")
                check("already" in s.message, "no repeat " + zone)
            pack = s.run._inventory.carried
            yield from tap("L")
            while s.combat.field.reloading:
                yield
            check(s.combat.field.loaded == 8, "field weapon loaded from pack")
            x,y = scene.ZONES[scene.FLICKER]
            place(x-8,y)
            s.pc.set_control_rotation(u.Rotator(yaw=0))
            yield
            yield
            check(s.combat.trace() in s.parts, "Flicker Stalker in sight")
            before = pack.quantity("ammo_9mm_crude")
            yield from tap("LeftMouseButton")
            check(s.hunter.staggered and pack.quantity("ammo_9mm_crude") == before-1,
                  "live shot interrupts Stalker and consumes one round")
            yield from tap("I")
            check(s.terminal.mode == "pack", "inspect field pack")
            place(x,y)
            while s.run.active:
                yield
            check("died" in s.message and s.run.status == saved, "Stalker hard loss, safe state intact")
            check(s.terminal is None, "death closed field pack")
        while s.return_at:
            yield
    for _ in range(4):
        place(0,scene.DOOR_Y-1)
        yield from tap("E")
        place(-2,-3.5)
        yield from tap("E")
        x,y = scene.ZONES[scene.STABLE]
        place(x+scene.EXIT_OFFSET,y+6)
        yield from tap("E")
        while s.return_at:
            yield
        yield from tap("E")
        place(-5,-66.6)
        yield from tap("E")
    check(s.run.lamp and ExpeditionRun(live.save_path).lamp, "Signal Lamp completed and saved")
    check(not s.actors["LD_Signal"].get_editor_property("hidden"), "lamp visible in world")
    return contents(s.run)


def test():
    stored = yield from first_session()
    check(bool(stored), "left supplies in the locker")
    level.editor_request_end_play()
    while level.is_in_play_in_editor() or live.session is not None:
        yield
    yield
    level.editor_request_begin_play()
    while live.session is None:
        yield
    s = live.session
    check(not s.run.active and contents(s.run) == stored, "locker restored across PIE restart")
    check(s.run.lamp and not s.actors["LD_Signal"].get_editor_property("hidden"),
          "completed lamp restored across PIE restart")
    place(-8,-72.3)
    yield from tap("I")
    check(s.terminal.mode=="locker" and s.terminal.rows(), "locker usable after restart")
    yield from tap("E")
    check("Withdrew" in s.message, "withdraw after restart")
    u.log("LD: EXPEDITION SMOKE PASSED")


def step(_dt):
    try:
        if live.failure:
            raise RuntimeError(live.failure)
        if time.monotonic() > deadline:
            raise TimeoutError("PIE smoke timed out")
        next(suite)
        return
    except StopIteration:
        pass
    except Exception:
        u.log_error("LD: EXPEDITION SMOKE FAILED\n" + traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    live.save_path = live.DEFAULT_SAVE
    temp.cleanup()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


level = u.get_editor_subsystem(u.LevelEditorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if world.get_name() != "LD_ServiceHalls_Expedition":
    assert level.load_level("/Game/Maps/LD_ServiceHalls_Expedition")
batch_class = u.EditorAssetLibrary.load_blueprint_class("/Game/Expedition/BP_HallBatch")
temp = TemporaryDirectory()
live.save_path = Path(temp.name) / "smoke.json"
deadline = time.monotonic() + 145
suite = test()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(step)
level.editor_request_begin_play()

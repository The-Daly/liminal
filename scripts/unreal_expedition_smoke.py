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
            yield from tap("I")
            check(s.terminal.mode == "pack", "inspect field pack")
            place(*scene.ZONES[scene.FLICKER])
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
deadline = time.monotonic() + 90
suite = test()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(step)
level.editor_request_begin_play()

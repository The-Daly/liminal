"""Single-player PIE adapter for the self-contained Service Halls map."""
import math
import traceback
from pathlib import Path

import unreal as u

import expedition_scene as scene
from expedition_guide import Guide
from expedition_panel import Terminal
from expedition_run import ExpeditionRun
from expedition_threat import PARTS, Stalker
from ld_expedition_hud import FieldHUD
from ld_expedition_combat import Combat


def key(name):
    result = u.Key()
    result.set_editor_property("key_name", name)
    return result


KEYS = {name: key(name) for name in (
    "E", "Q", "N", "R", "I", "J", "K", "F", "Left", "Right", "T", "L",
    "LeftMouseButton", "RightMouseButton")}
DEFAULT_SAVE = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "ServiceHalls/meg.json"
save_path = DEFAULT_SAVE
session = None
failure = ""
_handle = None


class Session:
    def __init__(self, world, pc, pawn):
        self.world, self.pc, self.pawn = world, pc, pawn
        self.run = ExpeditionRun(save_path)
        self.guide = Guide()
        self.target = scene.GATE
        self.places = tuple(scene.stations())
        self.held = set()
        self.terminal = None
        self.time = self.refresh = self.return_at = 0.0
        self.hunter = Stalker()
        self.actors = {str(tag): obj for obj in u.GameplayStatics.get_all_actors_of_class(world, u.Actor)
                       for tag in obj.tags if str(tag).startswith("LD_")}
        self.parts = [self.actors[f"LD_Stalker_{i}"] for i in range(len(PARTS))]
        self.light = self.actors["LD_Flicker"].get_component_by_class(u.PointLightComponent)
        self.actors["LD_Signal"].set_actor_hidden_in_game(not self.run.lamp)
        self.door(False)
        self.move = pawn.get_movement_component()
        self.move.set_editor_property("max_speed", 250.0)
        self.move.set_plane_constraint_normal(u.Vector(0,0,1))
        self.move.set_plane_constraint_origin(u.Vector(0,0,scene.EYE*100))
        self.move.set_plane_constraint_enabled(True)
        self.move.snap_updated_component_to_plane()
        self.hud = FieldHUD(pc)
        self.combat = Combat(self)
        self.notify("Follow the amber floor marks. Approach the north bulkhead and press E.")

    def door(self, opened):
        self.open = opened
        door = self.actors["LD_Bulkhead"]
        door.set_actor_enable_collision(not opened)
        door.set_actor_hidden_in_game(opened)

    def notify(self, message):
        self.message, self.until = message, self.time + 6
        self.refresh = 0
        u.log("LD: " + message)

    def nearby(self, x, y):
        dist = lambda spot: math.hypot(spot.x-x, spot.y-y)
        nearest = min(self.places, key=dist)
        if self.run.active and nearest.action in ("deploy", "deposit", "contribute"):
            return None
        if dist(nearest) <= 2.9:
            return nearest
        return None

    def interact(self, place):
        if not place:
            return "Move closer to a marked station, cache or crew member."
        action = place.action
        if action == "deploy":
            result = self.run.deploy()
            if self.run.active:
                self.door(True)
                self.hunter = Stalker()
                self.combat.reset()
                self.target = scene.GATE
            return result
        if action == "practice":
            return self.combat.borrow()
        if action == "loot":
            result = self.run.loot(place.key)
            if place.key == "arrival" and self.target == scene.GATE:
                self.target = scene.STABLE
            return result
        if action == "extract":
            return self.run.extract(place.key == scene.BOOTH)
        if action == "deposit":
            return self.run.deposit()
        if action == "contribute":
            result = self.run.contribute()
            self.actors["LD_Signal"].set_actor_hidden_in_game(not self.run.lamp)
            return result
        return f"{place.prompt}: {place.detail}"

    def fade(self, start, end):
        camera = u.GameplayStatics.get_player_camera_manager(self.world, 0)
        camera.start_camera_fade(start, end, .48, u.LinearColor(0,0,0,1), False, end == 1)

    def terminal_mode(self, place):
        if place and place.key == scene.TRADER and self.run.active:
            return "trade"
        if place and place.action == "deposit" and not self.run.active:
            return "locker"
        return "pack"

    def panel_input(self, place, pressed):
        mode = self.terminal_mode(place)
        if self.terminal and self.terminal.mode != mode:
            self.terminal = None
            self.hud.show_terminal(None)
            self.notify("Station closed. Move closer and press I to reopen.")
            return True
        if "I" in pressed:
            self.terminal = None if self.terminal else Terminal(self.run, mode)
            self.hud.show_terminal(self.terminal)
            return True
        if self.terminal and pressed:
            result = self.terminal.handle(pressed)
            if result:
                self.notify(result)
            self.hud.show_terminal(self.terminal)
        return self.terminal is not None

    def return_home(self):
        self.move.stop_movement_immediately()
        self.pawn.set_actor_location(u.Vector(-800,-7230,scene.EYE*100),False,True)
        self.pc.set_control_rotation(u.Rotator(yaw=-90))
        self.door(False)
        self.fade(1,0)
        self.return_at = 0

    def threat(self, dt, x, y):
        fx,fy = scene.ZONES[scene.FLICKER]
        if abs(x-fx) > 60 or abs(y-fy) > 60:
            return
        stalker = self.hunter
        if stalker.tick(dt,x-fx,y-fy,self.run.sanity):
            self.notify(self.run.die())
            return
        self.light.set_intensity(120 if stalker.flicker else 5800)
        self.actors["LD_FlickerModel"].set_actor_location(
            u.Vector((fx+stalker.x)*100,(fy+stalker.y)*100,0),False,True)
        for obj,(dx,dy,z,*_) in zip(self.parts, PARTS):
            obj.set_actor_location(u.Vector((fx+stalker.x+dx)*100,(fy+stalker.y+dy)*100,z*100),False,True)

    def show(self, x, y, place):
        if self.run.active:
            title = f"01   SERVICE HALLS    /    SANITY {self.run.sanity:.1f}    [Q] Water"
            route = self.guide.hint(x,y,self.pc.get_control_rotation().yaw,self.target)
            guide = f"{scene.LABELS[self.target]}    /    {route}    [N] Cycle    [T] Range    [R] Stable"
            if self.target == "range":
                if self.combat.loan:
                    guide = "Training   /   Three lanes by the lockers   /   Leave to return loan   /   [R] Stable"
                elif route == "On site":
                    guide = "Training   /   Borrow at blue counter [E]   /   [L] Load   /   Left click to fire"
            if self.target in (scene.BOOTH, scene.STABLE) and route == "On site":
                guide = "Find the lit return arch [E] in the northeast corner."
            alert = self.hunter.warning
        else:
            title = "LIMINAL   /   M.E.G.   /   FIELD STATION     01"
            guide = "Storage in side room   /   Signal Lamp board by gate   /   Deploy under amber lights"
            alert = ""
        self.hud.set(self.hud.header, title + "    [I] Pack")
        self.hud.set(self.hud.inventory, self.run.status)
        self.hud.set(self.hud.guide, guide)
        prompt = "[E] " + place.prompt if place else ""
        mode = self.terminal_mode(place)
        if mode == "trade":
            prompt = "[E] Talk    /    [I] Trade"
        elif mode == "locker":
            prompt = "[E] Deposit all    /    [I] Locker"
        self.hud.set(self.hud.prompt, "" if self.terminal else prompt)
        self.hud.set(self.hud.info, self.message if self.time < self.until else "")
        self.hud.set(self.hud.alert, alert)

    def tick(self, dt):
        self.time += dt
        held = {name for name,k in KEYS.items() if self.pc.is_input_key_down(k)}
        # Merge short clicks into the held state before detecting the rising edge.
        if self.pc.was_input_key_just_pressed(KEYS["LeftMouseButton"]):
            held.add("LeftMouseButton")
        pressed = held - self.held
        self.held = held
        if self.return_at:
            if self.time >= self.return_at:
                self.return_home()
            return
        pos = self.pawn.get_actor_location()
        x, y = pos.x/100, pos.y/100
        place = self.nearby(x,y)
        active = self.run.active
        panel = self.panel_input(place, pressed)
        if not panel and "E" in pressed:
            self.notify(self.interact(place))
        if self.run.active:
            if self.open and y > scene.DOOR_Y + 1.2:
                self.door(False)
            if not panel and "Q" in pressed:
                self.notify(self.run.drink())
            if not panel and "N" in pressed:
                self.target = self.guide.next_target(self.target)
            if not panel and "R" in pressed:
                self.target = scene.STABLE
            if not panel and "T" in pressed:
                self.target = "range"
            result = self.run.tick(dt)
            if result:
                self.notify(result)
        self.combat.tick(dt,x,y,pressed,panel)
        if self.run.active:
            self.threat(dt,x,y)
        if active and not self.run.active:
            self.combat.display(False)
            self.terminal = None
            self.hud.show_terminal(None)
            self.fade(0,1)
            self.return_at = self.time + .52
        if self.time >= self.refresh or pressed:
            self.show(x,y,place)
            self.refresh = self.time + .1


def tick(_slate_delta):
    global session, failure
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    world = editor.get_game_world()
    if not world or "LD_ServiceHalls_Expedition" not in world.get_name():
        session, failure = None, ""
        return
    if failure or u.GameplayStatics.is_game_paused(world):
        return
    try:
        pc = u.GameplayStatics.get_player_controller(world,0)
        if not pc or not pc.get_controlled_pawn():
            return
        if session is None or session.world != world:
            session = Session(world,pc,pc.get_controlled_pawn())
        session.tick(u.GameplayStatics.get_world_delta_seconds(world))
    except Exception:
        failure = traceback.format_exc()
        u.log_error(failure)
        u.SystemLibrary.print_string(world,"Field station unavailable. Check Output Log > LogPython.",
                                     True,False,u.LinearColor(1,.1,.1,1),60)


def register():
    global _handle
    if _handle is None:
        _handle = u.register_slate_post_tick_callback(tick)

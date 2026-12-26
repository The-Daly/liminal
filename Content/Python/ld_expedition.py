"""Single-player PIE adapter for the self-contained Service Halls map."""
import math
import traceback
from pathlib import Path

import unreal as u

import expedition_scene as scene
import threshold
from threshold_fluorescence import pool_light
import threshold_stack as stack
from expedition_guide import Guide
from expedition_panel import Terminal
from pack_layout import PackLayout
from expedition_run import ExpeditionRun
from expedition_threat import PARTS, Stalker
from field_sites import DENS, ration_sites
from ld_field import Field
from ld_expedition_hud import FieldHUD
from ld_expedition_combat import Combat
from ld_operator_view import OperatorView
from ld_home import HomeView
from ld_party import FieldParty
from room_panel import RoomPanel


def key(name):
    result = u.Key()
    result.set_editor_property("key_name", name)
    return result


KEYS = {name: key(name) for name in (
    "E", "Q", "N", "R", "I", "J", "K", "F", "Left", "Right", "T", "L", "C", "P",
    "LeftMouseButton", "RightMouseButton", "V", "O", "G", "H", "B", "Up", "Down")}
DEFAULT_SAVE = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "ServiceHalls/meg.json"
save_path = DEFAULT_SAVE
session = None
failure = ""
_handle = None


class Session:
    def __init__(self, world, pc, pawn):
        self.world, self.pc, self.pawn = world, pc, pawn
        self.run = ExpeditionRun(save_path)
        self.guide = Guide({kind: den.cell for kind, den in DENS.items()})
        self.target = scene.GATE
        self.places = (*scene.stations(), *ration_sites())
        self.held = set()
        self.terminal = None
        self.pack_layout = PackLayout()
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
        self.operator = OperatorView(self)
        self.guided = False
        self.layer = 0
        self.pool_cell = None
        self.ramp = None
        self.offices = {i:tuple(stack.fixtures(i)) for i in (1,2,3)}
        self.field = Field(self)
        self.transit = None
        self.home = HomeView(self)
        self.party = FieldParty(self)
        self.noise_until = 0.
        self.notify("WASD   Move       R   Find field station       O   Operator       I   Pack")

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
                self.field.reset()
                self.party.start()
                self.target = scene.GATE
            return result
        if action == "practice":
            return self.combat.borrow()
        if action in ("loot", "resupply"):
            result = self.field.search(place)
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
        room = self.terminal and self.terminal.mode == "room"
        if room or "C" in pressed:
            p = self.pawn.get_actor_location()
            inside = self.home.inside(p.x/100,p.y/100)
            if room and ("C" in pressed or not inside):
                self.terminal = None
            elif inside and not self.terminal:
                self.notify(self.run.bank())
                self.terminal = RoomPanel(self.run)
            elif room:
                if not pressed:
                    return True
                if result := self.terminal.handle(pressed):
                    self.notify(result)
                    self.home.refresh()
            else:
                self.notify("Visit quarters C through the west door by storage.")
                return True
            self.hud.show_terminal(self.terminal)
            return True
        if "P" in pressed and not self.terminal:
            self.notify(self.home.spray())
            return True
        mode = self.terminal_mode(place)
        if self.terminal and self.terminal.mode != mode:
            self.terminal = None
            self.hud.show_terminal(None)
            self.notify("Station closed. Move closer and press I to reopen.")
            return True
        if "I" in pressed:
            self.terminal = None if self.terminal else Terminal(self.run, mode, self.pack_layout)
            self.hud.show_terminal(self.terminal)
            return True
        if self.terminal and pressed:
            if "LeftMouseButton" in pressed and self.terminal.layout:
                index = self.hud.pack_hit()
                if index is not None:
                    self.terminal.layout.select(index)
                    pressed = pressed | {"E"}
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
            self.hunter.warning = ""
            return
        stalker = self.hunter
        if stalker.tick(dt,x-fx,y-fy,self.run.sanity):
            bearing = math.degrees(math.atan2(fy+stalker.y-y,fx+stalker.x-x))
            self.notify(self.run.strike(bearing-self.pc.get_control_rotation().yaw))
            stalker.rearm()
            return
        self.light.set_intensity(120 if stalker.flicker else 5800)
        self.actors["LD_FlickerModel"].set_actor_location(
            u.Vector((fx+stalker.x)*100,(fy+stalker.y)*100,0),False,True)
        for obj,(dx,dy,z,*_) in zip(self.parts, PARTS):
            obj.set_actor_location(u.Vector((fx+stalker.x+dx)*100,(fy+stalker.y+dy)*100,z*100),False,True)

    def show(self, x, y, place):
        if not self.run.active and y < threshold.EDGE:
            for index in (self.hud.header,self.hud.inventory,self.hud.guide,self.hud.health,
                          self.hud.alert,self.hud.prompt):
                self.hud.set(index,"")
            heading = threshold.heading(x,y,self.pc.get_control_rotation().yaw)
            self.hud.set(self.hud.info, ("00    /    THRESHOLD       Field station: "+heading+"     [R] Hide")
                         if self.guided else self.message if self.time<self.until else "")
            return
        if self.run.active:
            lamp = "ON" if self.field.light_on else "OFF"
            title = f"01 / SANITY {self.run.sanity:.1f}  [Q] Water  [G] Light {lamp}  [H] Scan  [B] Cases"
            route = self.guide.hint(x,y,self.pc.get_control_rotation().yaw,self.target)
            label = scene.LABELS.get(self.target, "TRACE / " + self.target.upper())
            guide = f"{label}    /    {route}    [N] Cycle    [T] Range    [R] Stable"
            if self.combat.loan:
                guide = f"Armor dummy   /   {self.combat.dummy.label}   /   [V] Reset + cycle kit"
            elif self.target == "range":
                if route == "On site":
                    guide = "Training   /   Borrow at blue counter [E]   /   [L] Load   /   Left click to fire"
            if self.target in (scene.BOOTH, scene.STABLE) and route == "On site":
                guide = "Find the lit return arch [E] in the northeast corner."
            alert = self.party.warning or self.field.warning or self.hunter.warning
        else:
            title = "M.E.G.   /   FIELD STATION     01    [O] Operator"
            guide = "Quarters C west of storage   /   Signal Lamp board by gate   /   Deploy under amber lights"
            alert = ""
        self.hud.set(self.hud.header, title + "    [I] Pack")
        self.hud.set(self.hud.inventory, self.run.status)
        self.hud.set(self.hud.guide, guide)
        self.hud.set(self.hud.health, self.run.injuries.summary(self.run.vest) if self.run.active else "")
        prompt = "[E] " + place.prompt if place else ""
        if place and ((place.action == "loot" and self.run.searched(place.key))
                      or (place.action == "resupply" and self.run.resupplied(place.key))):
            prompt = "Already searched"
        mode = self.terminal_mode(place)
        if mode == "trade":
            prompt = "[E] Talk    /    [I] Trade"
        elif mode == "locker":
            prompt = "[E] Deposit all    /    [I] Locker"
        if self.home.inside(x,y):
            prompt = "[C] Quarters   /   Bank finds, craft and decorate"
        elif self.party.nearby(x,y) is not None:
            prompt = "[E] Search fallen surveyor"
        if place and place.action == "deploy" and not self.run.pouch.get("paint") and self.run.home.stock["paint"]:
            prompt = "[E] Deploy with 1 paint at risk"
        if not self.terminal and not self.run.active and self.run.home.stock["paint"]:
            self.hud.set(self.hud.health,"[P] Tag wall   /   Uses carried paint before room stock")
        elif self.run.active and self.run.pouch.get("paint"):
            self.hud.set(self.hud.inventory,self.run.status+"   [P] Paint "+str(self.run.pouch["paint"]))
        self.hud.set(self.hud.prompt, "" if self.terminal else prompt)
        self.hud.set(self.hud.info, self.message if self.time < self.until else "")
        self.hud.set(self.hud.alert, alert)

    @property
    def below(self):
        return self.layer>0

    def level(self, layer):
        self.layer = layer
        for i in range(3):
            suffix = str(i) if i else ""
            self.actors["LD_Void"+suffix].set_actor_hidden_in_game(layer>i)
            for j in range(len(threshold.SHAFTS)):
                name = f"LD_Ladder{i+1}_{j}" if i else f"LD_Ladder_{j}"
                self.actors[name].set_actor_hidden_in_game(layer!=i+1)
        self.refresh = self.until = 0
        self.hud.set(self.hud.header,"")
        self.hud.set(self.hud.info,"")

    def lighting(self,x,y):
        # A sliding pool of nine lights keeps the annex cost independent of size.
        cell = (round(x/9),round(y/9),self.layer) if (self.below or y<-223 or x>55) else None
        if cell==self.pool_cell:
            return
        self.pool_cell = cell
        for i in range(9):
            lamp = self.actors[f"LD_OfficePool_{i}"]
            comp = lamp.get_component_by_class(u.PointLightComponent)
            power = 0.
            if cell:
                a,b,layer = cell
                lx, ly = (a+i%3-1)*9, (b+i//3-1)*9
                px,py,pz,power,rgb = pool_light(lx,ly,layer)
                lamp.set_actor_location(u.Vector(px*100,py*100,pz*100),False,True)
                comp.set_light_color(u.LinearColor(*rgb,1.))
            comp.set_intensity(power)

    def place_depth(self,x,y,depth):
        pos = u.Vector(x*100,y*100,(scene.EYE-depth*threshold.DEPTH)*100)
        self.move.set_plane_constraint_origin(pos)
        self.pawn.set_actor_location(pos,False,True)

    def lower_office(self,x,y,pressed,dt):
        self.combat.sound.tick(x,y,self.hunter)
        result = self.run.office_tick(dt,self.layer)
        if result:
            self.notify(result)
            if result.startswith("You died"):
                self.terminal = None
                self.hud.show_terminal(None)
                self.level(0)
                self.move.stop_movement_immediately()
                self.place_depth(*threshold.START,0)
                self.notify(result)
                return
        if self.panel_input(None, pressed):
            return
        if "Q" in pressed:
            self.notify(self.run.office_drink())
        action,key,a,b = min(self.offices[self.layer],key=lambda p: math.dist(p[2:],(x,y)))
        hint = "Find amber stripes to climb"
        if math.dist((a,b),(x,y))<2.1:
            hint = "[E] Search case" if action=="case" else "[E] Deploy to 01 / Service Halls"
            if action == "case" and self.run.office_searched(key):
                hint = "Already searched"
            if "E" in pressed:
                if action=="case":
                    self.notify(self.run.search_office(self.layer,key))
                    self.field.office(key)
                else:
                    msg = self.interact(self.nearby(0,scene.DOOR_Y-1.6))
                    if self.run.active:
                        self.level(0)
                        self.move.stop_movement_immediately()
                        self.place_depth(0,scene.DOOR_Y+2,0)
                        self.pc.set_control_rotation(u.Rotator(yaw=90))
                    self.notify(msg)
                    return
        if self.time>=self.refresh:
            self.hud.set(self.hud.header,f"00    /    LAYER {self.layer+1}     SANITY {self.run.sanity:.1f}    [Q] Water")
            self.hud.set(self.hud.info,self.message if self.time<self.until else hint)
            self.refresh = self.time+.1

    def vertical_travel(self,x,y,pressed,dt):
        if not self.transit:
            self.lighting(x,y)
            ramp = stack.ramp_at(x,y,self.layer)
            if ramp is not None:
                if self.terminal:
                    self.terminal = None
                    self.hud.show_terminal(None)
                self.ramp = ramp
                self.place_depth(x,y,ramp)
                self.hud.set(self.hud.info,"")
                return True
            if self.ramp is not None:
                self.level(round(self.ramp))
                self.place_depth(x,y,self.layer)
                self.ramp = None
            climb = False
            if self.below:
                a,b = min(threshold.ladders(self.layer),key=lambda p:math.dist(p,(x,y)))
                climb = a-1.1<x<a+1.35 and abs(y-b)<1.12
                if climb and ("E" not in pressed or self.terminal):
                    self.lower_office(x,y,pressed,dt)
                    if self.below:
                        self.hud.set(self.hud.info,"[E] Climb to the carpet")
                    return True
            if not climb:
                target = None
                if self.layer<3:
                    offset = threshold.OFFSETS[self.layer]
                    target = threshold.fall_target(x-offset,y)
                if not target:
                    if self.below:
                        self.lower_office(x,y,pressed,dt)
                        return True
                    return False
                a,b = target[0]+offset,target[1]
            self.terminal = None
            self.hud.show_terminal(None)
            self.move.stop_movement_immediately()
            self.pc.set_ignore_move_input(True)
            self.transit = (self.time,x,y,a,b,climb,self.layer-int(climb))
            self.hud.set(self.hud.info,"")

        start,x0,y0,a,b,climb,upper = self.transit
        elapsed = self.time-start
        if climb:
            align = min(1.,elapsed/.42)
            step = min(1.,max(0.,(elapsed-2.22)/.55))
            x = x0+(a-.65-x0)*align-1.55*step
            y = y0+(b-y0)*align
            depth = 1.-min(1.,max(0.,(elapsed-.42)/1.8))
            done = step>=1.
        else:
            depth = min(1.,elapsed/1.01)**2
            drift = min(1.,elapsed/.28)
            x,y = x0+(a-x0)*drift,y0+(b-y0)*drift
            done = depth>=1.
        camera = u.GameplayStatics.get_player_camera_manager(self.world,0)
        blackout = max(0.,min(1.,(depth-.18)/.16,(.88-depth)/.27))
        camera.set_manual_camera_fade(blackout,u.LinearColor(0,0,0,1),False)
        if self.layer!=upper+int(depth>.46):
            self.level(upper+int(depth>.46))
            self.lighting(x,y)
        self.place_depth(x,y,upper+depth)
        if done:
            camera.stop_camera_fade()
            self.pc.set_ignore_move_input(False)
            self.transit = None
            self.combat.sound.play("step",.46,.78)
        return True

    def tick(self, dt):
        self.time += dt
        self.home.tick()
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
        weight = threshold.pit_exposure(pos.x/100,pos.y/100,self.layer)
        if weight!=getattr(self,"pit_weight",0.):
            self.actors["LD_PitGrade"].set_editor_property("blend_weight",weight)
            self.pit_weight = weight
        if not self.operator.active and not self.run.active:
            if pos.y < threshold.EDGE*100 and self.vertical_travel(pos.x/100,pos.y/100,pressed,dt):
                return
        closing = self.operator.active
        if self.operator.handle(self,pressed,held,dt):
            self.home.tick()
            return
        if closing:
            pressed = set()
        pos = self.pawn.get_actor_location()
        x, y = pos.x/100, pos.y/100
        place = self.nearby(x,y)
        if not self.run.active and y < threshold.EDGE and "R" in pressed:
            self.guided = not self.guided
        active = self.run.active
        panel = self.panel_input(place, pressed)
        if not panel and "E" in pressed:
            fallen = self.party.nearby(x,y)
            self.notify(self.party.search(fallen) if fallen is not None else self.interact(place))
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
            if not panel and pressed.intersection(("H", "B")):
                targets = tuple(DENS if "H" in pressed else scene.WINGS)
                index = targets.index(self.target) + 1 if self.target in targets else 0
                self.target = targets[index % len(targets)]
            result = self.run.tick(dt)
            if result:
                self.notify(result)
        self.combat.tick(dt,x,y,pressed,panel)
        if self.run.active:
            self.threat(dt,x,y)
        if self.run.active:
            self.field.tick(dt, x, y, () if panel else pressed)
        if self.run.active:
            self.party.tick(dt,x,y,self.time < self.noise_until or self.pawn.get_velocity().length() > 90)
        if active and not self.run.active:
            self.party.stop()
            self.field.reset()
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

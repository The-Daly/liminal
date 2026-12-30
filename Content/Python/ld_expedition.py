"""Single-player PIE adapter for the self-contained Service Halls map."""
import math
import traceback
from pathlib import Path

import unreal as u

import expedition_scene as scene
import meg_plan as hq
import expedition_range as training
import threshold
import threshold_atrium as atrium
from threshold_fluorescence import gallery_exposure
from ld_inspect import Inspection
from ld_armory import RangeDisplay, Workbench
from ld_convergence import AnchorView
from input_bindings import InputBindings, MENU_KEYS, menu_pressed
from ld_field_menu import FieldMenu
from ld_kit_portrait import KitPortrait
from ld_accessibility import Preferences
from ld_settings import Settings
from ld_body import FirstPersonBody
from ld_troffers import Troffers
from threshold_travel import Travel, ladder_target, WALK, SPRINT, JUMP_HEIGHT, JUMP_TIME, jump_height
import threshold_stack as stack
from ld_office_traces import OfficeTraces
from ld_ground_loot import GroundLoot
from ld_focus import Sight
from ld_lean import ShoulderLean
from office_traces import TRACES
from ingress_sites import FINDS
from expedition_guide import Guide
from expedition_panel import Terminal
from pack_layout import LONG_GUNS, PackLayout, QUICK_KEYS
from pack_pointer import PackPointer
from expedition_run import ExpeditionRun, OFFICE_CASES
from expedition_threat import PARTS, Stalker
from field_sites import DENS, ration_sites
from ld_field import Field
from ld_expedition_hud import FieldHUD
from ld_expedition_combat import Combat
from ld_operator_view import OperatorView
from ld_home import HomeView
from ld_hub import HubView
from faction_hub import PIVOT, STATION_START, at_desk, board, station_name, station_opacity
from ld_party import FieldParty
from room_panel import RoomPanel
from suite_ladder import Climb
from ld_ladder_hands import LadderHands
from ld_ladder_body import LadderBody
from ladder_motion import RUNG_PITCH, sample


def key(name):
    result = u.Key()
    result.set_editor_property("key_name", name)
    return result


WHEEL = key("MouseWheelAxis")
WHEEL_UP, WHEEL_DOWN = key("MouseScrollUp"), key("MouseScrollDown")
KEYS = {name: key(name) for name in (
    "E", "Q", "N", "R", "I", "J", "K", "F", "Left", "Right", "T", "L", "C", "P", "Z", "U",
    "LeftMouseButton", "RightMouseButton", "V", "O", "G", "H", "B", "Up", "Down",
    "LeftShift", "RightShift", "SpaceBar", "M", "X", "F9", "F10", "BackSpace", *QUICK_KEYS, *MENU_KEYS)}


def profile_path():
    """The prototype launcher selects a separate local character, never a faction swap."""
    args = u.SystemLibrary.get_command_line().lower().split()
    team = next((t for t in ("bntg", "clippers") if "-ldfaction=" + t in args), "meg")
    saved = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    if team == "meg" and "-ldquarterstour" in args:
        from quarters_tour import preview_profile
        return preview_profile(saved)
    return saved / "ServiceHalls" / (team + ".json")


DEFAULT_SAVE = profile_path()
save_path = DEFAULT_SAVE
session = None
failure = ""
# Arrow keys also steer the native spectator pawn, taking focus off the rack.
RACK_INPUT = {"F": "F", "V": "V", "Comma": "Left", "Period": "Right",
              "LeftBracket": "Up", "RightBracket": "Down"}
KEYS.update({name: key(name) for name in RACK_INPUT})
_handle = None


class Session:
    def __init__(self, world, pc, pawn):
        self.world, self.pc, self.pawn = world, pc, pawn
        self.run = ExpeditionRun(save_path)
        self.bindings = InputBindings(save_path.parent / "input_bindings.json", tuple(KEYS))
        self.physical_keys = {name: key(name) for name in self.bindings.keys}
        self.physical_keys.update(KEYS)
        caps = self.bindings.keycaps()
        self.pack_key = caps.get("Tab", caps["I"])
        self.jump_key = caps["SpaceBar"].replace("SpaceBar", "Space")
        if self.bindings.error:
            u.log_warning(self.bindings.error)
        self.guide = Guide({kind: den.cell for kind, den in DENS.items()})
        self.target = scene.GATE
        self.places = (*scene.stations(), *ration_sites())
        self.last_focus = None
        self.held = set()
        self.terminal = None
        self.pack_layout = PackLayout(self.run._inventory.carried.pack_rows, mounts=True)
        self.pack_layout.restore(self.run.pack_positions)
        self.portrait = KitPortrait()
        self.time = self.refresh = self.return_at = 0.0
        self.hunter = Stalker()
        self.actors = {str(tag): obj for obj in u.GameplayStatics.get_all_actors_of_class(world, u.Actor)
                       for tag in obj.tags if str(tag).startswith("LD_")}
        self.parts = [self.actors[f"LD_Stalker_{i}"] for i in range(len(PARTS))]
        self.light = self.actors["LD_Flicker"].get_component_by_class(u.PointLightComponent)
        self.actors["LD_Signal"].set_actor_hidden_in_game(not self.run.lamp)
        self.door(False)
        self.move = pawn.get_movement_component()
        self.sprinting = False
        self.speed_factor = 1.
        self.move.set_editor_property("max_speed", WALK)
        self.move.set_plane_constraint_normal(u.Vector(0,0,1))
        self.move.set_plane_constraint_origin(u.Vector(0,0,scene.EYE*100))
        self.move.set_plane_constraint_enabled(True)
        self.move.snap_updated_component_to_plane()
        args = u.SystemLibrary.get_command_line().lower().split()
        tour = "-ldquarterstour" in args and self.run.team == "meg" and save_path == DEFAULT_SAVE
        station_start = not self.run.active and ("-ldstationstart" in args or tour)
        self.hq_return = (station_start and self.run.team=="meg" and
                          ("-ldheadquarters" in args or tour))
        self.hq_sites = hq.stations(scene.Station) if self.run.team=="meg" else ()
        self.climbing = None
        self.hands = LadderHands(self)
        self.ladder_body = LadderBody(self)
        if station_start:
            x, y, yaw = (hq.X, 0., -90) if self.hq_return else STATION_START
            if tour:
                x, y, yaw = hq.X-3.1, 6.80, 55.
            self.move.stop_movement_immediately()
            self.place_depth(x, y, 0)
            pc.set_control_rotation(u.Rotator(yaw=yaw))
            u.log(f"LD: STATION START {self.run.team} {pawn.get_actor_location()} yaw={pc.get_control_rotation().yaw}")
        self.hud = FieldHUD(pc)
        self.hud.context.bindings = self.bindings.keycaps()
        self.anchor = AnchorView(self)
        self.combat = Combat(self)
        self.lean = ShoulderLean(self)
        self.operator = OperatorView(self)
        self.inspect = Inspection(self)
        self.bench = Workbench()
        self.range_display = RangeDisplay(self.actors)
        self.elevation = 0.
        self.takeoff = None
        self.guided = False
        self.layer = 0
        self.troffers = Troffers(self)
        self.ramp = None
        self.offices = {i: tuple(stack.fixtures(i)) for i in (1, 2, 3)}
        self.office_targets = {
            layer: tuple(site for site in sites if site[0] != "case" or (layer, site[1]) in OFFICE_CASES)
            for layer, sites in self.offices.items()
        }
        self.traces = OfficeTraces(self)
        self.ground = GroundLoot(self)
        self.field = Field(self)
        self.transit = None
        self.home = HomeView(self)
        self.hub = HubView(self)
        self.party = FieldParty(self)
        self.noise_until = 0.
        self.settings = Settings(self)
        self.preferences = Preferences(self)
        self.menu = FieldMenu(self)
        self.body = FirstPersonBody(self)
        if tour:
            home = self.run.home
            u.log(f"LD: HQ TOUR {save_path} loft={home.loft} storage={home.storage_tier} cooker={home.cooker_tier} decor={home.equipped}")
            self.notify("Quarters C    /    F  Use or mount    /    W  Up    S  Down    /    C  Customize")
        elif self.hq_return:
            self.notify("M.E.G. HQ    /    Left: storage    /    Right: briefing    /    Behind: quarters")
        elif station_start:
            start = pawn.get_actor_location()
            end = u.Vector(start.x, (threshold.EDGE - 3.) * 100, start.z)
            hit = u.SystemLibrary.sphere_trace_single_by_profile(
                world, start, end, 35., "Pawn", False, [pawn], u.DrawDebugTrace.NONE, True)
            if hit:
                u.log_warning(f"LD: Threshold aisle obstruction: {hit}")
            else:
                u.log("LD: Threshold aisle clear from spawn into Level 0")
            self.notify(f"Turn left for 00 / THRESHOLD    /    F  Interact    /    {self.pack_key}  Pack    /    {self.jump_key}  Jump")
        else:
            self.notify(f"Q/E  Lean   /   F  Interact   /   {self.pack_key}  Pack   /   {self.jump_key}  Jump   /   Shift  Sprint   /   R  Station")
        u.log("LD: EXPLORATION READY / Level 0")

    def door(self, opened):
        self.open = opened
        door = self.actors["LD_Bulkhead"]
        door.set_actor_enable_collision(not opened)
        door.set_actor_hidden_in_game(opened)

    def transfer(self, training_lane=False):
        """The bulkhead folds the empty approach, not the raid itself."""
        self.door(False)
        self.move.stop_movement_immediately()
        self.level(0)
        if training_lane:
            x, y = training.BENCH
            self.place_depth(x, y-1.45, 0)
            self.target = "range"
        else:
            self.place_depth(*scene.RECEIVING_ENTRY, 0)
        self.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-14 if training_lane else 0))
        self.fade(1., 0.)

    def notify(self, message):
        self.message, self.until = message, self.time + 6
        self.refresh = 0
        u.log("LD: " + message)

    def facing(self,dx,dy,low=False):
        rot = self.pc.get_control_rotation()
        yaw = math.radians(rot.yaw)
        along = math.cos(yaw)*dx+math.sin(yaw)*dy
        across = abs(math.sin(yaw)*dx-math.cos(yaw)*dy)
        return (along>=-.05 and across<.46+.16*along and
                (-89 if low else -64)<rot.pitch<(8 if low else 42))

    def nearby(self, x, y):
        candidates = []
        if self.hq_sites and not (self.run.active or self.below):
            if hq.private(x, y):
                candidates.extend(p for p in self.home.fixtures
                                  if math.hypot(x-p.x,y-p.y) <= 2.7)
            for site in self.hq_sites:
                if math.hypot(x-site.x, y-site.y) > 2.5:
                    continue
                if site.key in ("hq_up", "hq_down") and (
                        not self.run.home.loft or bool(self.elevation) != (site.key=="hq_down")):
                    continue
                candidates.append(site)
        if not self.run.active and at_desk(x, y):
            candidates.append(scene.Station("dispatch", "workbay", *PIVOT, self.hub.bay.name))
        for p in self.places:
            if abs(p.x-x) > 2.9 or abs(p.y-y) > 2.9:
                continue
            if self.run.active and p.action in ("deploy", "deposit", "contribute", "refill"):
                continue
            reach = 2. if p.action == "refill" else 2.9
            if math.hypot(p.x-x, p.y-y) <= reach and (p.action != "refill" or x > p.x):
                candidates.append(p)
        if candidates:
            return Sight(self).station(candidates, scene.cabinet)

    def cross(self, x, y, yaw, rise=0., pitch=0.):
        self.lean.reset()
        self.move.stop_movement_immediately()
        self.elevation = rise
        self.place_depth(x, y, -rise/threshold.DEPTH)
        self.pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=pitch))
        self.hud.context.show()
        self.anchor.open = False
        self.fade(1., 0.)
        self.refresh = self.until = 0.

    def mount(self, place, x, y):
        self.until = self.time
        self.hud.set(self.hud.info, "")
        self.stow_weapon()
        self.move.stop_movement_immediately()
        self.pc.set_ignore_move_input(True)
        self.pc.set_ignore_look_input(True)
        rot = self.pc.get_control_rotation()
        self.climbing = Climb(place.key, (x,y,self.elevation,rot.yaw,rot.pitch))
        self.anchor.hide()

    def ladder_drive(self):
        return int("W" in self.held) - int("S" in self.held)

    def ladder_pose(self, x, y, rise, yaw, rungs, descending=False):
        pose = sample(rungs, descending)
        self.ladder_body.show(pose, x, y, rise, yaw)
        self.hands.show(rungs, descending)
        forward, right, up = pose.head_xyz
        angle = math.radians(yaw)
        x += forward*math.cos(angle) - right*math.sin(angle)
        y += forward*math.sin(angle) + right*math.cos(angle)
        self.place_depth(x,y,-(rise+up)/threshold.DEPTH)

    def climb_hq(self, dt):
        trip = self.climbing
        trip.advance(dt, self.ladder_drive())
        x,y,rise,yaw,pitch = trip.pose()
        self.pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
        if trip.key == "hq_shaft":
            self.combat.camera.set_manual_camera_fade(
                max(0.,(trip.progress-.79)/.21),u.LinearColor(0,0,0,1),False)
        if not trip.complete:
            # The authored ladder origins are floor level and 4 m below the shaft.
            rungs = ((-4.-rise) if trip.key=="hq_shaft" else
                     -rise if trip.descending else rise) / RUNG_PITCH
            self.ladder_pose(x,y,rise,yaw,rungs,trip.descending)
            self.hud.context.show("F) Release","W up   /   S down",progress=trip.progress)
            return
        self.hands.hide()
        self.ladder_body.hide()
        self.place_depth(x,y,-rise/threshold.DEPTH)
        self.climbing = None
        self.pc.set_ignore_move_input(False)
        self.pc.set_ignore_look_input(False)
        self.combat.camera.stop_camera_fade()
        if trip.key == "hq_shaft" and not trip.cancel:
            self.cross(*threshold.START, 90)
        else:
            self.elevation = rise
            self.hud.context.show()
            self.refresh = 0.
        self.combat.sound.play("step",.46,.78)

    def interact(self, place):
        if not place:
            return "Move closer to a marked station, cache or crew member."
        action = place.action
        if action=="headquarters":
            self.hq_return = True
            self.cross(hq.X,0.,-90)
            return "M.E.G. / Field Station 01"
        if action == "deploy":
            result = self.run.deploy()
            if self.run.active:
                self.door(True)
                self.hunter = Stalker()
                self.combat.reset()
                self.field.reset()
                self.party.start()
                self.target = scene.GATE
                self.hq_return = place.key.startswith("hq_")
                if place.key in ("training", "hq_range"):
                    self.transfer(training_lane=True)
                    result = "Training range / deployed. Borrow a practice pistol at the counter."
                if any(self.run._inventory.carried.quantity(item) for item in LONG_GUNS):
                    result += f"  [1] Rifle   [2] Pipe   [3] Sawed-Off   [4] Pistol   /   [{self.pack_key}] Pack"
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
        if action == "refill":
            return self.run.refill("hub")
        if action == "deposit":
            return self.run.deposit()
        if action == "dispatch" or (action == "contribute" and self.run.team != "meg"):
            self.anchor.open = not self.anchor.open
            return self.run.convergence.order.title if self.anchor.open else "Dispatch closed."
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
        if place and not self.run.active and (place.action == "deposit" or
                (place.action == "suite" and place.use == "locker")):
            return "locker"
        return "pack"

    def close_terminal(self, *, save=True):
        self.bench.close(self)
        if self.terminal and self.terminal.layout:
            self.portrait.hide(self)
            if save and not self.run.save_pack_positions(self.pack_layout.snapshot()):
                self.notify("Layout not saved. Gear retained.")
        self.terminal = None
        self.hud.show_terminal(None)

    def panel_input(self, place, pressed):
        if self.bench.active:
            if pressed.intersection(("I", "Tab")):
                self.close_terminal()
            elif not self.bench.update(self, pressed):
                self.bench.close(self)
                self.portrait.show(self)
                self.hud.show_terminal(self.terminal)
            return True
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
                self.notify("Visit Quarters C in the south hallway." if hq.inside(p.x/100,p.y/100)
                            else "Visit quarters C through the west door by storage.")
                return True
            self.hud.show_terminal(self.terminal)
            return True
        if "P" in pressed and not self.terminal:
            self.notify(self.home.spray())
            return True
        # Tab addresses carried gear even when standing at the locker or trader.
        direct_pack = "Tab" in pressed or (self.terminal and self.terminal.layout)
        mode = "pack" if direct_pack else self.terminal_mode(place)
        if self.terminal and self.terminal.mode != mode:
            self.close_terminal()
            self.notify("Station closed. Move closer and press I to reopen.")
            return True
        if pressed.intersection(("I", "Tab")):
            if self.terminal:
                self.close_terminal()
                return True
            self.pack_layout = self.pack_layout.resized(self.run._inventory.carried.pack_rows)
            self.terminal = Terminal(self.run, mode, self.pack_layout, field_gun=self.combat.field,
                                     drop_stack=self.ground.drop)
            if self.terminal.layout:
                self.pointer = PackPointer()
                self.portrait.show(self)
            self.hud.show_terminal(self.terminal)
            return True
        if self.terminal and self.terminal.mode == "trade":
            wheel = self.pc.get_input_analog_key_state(WHEEL)
            if not wheel:
                wheel = int(self.pc.was_input_key_just_pressed(WHEEL_UP)) - int(self.pc.was_input_key_just_pressed(WHEEL_DOWN))
            delta = -max(1, round(wheel)) if wheel > 0 else max(1, round(-wheel)) if wheel else 0
            if (delta and self.terminal.scroll_stock(delta)) or self.hud.trade_scale != 1.4 * self.hud.pack_fit():
                self.hud.show_terminal(self.terminal)
            mouse = self.pc.get_mouse_position()
            self.hud.trade_hover(self.terminal, mouse)
            if "LeftMouseButton" in pressed:
                pressed = self.hud.trade_click(self.terminal, mouse)
                if "I" in pressed:
                    self.close_terminal()
                    return True
                if not pressed:
                    self.hud.show_terminal(self.terminal)
        if self.terminal and self.terminal.layout:
            if self.portrait.open:
                self.operator.follow_head()
            pressed, dirty = self.pointer.update(self.terminal, self.hud, pressed, self.held)
            if not pressed and (dirty or self.terminal.magazine() != self.hud.last_magazine
                                or self.hud.pack_fit() != self.hud._fit):
                self.hud.show_terminal(self.terminal)
        if self.terminal and pressed:
            was_equipped = self.combat.field.item_id
            was_loading = self.combat.field.reloading
            result = self.terminal.handle(pressed)
            if self.terminal.inspect_weapon:
                weapon = self.terminal.inspect_weapon
                self.terminal.inspect_weapon = None
                self.portrait.hide(self)
                self.hud.hide_pack()
                self.hud._pack_state = None
                self.until = self.time
                self.bench.open(self, weapon, self.terminal.inspect_copy)
                return True
            if self.combat.field.item_id != was_equipped:
                self.combat.loan = None
            if self.combat.field.reloading and not was_loading:
                self.combat.sound.play("reload")
                self.until = self.time
            elif result:
                self.notify(result)
            self.hud.show_terminal(self.terminal)
        return self.terminal is not None

    def return_home(self):
        if self.hq_return:
            self.cross(hq.X-6.9,-.3,180)
        else:
            self.cross(-8,-72.3,-90)
        self.door(False)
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
        if self.hud.pack_open:
            for index in (self.hud.header, self.hud.inventory, self.hud.guide, self.hud.health):
                self.hud.set(index, "")
            self.hud.context.show()
            self.hud.set(self.hud.info, self.message if self.time < self.until else "")
            return
        if not self.run.active and y < threshold.EDGE:
            for index in (self.hud.header,self.hud.inventory,self.hud.guide,self.hud.health,
                          self.hud.alert,self.hud.prompt):
                self.hud.set(index,"")
            heading = threshold.heading(x,y,self.pc.get_control_rotation().yaw)
            self.hud.context.show(*(self.anchor.focus or ()))
            self.hud.set(self.hud.info, ("00    /    THRESHOLD       Field station: "+heading+"     [R] Hide")
                         if self.guided else self.message if self.time<self.until else "")
            return
        if self.run.active:
            lamp = "ON" if self.field.light_on else "OFF"
            title = f"01 / SANITY {self.run.sanity:.1f}  [G] Light {lamp}  [H] Scan  [B] Cases"
            route = self.guide.hint(x,y,self.pc.get_control_rotation().yaw,self.target)
            label = scene.LABELS.get(self.target, "TRACE / " + self.target.upper())
            guide = f"{label}    /    {route}    [N] Cycle    [T] Range    [R] Stable"
            if self.combat.loan:
                guide = f"Practice lane   /   {self.combat.dummy.label}   /   [V] Cycle kit"
            elif self.target == "range":
                if route == "On site":
                    guide = "Training   /   Borrow at blue counter [F]   /   [L] Load   /   Left click to fire"
            if self.target in (scene.BOOTH, scene.STABLE) and route == "On site":
                guide = "Find the lit return arch [F] in the northeast corner."
            alert = self.party.warning or self.field.warning or self.hunter.warning
        else:
            title = station_name(self.run.team) + "    [O] Operator"
            guide = f"Quarters C west of storage   /   {board(self.run.team)} by gate   /   Range panel beside gate"
            if hq.inside(x,y):
                guide = "M.E.G. HQ    /    West: storage, armory, range    /    East: water, containment    /    South: quarters"
            alert = ""
        self.hud.set(self.hud.header, title + f"    [{self.pack_key}] Pack" + self.load_warning())
        self.hud.set(self.hud.inventory, self.run.status)
        self.hud.set(self.hud.guide, guide)
        health = self.run.injuries.summary(self.run.vest) if self.run.active else ""
        self.hud.set(self.hud.health, self.preferences.health(health))
        action = name = ""
        if place and place.action == "suite":
            verb = {"read":"Read", "valve":"Turn", "locker":"Open", "cook":"Cook",
                    "bedding":"Customize", "print":"Change"}.get(place.use, "Use")
            action,name = "F) "+verb,place.prompt
        elif place and place.action == "ladder":
            action,name = "F) Mount",place.prompt
        elif place and place.action == "headquarters":
            action,name = "F) Enter",place.prompt
        elif self.home.inside(x,y):
            action,name = "C) Customize","Personal quarters"
        elif self.party.nearby(x,y) is not None:
            action,name = "F) Search","Fallen surveyor"
        elif place:
            key = place.key
            kind = place.action
            if kind=="loot":
                action = "Searched" if self.run.searched(key) else "F) Open"
                name = "Service locker" if scene.cabinet(key) else "Shipping crate"
            elif kind=="resupply":
                action = "Searched" if self.run.resupplied(key) else "F) Take supplies"
                name = "Emergency ration case"
            elif kind=="talk":
                action,name = ("F) Talk    I) Trade" if key==scene.TRADER else "F) Talk"),place.prompt
            elif kind=="deploy":
                action = "F) Deploy"
                name = "Range / loan counter" if key in ("training","hq_range") else "Service Halls / Receiving"
                if not self.run.pouch.get("paint") and self.run.home.stock["paint"]:
                    name += "  /  1 paint at risk"
            elif kind=="refill":
                action,name = "F) Refill bottle","Almond Water dispenser"
            elif kind=="deposit":
                action,name = "F) Deposit    I) Open","Personal locker"
            elif kind=="extract":
                action,name = "F) Extract","Ticket booth  /  1 Movie Ticket" if key==scene.BOOTH else "Stable return"
            elif kind == "dispatch" or (kind == "contribute" and self.run.team != "meg"):
                action = "F) Close dispatch" if self.anchor.open else "F) Read dispatch"
                name = self.hub.bay.name
            elif kind=="contribute":
                action,name = "F) Contribute","Signal Lamp Project"
            elif kind=="practice":
                action,name = "F) Borrow pistol","Range counter"
        if not self.terminal and not self.run.active and self.run.home.stock["paint"]:
            self.hud.set(self.hud.health,"[P] Tag wall   /   Uses carried paint before room stock")
        elif self.run.active and self.run.pouch.get("paint"):
            self.hud.set(self.hud.inventory,self.run.status+"   [P] Paint "+str(self.run.pouch["paint"]))
        self.hud.context.show("" if self.terminal or self.inspect.active else action,name)
        self.hud.set(self.hud.info, self.message if self.time < self.until else "")
        self.hud.set(self.hud.alert, alert)

    @property
    def below(self):
        return self.layer>0

    def load_warning(self):
        if self.speed_factor >= 1:
            return ""
        return f"   HEAVY   -{(1-self.speed_factor)*100:.0f}% SPEED"

    def level(self, layer):
        self.lean.reset()
        self.layer = layer
        self.hud.context.show()
        for i in range(3):
            suffix = str(i) if i else ""
            self.actors["LD_Void"+suffix].set_actor_hidden_in_game(layer>i)
            for j,_ in enumerate(threshold.ladders(i+1)):
                name = f"LD_Ladder{i+1}_{j}" if i else f"LD_Ladder_{j}"
                self.actors[name].set_actor_hidden_in_game(layer!=i+1)
        self.refresh = self.until = 0
        # Lower layers draw their own HUD and never refresh the HQ directions.
        for index in (self.hud.header, self.hud.info, self.hud.guide, self.hud.inventory,
                      self.hud.health, self.hud.alert, self.hud.prompt):
            self.hud.set(index, "")

    def place_depth(self,x,y,depth):
        self.takeoff = None
        pos = u.Vector(x*100,y*100,(scene.EYE-depth*threshold.DEPTH)*100)
        self.move.set_plane_constraint_origin(pos)
        self.pawn.set_actor_location(pos,False,True)

    def jump(self, requested):
        """Sweep the real pawn vertically; native movement still handles the horizontal path."""
        if self.takeoff is None and not requested:
            return
        pos = self.pawn.get_actor_location()
        now = u.GameplayStatics.get_time_seconds(self.world)
        if self.takeoff is None:
            if (self.terminal or self.transit or self.return_at or self.operator.active
                    or self.inspect.active or self.ramp is not None or self.elevation
                    or stack.ramp_at(pos.x/100, pos.y/100, self.layer) is not None):
                return
            head = pos + u.Vector(0, 0, JUMP_HEIGHT*100)
            if u.SystemLibrary.sphere_trace_single_by_profile(
                    self.world, pos, head, 35., "Pawn", False, [self.pawn], u.DrawDebugTrace.NONE, True):
                return
            self.takeoff = now, pos.z
        start, floor_z = self.takeoff
        elapsed = now - start
        goal = u.Vector(pos.x, pos.y, floor_z + 100*jump_height(elapsed))
        self.pawn.set_actor_location(goal, True, True)
        self.move.set_plane_constraint_origin(self.pawn.get_actor_location())
        if elapsed >= JUMP_TIME:
            self.takeoff = None

    def stow_weapon(self):
        """Hide the field rig during transitions without changing ownership."""
        self.lean.reset()
        self.combat.display(False)
        self.field.update_torch(())

    def lower_office(self,x,y,pressed,dt, *, menu=False):
        result = self.run.office_tick(dt,self.layer)
        if result:
            self.notify(result)
            if result.startswith("You died"):
                self.cancel_menus()
                self.close_terminal(save=False)
                self.level(0)
                self.move.stop_movement_immediately()
                self.place_depth(*threshold.START,0)
                self.stow_weapon()
                self.notify(result)
                return
        panel = menu or self.panel_input(None, pressed)
        blocked = panel or bool(self.inspect.active)
        self.combat.tick(dt, x, y, pressed, blocked)
        self.field.update_torch(() if blocked else pressed)
        if panel:
            self.hud.context.show()
            if self.hud.pack_open:
                self.show(x, y, None)
            return
        action,key,a,b = min(self.office_targets[self.layer],key=lambda p: math.dist(p[2:],(x,y)))
        trace = TRACES.get(key)
        find = FINDS.get(key)
        loose = self.ground.focus(x, y)
        if loose:
            self.ground.interact(loose, pressed)
        elif (math.dist((a,b),(x,y)) < 2.1 and not self.inspect.active
                and (not find or (find.accessible(x, y) and self.traces.find_anchor(self, key) is not None))
                and (not trace or trace.accessible(y))
                and (Sight(self).prop(self.actors["LD_Supply_"+key]) if action == "case"
                     else self.facing(a-x, b-y))):
            if action=="case":
                verb, label = ("F) Search", trace.label) if trace else ("F) Open", "Survey supply case")
                if find:
                    verb, label = "F) Search", self.traces.labels[key]
                self.hud.context.show("" if self.run.office_searched(key) else verb, label)
            else:
                self.hud.context.show("F) Deploy","Service Halls")
            if "F" in pressed:
                if action=="case":
                    self.notify(self.run.search_office(self.layer,key))
                    self.field.office(key)
                else:
                    msg = self.interact(next(p for p in self.places if p.action=="deploy" and p.key=="gate"))
                    if self.run.active:
                        self.transfer()
                    self.notify(msg)
                    return
        else:
            self.hud.context.show()
        if self.time>=self.refresh:
            self.hud.set(self.hud.header,f"00    /    LAYER {self.layer+1}     SANITY {self.run.sanity:.1f}    [{self.pack_key}] Pack" + self.load_warning())
            self.hud.set(self.hud.info,self.message if self.time<self.until else "")
            self.refresh = self.time+.1

    def vertical_travel(self,x,y,pressed,dt):
        if not self.transit:
            rise = atrium.offset(x,y) if not self.below else 0.
            if rise != self.elevation:
                self.elevation = rise
                self.place_depth(x,y,-rise/threshold.DEPTH)
            ramp = stack.ramp_at(x,y,self.layer)
            if ramp is not None:
                self.stow_weapon()
                if self.terminal:
                    self.close_terminal()
                self.hud.context.show()
                self.ramp = ramp
                self.place_depth(x,y,ramp)
                self.hud.set(self.hud.info,"")
                return True
            if self.ramp is not None:
                self.level(round(self.ramp))
                self.place_depth(x,y,self.layer)
                self.ramp = None
            rot = self.pc.get_control_rotation()
            ladder = ladder_target(self.layer,x,y,rot.yaw,rot.pitch) if (
                self.below and self.takeoff is None and not self.terminal and not self.inspect.active
                and not pressed.intersection(("I", "Tab"))) else None
            if ladder:
                a,b = ladder
                if "F" not in pressed:
                    self.lower_office(x,y,pressed,dt)
                    if self.below:
                        self.hud.context.show("F) Mount","Service ladder")
                    return True
            else:
                target = None
                if self.layer<3 and self.takeoff is None:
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
            self.pc.set_ignore_look_input(True)
            self.lean.reset()
            self.transit = Travel(x,y,a,b,self.layer,rot.yaw,rot.pitch,bool(ladder))
            self.hud.set(self.hud.info,"")
            self.hud.set(self.hud.header,"")

        travel = self.transit
        self.stow_weapon()
        x,y,depth,pitch,blackout,done = travel.advance(dt,self.ladder_drive())
        self.pc.set_control_rotation(u.Rotator(yaw=travel.yaw,pitch=pitch))
        camera = self.combat.camera
        camera.set_manual_camera_fade(blackout,u.LinearColor(0,0,0,1),False)
        if self.layer!=travel.visible:
            self.level(travel.visible)
        if travel.climb and not done:
            self.ladder_pose(x,y,-depth*threshold.DEPTH,travel.yaw,
                             (travel.start-depth)*threshold.DEPTH/RUNG_PITCH)
            self.hud.context.show("F) Release","W up   /   S down", progress=travel.progress)
        else:
            self.place_depth(x,y,depth)
            self.hud.context.show()
        if done:
            self.ladder_body.hide()
            self.hands.hide()
            camera.stop_camera_fade()
            self.pc.set_ignore_move_input(False)
            self.pc.set_ignore_look_input(False)
            self.transit = None
            self.hud.context.show()
            self.refresh = 0.
            self.combat.sound.play("step",.46,.78)
        return True

    def cancel_menus(self):
        for panel in (self.preferences, self.settings):
            if panel.is_open:
                panel.tick(0., {"Q"}, set())
        if self.menu.page == "settings":
            # The settings panel, not its parent, held the input lock.
            self.menu.page = None
        self.menu.close()

    def modal_input(self, pressed, held, dt):
        if self.bench.active:
            return False
        if self.menu.page:
            return self.menu.tick(pressed, held, dt)
        if self.settings.is_open or self.preferences.is_open:
            panel = self.settings if self.settings.is_open else self.preferences
            if {"Escape","BackSpace"} & pressed:
                pressed = {"Q"}
            return panel.tick(dt, pressed, held)
        if self.menu.tick(pressed, held, dt):
            return True
        busy = self.terminal or self.operator.active or self.transit or self.return_at or self.inspect.active
        if not busy and self.ramp is None:
            return self.preferences.tick(dt, pressed, held) or self.settings.tick(dt, pressed, held)
        return False

    def tick(self, dt):
        self.time += dt
        self.ground.sync()
        self.range_display.sync(self)
        # The upper offices and three stacked annexes are Level 0. The station
        # and quarters north of this boundary remain safe, even with a loaded kit.
        y = self.pawn.get_actor_location().y / 100.
        self.run.in_office = not self.run.active and not self.return_at and (self.below or y < threshold.EDGE)
        # Lower layers and expeditions reuse the header for sanity and health.
        self.hud.fade_station(1. if self.run.active or self.below else station_opacity(y, threshold.EDGE))
        self.troffers.tick()
        self.home.tick()
        if not (self.climbing or (self.transit and self.transit.climb)):
            self.body.tick(self, dt)
        raw = {name for name,k in self.physical_keys.items() if self.pc.is_input_key_down(k)}
        # Merge short clicks into the held state before detecting the rising edge.
        for name, button in self.physical_keys.items():
            if (name.endswith("MouseButton") or name in ("Escape", "BackSpace", "E", "F", "Tab", "SpaceBar")) and self.pc.was_input_key_just_pressed(button):
                raw.add(name)
        held, pressed = self.bindings.update(raw, dt)
        if self.terminal and self.terminal.mode == "trade" and not self.menu.page:
            pressed = self.bindings.physical_presses.intersection(KEYS)
        release = "Escape" in pressed or ("F" in pressed and "F" not in self.held)
        self.held = held
        # Mounted movement owns both input axes until we reach a safe landing.
        if self.climbing:
            self.climbing.cancel |= release
            self.climb_hq(dt)
            return
        if self.transit and self.transit.climb:
            self.transit.cancel |= release
            pos = self.pawn.get_actor_location()
            self.vertical_travel(pos.x/100, pos.y/100, pressed, dt)
            return
        if self.menu.page or self.preferences.is_open or self.settings.is_open:
            pressed = menu_pressed(pressed)
        modal = self.modal_input(pressed, held, dt)
        self.jump(not modal and "SpaceBar" in pressed and not pressed.intersection(("I", "Tab", "O", "C", "F")))
        if modal:
            self.climbing = None
            self.hud.context.show()
            self.anchor.hide()
            self.refresh = 0
            # Menus consume controls, not simulation. A raid never becomes a safe zone.
            pressed, held = set(), set()
            self.held = held
            if not self.run.active:
                self.stow_weapon()
                if self.below:
                    p = self.pawn.get_actor_location()
                    self.lower_office(p.x/100, p.y/100, pressed, dt, menu=True)
                return
        self.hud.highlight = self.preferences.highlight
        sprint = bool(held.intersection(("LeftShift","RightShift")) and
                      not (self.terminal or self.operator.active or self.transit or self.return_at))
        factor = self.run.speed_factor
        if sprint != self.sprinting or factor != self.speed_factor:
            self.sprinting = sprint
            self.speed_factor = factor
            self.move.set_editor_property("max_speed", factor * (SPRINT if sprint else WALK))
        if self.return_at:
            self.lean.reset()
            if self.time >= self.return_at:
                self.return_home()
            return
        pos = self.pawn.get_actor_location()
        self.inspect.tick(self,pressed,held,pos.x/100,pos.y/100,dt)
        weight = max(threshold.pit_exposure(pos.x/100, pos.y/100, self.layer),
                     gallery_exposure(pos.x/100, pos.y/100, self.layer))
        if weight!=getattr(self,"pit_weight",0.):
            self.actors["LD_PitGrade"].set_editor_property("blend_weight",weight)
            self.pit_weight = weight
        if not self.operator.active and not self.run.active:
            if pos.y < threshold.EDGE*100 and self.vertical_travel(pos.x/100,pos.y/100,pressed,dt):
                self.anchor.hide()
                return
        closing = self.operator.active
        if self.operator.handle(self,pressed,held,dt):
            self.climbing = None
            self.stow_weapon()
            self.anchor.hide()
            self.hud.context.show()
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
        panel = modal or self.panel_input(place, pressed)
        if not panel and hq.inside(x,y) and x < hq.X-13.45 and 1.85 < y < 4.1:
            self.cross(0.,threshold.EDGE-1.65,-90)
            return
        loose = None if panel else self.ground.focus(x, y)
        exhibit = None if panel or loose or self.inspect.active else self.range_display.focus(self)
        rack_key = next((k for k in RACK_INPUT if k in pressed), None) if exhibit else None
        if rack_key:
            self.range_display.advance(self, RACK_INPUT[rack_key])
            exhibit = self.range_display.focus(self)
            pressed = pressed - {rack_key}
        if (place and place.action=="ladder" and "F" in pressed and
                not (panel or loose or self.inspect.active) and self.takeoff is None):
            self.mount(place, x, y)
            return
        if loose:
            self.ground.interact(loose, pressed)
            pressed = pressed - {"F"}
        if (not panel and not self.inspect.active and place and place.action=="suite"
                and "F" in pressed):
            self.home.use(place)
            self.hud.context.show()
            self.refresh = 0.
            return
        self.anchor.tick(self, x, y, pressed)
        if not panel and not loose and "F" in pressed:
            fallen = self.party.nearby(x,y)
            self.notify(self.party.search(fallen) if fallen is not None else self.interact(place))
        if self.run.active:
            if self.open and y > scene.DOOR_Y + 1.2:
                # Only a real crossing takes the shortcut. Moving straight
                # to another site (e.g. a saved spawn) must not redirect it.
                if y < scene.DOOR_Y + 5. and abs(x) < 2:
                    self.transfer()
                    x,y = scene.RECEIVING_ENTRY
                else:
                    self.door(False)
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
        blocked = panel or bool(self.inspect.active)
        self.combat.tick(dt,x,y,pressed,blocked)
        if not self.run.active:
            self.field.update_torch(() if blocked else pressed)
        if self.run.active:
            self.threat(dt,x,y)
        if self.run.active:
            self.field.tick(dt, x, y, () if panel else pressed)
        if self.run.active:
            self.party.tick(dt,x,y,self.time < self.noise_until or self.pawn.get_velocity().length() > 90)
        if active and not self.run.active:
            if self.takeoff is not None:
                self.place_depth(x, y, 0)
            self.lean.reset()
            self.cancel_menus()
            self.party.stop()
            self.field.reset()
            self.combat.display(False)
            self.close_terminal(save=False)
            self.fade(0,1)
            self.return_at = self.time + .52
        # Clear stale prompts immediately on aim changes, without updating
        # the rest of the HUD at render frequency when the view is steady.
        focus = (place, loose, blocked, exhibit)
        if not modal and (focus != self.last_focus or self.time >= self.refresh or pressed):
            self.last_focus = focus
            self.show(x,y,place)
            if loose and loose.id in self.ground.actors:
                self.ground.interact(loose, set())
            elif exhibit:
                self.range_display.show_prompt(self, exhibit)
            self.refresh = self.time + .1


def tick(_slate_delta):
    global session, failure
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    world = editor.get_game_world()
    if not world or "LD_ServiceHalls_Expedition" not in world.get_name():
        if session is not None:
            previous, session = session, None
            previous.settings.close(world_gone=True)
            previous.preferences.close(world_gone=True)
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

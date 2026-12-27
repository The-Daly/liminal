"""PIE presentation of banked room upgrades, fitting-bay clothes and temporary tags."""
from math import atan2, degrees

import unreal as u

from room_catalog import CATALOG
import meg_plan
import suite_fixtures as suite
from room_panel import TABS, RoomPanel


# The fitting bay needs skeletal-compatible cloth, not the static station paints.
WEAVE = {
    "red": "bntg_trim", "teal": "clippers_trim", "ochre": "meg_trim", "blue": "bntg",
    "white": "khaki", "olive": "meg", "rust": "clippers", "mint": "neutral_trim",
}
LIGHT = {
    "red": (1,.18,.12), "teal": (.16,.88,1), "ochre": (1,.55,.13),
    "blue": (.24,.46,1), "white": (1,.91,.76), "olive": (.66,.84,.25),
    "rust": (1,.33,.11), "mint": (.24,1,.63),
}
DECOR = {
    "Cot": ("bedding", "bntg"), "Lamp": ("lamp", "white"),
    "Fairy": ("lights", "mint"), "Coat": ("coat", "fabric"),
    "Sweater": ("sweater", "fabric"), "Hat": ("hat", "fabric"),
    "Curio": ("curio", "leather"),
}
WALLS = {"Hall_wallpaper", "Hall_cement", "Hall_bone", "Hall_olive", "Hall_blue"}
TAG_SECONDS = 2100


class HomeView:
    def __init__(self, session):
        self.s = session
        self.unlit = set()
        self.heating = True
        self.suite = {k.removeprefix("LD_Suite_"): a for k,a in session.actors.items()
                      if k.startswith("LD_Suite_")}
        self.room = {k.removeprefix("LD_Home_"): a for k,a in session.actors.items()
                     if k.startswith("LD_Home_")}
        self.hat = session.actors["LD_WornHat"]
        self.hat.set_actor_hidden_in_game(True)
        self.tags = [session.actors[f"LD_Tag_{i}"] for i in range(16)]
        self.marks = {}
        self.original = {}
        self.materials = {}
        self.preview = None
        for tag in self.tags:
            tag.set_actor_hidden_in_game(True)
        self.refresh()

    def inside(self, x, y) -> bool:
        return (not self.s.run.active and not self.s.below
                and ((-20 <= x <= -12 and -76 <= y <= -68)
                     or (self.s.run.team == "meg" and meg_plan.private(x,y))))

    def _tint(self, mesh, slot, entry, *, cloth=False):
        index = mesh.get_material_index(slot)
        if index < 0:
            return
        key = mesh, index
        if key not in self.original:
            self.original[key] = mesh.get_material(index)
        material = self.original[key]
        if entry:
            if cloth:
                path = "Crew/M_LD_Weave_" + WEAVE[entry.color]
            elif entry.color == "mint":
                # Station mint is emissive signage, too bright on fabric.
                path = "Models/M_Field_mint"
            else:
                path = "M_Station_" + entry.color
            if path not in self.materials:
                self.materials[path] = u.load_asset("/Game/Expedition/" + path)
            material = self.materials[path] or material
        if mesh.get_material(index) != material:
            mesh.set_material(index, material)

    def _suite(self, home):
        self.loft = home.loft
        self.fixtures = tuple(suite.fixtures(home))
        self._lamps(home)
        art = CATALOG.get(home.equipped.get("print"))
        for tag, actor in self.suite.items():
            key = tag.removesuffix("_Footprint")
            if key.startswith("Loft"):
                active = home.loft
            elif key.startswith("Starter"):
                active = not home.loft
            elif key.startswith("Storage"):
                active = key == "Storage"+str(home.storage_tier)
            elif key.startswith("Cooker"):
                active = key == "Cooker"+str(home.cooker_tier)
            elif key.startswith("Frame"):
                active = bool(art and key == "Frame"+str(art.pattern))
            else:
                active = DECOR[key][0] in home.equipped
            if tag.endswith("_Footprint"):
                actor.set_actor_enable_collision(active)
                continue
            actor.set_actor_hidden_in_game(not active)
            decor = "Cot" if key.endswith("Cot") else key
            if active and (decor in DECOR or key.startswith("Frame")):
                kind, slot = DECOR.get(decor, ("print", "bntg"))
                self._tint(actor.get_component_by_class(u.StaticMeshComponent), slot,
                           CATALOG.get(home.equipped.get(kind)))

    def _lamps(self, home):
        for key in suite.SWITCHES:
            actor = self.s.actors.get("LD_Cabin_"+key)
            if not actor:
                continue
            kind = {"Lamp":"lamp", "Fairy":"lights"}.get(key)
            fitted = kind in home.equipped if kind else home.loft
            on = fitted and key not in self.unlit
            light = actor.get_component_by_class(u.PointLightComponent)
            light.set_visibility(on)
            actor.set_actor_hidden_in_game(not on)
            if key == "Bedside":
                light.set_light_color(u.LinearColor(1.,.49,.17,1.) if self.heating else
                                      u.LinearColor(.68,.79,1.,1.))

    def use(self, place):
        s = self.s
        use = place.use
        if use == "locker":
            s.panel_input(place, {"I"})
        elif use == "read":
            s.notify(suite.NOTES[place.key])
        elif use == "valve":
            self.heating = not self.heating
            self._lamps(s.run.home)
            s.notify("Hot water circulating." if self.heating else "Heating isolated. The loft cools.")
        elif use in suite.SWITCHES:
            self.unlit.symmetric_difference_update({use})
            self._lamps(s.run.home)
            s.notify(place.prompt + (" off" if use in self.unlit else " on"))
        else:
            s.notify(s.run.bank())
            panel = RoomPanel(s.run)
            if use in TABS:
                panel.tab = TABS.index(use)
            else:
                panel.index = panel.rows().index(use)
            s.terminal = panel
            s.hud.show_terminal(panel)

    def refresh(self):
        home = self.s.run.home
        self._suite(home)
        self.equipped = home.equipped.copy()
        self.tiers = home.storage_tier, home.cooker_tier
        self.layer = self.s.layer
        visible = not self.s.below
        if "Ceiling" in self.room:
            self.room["Ceiling"].set_actor_hidden_in_game(not visible)
        for name, tier in zip(("Storage", "Cooker"), self.tiers):
            for i in range(1,5):
                key = name+str(i)
                active = visible and i == tier
                self.room[key].set_actor_hidden_in_game(not active)
                blocker = self.room.get(key+"_Collision")
                if blocker:
                    blocker.set_actor_enable_collision(active)
                foot = self.room.get(key+"_Footprint")
                if foot:
                    foot.set_actor_enable_collision(active)
        for name,(kind,slot) in DECOR.items():
            actor = self.room[name]
            entry = CATALOG.get(self.equipped.get(kind))
            actor.set_actor_hidden_in_game(not visible or (not entry and name != "Cot"))
            if foot := self.room.get(name+"_Footprint"):
                foot.set_actor_enable_collision(visible and bool(entry))
            self._tint(actor.get_component_by_class(u.StaticMeshComponent), slot, entry)
        art = CATALOG.get(self.equipped.get("print"))
        for i in range(4):
            actor = self.room[f"Frame{i}"]
            actor.set_actor_hidden_in_game(not visible or not art or i != art.pattern)
            if art and i == art.pattern:
                self._tint(actor.get_component_by_class(u.StaticMeshComponent), "bntg", art)
        for name,kind in (("Bulb","lamp"), ("String","lights")):
            actor = self.room[name]
            light = actor.get_component_by_class(u.PointLightComponent)
            entry = CATALOG.get(self.equipped.get(kind))
            on = visible and entry is not None
            if on:
                light.set_light_color(u.LinearColor(*LIGHT[entry.color],1))
            light.set_visibility(on)
            actor.set_actor_hidden_in_game(not on)
        for i,(layer,expires) in self.marks.items():
            self.tags[i].set_actor_hidden_in_game(layer != self.layer or expires <= self.s.time)

    def _preview(self):
        operator = self.s.operator
        actor = operator.models[operator.index] if operator.active else None
        if actor:
            self.hat.set_actor_scale3d(actor.get_actor_scale3d())
        look = (actor, self.equipped.get("coat"), self.equipped.get("sweater"),
                self.equipped.get("hat"))
        if look != self.preview:
            if self.preview and self.preview[0] and self.preview[0] != actor:
                previous = self.preview[0].get_component_by_class(u.SkeletalMeshComponent)
                for slot in ("fabric","trim"):
                    self._tint(previous, slot, None)
            if actor:
                mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
                coat, sweater, hat = (CATALOG.get(k) for k in look[1:])
                self._tint(mesh, "fabric", coat or sweater, cloth=True)
                self._tint(mesh, "trim", sweater, cloth=True)
                self._tint(self.hat.get_component_by_class(u.StaticMeshComponent), "fabric", hat)
                self.hat.set_actor_scale3d(actor.get_actor_scale3d())
            self.hat.set_actor_hidden_in_game(not actor or not look[3])
            self.preview = look
        if actor and look[3]:
            # The hat and operator share -X forward. Follow idle head translation
            # without inheriting the imported attachment bone's axis conversion.
            mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
            if mesh.does_socket_exist("attach_helmet"):
                point = mesh.get_socket_location("attach_helmet")
            else:
                point = u.MathLibrary.transform_location(actor.get_actor_transform(),u.Vector(0,0,176))
            self.hat.set_actor_location(point,False,True)
            self.hat.set_actor_rotation(actor.get_actor_rotation(),False)

    def _expire(self):
        for i,(_,expires) in list(self.marks.items()):
            if expires <= self.s.time:
                self.tags[i].set_actor_hidden_in_game(True)
                del self.marks[i]

    def tick(self):
        home = self.s.run.home
        self._expire()
        if (self.layer != self.s.layer or self.equipped != home.equipped or self.loft != home.loft
                or self.tiers != (home.storage_tier, home.cooker_tier)):
            self.refresh()
        self._preview()

    def _wall(self, start, end):
        hit = u.SystemLibrary.line_trace_single(
            self.s.world,start,end,u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,
            [self.s.pawn],u.DrawDebugTrace.NONE,True)
        if hit:
            values = hit.to_tuple()
            point, normal, actor = values[5], values[7], values[9]
            if actor and actor.get_actor_label() in WALLS and abs(normal.z) < .01:
                return point,normal

    def spray(self) -> str:
        s = self.s
        self._expire()
        free = next((i for i in range(len(self.tags)) if i not in self.marks), None)
        if free is None:
            return "All 16 marks are still wet. Wait for one to fade."
        camera = u.GameplayStatics.get_player_camera_manager(s.world,0)
        start = camera.get_camera_location()
        forward = u.MathLibrary.get_forward_vector(camera.get_camera_rotation())
        hit = self._wall(start,start+forward*400)
        if not hit:
            return "Aim at a nearby wall."
        point,normal = hit
        # The stencil is 60 x 56 cm. Keep all four corners on the wall and
        # reject marks overlapping another stencil on this face.
        tangent = u.Vector(-normal.y,normal.x,0)
        for i,(layer,_) in self.marks.items():
            if layer != s.layer:
                continue
            delta = self.tags[i].get_actor_location()-point
            if (abs(delta.x*normal.x+delta.y*normal.y) < 3
                    and abs(delta.x*tangent.x+delta.y*tangent.y) < 60 and abs(delta.z) < 56):
                return "That spot is already marked."
        for side in (-30,30):
            for h in (-28,28):
                corner = point+tangent*side+u.Vector(0,0,h)
                if not self._wall(corner+normal*1,corner-normal*1):
                    return "Find a wider patch of wall."
        if not s.run.spend_paint():
            return "No paint spent. Check your supplies."
        tag = self.tags[free]
        tag.set_actor_location(point+normal*.3,False,True)
        tag.set_actor_rotation(u.Rotator(yaw=degrees(atan2(normal.y,normal.x))),False)
        tag.set_actor_hidden_in_game(False)
        self.marks[free] = s.layer, s.time+TAG_SECONDS
        return "Wall marked. Paint fades in 35 minutes."

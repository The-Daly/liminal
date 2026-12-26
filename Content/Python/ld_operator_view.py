"""Faction issue preview. The pawn never moves into the fitting bay."""
import unreal as u

from expedition_scene import FITTING, PRESETS
from starter_packs import ISSUE
from operator_appearance import EYES, HAIR, MARKS, OPTIONS, STYLES


class OperatorView:
    def __init__(self, session):
        self.camera = session.actors["LD_Fitting"]
        self.models = [session.actors["LD_Operator_"+role] for role in PRESETS]
        self.presets = {pack.role: (team, pack) for team, pack in ISSUE.items()}
        for role, actor in zip(PRESETS, self.models):
            team, _ = self.presets[role]
            mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
            for slot, suffix in (("fabric", ""), ("trim", "_trim")):
                material = u.load_asset("/Game/Expedition/Crew/M_LD_Weave_" + team + suffix)
                mesh.set_material(mesh.get_material_index(slot), material)
        self.active = False
        self.index = PRESETS.index(session.run._inventory.backpack.role)
        self.angle = 0.
        self.close = False
        self.option = 0
        self.parts = []
        self.tints = {}
        folder = "/Game/Expedition/Crew/M_LD_"
        self.cut = u.load_asset(folder+"Cut")
        self.eye = u.load_asset(folder+"EyeTint")
        for i,actor in enumerate(self.models):
            mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
            mesh.set_material(mesh.get_material_index("Hair"+str(i)),self.cut)

    def clear_parts(self):
        for actor in self.parts:
            actor.set_actor_hidden_in_game(True)
        self.parts.clear()

    def tint(self, mesh, slot, rgb, base=None):
        key = (mesh,slot)
        if key not in self.tints:
            index = mesh.get_material_index(slot)
            if index < 0:
                raise RuntimeError("Missing appearance slot: "+slot)
            self.tints[key] = mesh.create_dynamic_material_instance(index,base or mesh.get_material(index))
        self.tints[key].set_vector_parameter_value("Tint",u.LinearColor(*rgb,1.))

    def dress(self, s):
        look = s.run.look
        self.clear_parts()
        actor = self.models[self.index]
        actor.set_actor_scale3d(u.Vector(look.scale,look.scale,look.scale))
        role = PRESETS[self.index]
        mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
        self.tint(mesh,"Iris",EYES[look.eyes],self.eye)
        hair = s.actors[f"LD_Fit_Hair{role}{STYLES.index(look.style)+1}"]
        self.tint(hair.get_component_by_class(u.StaticMeshComponent),"fabric",HAIR[look.hair])
        self.parts.append(hair)
        if look.mark != "None":
            self.parts.append(s.actors[f"LD_Fit_Mark{role}{MARKS.index(look.mark)}"])
        for part in self.parts:
            part.set_actor_hidden_in_game(False)
            part.set_actor_scale3d(actor.get_actor_scale3d())

    def follow_head(self):
        # Recover the animated head axes from three authored rig landmarks.
        mesh = self.models[self.index].get_component_by_class(u.SkeletalMeshComponent)
        top = mesh.get_socket_location("attach_helmet")
        origin = mesh.get_socket_location("attach_headset")
        front = mesh.get_socket_location("attach_visor")
        rot = u.MathLibrary.make_rot_from_zx(top-origin,origin-front)
        floor = origin - (top-origin)*(165/12)
        for part in self.parts:
            part.set_actor_location_and_rotation(floor,rot,False,True)

    def handle(self, s, pressed, held, dt):
        if "O" in pressed and not s.run.active and not s.terminal:
            self.active = not self.active
            s.move.stop_movement_immediately()
            s.pc.set_ignore_move_input(self.active)
            s.pc.set_ignore_look_input(self.active)
            if not self.active:
                self.clear_parts()
                self.models[self.index].set_actor_hidden_in_game(True)
                s.pc.set_view_target_with_blend(s.pawn,0.)
                s.notify("Issued kit   /   " + s.run._inventory.backpack.label)
                return False
            self.angle = 0.
            self.close = False
            s.pc.set_view_target_with_blend(self.camera,0.)

        if not self.active:
            return False
        self.angle = (self.angle+70*dt*(("Right" in held)-("Left" in held))) % 360
        if pressed.intersection(("O","E","Q","Up","Down","J","K")):
            self.option = (self.option + ("Down" in pressed) - ("Up" in pressed)) % len(OPTIONS)
            key = tuple(OPTIONS)[self.option]
            if pressed.intersection(("J","K")):
                if not s.run.fit(key,1 if "K" in pressed else -1):
                    s.notify("Profile unavailable. Appearance unchanged.")
            if "E" in pressed:
                self.models[self.index].set_actor_hidden_in_game(True)
                self.index = (self.index+1)%len(self.models)
            self.models[self.index].set_actor_hidden_in_game(False)
            if "Q" in pressed:
                self.close = not self.close
            x,y = FITTING
            self.dress(s)
            distance,z = (1.16,1.595) if self.close else (5.65,.98)
            z *= s.run.look.scale
            offset = .169 if self.close else .36
            self.camera.set_actor_location(u.Vector((x-distance)*100,(y-offset)*100,z*100),False,True)
            hud = s.hud
            _, pack = self.presets[PRESETS[self.index]]
            hud.set(hud.header,f"{pack.faction.upper()}   /   {pack.role.upper()}     {self.index+1:02d} / {len(self.models):02d}")
            hud.set(hud.inventory,pack.label.upper()+"   /   Kit preview only")
            hud.set(hud.guide,"[E] Next kit    [Q] "+("Full body" if self.close else "Portrait")+
                    "    [Left / Right] Turn    [O] Return")
            hud.set(hud.health,f"[Up/Down] {key.upper()}   /   {s.run.look.describe(key)}   [J/K] Adjust")
            for i in (hud.info,hud.alert,hud.prompt,hud.weapon,hud.reticle):
                hud.set(i,"")
        self.models[self.index].set_actor_rotation(u.Rotator(yaw=self.angle),False)
        self.follow_head()
        return True

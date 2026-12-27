"""Preview one of 25 local identities; commit only on explicit confirmation."""
import math

import unreal as u

from expedition_scene import FITTING, PRESETS
from starter_packs import ISSUE
from operator_appearance import EYES, HAIR, MARKS, STYLES
from operator_roster import ROSTER, by_key


def _softbox(world):
    # A small, diffuse source only in the isolated fitting booth. The existing
    # overhead and back lights give the hair a rim but leave eye sockets black.
    from ld_anchor_signal import _point
    x, y = FITTING
    return _point(world, x-.98, y-.27, 1.78, (1., .94, .87), 161., 32.)


class OperatorView:
    def __init__(self, session):
        self.camera = session.actors["LD_Fitting"]
        self.fill = _softbox(session.world)
        self.models = [session.actors["LD_Operator_"+role] for role in PRESETS]
        team = next(team for team, pack in ISSUE.items()
                    if pack.role == session.run._inventory.backpack.role)
        for actor in self.models:
            mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
            for slot, suffix in (("fabric", ""), ("trim", "_trim")):
                material = u.load_asset("/Game/Expedition/Crew/M_LD_Weave_" + team + suffix)
                mesh.set_material(mesh.get_material_index(slot), material)
        self.active = False
        self.index = self.equipped_index(session)
        self.angle = 0.
        self.close = False
        self.cursor = 0
        self.panel = None
        self.parts = []
        self.tints = {}
        folder = "/Game/Expedition/Crew/M_LD_"
        self.cut = u.load_asset(folder+"Cut")
        self.eye = u.load_asset(folder+"EyeTint")
        for i,actor in enumerate(self.models):
            mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
            # Fitting grooms already include tapered brows. Do not double them
            # with the flat cards used by distant residents.
            for slot in mesh.get_material_slot_names():
                if str(slot).startswith(("Hair", "Brows")):
                    mesh.set_material(mesh.get_material_index(slot), self.cut)

    @staticmethod
    def equipped_index(s):
        person = by_key(s.run.persona)
        return PRESETS.index(person.role if person else s.run._inventory.backpack.role)

    def clear_parts(self):
        self.fill.set_visibility(False)
        for actor in self.parts:
            actor.set_actor_hidden_in_game(True)
        self.parts.clear()

    def tint(self, mesh, slot, rgb, base=None, parameter="Tint"):
        key = (mesh,slot)
        if key not in self.tints:
            index = mesh.get_material_index(slot)
            if index < 0:
                raise RuntimeError("Missing appearance slot: "+slot)
            self.tints[key] = mesh.create_dynamic_material_instance(index,base or mesh.get_material(index))
        self.tints[key].set_vector_parameter_value(parameter,u.LinearColor(*rgb,1.))

    def dress(self, s, person=None):
        person = person or by_key(s.run.persona)
        look = person.look if person else s.run.look
        self.clear_parts()
        actor = self.models[self.index]
        actor.set_actor_scale3d(u.Vector(look.scale,look.scale,look.scale))
        role = PRESETS[self.index]
        self.fill.set_intensity(98. if role == "Worker" else 20.)
        self.fill.set_visibility(True)
        mesh = actor.get_component_by_class(u.SkeletalMeshComponent)
        self.tint(mesh, "Face"+str(self.index), person.tone if person else (1., 1., 1.), parameter="Tone")
        for key in ROSTER[0].morphs:
            mesh.set_morph_target(key, person.morphs[key] if person else 0.)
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

    def expression(self, seconds):
        """Small asymmetrical mouth and cheek shifts between glances, not dialogue."""
        mesh = self.models[self.index].get_component_by_class(u.SkeletalMeshComponent)
        phase = seconds + self.index * 1.8
        ease = (.5 + .5*math.sin(phase*1.23))**3
        mesh.set_morph_target("lip_purse", .04 + .09*max(0., math.sin(phase*.83)))
        mesh.set_morph_target("lip_corner_pull_l", .08 + .12*ease)
        mesh.set_morph_target("lip_corner_pull_r", .06 + .05*ease)
        mesh.set_morph_target("cheek_raise", .07 + .14*ease)

    def preview(self, s, cursor):
        person = ROSTER[cursor]
        self.cursor = cursor
        self.models[self.index].set_actor_hidden_in_game(True)
        self.index = PRESETS.index(person.role)
        self.dress(s, person)
        self.models[self.index].set_actor_hidden_in_game(False)
        distance, height = (1.06, 1.58) if self.close else (6.02, .73)
        scale = person.look.scale * 100
        x, y = FITTING
        self.camera.set_actor_location(u.Vector(x*100-distance*scale, y*100-distance*.17*scale,
                                                height*scale), False, True)
        if self.panel:
            self.panel.show(cursor, s.run.persona, self.close)

    def dismiss(self, s):
        self.active = False
        if self.panel:
            self.panel.hide()
        self.clear_parts()
        self.models[self.index].set_actor_hidden_in_game(True)
        self.index = self.equipped_index(s)
        s.pc.set_view_target_with_blend(s.pawn, 0.)
        s.pc.show_mouse_cursor = False
        s.pc.set_ignore_move_input(False)
        s.pc.set_ignore_look_input(False)
        s.refresh = 0

    def handle(self, s, pressed, held, dt):
        if not self.active:
            if "O" not in pressed or s.run.active or s.terminal or s.inspect.active:
                return False
            self.active = True
            s.move.stop_movement_immediately()
            s.pc.set_ignore_move_input(True)
            s.pc.set_ignore_look_input(True)
            s.pc.show_mouse_cursor = True
            s.pc.set_view_target_with_blend(self.camera, 0.)
            self.angle = -7.
            self.close = True
            hud = s.hud
            for i in (hud.header, hud.inventory, hud.guide, hud.health, hud.info,
                      hud.alert, hud.prompt, hud.weapon, hud.reticle):
                hud.set(i, "")
            if self.panel is None and "-LDMakeCards" not in u.SystemLibrary.get_command_line():
                from ld_roster_panel import RosterPanel
                self.panel = RosterPanel(hud)
            start = next((i for i, p in enumerate(ROSTER) if p.key == s.run.persona), self.index)
            self.preview(s, start)
        else:
            click = self.panel.hit() if self.panel and "LeftMouseButton" in pressed else None
            if "O" in pressed or click == "cancel":
                self.dismiss(s)
                return False
            if pressed.intersection(("E", "Enter")) or click == "confirm":
                person = ROSTER[self.cursor]
                if s.run.select_operator(person.key):
                    from ld_body import FirstPersonBody
                    self.dismiss(s)
                    old = s.body
                    s.body = FirstPersonBody(s)
                    old.actor.destroy_actor()
                    s.notify("Operator   /   " + person.name)
                    return False
                self.panel.show(self.cursor, s.run.persona, self.close, "Could not save. Selection unchanged.")
            step = ("Right" in pressed) - ("Left" in pressed) + 5*(("Down" in pressed) - ("Up" in pressed))
            if isinstance(click, int):
                self.preview(s, click)
            elif step:
                self.preview(s, (self.cursor + step) % len(ROSTER))
            elif "Q" in pressed or click == "toggle":
                self.close = not self.close
                self.preview(s, self.cursor)
        self.angle = (self.angle + 70*dt*(("K" in held)-("J" in held))) % 360
        self.models[self.index].set_actor_rotation(u.Rotator(yaw=self.angle),False)
        self.expression(s.time)
        self.follow_head()
        return True

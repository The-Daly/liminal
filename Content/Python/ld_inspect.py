"""Camera-relative tools for the local expedition. No firearm state is granted here."""
import unreal as u
import threshold_atrium as court
import threshold_maze as maze
import threshold
from starter_packs import ISSUE


def readout(s,x,y):
    if s.run.active:
        return "01","SERVICE HALLS","Extraction active"
    if s.below:
        return "00",f"OFFICES  /  {s.layer+1}","Sanity draining"
    if court.inside(x,y):
        return "00","WINDOW COURT","Indoor atrium" if x>=court.HALL else "Low passage"
    if y<maze.NORTH:
        return "00","OFFICE MAZE","Upper annex"
    if y<threshold.EDGE:
        return "00","THRESHOLD","Upper offices"
    return "00","FIELD STATION",ISSUE[s.run.team].faction + " outpost"


class Inspection:
    def __init__(self,s):
        self.parts = {k:s.actors["LD_Inspect_"+k] for k in
                      ("ZoneReader","DisplayCarbine","Reflex","Scope","FieldLight")}
        self.text = [s.actors[f"LD_Readout_{i}"] for i in range(3)]
        self.last = None
        self.view = self.reading = self.light = False
        self.angle = self.optic = 0
        self.active = set()
        self.seated = True
        self.offset = 0.
        self.magazine = None
        self.fill = None

    def _prepare_display(self, s):
        # Build once in the PIE world. The magazine shares the rifle's FBX
        # origin and is never a second ammunition pool or a world pickup.
        if self.magazine is not None:
            return
        from ld_anchor_signal import _point
        rifle = self.parts["DisplayCarbine"]
        magazine = rifle.call_method("AddComponentByClass", (
            u.StaticMeshComponent.static_class(), False, u.Transform(), False))
        magazine.set_mobility(u.ComponentMobility.MOVABLE)
        magazine.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        magazine.set_cast_shadow(False)
        magazine.set_static_mesh(u.load_asset("/Game/Expedition/Models/SM_LD_SurveyMagazine"))
        self.magazine = magazine
        self.fill = _point(s.world,0,0,0,(.89,.94,1.),72.,9.)
        self.fill.set_editor_property("specular_scale", .78)

    def tick(self,s,pressed,held,x,y,dt):
        blocked = (s.terminal or s.transit or s.operator.active or s.ramp is not None
                   or pressed.intersection({"C","I","Tab","O","F"}))
        if blocked or s.run.active:
            self.view = False
        elif "U" in pressed:
            self.view = not self.view
        self.reading = "Z" in held and not blocked and not self.view
        visible = set()
        sight = ("None","Reflex","Scope")
        if self.view:
            self._prepare_display(s)
            if "L" in pressed:
                self.seated = not self.seated
            self.angle += 75*dt*(("Right" in held)-("Left" in held))
            if "J" in pressed or "K" in pressed:
                self.optic = (self.optic+(1 if "K" in pressed else -1))%3
            if "X" in pressed:
                self.light = not self.light
            visible.add("DisplayCarbine")
            if self.optic:
                visible.add(sight[self.optic])
            if self.light:
                visible.add("FieldLight")
            action = "Lower" if self.seated else "Seat"
            s.hud.set(s.hud.weapon,f"L {action} mag   RMB Zoom   J/K {sight[self.optic]}   X Light   U Close")
        elif self.reading:
            visible.add("ZoneReader")
        if "DisplayCarbine" in self.active and not self.view:
            s.hud.set(s.hud.weapon,"")
            self.fill.set_visibility(False)
            self.seated = True
            self.offset = 0.
        for k in self.active ^ visible:
            self.parts[k].set_actor_hidden_in_game(k not in visible)
            if k=="ZoneReader":
                for obj in self.text:
                    obj.set_actor_hidden_in_game(not self.reading)
        self.active = visible
        if not visible:
            return
        camera = s.combat.camera
        rot = camera.get_camera_rotation()
        fwd = u.MathLibrary.get_forward_vector(rot)
        up = u.MathLibrary.get_up_vector(rot)
        right = u.MathLibrary.get_right_vector(rot)
        origin = camera.get_camera_location()
        if self.reading:
            focus = "RightMouseButton" in held
            origin += fwd*(24 if focus else 34) + right*(0 if focus else 9) - up*(0 if focus else 3)
            values = readout(s,x,y)
            face = u.MathLibrary.compose_rotators(u.Rotator(yaw=180),rot)
            for obj,value,dz in zip(self.text,values,(.27,-1.26,-2.62)):
                if values != self.last:
                    obj.get_component_by_class(u.TextRenderComponent).set_text(value)
                obj.set_actor_location_and_rotation(origin-fwd*.20+up*dz,face,False,True)
            self.last = values
        else:
            focus = "RightMouseButton" in held
            self.offset += ((0. if self.seated else 9.)-self.offset)*min(1.,dt*14.)
            self.magazine.set_relative_location(u.Vector(0,0,-self.offset),False,True)
            # Keep the mag in frame when lowered, even in the detail view.
            origin += fwd*(39 if focus else 68) + up*((13 if focus else 5)+self.offset*.73)
            self.fill.get_owner().set_actor_location(origin - fwd*35 - right*14 + up*11,False,True)
            self.fill.set_intensity(14.)
            self.fill.set_visibility(True)
            rot = u.MathLibrary.compose_rotators(u.Rotator(yaw=90+self.angle),rot)
        for k in visible:
            self.parts[k].set_actor_location_and_rotation(origin,rot,False,True)

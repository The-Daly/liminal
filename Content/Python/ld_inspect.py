"""Camera-relative tools for the local expedition. No firearm state is granted here."""
import unreal as u
import threshold_atrium as court
import threshold_maze as maze
import threshold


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
    return "00","FIELD STATION","M.E.G. outpost"


class Inspection:
    def __init__(self,s):
        self.parts = {k:s.actors["LD_Inspect_"+k] for k in
                      ("ZoneReader","DisplayCarbine","Reflex","Scope","FieldLight")}
        self.text = [s.actors[f"LD_Readout_{i}"] for i in range(3)]
        self.last = None
        self.view = self.reading = self.light = False
        self.angle = self.optic = 0
        self.active = set()

    def tick(self,s,pressed,held,x,y,dt):
        blocked = (s.terminal or s.transit or s.operator.active or s.ramp is not None
                   or pressed.intersection({"C","I","O","E"}))
        if blocked or s.run.active:
            self.view = False
        elif "U" in pressed:
            self.view = not self.view
        self.reading = "Z" in held and not blocked and not self.view
        visible = set()
        sight = ("None","Reflex","Scope")
        if self.view:
            self.angle += 75*dt*(("Right" in held)-("Left" in held))
            if "J" in pressed or "K" in pressed:
                self.optic = (self.optic+(1 if "K" in pressed else -1))%3
            if "F" in pressed:
                self.light = not self.light
            visible.add("DisplayCarbine")
            if self.optic:
                visible.add(sight[self.optic])
            if self.light:
                visible.add("FieldLight")
            s.hud.set(s.hud.weapon,f"DISPLAY   [J/K] {sight[self.optic]}   [F] Light: {'On' if self.light else 'Off'}    Arrows: Turn   [U] Close")
        elif self.reading:
            visible.add("ZoneReader")
        if "DisplayCarbine" in self.active and not self.view:
            s.hud.set(s.hud.weapon,"")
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
            origin += fwd*68 + up*5
            rot = u.MathLibrary.compose_rotators(u.Rotator(yaw=90+self.angle),rot)
        for k in visible:
            self.parts[k].set_actor_location_and_rotation(origin,rot,False,True)

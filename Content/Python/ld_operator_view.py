"""Local M.E.G. appearance preview. The pawn never moves into the fitting bay."""
import unreal as u

from expedition_scene import FITTING, PRESETS


class OperatorView:
    def __init__(self, session):
        self.camera = session.actors["LD_Fitting"]
        self.models = [session.actors["LD_Operator_"+role] for role in PRESETS]
        self.active = False
        self.index = 0
        self.angle = 0.
        self.close = False

    def handle(self, s, pressed, held, dt):
        if "O" in pressed and not s.run.active and not s.terminal:
            self.active = not self.active
            s.move.stop_movement_immediately()
            s.pc.set_ignore_move_input(self.active)
            s.pc.set_ignore_look_input(self.active)
            if not self.active:
                self.models[self.index].set_actor_hidden_in_game(True)
                s.pc.set_view_target_with_blend(s.pawn,0.)
                s.notify("Operator / "+PRESETS[self.index]+"   |   Appearance only")
                return False
            self.angle = 0.
            self.close = False
            s.pc.set_view_target_with_blend(self.camera,0.)

        if not self.active:
            return False
        self.angle = (self.angle+70*dt*(("Right" in held)-("Left" in held))) % 360
        if "O" in pressed or "E" in pressed or "Q" in pressed:
            if "E" in pressed:
                self.models[self.index].set_actor_hidden_in_game(True)
                self.index = (self.index+1)%len(self.models)
            self.models[self.index].set_actor_hidden_in_game(False)
            if "Q" in pressed:
                self.close = not self.close
            x,y = FITTING
            distance,z = (1.38,1.54) if self.close else (5.65,.98)
            self.camera.set_actor_location(u.Vector((x-distance)*100,y*100,z*100),False,True)
            hud = s.hud
            hud.set(hud.header,"M.E.G.   /   OPERATOR FITTING      %02d / %02d" % (self.index+1,len(self.models)))
            hud.set(hud.inventory,PRESETS[self.index].upper()+"   /   Appearance only")
            hud.set(hud.guide,"[E] Next kit    [Q] "+("Full body" if self.close else "Portrait")+
                    "    [Left / Right] Turn    [O] Return")
            for i in (hud.info,hud.alert,hud.prompt,hud.weapon,hud.reticle,hud.health):
                hud.set(i,"")
        self.models[self.index].set_actor_rotation(u.Rotator(yaw=self.angle),False)
        return True

"""In-session menu. Keep Unreal's Stop command separate from player sign-out."""
import unreal as u

from field_exit import exit_notice, shelter


class FieldMenu:
    OPTIONS = {
        "field": ("Resume", "Interface & sound", "Graphics & controls", "Main menu", "Log out"),
        "home": ("Enter station", "Interface & sound", "Graphics & controls", "Log out"),
        "confirm": ("Cancel", "Confirm"),
    }
    LEFT, TOP, WIDTH, STEP = -350, -117, 700, 60

    def __init__(self, session):
        self.s = session
        self.page = None
        self.index = 0
        self.error = ""
        self.lines = []
        self.last_mouse = None
        self.pending = None

    def _shelter(self):
        s = self.s
        p = s.pawn.get_actor_location()
        x, y = p.x / 100, p.y / 100
        return shelter(x, y, active=s.run.active, layer=s.layer,
                       private_room=s.home.inside(x, y))

    def _build(self):
        hud = self.s.hud
        def line(y, h, font, ink):
            index = hud.line(self.s.pc, self.LEFT, y, self.WIDTH, h, font, ink, (.5,.5))
            self.lines.append(index)
            return index

        gold, bone = (1., .69, .24), (.82, .87, .80)
        self.title = line(-293, 63, 23, gold)
        self.note = line(-230, 109, 15, bone)
        self.rows = [line(self.TOP+i*self.STEP, self.STEP-3, 18, bone) for i in range(5)]
        self.footer = line(186, 55, 14, gold)

    def _draw(self):
        if not self.lines:
            self._build()
        s = self.s
        titles = {"field": "FIELD MENU", "home": "OPERATIONS", "confirm": self.pending or ""}
        location = self._shelter()
        note = location or "Unsheltered   /   The world is still running."
        if self.page == "confirm":
            note = exit_notice(location, s.run.active)
        elif self.page == "home":
            note = "Local operator   /   " + s.run._inventory.backpack.faction + "\n" + s.run.status
        s.hud.set(self.title, "LIMINAL    /    " + titles[self.page].upper())
        s.hud.set(self.note, note)
        items = self.OPTIONS[self.page]
        for i, widget in enumerate(self.rows):
            color = (.18,.105,.025) if i == self.index else (.013,.023,.024)
            if self.page == "confirm" and not location and i == 1:
                color = (.36,.06,.025) if i == self.index else (.105,.025,.016)
            s.hud.widgets[widget][0].set_brush_color(u.LinearColor(*color,.98))
            label = items[i] if i < len(items) else ""
            if label == "Confirm":
                label = "Confirm   /   " + self.pending
            s.hud.set(widget, ((">    " if i == self.index else "      ") + label) if label else " ")
        guide = "Up / Down    Navigate       Enter    Select       Esc    Back"
        if self.page == "home":
            guide = "Local profile     /     Select Enter station to play"
        s.hud.set(self.footer, self.error or guide)

    def _open(self, page):
        s = self.s
        if self.page is None:
            s.pc.set_ignore_move_input(True)
            s.pc.set_ignore_look_input(True)
            s.move.stop_movement_immediately()
        self.page, self.index = page, 0
        self.error = ""
        self.last_mouse = s.pc.get_mouse_position()
        s.pc.show_mouse_cursor = True
        s.hud.context.show()
        s.anchor.hide()
        s.combat.display(False)
        for i in (s.hud.header,s.hud.inventory,s.hud.health,s.hud.alert,s.hud.prompt,
                  s.hud.weapon,s.hud.reticle,s.hud.guide,s.hud.info):
            s.hud.set(i, "")
        self._draw()

    def close(self):
        if self.page is None:
            return
        s = self.s
        for widget in self.lines:
            s.hud.set(widget, "")
        s.pc.show_mouse_cursor = False
        s.pc.set_ignore_move_input(False)
        s.pc.set_ignore_look_input(False)
        self.page = None
        s.refresh = 0

    def _confirm(self):
        s = self.s
        if not s.run.leave_field(sheltered=bool(self._shelter())):
            self.error = "Save failed. Still connected. Cancel or try again."
            self._draw()
            return
        self.close()
        if self.pending == "Log out":
            u.get_editor_subsystem(u.LevelEditorSubsystem).editor_request_end_play()
            return
        s.party.stop()
        s.field.reset()
        s.anchor.open = False
        s.level(0)
        s.elevation = 0.
        s.place_depth(-8., -72.3, 0.)
        s.return_home()
        self._open("home")

    def _activate(self):
        action = self.OPTIONS[self.page][self.index]
        if action in ("Resume", "Enter station"):
            self.close()
        elif action in ("Interface & sound", "Graphics & controls"):
            self.back = self.page
            self.close()
            self.page = "settings"
            self.panel = self.s.preferences if action.startswith("Interface") else self.s.settings
            self.panel.tick(0., {"F9" if self.panel is self.s.preferences else "F10"}, set())
        elif action == "Cancel":
            self._open(self.back)
        elif action == "Confirm":
            self._confirm()
        else:
            self.pending = action
            self.back = self.page
            self._open("confirm")

    def _hit(self, mouse):
        if mouse:
            w, h = self.s.pc.get_viewport_size()
            scale = u.WidgetLayoutLibrary.get_viewport_scale(self.s.pc)
            x = (mouse[0]-w/2)/scale - self.LEFT
            y = (mouse[1]-h/2)/scale - self.TOP
            if 0 <= x < self.WIDTH and 0 <= y < len(self.OPTIONS[self.page])*self.STEP:
                return int(y // self.STEP)

    def tick(self, pressed, held, dt):
        s = self.s
        back = bool({"Escape","BackSpace"} & pressed)
        if self.page == "settings":
            self.panel.tick(dt, {"Q"} if back else pressed, held)
            if not self.panel.is_open:
                self.page = None
                self._open(self.back)
            return True
        if self.page is None:
            if not back or s.return_at or s.transit:
                return False
            if s.terminal:
                if s.terminal.layout and (s.terminal.context_actions or s.terminal.layout.held is not None):
                    s.terminal.handle({"Q"})
                    s.hud.show_terminal(s.terminal)
                else:
                    s.close_terminal()
            elif s.operator.active:
                s.operator.handle(s, {"O"}, set(), dt)
            elif s.inspect.active:
                s.inspect.tick(s, {"I"}, set(), 0, 0, dt)
            elif s.ramp is not None:
                s.notify("Finish the descent before opening the menu.")
            else:
                self._open("field")
            return True
        if back or "Q" in pressed:
            if self.page == "confirm":
                self._open(self.back)
            elif self.page == "field":
                self.close()
            return True
        mouse = s.pc.get_mouse_position()
        hit = self._hit(mouse)
        before = self.index
        if mouse != self.last_mouse or "LeftMouseButton" in pressed:
            self.last_mouse = mouse
            if hit is not None:
                self.index = hit
        step = int(bool(pressed & {"Down","S"})) - int(bool(pressed & {"Up","W"}))
        self.index = (self.index + step) % len(self.OPTIONS[self.page])
        if "Enter" in pressed or (hit is not None and "LeftMouseButton" in pressed):
            self._activate()
        elif before != self.index:
            self._draw()
        return True

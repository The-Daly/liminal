"""PIE settings. Only explicit confirmation changes the session or saves a profile."""
from math import isfinite

import unreal as u

import pc_settings as prefs


class Settings:
    def __init__(self, session):
        self.s = session
        self.path = session.run._path.parent / "pc_settings.json"
        self.applied = prefs.defaults()
        self.notice = ""
        try:
            self.saved = prefs.load(self.path)
        except (ValueError, OSError) as exc:
            self.saved = prefs.defaults()
            self.notice = "Unreadable profile. Enter replaces it with the displayed settings."
            u.log_warning(f"PC settings: {exc}")
        self.pending = self.saved.copy()
        self.index = 0
        self.is_open = False
        self._overrides = set()
        self._tag = f"-setby=Preview -tag=LDSettings_{id(self):x}"
        self._look = None
        self._size = None
        self._rows = []
        self._counter = None
        self._duration = self._frames = 0
        self.benchmark = None
        self._repeat = 0.

    def _quality(self, name, level, *, restoring=False):
        # Only allow-listed sg.* variables and integer levels reach the console.
        cvar = prefs.GRAPHICS[name]
        get = u.SystemLibrary.get_console_variable_int_value
        world = (u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
                 if restoring else self.s.world)
        # UE's Preview priority has a tagged stack. Removing our entry reveals
        # the previous priority as well as the value, including editor presets.
        if level == prefs.INHERIT:
            if name in self._overrides:
                u.SystemLibrary.execute_console_command(world, f"UnsetCVar {cvar} {self._tag}")
                self._overrides.remove(name)
            return
        target = prefs.QUALITY.index(level)
        if get(cvar) != target:
            self._overrides.add(name)
            u.SystemLibrary.execute_console_command(world, f"SetCVar {cvar} {target} {self._tag}")
            if get(cvar) != target:
                raise RuntimeError(f"{name} rejected by engine")

    def _sensitivity(self, value):
        pc = self.s.pc
        if self._look is None:
            if value == "1.000":
                return
            # This pawn explicitly enables legacy scales. Preserve pitch sign.
            self._look = (pc.get_deprecated_input_yaw_scale(),
                          pc.get_deprecated_input_pitch_scale())
        pc.set_deprecated_input_yaw_scale(self._look[0]*float(value))
        pc.set_deprecated_input_pitch_scale(self._look[1]*float(value))

    def _inset(self, enabled):
        pc, hud = self.s.pc, self.s.hud
        size = (*pc.get_viewport_size(), u.WidgetLayoutLibrary.get_viewport_scale(pc)) if enabled else None
        if size == self._size:
            return
        inset = prefs.safe_inset(*size) if size else 0.
        for index in (hud.header, hud.inventory, hud.guide, hud.health, hud.info):
            hud.widgets[index][0].set_render_translation(u.Vector2D(inset, 0))
        for index in (hud.weapon, self._counter):
            if index is not None:
                hud.widgets[index][0].set_render_translation(u.Vector2D(-inset, 0))
        self._size = size

    def _apply(self, values):
        for name in prefs.GRAPHICS:
            if name in self._overrides or values[name] != prefs.INHERIT:
                self._quality(name, values[name])
        self._sensitivity(values[prefs.SENSITIVITY])
        self._inset(values[prefs.SAFE])

    def _confirm(self):
        try:
            values = prefs.validate(self.pending)
            self._apply(values)
            prefs.save(self.path, values)
        except Exception as exc:
            self.notice = "Could not apply settings. Check the log or press Q to cancel."
            u.log_warning(f"PC settings: {exc}")
            try:
                self._apply(self.applied)
            except Exception as rollback:
                u.log_warning(f"PC settings rollback: {rollback}")
            self._draw()
            return
        self.applied = values
        self.saved = values.copy()
        self.notice = ""
        self._dismiss()

    def _open(self):
        hud, pc = self.s.hud, self.s.pc
        if not self._rows:
            # Reuse the field terminal's DPI-aware, non-interactive viewport lines.
            gold, paper = (1., .76, .32), (.82, .88, .83)
            def line(x, y, width, height, size, color):
                return hud.line(pc, x, y, width, height, size, color, (.5, .5))

            self._title = line(-440, -313, 880, 47, 20, gold)
            for i in range(len(prefs.ROWS)):
                y = -266 + i*32
                self._rows.append((line(-440,y,490,32,15,paper), line(50,y,390,32,15,gold)))
            self._status = line(-440, 246, 880, 33, 14, paper)
            self._help = line(-440, 279, 880, 38, 15, gold)
        self.pending = self.saved.copy()
        self._repeat = 0.
        self._draw()
        pc.set_ignore_move_input(True)
        pc.set_ignore_look_input(True)
        self.is_open = True

    def _summary(self):
        if not self.benchmark:
            return "Left / Right: adjust     Hold Shift for 0.001 sensitivity steps"
        result = self.benchmark.result
        if not result:
            return f"Sampling gameplay   /   {self.benchmark.elapsed:.1f} of 60 s"
        return (f"Average {result['average']:.1f} FPS     1% low {result['low_1']:.1f}"
                f"     0.1% low {result['low_01']:.1f}     {result['frames']} frames")

    def _draw(self):
        hud = self.s.hud
        hud.set(self._title, "PC SETTINGS     /     FIELD SESSION")
        for i, (name, (left, right)) in enumerate(zip(prefs.ROWS, self._rows)):
            selected = i == self.index
            color = (.14,.092,.025) if selected else ((.019,.031,.03) if i%2 else (.01,.019,.018))
            for index in (left, right):
                hud.widgets[index][0].set_brush_color(u.LinearColor(*color, .99))
            hud.set(left, (">   " if selected else "     ") + name)
            if name == prefs.BENCH:
                value = "Stop" if self.benchmark and not self.benchmark.result else "Start"
            else:
                value = self.pending[name]
                if type(value) is bool:
                    value = "On" if value else "Off"
                if value != self.applied[name] and name in prefs.GRAPHICS:
                    value += "   *"
            hud.set(right, str(value))
        hud.set(self._status, self.notice or self._summary())
        action = "Benchmark" if prefs.ROWS[self.index] == prefs.BENCH else "Apply and save"
        hud.set(self._help, f"Up / Down: select      Enter: {action}      Q / F10: discard and close")

    def _dismiss(self):
        if not self.is_open:
            return
        self.is_open = False
        self.s.pc.set_ignore_look_input(False)
        self.s.pc.set_ignore_move_input(False)
        for index in (self._title, self._status, self._help, *(i for pair in self._rows for i in pair)):
            self.s.hud.set(index, "")
        self.pending = self.saved.copy()
        self.s.refresh = 0.
        self._display()

    def _display(self):
        line = []
        if self._duration:
            if self.applied[prefs.FPS]:
                line.append(f"{self._frames/self._duration:.1f} FPS")
            if self.applied[prefs.MS]:
                line.append(f"{1000*self._duration/self._frames:.2f} ms")
        if self.benchmark and self.benchmark.result is None:
            line.append(f"Test {self.benchmark.elapsed:.0f}/60 s")
        if line and self._counter is None:
            self._counter = self.s.hud.line(self.s.pc,-456,32,424,42,16,(1.,.82,.43),(1,0))
            self._size = None
            self._inset(self.applied[prefs.SAFE])
        if self._counter is not None:
            self.s.hud.set(self._counter, "    ".join(line))
        self._duration = self._frames = 0

    def tick(self, dt, pressed, held):
        if not self.is_open:
            if "F10" in pressed:
                self._open()
                return True
            if isfinite(dt) and dt > 0:
                if self.benchmark and self.benchmark.result is None:
                    self.benchmark.sample(dt)
                    if self.benchmark.result:
                        self.s.notify(self._summary())
                self._duration += dt
                self._frames += 1
                if self._duration >= .5:
                    self._display()
                    self._inset(self.applied[prefs.SAFE])
            return False

        if pressed.intersection(("Q", "F10")):
            self._dismiss()
        elif pressed.intersection(("Up", "Down")):
            self.index = (self.index + (1 if "Down" in pressed else -1)) % len(prefs.ROWS)
            self._draw()
        elif "Enter" in pressed:
            if prefs.ROWS[self.index] == prefs.BENCH:
                if self.pending != self.saved:
                    self.notice = "Apply or discard your draft before starting a benchmark."
                    self._draw()
                else:
                    self.benchmark = None if self.benchmark and not self.benchmark.result else prefs.Benchmark()
                    self.notice = ""
                    self._dismiss()
            else:
                self._confirm()
        else:
            key = prefs.ROWS[self.index]
            self._repeat -= dt
            arrows = pressed.intersection(("Left", "Right"))
            if not arrows and key == prefs.SENSITIVITY and self._repeat <= 0:
                arrows = held.intersection(("Left", "Right"))
            if arrows:
                self._repeat = .32 if arrows & pressed else .055
                prefs.adjust(self.pending, key, 1 if "Right" in arrows else -1,
                             bool(held.intersection(("LeftShift", "RightShift"))))
                self._draw()
        return True

    def close(self, *, world_gone=False):
        """Release only our overrides, even if the PIE viewport has gone away."""
        for name in tuple(self._overrides):
            try:
                self._quality(name, prefs.INHERIT, restoring=True)
            except Exception as exc:
                u.log_warning(f"PC settings restore {name}: {exc}")
        # A stale PIE wrapper can throw even on is_valid(). Only touch live actors.
        if not world_gone and u.SystemLibrary.is_valid(self.s.pc):
            self._dismiss()
            self._sensitivity("1.000")
            self._inset(False)
            if self._counter is not None:
                self.s.hud.set(self._counter, "")

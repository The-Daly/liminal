"""F9 field preferences for the local PIE session, separate from PC tuning."""
import unreal as u

from character_health import MAX_HP
from player_preferences import color_grade, health_text, horizontal_fov, load, save


_ROWS = (
    ("fov", "Vertical view"),
    ("health", "Health readout"),
    ("palette", "Field ink"),
    ("highlight", "Highlight pack actions"),
    ("postfx", "Personal PostFX"),
    ("saturation", "Saturation"),
    ("brightness", "Brightness"),
    ("grade", "Filter"),
    ("vision", "Color correction"),
    ("volume", "Overall sound"),
)
_INK = {"Paper": (1., 1., .95), "Ice": (.46, .88, 1.), "Amber": (1., .69, .19)}
_VISION = {
    "Deuteranope": ((.55, .84, 1.), (1., .72, .14)),
    "Protanope": ((.33, .9, 1.), (1., .93, .37)),
    "Tritanope": ((.49, 1., .88), (1., .55, .59)),
}


def _vision_support():
    # Slate correction affects the editor too. Only use it if we can restore
    # all four existing preview settings without changing the config object.
    try:
        editor = u.get_default_object(u.EditorStyleSettings)
        previous = tuple(editor.get_editor_property("color_vision_deficiency_" + field)
                         for field in ("preview_type", "severity", "correction",
                                       "correction_preview_with_deficiency"))
        modes = {key: getattr(u.ColorVisionDeficiency, key.upper()) for key in _VISION}
        return u.WidgetBlueprintLibrary.set_color_vision_deficiency_type, previous, modes
    except Exception:
        return None


class Preferences:
    def __init__(self, session):
        self.s = session
        self.path = session.run._path.parent / "player_preferences.json"
        self.saved = self.current = load(self.path)
        self.open = False
        self.index = 0
        self.lines = []
        self._projection = None
        self._last_grade = (1., (1., 1., 1.))
        self._camera = session.combat.camera
        self._original = {k: self._camera.get_editor_property(k)
                          for k in ("default_fov", "default_aspect_ratio")}
        self._vision = _vision_support()
        self._correcting = False
        self._mix = None
        self._master = u.load_asset("/Engine/EngineSounds/Master") if session.combat.sound.hum else None
        self._colors = {}
        hud = session.hud
        for index in (hud.header, hud.inventory, hud.guide, hud.health, hud.alert,
                      hud.info, hud.weapon, hud.reticle, hud.context.action, hud.context.mark,
                      hud.context.name):
            label = hud.widgets[index][1]
            self._colors[index] = label.get_editor_property("color_and_opacity").copy()
        self._grades = []
        for volume in u.GameplayStatics.get_all_actors_of_class(session.world, u.PostProcessVolume):
            settings = volume.get_editor_property("settings")
            for field in ("color_saturation", "color_gain"):
                enabled = settings.get_editor_property("override_" + field)
                if enabled or volume == session.actors.get("LD_Grade"):
                    self._grades.append((volume, field, enabled, settings.get_editor_property(field).copy()))
        self._preview()

    @property
    def highlight(self):
        return self.current.highlight

    @property
    def is_open(self):
        return self.open

    def health(self, text):
        return health_text(self.current.health, text, self.s.run.injuries.health.hp, MAX_HP)

    def _project(self):
        width, height = self.s.pc.get_viewport_size()
        if not width or not height or self.s.operator.active:
            return
        aspect = width / height
        combat = self.s.combat
        angle = horizontal_fov(self.current.fov, aspect, combat.aim, combat.weapon.aim_zoom)
        if self._projection != (angle, aspect):
            # Set both: MaintainYFOV otherwise converts using the old aspect.
            self._camera.set_editor_properties(dict(default_fov=angle, default_aspect_ratio=aspect))
            self._projection = angle, aspect

    def _grade(self, saturation, gain):
        if (saturation, gain) == self._last_grade:
            return
        for volume, field, enabled, base in self._grades:
            settings = volume.get_editor_property("settings")
            if field == "color_gain":
                changed = gain != (1., 1., 1.)
                value = u.Vector4(base.x*gain[0], base.y*gain[1], base.z*gain[2], base.w)
            else:
                changed = saturation != 1.
                value = u.Vector4(base.x, base.y, base.z, base.w*saturation)
            settings.set_editor_property("override_" + field, enabled or changed)
            settings.set_editor_property(field, value if changed else base)
            volume.set_editor_property("settings", settings)
        self._last_grade = saturation, gain

    def _palette(self, palette, vision):
        if self._vision:
            apply, previous, modes = self._vision
            if vision in modes:
                apply(modes[vision], 8., True, False)
                self._correcting = True
            elif self._correcting:
                apply(*previous)
                self._correcting = False
        hud = self.s.hud
        for index, original in self._colors.items():
            warning = index in (hud.health, hud.alert, hud.context.action, hud.context.mark)
            color = _INK.get(palette) if not warning else None
            if not self._vision and vision in _VISION:
                color = _VISION[vision][int(warning)]
            tint = original
            if color:
                tint = u.SlateColor()
                tint.set_editor_property("specified_color", u.LinearColor(*color, 1.))
            hud.widgets[index][1].set_color_and_opacity(tint)

    def _sound(self, volume):
        if not self._master:
            return
        audio = u.GameplayStatics
        if volume == 100:
            if self._mix:
                audio.pop_sound_mix_modifier(self.s.world, self._mix)
                self._mix = None
            return
        if not self._mix:
            self._mix = u.new_object(u.SoundMix, outer=self.s.pc)
            audio.push_sound_mix_modifier(self.s.world, self._mix)
        audio.set_sound_mix_class_override(self.s.world, self._mix, self._master,
                                           volume/100, 1., .08, True)

    def _preview(self):
        self._project()
        self._grade(*color_grade(self.current))
        self._palette(self.current.palette, self.current.vision)
        self._sound(self.current.volume)
        self.s.refresh = 0

    def _draw(self, message=""):
        hud = self.s.hud
        gold, paper = (1., .65, .19), (.85, .9, .84)
        if not self.lines:
            def line(x, y, w, h, size, color):
                index = hud.line(hud.pc, x, y, w, h, size, color, (1, .5))
                self.lines.append(index)
                return index

            self.title = line(-532, -298, 500, 50, 18, gold)
            self.rows = []
            for i in range(len(_ROWS)):
                y = -244+i*47
                self.rows.append((line(-532, y, 290, 45, 15, paper),
                                  line(-240, y, 208, 45, 15, gold)))
            self.help = line(-532, 228, 500, 68, 14, paper)
        hud.set(self.title, "F9    /    FIELD PREFERENCES")
        for i, (key, caption) in enumerate(_ROWS):
            label, value = self.rows[i]
            selected = i == self.index
            bg = (.16, .092, .025) if selected else (.012, .024, .022)
            for index in (label, value):
                hud.widgets[index][0].set_brush_color(u.LinearColor(*bg, .96))
            if key == "vision" and not self._vision:
                caption = "HUD color vision"
            setting = getattr(self.current, key)
            text = str(setting)
            if isinstance(setting, bool):
                text = "On" if setting else "Off"
            elif key == "fov":
                text += " deg"
            elif key in ("brightness", "volume", "saturation"):
                text += "%"
            if key == "volume" and not self._master:
                text = "No audio"
            elif key in ("postfx", "brightness", "saturation", "grade") and not self._grades:
                text = "Unavailable"
            elif key in ("brightness", "saturation", "grade") and not self.current.postfx:
                text = "Bypassed"
            hud.set(label, (">  " if selected else "    ") + caption)
            hud.set(value, text)
        hud.set(self.help, (message or "Up / Down   Select      Left / Right   Preview") +
                "\nEnter   Apply                Q   Cancel")

    def _dismiss(self):
        if self.open:
            self.open = False
            for index in self.lines:
                self.s.hud.set(index, "")
            self.s.pc.set_ignore_look_input(False)
            self.s.pc.set_ignore_move_input(False)

    def tick(self, dt, pressed, held):
        self._project()
        if not self.open:
            if "F9" not in pressed:
                return False
            if (getattr(getattr(self.s, "settings", None), "is_open", False)
                    or self.s.terminal or self.s.transit or self.s.operator.active or self.s.inspect.active
                    or self.s.ramp is not None or self.s.return_at):
                return False
            self.open = True
            self.s.pc.set_ignore_move_input(True)
            self.s.pc.set_ignore_look_input(True)
            self._draw()
        elif "Q" in pressed or "F9" in pressed:
            self.current = self.saved
            self._preview()
            self._dismiss()
        elif "Enter" in pressed:
            try:
                save(self.path, self.current)
            except OSError:
                self._draw("Save failed. Retry or cancel.")
            else:
                self.saved = self.current
                self._dismiss()
        elif pressed.intersection(("Up", "Down", "Left", "Right")):
            self.index = (self.index + ("Down" in pressed) - ("Up" in pressed)) % len(_ROWS)
            key = _ROWS[self.index][0]
            delta = ("Right" in pressed) - ("Left" in pressed)
            disabled = ((key == "volume" and not self._master)
                        or (key == "postfx" and not self._grades)
                        or (key in ("brightness", "saturation", "grade")
                            and not (self._grades and self.current.postfx)))
            if delta and not disabled:
                self.current = self.current.step(key, delta)
                self._preview()
            self._draw()
        return True

    def close(self, *, world_gone=False):
        """The editor can tear down the PIE world before the next Slate callback."""
        if self._correcting:
            apply, previous, _ = self._vision
            apply(*previous)
            self._correcting = False
        if world_gone or not u.SystemLibrary.is_valid(self.s.pc):
            return
        self._palette("Field", "Off")
        self._dismiss()
        self._sound(100)
        self._grade(1., (1., 1., 1.))
        self._camera.set_editor_properties(self._original)

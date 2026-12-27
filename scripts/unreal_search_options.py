"""Optional search treatments for the rendered review. No changes to key handling."""
import unreal as u


INK = (.007, .013, .015, .93)
WHITE = (.93, .94, .89, 1.)
ORANGE = (1., .41, .12, 1.)
CLEAR = (0., 0., 0., 0.)


class SearchOptions:
    def __init__(self, hud):
        self.hud = hud
        self.parts = []
        self.name = self.action = None
        self.style = None

    def _piece(self, x, y, w, h, fill, text="", size=14, color=WHITE, center=False, angle=0):
        index = self.hud.line(self.hud.pc, x, y, w, h, size, color[:3], (.5, .5))
        panel, label = self.hud.widgets[index]
        panel.set_padding(u.Margin())
        panel.set_brush_color(u.LinearColor(*fill))
        if center:
            panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)
        if angle:
            panel.set_render_transform_angle(angle)
        if fill == CLEAR:
            label.set_shadow_color_and_opacity(u.LinearColor(0., 0., 0., .86))
            label.set_shadow_offset(u.Vector2D(1., 1.))
        label.set_text(text)
        self.parts.append(index)
        return label

    def _pin(self, x, y, accent):
        self._piece(x-6, y-6, 12, 12, INK, angle=45)
        self._piece(x-3, y-3, 6, 6, accent, angle=45)

    def _focus(self):
        self._pin(0, 0, WHITE)
        self._piece(26, -17, 34, 34, WHITE, "E", 15, INK, True)
        self.action = self._piece(71, -20, 190, 36, CLEAR, size=18)
        self.name = self._piece(71, 13, 280, 27, CLEAR, size=13)

    def _strip(self):
        self._piece(-5, -1, 10, 2, WHITE)
        self._piece(-1, -5, 2, 10, WHITE)
        self._piece(-224, 0, 448, 62, INK)
        self._piece(-224, 0, 4, 62, ORANGE)
        self._piece(-207, 13, 36, 36, ORANGE, "E", 16, INK, True)
        self.action = self._piece(-157, 0, 102, 62, CLEAR, size=15, color=ORANGE)
        self._piece(-46, 15, 1, 32, (.28, .29, .24, .9))
        self.name = self._piece(-25, 0, 246, 62, CLEAR, size=15)

    def select(self, style):
        for index in self.parts:
            self.hud.viewport.remove_widget(self.hud.widgets[index][0])
        self.parts.clear()
        self.style = style
        {"FOCUS": self._focus, "STRIP": self._strip}[style]()

    def show(self, action="", name="", **kwargs):
        self._last = (action, name)
        action = action.removeprefix("E) ")
        if not self.style:
            return
        visible = bool(action)
        if visible:
            self.action.set_text(action.upper() if self.style != "FOCUS" else action)
            self.name.set_text(name)
        dx = dy = 0
        width, height = self.hud.pc.get_viewport_size()
        dpi = u.WidgetLayoutLibrary.get_viewport_scale(self.hud.pc)
        for i, index in enumerate(self.parts):
            panel = self.hud.widgets[index][0]
            if self.style == "STRIP" and i >= 2:
                dy = height*.29/dpi
            panel.set_render_translation(u.Vector2D(dx, dy))
            panel.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE if visible else u.SlateVisibility.COLLAPSED)

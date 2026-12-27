"""Transparent field interaction cue. The caller supplies the binding and verb."""
import unreal as u


class ContextPrompt:
    def __init__(self, hud):
        self.hud = hud
        self._last = None

        def line(width, height, y, size, color, anchor_y=.81):
            index = hud.line(hud.pc, -width/2, y, width, height, size, color, (.5, anchor_y))
            panel, label = hud.widgets[index]
            panel.set_padding(u.Margin())
            panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)
            panel.set_brush_color(u.LinearColor(0, 0, 0, 0))
            label.set_shadow_color_and_opacity(u.LinearColor(0, 0, 0, .96))
            label.set_shadow_offset(u.Vector2D(1, 1))
            return index

        # A shared anchor keeps the baseline gap in DPI-scaled Slate units.
        self.action = line(860, 36, -36, 19, (1., .62, .105))
        self.name = line(860, 32, 0, 17, (1., .72, .24))
        self.mark = line(64, 24, -12, 11, (1., .60, .09), .5)
        self.show()

    def show(self, action="", name=""):
        """For example: show("E) Open", "Filing Cabinet"). Call show() to clear."""
        action = (action or "").strip()
        name = (name or "").strip() if action else ""
        if self._last == (action, name):
            return
        self.hud.set(self.action, action)
        self.hud.set(self.name, name)
        self.hud.set(self.mark, "[ x ]" if action else "")
        self._last = (action, name)

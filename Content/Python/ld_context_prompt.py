"""A small survey marker beside the focused surface. No persistent HUD panel."""
import unreal as u


class ContextPrompt:
    def __init__(self, hud):
        self.hud = hud
        self._last = None
        self.parts = []
        self.bindings = {}

        def piece(x, y, w, h, fill, size=1, ink=(.93, .94, .90), center=False, angle=0):
            index = hud.line(hud.pc, x, y, w, h, size, ink, (.5, .5))
            panel, label = hud.widgets[index]
            panel.set_padding(u.Margin())
            panel.set_brush_color(u.LinearColor(*fill))
            if center:
                panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)
            if angle:
                panel.set_render_transform_angle(angle)
            self.parts.append(index)
            return index

        clear = (0., 0., 0., 0.)
        mint = (.39, .90, .79, 1.)
        ink = (.006, .015, .016, .91)
        piece(-6, -6, 12, 12, ink, angle=45)
        piece(-3, -3, 6, 6, mint, angle=45)
        piece(0, -19, 54, 1.5, mint, angle=-45)
        piece(46, -38, 26, 1.5, mint)
        piece(71, -74, 300, 74, ink)
        piece(71, -74, 3, 74, mint)
        self.name = piece(87, -70, 280, 31, clear, 15)
        self.mark = piece(87, -34, 40, 23, (.075, .18, .16, 1.), 12, mint[:3], True)
        self.action = piece(137, -38, 229, 30, clear, 13, mint[:3])
        self.track = piece(74, -3, 297, 3, mint)
        hud.widgets[self.track][0].set_render_transform_pivot(u.Vector2D(0, .5))
        self.show()

    def show(self, action="", name="", *, anchor=None, progress=None):
        """Use a world point for stationary props; otherwise follow the sight line."""
        action = (action or "").strip()
        name = (name or "").strip() if action else ""
        if self._last != (action, name):
            self._last = action, name
            if action:
                # Some station counters have both a primary and a secondary key.
                primary, *extra = action.split("    ")
                key, _, verb = primary.partition(") ")
                cap = self.bindings.get(key, key) if verb else ""
                verb = verb or primary
                for item in extra:
                    shortcut, _, label = item.partition(") ")
                    verb += "   /   " + self.bindings.get(shortcut, shortcut) + "  " + label
                self.hud.set(self.mark, cap)
                self.hud.set(self.action, verb)
                self.hud.set(self.name, name)
            else:
                for index in self.parts:
                    self.hud.widgets[index][0].set_visibility(u.SlateVisibility.COLLAPSED)
        if not action:
            return
        dx = dy = 0.
        pc = self.hud.pc
        if anchor is not None:
            point = pc.project_world_location_to_screen(anchor, True)
            if point is not None:
                width, height = pc.get_viewport_size()
                scale = max(.01, u.WidgetLayoutLibrary.get_viewport_scale(pc))
                dx = max(-width/2/scale+12, min(width/2/scale-380, (point.x-width/2)/scale))
                dy = max(-height/2/scale+84, min(height/2/scale-12, (point.y-height/2)/scale))
        for index in self.parts:
            panel, label = self.hud.widgets[index]
            visible = index != self.track or progress is not None
            if index == self.mark and not str(label.get_text()):
                visible = False
            panel.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE if visible else u.SlateVisibility.COLLAPSED)
            panel.set_render_translation(u.Vector2D(dx, dy))
        if progress is not None:
            self.hud.widgets[self.track][0].set_render_scale(u.Vector2D(max(0., min(1., progress)), 1.))

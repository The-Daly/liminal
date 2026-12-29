"""A small survey marker beside the focused surface. No persistent HUD panel."""
import unreal as u


def _project(pc, anchor):
    # Use the rendered player view (including lean, roll and ADS), not control
    # rotation or the pawn's eye. The widgets occupy the full game viewport.
    point = pc.project_world_location_to_screen(anchor, False)
    if point is None:
        return None
    width, height = pc.get_viewport_size()
    scale = max(.01, u.WidgetLayoutLibrary.get_viewport_scale(pc))
    if not (0 <= point.x < width and 0 <= point.y < height):
        return None
    x, y = (point.x - width/2)/scale, (point.y - height/2)/scale
    # Flip the card and leader instead of clamping the diamond off its surface.
    return x, y, (width - point.x)/scale < 380, point.y/scale < 84


class ContextPrompt:
    def __init__(self, hud):
        self.hud = hud
        self._last = None
        self.fitted = ()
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
        self.pin = (piece(-6, -6, 12, 12, ink, angle=45),
                    piece(-3, -3, 6, 6, mint, angle=45))
        self.stem = piece(0, -19, 54, 1.5, mint, angle=-45)
        self.elbow = piece(46, -38, 26, 1.5, mint)
        self.riser = piece(45, -203, 1.5, 166, mint)
        piece(71, -74, 300, 74, ink)
        piece(71, -74, 3, 74, mint)
        self.name = piece(87, -70, 280, 31, clear, 15)
        self.mark = piece(87, -34, 40, 23, (.075, .18, .16, 1.), 12, mint[:3], True)
        self.action = piece(137, -38, 229, 30, clear, 13, mint[:3])
        self.track = piece(74, -3, 297, 3, mint)
        # Raised weapon prompts have room below the keycap, above the item.
        self.mount_rows = []
        for y in (2, 31, 60):
            self.mount_rows.append((
                piece(71, y, 85, 28, (.027, .064, .061, .96), 11, mint[:3], True),
                piece(156, y, 215, 28, ink, 13),
            ))
        self.mount_index = {widget: i for i, row in enumerate(self.mount_rows) for widget in row}
        hud.widgets[self.track][0].set_render_transform_pivot(u.Vector2D(0, .5))
        self.show()

    def show(self, action="", name="", *, anchor=None, progress=None, raised=False, fitted=()):
        """Use a world point for stationary props; otherwise follow the sight line."""
        action = (action or "").strip()
        placement = (0., 0., False, False)
        if action and anchor is not None:
            placement = _project(self.hud.pc, anchor)
            if placement is None:
                action = ""
        name = (name or "").strip() if action else ""
        fitted = fitted if action and raised else ()
        if fitted != self.fitted:
            self.fitted = fitted
            for (slot, part), (mount, title) in zip(self.mount_rows, fitted):
                self.hud.set(slot, mount.upper())
                self.hud.set(part, "   " + title)
        if self._last != (action, name):
            self._last = action, name
            if action:
                # Some station counters have both a primary and a secondary key.
                primary, *extra = action.split("    ")
                key, _, verb = primary.partition(") ")
                # Legacy site labels may still say E. Only resolve the world
                # keycap here; panel commands and the original action stay intact.
                if key == "E":
                    key = "F"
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
        x, y, left, below = placement
        for index in self.parts:
            panel, label = self.hud.widgets[index]
            visible = index != self.track or progress is not None
            if index in self.mount_index:
                visible = self.mount_index[index] < len(fitted)
            if index == self.riser:
                visible = raised
            if index == self.mark and not str(label.get_text()):
                visible = False
            panel.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE if visible else u.SlateVisibility.COLLAPSED)
            # Mirror each leader segment about the pin. Translate the whole
            # 300 x 74 card as one piece so text and progress stay upright.
            dx = dy = 0.
            if index == self.stem:
                panel.set_render_transform_angle(45 if left != below else -45)
                dx, dy = -54, 36.5
            elif index == self.elbow:
                dx, dy = -118, 74.5
            elif index not in self.pin:
                dx, dy = -442, 74
            if raised and index not in (*self.pin, self.stem, self.riser):
                y_offset = -165
            else:
                y_offset = 0
            panel.set_render_translation(u.Vector2D(x + (dx if left else 0), y + y_offset + (dy if below else 0)))
        if progress is not None:
            self.hud.widgets[self.track][0].set_render_scale(u.Vector2D(max(0., min(1., progress)), 1.))

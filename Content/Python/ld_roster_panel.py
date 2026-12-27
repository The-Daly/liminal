"""Operator fitting-room contact sheet. Input and the live model belong to OperatorView."""
from textwrap import shorten

import unreal as u
from operator_roster import ROSTER


COAL = (.005, .011, .012)
INK = (.011, .024, .025)
TEAL = (.025, .070, .067)
EDGE = (.046, .087, .083)
OYSTER = (.91, .92, .83)
ASH = (.55, .68, .63)
MINT = (.32, .93, .69)
CENTER = (.5, .5)


class RosterPanel:
    # Centre-relative Slate units. The live camera is centred at +408.
    TOGGLE = (48, 405, 190, 60)
    CANCEL = (244, 405, 166, 60)
    CONFIRM = (416, 405, 352, 60)

    def __init__(self, hud):
        self.hud = hud
        self.pc = hud.pc
        self.cards = []
        self._frames = []
        self._nodes = []
        self._targets = {}
        self._fit = None
        self._state = None

    def _track(self, widget, rect):
        x, y, w, h = rect
        self._nodes.append((widget, x+w/2, y+h/2))

    def _line(self, rect, text=" ", size=1, ink=OYSTER, base=COAL, align="left"):
        index = self.hud.line(self.pc, *rect, size, ink, CENTER)
        panel, label = self.hud.widgets[index]
        panel.set_brush_color(u.LinearColor(*base, 1))
        panel.set_padding(u.Margin())
        if align == "center":
            panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)
        elif align == "right":
            panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_RIGHT)
        label.set_text(text)
        self._track(panel, rect)
        return index

    def _photo(self, person, rect):
        image = u.new_object(u.Image, outer=self.pc)
        self.cards.append(image)
        point = u.Vector2D(*CENTER)
        slot = u.GameViewportWidgetSlot()
        slot.set_editor_property("anchors", u.Anchors(point, point))
        x, y, w, h = rect
        slot.set_editor_property("offsets", u.Margin(left=x, top=y, right=w, bottom=h))
        image.set_visibility(u.SlateVisibility.COLLAPSED)
        if not self.hud.viewport.add_widget(image, slot):
            raise RuntimeError("Could not mount operator portrait: " + person.key)
        self._track(image, rect)

    def _build(self):
        line = self._line
        line((-830, -465, 735, 930))
        line((-812, -446, 4, 32), base=MINT)
        line((-795, -453, 440, 46), "Operator roster", 23)
        self._file = line((-345, -451, 232, 42), " ", 14, MINT, COAL, "right")
        for i, person in enumerate(ROSTER):
            row, col = divmod(i, 5)
            x, y = -812+142*col, -394+166*row
            rect = (x, y, 132, 158)
            self._targets[i] = rect
            initials = "".join(word[0] for word in person.name.split())
            frame = line(rect, initials, 19, COAL, EDGE, "center")
            self._photo(person, (x+2, y+2, 128, 128))
            surname = person.name.rsplit(" ", 1)[-1].upper()
            caption = line((x+2, y+130, 128, 26), surname, 12, OYSTER, INK, "center")
            self._frames.append((frame, caption))

        line((-812, 430, 416, 31), "Arrow keys    Browse        J / K    Rotate", 13, ASH)
        self._saved = line((-396, 430, 284, 31), " ", 12, MINT, COAL, "right")

        line((48, 325, 720, 74))
        line((48, 325, 4, 74), base=MINT)
        self._name = line((70, 332, 402, 60), " ", 24)
        self._height = line((472, 332, 274, 60), " ", 16, ASH, COAL, "right")
        self._toggle = line(self.TOGGLE, " ", 15, OYSTER, TEAL, "center")
        line(self.CANCEL, "[O]   Cancel", 15, OYSTER, INK, "center")
        line(self.CONFIRM, "[E / Enter]    Confirm", 17, COAL, MINT, "center")
        self._targets.update(toggle=self.TOGGLE, cancel=self.CANCEL, confirm=self.CONFIRM)
        self._error = line((48, 277, 720, 42), " ", 13, (1., .74, .57), COAL, "center")

    def _resize(self):
        width, height = self.pc.get_viewport_size()
        dpi = u.WidgetLayoutLibrary.get_viewport_scale(self.pc)
        if width <= 0 or height <= 0 or dpi <= 0:
            return None
        fit = min(1., width/(1720*dpi), height/(990*dpi))
        if fit != self._fit:
            # Like the field pack, scale each widget around its own centre
            # and translate that centre around the viewport midpoint.
            self._fit = fit
            for widget, cx, cy in self._nodes:
                widget.set_render_scale(u.Vector2D(fit, fit))
                widget.set_render_translation(u.Vector2D(cx*(fit-1), cy*(fit-1)))
        return width/2, height/2, dpi*fit

    def show(self, i, saved_key, close, error=""):
        if not self.cards:
            self._build()
        self._resize()
        state = (i, saved_key, close, error)
        if state == self._state:
            return
        if self._state is None:
            for widget, _, _ in self._nodes:
                widget.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
            # The contact sheet shows every card. Rebind once per opening,
            # never on cursor movement or changes to the live camera.
            for image, person in zip(self.cards, ROSTER):
                texture = u.load_asset("/Game/Expedition/Roster/T_LD_Card_" + person.key)
                if texture:
                    image.set_brush_from_texture(texture, False)
                else:
                    image.set_visibility(u.SlateVisibility.COLLAPSED)  # Show initials.
        self._state = state
        saved_name = ""
        for j, (frame, caption) in enumerate(self._frames):
            saved = ROSTER[j].key == saved_key
            if saved:
                saved_name = ROSTER[j].name
            edge = MINT if j == i else EDGE
            fill = TEAL if j == i or saved else INK
            self.hud.widgets[frame][0].set_brush_color(u.LinearColor(*edge, 1))
            self.hud.widgets[caption][0].set_brush_color(u.LinearColor(*fill, 1))
        person = ROSTER[i]
        self.hud.set(self._file, f"FILE    {i+1:02d}   /   {len(ROSTER):02d}")
        self.hud.set(self._saved, "On file:  " + saved_name if saved_name else "No operator saved")
        self.hud.set(self._name, person.name)
        self.hud.set(self._height, person.look.describe("height"))
        self.hud.set(self._toggle, "[Q]   " + ("Full body" if close else "Portrait"))
        self.hud.set(self._error, shorten(error, width=65, placeholder="...") if error else "")

    def hide(self):
        if self._state is not None:
            for widget, _, _ in self._nodes:
                widget.set_visibility(u.SlateVisibility.COLLAPSED)
            for image in self.cards:
                image.set_brush(u.SlateBrush())
            self._state = None

    def hit(self):
        if self._state is None:
            return None
        view = self._resize()
        mouse = self.pc.get_mouse_position()
        if not view or not mouse:
            return None
        cx, cy, scale = view
        x, y = (mouse[0]-cx)/scale, (mouse[1]-cy)/scale
        for target, (left, top, w, h) in self._targets.items():
            if left <= x < left+w and top <= y < top+h:
                return target
        return None

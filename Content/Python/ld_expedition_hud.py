"""PIE-only UMG field overlay, attached to the player's game viewport."""
from textwrap import wrap
import unreal as u


class FieldHUD:
    def __init__(self, pc):
        self.viewport = u.get_engine_subsystem(u.GameViewportSubsystem)
        self.widgets = []
        self.header = self.line(pc, 32, 32, 905, 49, 19, (.91,.76,.38))
        self.inventory = self.line(pc, 32, 81, 905, 43, 16, (.78,.87,.82))
        self.guide = self.line(pc, 32, 124, 905, 43, 16, (.71,.81,.87))
        self.health = self.line(pc, 32, 167, 905, 43, 15, (.90,.79,.62))
        self.info = self.line(pc, 32, -93, 1280, 55, 17, (1,.88,.56), (0,1))
        self.prompt = self.line(pc, -268, 114, 536, 53, 19, (1,.91,.57), (.5,.5))
        self.alert = self.line(pc, -268, 177, 536, 53, 19, (1,.38,.21), (.5,.5))
        self.weapon = self.line(pc, -704, -154, 672, 52, 18, (1,.84,.52), (1,1))
        self.reticle = self.line(pc, -24, -24, 48, 48, 17, (1,.86,.49), (.5,.5))
        panel, _ = self.widgets[self.reticle]
        self.widgets[self.reticle][1].set_shadow_color_and_opacity(u.LinearColor(0,0,0,1))
        self.widgets[self.reticle][1].set_shadow_offset(u.Vector2D(1.5,1.5))
        panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)
        panel.set_padding(u.Margin())
        panel.set_brush_color(u.LinearColor(0,0,0,0))
        self.set(self.weapon,"")
        self.set(self.reticle,"")
        self.terminal = []
        for x,y,w,h in [(-580,-274,1160,64),(-580,-210,1160,52),
                        *[(-580,-158+i*51,580,51) for i in range(7)],
                        (0,-158,580,65),(0,-93,580,47),(0,-46,580,49),
                        (0,3,580,130),(0,133,580,66),(-580,199,1160,64)]:
            index = self.line(pc,x,y,w,h,20,(.8,.87,.81),(.5,.5))
            self.terminal.append(index)
            self.set(index,"")

    def line(self, pc, x,y,w,h,size,color,anchor=(0,0)):
        panel = u.new_object(u.Border, outer=pc)
        panel.set_brush_color(u.LinearColor(.008,.014,.014,.87))
        panel.set_padding(u.Margin(left=18, top=4, right=12, bottom=4))
        panel.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER)
        panel.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
        label = u.new_object(u.TextBlock, outer=panel)
        font = label.get_editor_property("font")
        font.set_editor_property("size", size)
        label.set_font(font)
        tint = u.SlateColor()
        tint.set_editor_property("specified_color", u.LinearColor(*color,1))
        label.set_color_and_opacity(tint)
        panel.add_child(label)
        point = u.Vector2D(*anchor)
        slot = u.GameViewportWidgetSlot()
        slot.set_editor_property("anchors", u.Anchors(point, point))
        slot.set_editor_property("offsets", u.Margin(left=x,top=y,right=w,bottom=h))
        if not self.viewport.add_widget(panel,slot):
            raise RuntimeError("Field HUD could not join the viewport")
        self.widgets.append((panel,label))
        return len(self.widgets)-1

    def set(self, index, value):
        panel,label = self.widgets[index]
        panel.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE if value else u.SlateVisibility.COLLAPSED)
        label.set_text(value)

    def show_terminal(self, terminal):
        if not terminal:
            for index in self.terminal:
                self.set(index,"")
            return
        header, title, items, details, prompt = terminal.display()
        if len(details) >= 4:
            details[3] = "\n".join(wrap(details[3],34))
        values = [header,title,*items,*([" "]*(7-len(items))),*details,*([" "]*(5-len(details))),prompt]
        for i,(index,value) in enumerate(zip(self.terminal,values)):
            panel, label = self.widgets[index]
            active = value.startswith(">  ")
            base = (.23,.14,.032) if active else (.018,.043,.047) if i in (0,9,14) else (.008,.014,.014)
            panel.set_brush_color(u.LinearColor(*base,.97))
            ink = (1,.78,.32) if active or i in (0,1,9,13) else (.8,.87,.81)
            tint = u.SlateColor()
            tint.set_editor_property("specified_color", u.LinearColor(*ink,1))
            label.set_color_and_opacity(tint)
            self.set(index,value)

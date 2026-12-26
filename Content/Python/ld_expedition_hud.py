"""PIE-only UMG field overlay, attached to the player's game viewport."""
import unreal as u


class FieldHUD:
    def __init__(self, pc):
        self.viewport = u.get_engine_subsystem(u.GameViewportSubsystem)
        self.widgets = []
        self.header = self.line(pc, 32, 32, 905, 49, 19, (.91,.76,.38))
        self.inventory = self.line(pc, 32, 81, 905, 43, 16, (.78,.87,.82))
        self.guide = self.line(pc, 32, 124, 905, 43, 16, (.71,.81,.87))
        self.info = self.line(pc, 32, -93, 1280, 55, 17, (1,.88,.56), (0,1))
        self.prompt = self.line(pc, -268, 114, 536, 53, 19, (1,.91,.57), (.5,.5))
        self.alert = self.line(pc, -268, 177, 536, 53, 19, (1,.38,.21), (.5,.5))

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

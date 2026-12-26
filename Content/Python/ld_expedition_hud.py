"""PIE-only UMG field overlay, attached to the player's game viewport."""
from textwrap import wrap
import unreal as u


class FieldHUD:
    GRID_X, GRID_Y = -630, -240
    CELL_W, CELL_H = 200, 160

    def __init__(self, pc):
        self.pc = pc
        self.pack_open = False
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

    def make_pack(self):
        self.pack_text = []
        self.pack_images = []
        self.icons = {}

        def label(x, y, w, h, size, tint, base=(.012,.023,.023)):
            index = self.line(self.pc, x,y,w,h,size,tint,(.5,.5))
            self.pack_text.append(index)
            self.widgets[index][0].set_brush_color(u.LinearColor(*base,.99))
            return index

        def icon(x, y, w, h):
            item = u.new_object(u.Image, outer=self.pc)
            point = u.Vector2D(.5,.5)
            slot = u.GameViewportWidgetSlot()
            slot.set_editor_property("anchors", u.Anchors(point,point))
            slot.set_editor_property("offsets", u.Margin(left=x,top=y,right=w,bottom=h))
            if not self.viewport.add_widget(item,slot):
                raise RuntimeError("Could not mount pack illustration")
            self.pack_images.append(item)
            return item

        gold, paper = (1,.74,.26), (.79,.87,.8)
        self.pack_bg = label(-646,-316,1292,632,1,paper,(.004,.008,.008))
        self.pack_title = label(-630,-302,1260,54,22,gold,(.025,.05,.047))
        self.pack_help = label(-630,248,1260,54,19,paper,(.025,.05,.047))
        self.cells = []
        for i in range(12):
            x = self.GRID_X + i%4*self.CELL_W
            y = self.GRID_Y + i//4*self.CELL_H
            tile = label(x,y,194,154,16,gold)
            panel = self.widgets[tile][0]
            panel.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_BOTTOM)
            panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_RIGHT)
            self.cells.append((tile,icon(x+13,y+4,168,118)))
        self.pack_side = label(173,-240,457,474,1,paper)
        self.bag = icon(242,-232,320,225)
        self.item_name = label(173,0,457,50,21,gold,(.042,.066,.054))
        self.item_value = label(173,50,457,46,16,paper)
        self.item_desc = label(173,96,457,138,15,paper)

    def pack_hit(self):
        mouse = self.pc.get_mouse_position()
        if not mouse:
            return None
        width,height = self.pc.get_viewport_size()
        scale = u.WidgetLayoutLibrary.get_viewport_scale(self.pc)
        col, dx = divmod((mouse[0]-width/2)/scale-self.GRID_X, self.CELL_W)
        row, dy = divmod((mouse[1]-height/2)/scale-self.GRID_Y, self.CELL_H)
        if 0 <= col < 4 and 0 <= row < 3 and dx < 194 and dy < 154:
            return int(row*4+col)

    def picture(self, widget, key):
        if key:
            if key not in self.icons:
                self.icons[key] = u.load_asset("/Game/Expedition/PackIcons/" + key)
            widget.set_brush_from_texture(self.icons[key], False)
        widget.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE if key else u.SlateVisibility.COLLAPSED)

    def draw_pack(self, terminal):
        if not hasattr(self,"pack_text"):
            self.make_pack()
        grid = terminal.layout
        header, _, _, details, prompt = terminal.display()
        self.set(self.pack_bg," ")
        self.set(self.pack_side," ")
        self.set(self.pack_title,header)
        self.set(self.pack_help,prompt)
        self.picture(self.bag,terminal.run._inventory.backpack.role)
        for i, (index,picture) in enumerate(self.cells):
            row = grid.cells[i]
            base = (.23,.132,.026) if i==grid.cursor else (.044,.19,.16) if i==grid.held else (
                (.042,.056,.047) if row else (.013,.022,.022))
            self.widgets[index][0].set_brush_color(u.LinearColor(*base,1))
            self.set(index,("MOVE   " if i==grid.held else "") + (f"x{row.quantity}" if row else " "))
            self.picture(picture,row.key if row else None)
        self.set(self.item_name,details[0])
        self.set(self.item_value,details[2] if len(details)>2 else " ")
        self.set(self.item_desc,"\n".join(wrap(details[3],39)) if len(details)>3 else " ")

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
        opened = bool(terminal and terminal.layout)
        if self.pack_open != opened:
            self.pack_open = opened
            self.pc.show_mouse_cursor = opened
            self.pc.set_ignore_look_input(opened)
            if not opened:
                for index in self.pack_text:
                    self.set(index,"")
                for image in self.pack_images:
                    self.picture(image,None)
        if opened:
            self.draw_pack(terminal)
            return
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

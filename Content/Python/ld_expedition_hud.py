"""PIE-only UMG field overlay, attached to the player's game viewport."""
from textwrap import wrap
import unreal as u
from ld_context_prompt import ContextPrompt
from ld_pack_view import PackViewMixin, WEAPON_ART
from field_attachments import ATTACHMENTS


class FieldHUD(PackViewMixin):
    def __init__(self, pc):
        self.pc = pc
        self.pack_open = False
        self.operator_portrait = None
        self.highlight = True
        self.terminal_open = False
        self.viewport = u.get_engine_subsystem(u.GameViewportSubsystem)
        self.widgets = []
        self.station_alpha = 1.
        self.header = self.line(pc, 32, 32, 905, 49, 19, (.91,.76,.38))
        self.inventory = self.line(pc, 32, 81, 905, 43, 16, (.78,.87,.82))
        self.guide = self.line(pc, 32, 124, 905, 43, 16, (.71,.81,.87))
        self.health = self.line(pc, 32, 167, 905, 43, 15, (.90,.79,.62))
        self.info = self.line(pc, 32, -93, 1280, 55, 17, (1,.88,.56), (0,1))
        self.prompt = self.line(pc, -268, 114, 536, 53, 19, (1,.91,.57), (.5,.5))
        self.alert = self.line(pc, -268, 177, 536, 53, 19, (1,.38,.21), (.5,.5))
        # Leave the lower right clear for the receiver and firing hand.
        self.weapon = self.line(pc, 32, -154, 672, 52, 18, (1,.84,.52), (0,1))
        self.reticle = self.line(pc, -24, -24, 48, 48, 17, (1,.86,.49), (.5,.5))
        self.reflex_lit = False
        panel, _ = self.widgets[self.reticle]
        self.widgets[self.reticle][1].set_shadow_color_and_opacity(u.LinearColor(0,0,0,1))
        self.widgets[self.reticle][1].set_shadow_offset(u.Vector2D(1.5,1.5))
        panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)
        panel.set_padding(u.Margin())
        panel.set_brush_color(u.LinearColor(0,0,0,0))
        self.set(self.weapon,"")
        self.set(self.prompt,"")
        self.set(self.reticle,"")
        self.context = ContextPrompt(self)
        self.trade_lines = []
        self.trade_image = None
        self.trade_key = None
        self.trade_visible = False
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

    def fade_station(self, amount):
        if amount != self.station_alpha:
            for index in (self.header, self.inventory, self.guide, self.health):
                self.widgets[index][0].set_render_opacity(amount)
            self.station_alpha = amount

    def set(self, index, value, *, reflex=False):
        panel,label = self.widgets[index]
        if index == self.reticle and reflex != self.reflex_lit:
            self.reflex_lit = reflex
            tint = u.SlateColor()
            tint.set_editor_property("specified_color", u.LinearColor(1,.015,.005,1)
                                     if reflex else u.LinearColor(1,.86,.49,1))
            label.set_color_and_opacity(tint)
            label.set_shadow_color_and_opacity(u.LinearColor(.35,0,0,.8) if reflex else u.LinearColor(0,0,0,1))
            label.set_shadow_offset(u.Vector2D(.5,.5) if reflex else u.Vector2D(1.5,1.5))
        panel.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE if value else u.SlateVisibility.COLLAPSED)
        label.set_text(value)

    def _trade_sample(self, key):
        """Counter stock is bare, even when a carried copy has fittings."""
        if key == self.trade_key:
            return
        self.trade_key = None
        if key:
            texture = u.load_asset("/Game/Expedition/PackIcons/" + key)
            if texture:
                if self.trade_image is None:
                    self.trade_image = self._image(198,-59.5,256,180,scale_with_pack=False)
                _, height, _ = WEAPON_ART.get(key, (256,180,None))
                scale = min(1.8, 104/height)
                self.trade_image.set_render_scale(u.Vector2D(scale,scale))
                self.trade_image.set_brush_from_texture(texture, False)
                self.trade_image.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
                self.trade_key = key
                return
        if self.trade_image is not None:
            self.trade_image.set_visibility(u.SlateVisibility.COLLAPSED)
            self.trade_image.set_brush(u.SlateBrush())

    def draw_trade(self, terminal):
        from expedition_run import TICKET

        # Fixed ledger cells: reuse the same viewport widgets for every quote.
        cursor = 0
        def cell(x, y, w, h, size, paper, ink, text=" "):
            nonlocal cursor
            if cursor == len(self.trade_lines):
                self.trade_lines.append(self.line(self.pc,x,y,w,h,size,ink,(.5,.5)))
            index = self.trade_lines[cursor]
            cursor += 1
            panel, label = self.widgets[index]
            panel.set_brush_color(u.LinearColor(*paper,1))
            tint = u.SlateColor()
            tint.set_editor_property("specified_color",u.LinearColor(*ink,1))
            label.set_color_and_opacity(tint)
            self.set(index,text or " ")

        _, _, _, details, prompt = terminal.display()
        rows = terminal.rows()
        buy = terminal.action == "Buy"
        focus = rows[terminal.index] if rows else None
        bag = terminal.run._inventory.carried
        tickets = bag.quantity(TICKET)
        weight = bag.total_weight(terminal.run._registry)
        start = terminal.index // terminal.PAGE * terminal.PAGE
        first = terminal.index+1 if rows else 0
        soot, iron, wash = (.009,.012,.011), (.033,.044,.038), (.052,.062,.049)
        brass, bone, ash = (.91,.52,.14), (.91,.85,.65), (.56,.61,.51)
        stock, carbon = (.58,.505,.337), (.038,.032,.021)
        oxide, mint = (.34,.077,.033), (.37,.71,.55)
        signal = brass if buy else mint

        cell(-584,-286,1168,572,1,soot,soot)
        cell(-572,-274,212,62,22,brass,soot,"B.N.T.G.")
        cell(-356,-274,500,62,22,iron,bone,"TURNSTILE    /    SALVAGE")
        cell(148,-274,424,62,19,iron,brass,f"{tickets} TICKETS     /     {weight:.2f} KG")
        cell(-572,-206,150,44,16,brass if buy else iron,soot if buy else ash,"01    BUY")
        cell(-418,-206,150,44,16,iron if buy else mint,ash if buy else soot,"02    SELL")
        source = "PACKS" if terminal.browsing_packs else "COUNTER STOCK" if buy else "YOUR PACK"
        cell(-264,-206,332,44,15,iron,bone,f"{source}     {first:02} / {len(rows):02}")
        cell(-572,-158,408,34,13,wash,ash,"LOT      DESCRIPTION")
        cell(-162,-158,104,34,13,wash,ash,"QTY")
        cell(-56,-158,124,34,13,wash,ash,"UNIT")
        for i in range(terminal.PAGE):
            n = start+i
            row = rows[n] if n < len(rows) else None
            selected = row and n == terminal.index
            base = signal if selected else (iron if i%2 else (.021,.029,.026))
            ink = soot if selected else bone if row and row.quantity else ash
            y = -120+i*48
            name = f"{n+1:02}      {row.name}" if row else ""
            cell(-572,y,408,45,16,base,ink,name)
            cell(-162,y,104,45,16,base,ink,str(row.quantity) if row else "")
            cell(-56,y,124,45,16,base,ink,f"{row.price} T" if row else "")

        # A paper counterfoil carries the quote, not an implied successful sale.
        cell(80,-206,492,44,15,carbon,bone,terminal.counter_fit(focus.key if focus else None))
        cell(80,-162,492,60,20,stock,carbon,details[0])
        cell(80,-102,492,34,14,stock,carbon,details[1].upper() if focus else "")
        cell(80,-68,492,40,15,stock,carbon,details[2] if focus else "")
        sample = focus and (focus.key in WEAPON_ART or focus.key in ATTACHMENTS)
        cell(80,-28,492,117,15,iron if sample else stock,carbon,
             " " if sample else "\n".join(wrap(details[3],39)) if focus else "")
        state = "NO ELIGIBLE ITEMS"
        stamp = oxide
        if focus:
            total = focus.price*terminal.quantity
            if not focus.quantity:
                state = "ALREADY FITTED OR BETTER" if terminal.browsing_packs else "OUT OF STOCK"
            elif buy and total > tickets:
                state = f"SHORT   /   {total-tickets} TICKETS"
            else:
                stamp = iron
                state = "TICKETS DUE" if buy else "TICKETS OFFERED"
        cell(80,91,492,48,15,stamp,bone,state)
        cell(80,139,492,74,22,iron,signal,details[4] if focus and focus.quantity else "")
        cell(-572,220,1144,54,16,wash,bone,prompt)
        cell(-572,278,1144,68,15,stock,carbon,"\n".join(wrap(details[3],96)) if sample else "")
        self._trade_sample(focus.key if sample else None)
        self.trade_visible = True

    def show_terminal(self, terminal):
        # Quantity and grid arrows also turn the default pawn. Keep the station
        # in focus while browsing, but still let walking away close it.
        if self.terminal_open != bool(terminal):
            self.terminal_open = bool(terminal)
            self.pc.set_ignore_look_input(self.terminal_open)
        opened = bool(terminal and terminal.layout)
        trade = bool(terminal and terminal.mode == "trade" and not opened)
        if self.trade_visible and not trade:
            self._trade_sample(None)
            for index in self.trade_lines:
                self.set(index,"")
            self.trade_visible = False
        if self.pack_open != opened:
            self.pack_open = opened
            self.pc.show_mouse_cursor = opened
            if not opened:
                self.hide_pack()
        if opened or trade or not terminal:
            for index in self.terminal:
                self.set(index,"")
            if opened:
                self.draw_pack(terminal)
            elif trade:
                self.draw_trade(terminal)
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

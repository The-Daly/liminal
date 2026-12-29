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
        self.trade_tiles = {}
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
                    self.trade_image = self._image(-128,-185,256,180,scale_with_pack=False)
                _, height, _ = WEAPON_ART.get(key, (256,180,None))
                scale = min(1.33, 112/height)
                self.trade_image.set_render_scale(u.Vector2D(scale,scale))
                self.trade_image.set_brush_from_texture(texture, False)
                self.trade_image.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
                self.trade_key = key
                return
        if self.trade_image is not None:
            self.trade_image.set_visibility(u.SlateVisibility.COLLAPSED)
            self.trade_image.set_brush(u.SlateBrush())

    def _trade_tile(self, x, y, key, width, height):
        # Reuse the visible page. Never retain textures for off-page stock.
        slot = (x,y)
        if slot not in self.trade_tiles:
            self.trade_tiles[slot] = (self._image(x-128,y-90,256,180,scale_with_pack=False), None)
        image, previous = self.trade_tiles[slot]
        if previous == key:
            return
        self.trade_tiles[slot] = (image, key)
        image.set_visibility(u.SlateVisibility.COLLAPSED)
        image.set_brush(u.SlateBrush())
        if not key:
            return
        path = "/Game/Expedition/PackIcons/" + key
        if not u.AssetRegistryHelpers.get_asset_registry().get_assets_by_package_name(path):
            return
        texture = u.load_asset(path)
        if texture:
            w,h,_ = WEAPON_ART.get(key,(256,180,None))
            scale = min(width/w,height/h)
            image.set_render_scale(u.Vector2D(scale,scale))
            image.set_brush_from_texture(texture,False)
            image.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)

    def draw_trade(self, terminal):
        from expedition_run import TICKET

        # Fixed ledger cells: reuse the same viewport widgets for every quote.
        cursor = 0
        def cell(x, y, w, h, size, paper, ink, text=" ", surface=None):
            nonlocal cursor
            if cursor == len(self.trade_lines):
                index = self.line(self.pc,x,y,w,h,size,ink,(.5,.5))
                border = self.widgets[index][0]
                border.set_padding(u.Margin(left=8,right=4))
                if surface:
                    border.set_brush_from_texture(u.load_asset("/Game/Expedition/PackIcons/Kit"+surface))
                self.trade_lines.append(index)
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
        from expedition_panel import Terminal
        from ld_pack_view import INK, LINER, WEBBING, PAPER, ASH, AMBER, FOCUS
        mint = (.45,.78,.62)
        stock_rows = rows if buy else Terminal(terminal.run,"trade").rows()
        carried = list(terminal.run.pack)
        if not buy and focus:
            carried.sort(key=lambda item: item[0] != focus.key)
        cell(-600,-318,1200,636,1,INK,INK)
        cell(-590,-308,195,49,18,AMBER,INK,"B.N.T.G.   /   04","Stub")
        cell(-393,-308,567,49,18,WEBBING,PAPER,"THE TURNSTILE     /     SALVAGE EXCHANGE","Record")
        cell(176,-308,414,49,17,WEBBING,PAPER,f"{tickets} TICKETS       /       {weight:.2f} KG","Record")
        source = "PACKS" if terminal.browsing_packs else "STOCK"
        cell(-590,-253,396,40,15,WEBBING,AMBER if buy else ASH,
             f"{source}     /     {first if buy else 1} OF {len(stock_rows)}" if stock_rows else source)
        cell(194,-253,396,40,15,WEBBING,mint if not buy else ASH,
             f"YOUR PACK    /    {min(8,len(carried))} OF {len(carried)}" if buy else f"SELL    /    {len(rows)} ACCEPTED")
        for i in range(terminal.PAGE):
            n = (start if buy else 0)+i
            row = stock_rows[n] if n < len(stock_rows) else None
            y = -210+i*65
            selected = buy and n == terminal.index and row
            base, tint = (FOCUS,AMBER) if selected else (LINER,PAPER)
            cell(-590,y,116,62,1,base,tint," ","Tray")
            cell(-472,y,278,31,14,base,tint,row.name if row else "")
            cell(-472,y+31,278,31,13,base,ASH,
                 f"{row.price} T      /      {row.quantity} LEFT" if row else "")
            self._trade_tile(-532,y+31,row.key if row else None,102,51)
        for i in range(8):
            x,y = 194+(i%2)*199,-210+(i//2)*114
            key,name,count = carried[i] if i<len(carried) else (None,"",0)
            selected = not buy and focus and focus.key==key
            cell(x,y,197,80,1,FOCUS if selected else LINER,ASH," ","Tray")
            cell(x,y+80,197,31,12,WEBBING,mint if selected else PAPER,
                 f"{name[:17]}   x{count}" if key else "")
            self._trade_tile(x+98,y+40,key,175,71)
        sample = focus and (focus.key in WEAPON_ART or focus.key in ATTACHMENTS)
        total = focus.price*terminal.quantity if focus else 0
        state = "NO ACCEPTED GOODS"
        if focus:
            state = "TICKETS DUE" if buy else "TICKETS OFFERED"
            if not focus.quantity:
                state = "NOT AN UPGRADE" if terminal.browsing_packs else "OUT OF STOCK"
            elif buy and total > tickets:
                state = f"SHORT BY {total-tickets} TICKETS"
        cell(-187,-253,374,40,15,WEBBING,PAPER,"REQUISITION" if buy else "BUYBACK","Record")
        cell(-187,-210,374,48,17,LINER,AMBER,details[0])
        cell(-187,-162,374,134,14,LINER,ASH," " if sample or not focus else details[1],"Tray")
        cell(-187,-26,374,38,13,WEBBING,PAPER,terminal.counter_fit(focus.key if focus else None))
        cell(-187,14,374,35,13,LINER,ASH,details[2] if focus else "")
        cell(-187,49,374,97,13,LINER,PAPER,"\n".join(wrap(details[3],34)[:4]) if focus else "")
        cell(-187,148,374,36,14,WEBBING,AMBER if buy else mint,state)
        cell(-187,184,374,58,19,PAPER,INK,details[4] if focus else " ","Record")
        cell(-590,250,1180,58,15,WEBBING,PAPER,prompt)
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
            for x,y in self.trade_tiles:
                self._trade_tile(x,y,None,0,0)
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

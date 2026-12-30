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
        self.trade_scale = 1.
        self.trade_targets = []
        self.hovered_weapon = None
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

    def equipment_backdrop(self):
        index = self.line(self.pc, -6000,-3000,12000,6000,1,(0,0,0),(.5,.5))
        self.widgets[index][0].set_brush_color(u.LinearColor(.002,.003,.004,.92))
        return index

    def _trade_sample(self, key):
        """Counter stock is bare, even when a carried copy has fittings."""
        if key == self.trade_key:
            return
        self.trade_key = None
        if key:
            texture = u.load_asset("/Game/Expedition/PackIcons/" + key)
            if texture:
                if self.trade_image is None:
                    self.trade_image = self._image(-44,-188,256,180,scale_with_pack=False)
                _, height, _ = WEAPON_ART.get(key, (256,180,None))
                scale = min(1.62, 116/height)
                self._position_trade(self.trade_image,84,-98,scale)
                self.trade_image.set_brush_from_texture(texture, False)
                self.trade_image.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
                self.trade_key = key
                return
        if self.trade_image is not None:
            self.trade_image.set_visibility(u.SlateVisibility.COLLAPSED)
            self.trade_image.set_brush(u.SlateBrush())

    def _position_trade(self, widget, x, y, scale=1.):
        fit = self.trade_scale
        widget.set_render_translation(u.Vector2D(x*(fit-1), y*(fit-1)))
        widget.set_render_scale(u.Vector2D(scale*fit, scale*fit))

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
            self._position_trade(image,x,y,scale)
            image.set_brush_from_texture(texture,False)
            image.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)

    def trade_target(self, mouse):
        if not self.trade_visible or not mouse:
            return None
        width, height = self.pc.get_viewport_size()
        scale = u.WidgetLayoutLibrary.get_viewport_scale(self.pc) * self.trade_scale
        if scale <= 0:
            return None
        x, y = (mouse[0]-width/2)/scale, (mouse[1]-height/2)/scale
        for left, top, w, h, target in self.trade_targets:
            if left <= x < left+w and top <= y < top+h:
                if isinstance(target, tuple) and target[0] == "scroll":
                    return ("scroll", round((y-top)/h * target[1]))
                return target
        return None

    def trade_click(self, terminal, mouse):
        target = self.trade_target(mouse)
        if isinstance(target, tuple):
            if target[0] == "scroll":
                terminal.scroll_stock(target[1] - terminal.stock_top)
            else:
                terminal.select_offer(*target)
            return set()
        return {target} if target else set()

    def trade_hover(self, terminal, mouse):
        target = self.trade_target(mouse)
        key = target[1] if isinstance(target, tuple) and target[0] != "scroll" else None
        if key == self.hovered_weapon:
            return
        self.hovered_weapon = key
        self.set(self.trade_description, terminal.weapon_stats(key) or self.quote_description)

    def draw_trade(self, terminal):
        from expedition_run import TICKET

        if not self.trade_lines:
            self.exchange_backdrop = self.equipment_backdrop()
        self.set(self.exchange_backdrop, " ")
        self.trade_targets.clear()
        fit = 1.4 * self.pack_fit()
        if fit != self.trade_scale:
            self.trade_scale = fit
            self._trade_sample(None)
            for x,y in self.trade_tiles:
                self._trade_tile(x,y,None,0,0)
        # Fixed ledger cells: reuse the same viewport widgets for every quote.
        cursor = 0
        def cell(x, y, w, h, size, paper, ink, text=" ", surface=None, target=None):
            nonlocal cursor
            if target:
                self.trade_targets.append((x,y,w,h,target))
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
            self._position_trade(panel,x+w/2,y+h/2)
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
        from expedition_panel import Terminal
        from ld_equipment_style import INK, TRAY, PLATE, PAPER, ASH, AMBER, FOCUS, MINT, EDGE
        stock_rows = rows if buy else Terminal(terminal.run,"trade").rows()
        limit = terminal.stock_limit(len(stock_rows))
        terminal.stock_top = min(terminal.stock_top, limit)
        start = terminal.stock_top * terminal.STOCK_COLUMNS
        carried = list(terminal.run.pack)
        if not buy and focus:
            carried.sort(key=lambda item: item[0] != focus.key)
        cell(-610,-324,1220,648,1,INK,INK)
        cell(-594,-310,5,44,1,AMBER,INK)
        cell(-589,-310,162,44,15,PLATE,AMBER,"B.N.T.G.","Tray")
        cell(-427,-310,575,44,19,PLATE,PAPER,"THE TURNSTILE","Tray")
        cell(148,-310,236,44,15,PLATE,ASH,f"LOAD     {weight:.2f} KG","Tray")
        cell(384,-310,210,44,16,PLATE,MINT,f"BALANCE    {tickets} T","Tray")
        cell(-594,-266,1188,2,1,EDGE,INK)
        source = "BACKPACKS" if terminal.browsing_packs else "STOCK"
        cell(-594,-256,286,36,14,TRAY,AMBER if buy else ASH,f"{source}      {len(stock_rows)}",
             target=None if buy else "F")
        cell(-308,-256,148,36,12,TRAY,ASH,"Wheel   Scroll" if limit else "")
        cell(-168,-216,8,453,1,PLATE,INK,target=("scroll",limit) if limit else None)
        offset = round(385*terminal.stock_top/max(1,limit))
        cell(-168,-216,8,68,1,AMBER if limit else PLATE,INK)
        thumb = self.widgets[self.trade_lines[cursor-1]][0]
        thumb.set_render_translation(u.Vector2D(-164*(fit-1), -182*(fit-1)+offset*fit))
        cell(328,-256,266,36,14,TRAY,MINT if not buy else ASH,
             f"YOUR PACK      {min(8,len(carried))} / {len(carried)}" if buy else f"SELL      {len(rows)} ACCEPTED",
             target="F" if buy else None)
        packs = {p.key:p for p in terminal.run.pack_offers} if terminal.browsing_packs else {}
        for i in range(terminal.PAGE):
            n = start+i
            row = stock_rows[n] if n < len(stock_rows) else None
            x,y = -600+(i%3)*144,-216+(i//3)*114
            selected = buy and n == terminal.index and row
            if row:
                self.trade_targets.append((x,y,142,111,("Buy",row.key)))
            base, tint = (FOCUS,AMBER) if selected else (TRAY,PAPER)
            offer = packs.get(row.key) if row else None
            note = f"{offer.rows*8}c" if offer else f"x{row.quantity}" if row else ""
            name = row.name.split(" / ")[0] if row else ""
            if len(name)>19:
                name = name[:17].rstrip()+"..."
            cell(x,y,142,22,11,base,tint,name)
            cell(x,y+22,142,63,1,base,tint," ","Tray")
            cell(x,y+85,87,26,12,AMBER if selected else PLATE,INK if selected else PAPER,
                 f"{row.price} T" if row else "")
            cell(x+87,y+85,55,26,11,base,ASH,note)
            art = offer.role if offer else row.key if row else None
            self._trade_tile(x+71,y+53,art,134,59)
        for i in range(8):
            x,y = 328+(i%2)*134,-216+(i//2)*114
            key,name,count = carried[i] if i<len(carried) else (None,"",0)
            selected = not buy and focus and focus.key==key
            if key:
                self.trade_targets.append((x,y,132,111,("Sell",key)))
            cell(x,y,132,82,1,FOCUS if selected else TRAY,ASH," ","Tray")
            short = name.replace("Crude Rifle Rounds","Rifle rounds").replace("Old Movie Ticket","Ticket")
            if len(short)>12:
                short = short[:10].rstrip()+"..."
            cell(x,y+82,132,29,11,PLATE,MINT if selected else PAPER,
                 f"{short}   x{count}" if key else "")
            self._trade_tile(x+66,y+41,key,126,72)
        sample = focus and (focus.key in WEAPON_ART or focus.key in ATTACHMENTS)
        art = focus.key if focus else None
        if art in packs:
            art = packs[art].role
        elif art and not sample and not u.AssetRegistryHelpers.get_asset_registry().get_assets_by_package_name(
                "/Game/Expedition/PackIcons/"+art):
            art = None
        total = focus.price*terminal.quantity if focus else 0
        state = "NO ACCEPTED GOODS"
        if focus:
            state = "TOTAL" if buy else "OFFER"
            if not focus.quantity:
                state = "NOT AN UPGRADE" if terminal.browsing_packs else "OUT OF STOCK"
            elif buy and total > tickets:
                state = f"SHORT BY {total-tickets} T"
        cell(-150,-256,468,36,14,PLATE,AMBER if buy else MINT,
             "PURCHASE" if buy else "BUYBACK","Tray")
        cell(-150,-216,468,48,20,TRAY,PAPER,details[0])
        cell(-150,-168,468,140,14,TRAY,ASH," " if art or not focus else details[1],"Tray")
        subtitle = terminal.counter_fit(focus.key) if sample else details[1] if art else ""
        cell(-150,-26,468,38,13,PLATE,MINT,subtitle)
        cell(-150,14,468,35,13,TRAY,ASH,details[2] if focus else "")
        self.quote_description = "\n".join(wrap(details[3],43)[:4]) if focus else " "
        cell(-150,49,468,115,13,TRAY,PAPER,self.quote_description)
        self.trade_description = self.trade_lines[cursor-1]
        self.hovered_weapon = None
        cell(-150,167,468,2,1,EDGE,INK)
        cell(-150,170,195,66,14,PLATE,ASH,state)
        cell(45,170,273,66,17,FOCUS if buy else PLATE,AMBER if buy else MINT,
             details[4] if focus else " ",target="E" if focus and focus.quantity else None)
        cell(-594,247,170,61,14,PLATE,AMBER,"R   Stock" if packs else "R   Packs",target="R")
        cell(-420,247,170,61,14,PLATE,MINT,"F   Sell" if buy else "F   Buy",target="F")
        cell(-246,247,328,61,13,TRAY,ASH,"J/K   Select      E   Confirm")
        adjustable = focus and focus.quantity > 1 and not packs
        cell(86,247,59,61,19,PLATE,PAPER if adjustable else ASH,"-",target="Left" if adjustable else None)
        cell(147,247,135,61,14,TRAY,PAPER,f"Qty    {terminal.quantity}")
        cell(284,247,59,61,19,PLATE,PAPER if adjustable else ASH,"+",target="Right" if adjustable else None)
        cell(347,247,247,61,14,PLATE,AMBER,"I   Close exchange",target="I")
        self._trade_sample(art)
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
            self.set(self.exchange_backdrop,"")
            self._trade_sample(None)
            for x,y in self.trade_tiles:
                self._trade_tile(x,y,None,0,0)
            for index in self.trade_lines:
                self.set(index,"")
            self.trade_visible = False
            self.trade_targets.clear()
            self.pc.show_mouse_cursor = opened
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
                self.pc.show_mouse_cursor = True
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

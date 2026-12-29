"""Spatial field kit. The terminal owns inventory, selection and transactions."""
from textwrap import fill

import unreal as u
from armory_catalog import PORTABLE
from armory_layout import MOUNTS, choices, sockets
from armory_models import MESHES
from expedition_run import AMMO, AMMO_BOXES, EMPTY_BOTTLE, RIFLE_AMMO, SHELLS, WATER
from field_attachments import ATTACHMENTS, MUZZLES, OPTICS, fit_key, slot_for
from pack_projection import compose
from pack_layout import QUICK_KEYS
from starter_packs import CATALOG


INK = (.004, .005, .006)
LINER = (.011, .014, .016)
WEBBING = (.036, .044, .046)
RIPSTOP = (.015, .019, .021)
PAPER = (.88, .81, .64)
ASH = (.57, .55, .46)
AMBER = (.99, .55, .16)
FOCUS = (.195, .085, .018)
FIT = (.035, .195, .139)
BLOCKED = (.32, .058, .028)
# Visible silhouette in the 256 x 180 brush, not the transparent studio canvas.
# Use uniform scaling for rotated weapons as well as horizontal ones.
WEAPON_ART = {
    "weapon_survey_rifle": (240, 78, "Survey Rifle"),
    "weapon_pipe_shotgun": (240, 37, "Pipe Shotgun"),
    "weapon_sawed_off": (240, 53, "Sawed-Off"),
    "weapon_service_pistol": (238, 158, "Pistol"),
}
WEAPON_ART.update({key: (240, round(120*(entry.depth+entry.crown)/entry.half_span), entry.label)
                   for key, entry in PORTABLE.items()})


class PackViewMixin:
    # All dimensions are centre-relative Slate units, including the mouse tests.
    GRID_Y = -338
    CELL_GAP = 1
    MENU_X, MENU_Y, MENU_W, MENU_STEP = 498, 48, 342, 33
    GEAR = {
        "Sling": (-840, -338, 174, 408),
        "Back": (-356, -338, 174, 408),
        **{key: (-840+i*166, 76, 160, 140)
           for i, key in enumerate(("Light", "Vest", "Pack", "Sidearm"))},
        **{key: (-840+i*166, 256, 160, 102) for i, key in enumerate(QUICK_KEYS)},
    }
    # The portrait accepts actions, but is not a gear tile or storage slot.
    GEAR_TARGETS = {**GEAR, "Operator": (-660, -338, 298, 408)}

    def _size_grid(self, grid):
        self._columns, self._rows = grid.COLUMNS, grid.ROWS
        self._pack_rows = grid.PACK_ROWS
        self.CELL_W = self.CELL_H = min(82, 660//grid.ROWS)
        self.GRID_X = 162 - self.CELL_W*4
        self.POUCH_BREAK = 696 - self.CELL_H*self._rows

    def _position(self, index):
        row, col = divmod(index, self._columns)
        y = self.GRID_Y + row*self.CELL_H
        return self.GRID_X + col*self.CELL_W, y + (self.POUCH_BREAK if row >= self._pack_rows else 0)

    def pack_gear_hit(self):
        point = self._mouse()
        if point:
            for key, (x, y, w, h) in self.GEAR_TARGETS.items():
                if x <= point[0] < x+w and y <= point[1] < y+h:
                    return key

    def pack_fit(self):
        # The pack is laid out on a 1716 x 902 Slate canvas. Allow a small
        # gutter even in a docked editor viewport or on a narrow monitor.
        width, height = self.pc.get_viewport_size()
        dpi = u.WidgetLayoutLibrary.get_viewport_scale(self.pc)
        if not width or not height or dpi <= 0:
            return 1.
        return min(1., width / (1760 * dpi), height / (950 * dpi))

    def _fit_panel(self, fit):
        self._fit = fit
        for widget, x, y in self._pack_centres:
            # Each widget rotates and scales around its own centre. Translate
            # that centre too so the entire kit shrinks around the viewport.
            widget.set_render_scale(u.Vector2D(fit, fit))
            widget.set_render_translation(u.Vector2D(x*(fit-1), y*(fit-1)))

    def _mouse(self):
        return self.pack_point(self.pc.get_mouse_position())

    def pack_point(self, mouse):
        """Map viewport pixels to the shared kit and attachment canvas."""
        if not self.pack_open or not mouse:
            return None
        width, height = self.pc.get_viewport_size()
        scale = u.WidgetLayoutLibrary.get_viewport_scale(self.pc) * self._fit
        if scale > 0:
            return (mouse[0]-width/2)/scale, (mouse[1]-height/2)/scale

    def pack_hit(self):
        point = self._mouse()
        if point is None:
            return None
        x, y = point[0]-self.GRID_X, point[1]-self.GRID_Y
        boundary = self._pack_rows*self.CELL_H
        if y >= boundary:
            y -= self.POUCH_BREAK
            if y < boundary:
                return None
        col, dx = divmod(x, self.CELL_W)
        row, dy = divmod(y, self.CELL_H)
        if (0 <= col < self._columns and 0 <= row < self._rows
                and dx < self.CELL_W-self.CELL_GAP and dy < self.CELL_H-self.CELL_GAP):
            return int(row*self._columns+col)

    def pack_action_hit(self):
        point = self._mouse()
        if point is None or not self._action_count:
            return None
        x, y = point
        row, dy = divmod(y-self.MENU_Y, self.MENU_STEP)
        if (self.MENU_X <= x < self.MENU_X+self.MENU_W and
                0 <= row < self._action_count and dy < self.MENU_STEP-3):
            return self._first_action + int(row)

    def _image(self, x, y, w, h, *, scale_with_pack=True):
        image = u.new_object(u.Image, outer=self.pc)
        point = u.Vector2D(.5, .5)
        slot = u.GameViewportWidgetSlot()
        slot.set_editor_property("anchors", u.Anchors(point, point))
        slot.set_editor_property("offsets", u.Margin(left=x, top=y, right=w, bottom=h))
        image.set_visibility(u.SlateVisibility.COLLAPSED)
        if not self.viewport.add_widget(image, slot):
            raise RuntimeError("Could not mount field kit image")
        if scale_with_pack:
            self._pack_centres.append((image, x+w/2, y+h/2))
        return image

    def picture(self, image, key):
        empty = key == EMPTY_BOTTLE
        if empty:
            key = WATER
        if key:
            self._used_icons.add(key)
            if key not in self.icons:
                path = "/Game/Expedition/PackIcons/" + key
                if (key in AMMO_BOXES or key in (AMMO, RIFLE_AMMO, SHELLS) or key in ATTACHMENTS) and not (
                        u.AssetRegistryHelpers.get_asset_registry().get_assets_by_package_name(path)):
                    self.icons[key] = None
                else:
                    self.icons[key] = u.load_asset(path)
            if key in AMMO_BOXES and not self.icons[key]:
                return self.picture(image, AMMO)
            if self.icons[key]:
                if self._bound_icons.get(image) == (key, empty):
                    return
                tint = (.48, .53, .55, .8) if empty else (1, 1, 1, 1)
                image.set_color_and_opacity(u.LinearColor(*tint))
                image.set_brush_from_texture(self.icons[key], False)
                image.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
                self._bound_icons[image] = (key, empty)
                return
        image.set_visibility(u.SlateVisibility.COLLAPSED)
        if self._bound_icons.pop(image, None) is not None:
            image.set_brush(u.SlateBrush())

    def _shade(self, index, color):
        self.widgets[index][0].set_brush_color(u.LinearColor(*color, .99))

    def _assembly(self, row, image, x, y, width, height, vertical=False, opacity=1., origin=(0,0)):
        parts = self._kits.get(fit_key(row.key, row.copy_index), ())
        if not parts:
            return
        for i, (key, dx, dy, scale) in enumerate(compose(row.key, parts, width, height, vertical)):
            if i:
                if self._layer_count == len(self._layers):
                    self._layers.append(self._image(-128, -90, 256, 180))
                brush = self._layers[self._layer_count]
                self._layer_count += 1
                self.picture(brush, key)
                ox, oy = 0, 0
            else:
                brush = image
                ox, oy = origin
            brush.set_render_translation(u.Vector2D((x+dx)*self._fit-ox, (y+dy)*self._fit-oy))
            brush.set_render_transform_angle(90. if vertical else 0.)
            brush.set_render_scale(u.Vector2D(scale*self._fit, scale*self._fit))
            brush.set_render_opacity(opacity)

    def _pack_line(self, x, y, w, h, size=15, tint=PAPER, base=LINER):
        index = self.line(self.pc, x, y, w, h, size, tint, (.5, .5))
        self.pack_text.append(index)
        self._pack_centres.append((self.widgets[index][0], x+w/2, y+h/2))
        self._shade(index, base)
        return index

    def _surface(self, index, name):
        # One brush per existing border; tint changes still convey drop validity.
        if name not in self._surfaces:
            self._surfaces[name] = u.load_asset("/Game/Expedition/PackIcons/Kit" + name)
        if self._surfaces[name]:
            self.widgets[index][0].set_brush_from_texture(self._surfaces[name])

    def _dress_pack(self):
        # The HUD may exist for an entire raid without the pack ever opening.
        self._lined_rows = None
        self._surface(self.kit_label, "Stub")
        for index in (self.pack_title, self.grid_title, self.worn_title, self.quick_label, self.pouch_title):
            self._surface(index, "Record")
        self._surface(self.inspect_title, "Record")
        self._surface(self.item_name, "Record")
        self._surface(self.pack_side, "Tray")
        for key, (panel, _, _) in self.gear_tiles.items():
            self._surface(panel, "Sleeve" if key in ("Sling", "Back") else "Pocket")
        for tile, _, _, _ in self.mount_tiles:
            self._surface(tile, "Tray")

    def _new_sprite(self):
        tile = self._pack_line(-40, -40, 80, 80, 1)
        self._surface(tile, "Tray")
        image = self._image(-128, -90, 256, 180)
        badge = self._pack_line(-26, -11, 52, 22, 12, PAPER, INK)
        name = self._pack_line(-68, -10, 136, 20, 12, PAPER)
        # These labels may join after the viewport has already been fitted.
        for index, align in ((badge, u.HorizontalAlignment.H_ALIGN_CENTER),
                             (name, u.HorizontalAlignment.H_ALIGN_RIGHT)):
            panel = self.widgets[index][0]
            panel.set_padding(u.Margin())
            panel.set_horizontal_alignment(align)
            panel.set_render_scale(u.Vector2D(self._fit, self._fit))
        self.widgets[name][0].set_brush_color(u.LinearColor(0, 0, 0, 0))
        return image, badge, tile, name

    def make_pack(self, grid):
        self._size_grid(grid)
        self.pack_text, self.icons = [], {}
        self._surfaces = {}
        self._bound_icons, self._used_icons = {}, set()
        self._pack_centres = []
        self._layers = []
        self._kits = {}
        self._fit = 1.
        self._first_action = self._action_count = 0
        self._pack_state = None
        self.last_magazine = None
        self._portrait_source = None

        line = self._pack_line
        self.pack_bg = line(-858, -460, 1716, 902, 1, PAPER, INK)
        self.kit_label = line(-840, -442, 206, 52, 18, INK, AMBER)
        self.pack_title = line(-634, -442, 890, 52, 17, PAPER, WEBBING)
        self.load_label = line(266, -442, 574, 32, 14, PAPER, LINER)
        self.load_ticks = [line(266+i*24, -406, 21, 14, 1) for i in range(24)]
        self.pack_help = line(-840, 368, 1680, 56, 17, PAPER, LINER)
        self.worn_title = line(-840, -384, 658, 40, 15, AMBER, WEBBING)
        self.grid_title = line(-166, -384, 654, 40, 15, AMBER, WEBBING)
        self.inspect_title = line(498, -384, 342, 40, 15, AMBER, WEBBING)
        self.pouch_title = line(-166, 0, 654, 32, 13, ASH)
        self.portrait_panel = line(*self.GEAR_TARGETS["Operator"], 1, PAPER, WEBBING)
        self.portrait_image = self._image(-654, -338, 286, 408)
        self.portrait_fallback = self._image(-654, -234, 286, 201)
        self.quick_label = line(-840, 222, 658, 30, 13, ASH)
        self.gear_tiles = {}
        for key, (x, y, w, h) in self.GEAR.items():
            panel = line(x, y, w, h, 18, ASH, LINER)
            self.widgets[panel][0].set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)
            label = line(x, y, w, 27, 12, ASH, WEBBING)
            self.widgets[label][0].set_padding(u.Margin(left=10))
            image = self._image(x+w/2-128, y+(h+27)/2-90, 256, 180)
            self.gear_tiles[key] = (panel, label, image)

        # Mount all cell backgrounds below the sprites, including future bag rows.
        rows = max(b.rows for offers in CATALOG.values() for b in offers)
        capacity = (rows+1)*self._columns
        self.cells = [line(-40, -40, 80, 80, 14, AMBER) for _ in range(capacity)]
        self._sprites = []
        self._drawn_sprites = 0

        self.pack_side = line(498, -338, 342, 210, 1, ASH, (.064, .066, .056))
        self.inspected = self._image(541, -323, 256, 180)
        self.item_name = line(498, -124, 342, 66, 16, INK, PAPER)
        self.item_type = line(498, -54, 342, 46, 13, ASH)
        self.item_value = line(498, -4, 342, 48, 14, PAPER)
        self.item_desc = line(498, 48, 342, 262, 15, PAPER)
        self.mount_tiles = []
        for i in range(len(MOUNTS)):
            y = 48 + i*88
            self.mount_tiles.append((
                line(498, y, 84, 84, 1, ASH, WEBBING),
                self._image(500, y+14, 80, 56),
                line(586, y, 254, 36, 12, ASH),
                line(586, y+36, 254, 48, 15, PAPER),
            ))
        self.balance = line(498, 314, 342, 44, 14, AMBER, WEBBING)
        # A partially loaded rifle has eight actions. Keep even the last one clickable.
        self._actions = [line(self.MENU_X, self.MENU_Y+i*self.MENU_STEP,
                              self.MENU_W, self.MENU_STEP-3, 14) for i in range(8)]
        for index in self._actions:
            self.widgets[index][0].set_padding(u.Margin(left=14))

    def _operator(self, terminal, tickets, rounds):
        grid = terminal.layout
        bag = terminal.run._inventory.backpack
        title = "01     /     EQUIPMENT"
        if self.last_magazine:
            loaded, capacity, reserve, busy = self.last_magazine
            state = "LOADING" if busy else f"{loaded}/{capacity}"
            title = f"01   /   EQUIPMENT    {terminal.field_gun.name}    {state}    {reserve} RESERVE"
        self.set(self.worn_title, title)
        self.set(self.portrait_panel, " ")
        target = self.operator_portrait
        if target is not None:
            if target is not self._portrait_source:
                brush = u.SlateBrush()
                brush.set_editor_property("resource_object", target)
                self.portrait_image.set_brush(brush)
                self._portrait_source = target
            self.portrait_image.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
        else:
            self.picture(self.portrait_image, None)
        self.picture(self.portrait_fallback, bag.role if target is None else None)
        self.set(self.balance, f"{tickets} TICKETS       /       {rounds} 9MM")
        quick = "QUICK ACCESS    /    1 - 4"
        if grid.held is not None:
            if grid.can_pin(grid.held):
                quick += "      DROP HERE TO PIN"
        elif grid.quick:
            quick += "      RIGHT-CLICK TO CLEAR"
        self.set(self.quick_label, quick)
        slots = terminal.gear_slots()
        for key, (panel, label, image) in self.gear_tiles.items():
            anchor = slots.get(key)
            row = grid.cells[anchor] if anchor is not None else None
            name = key.upper()
            if key in QUICK_KEYS:
                name = f"0{QUICK_KEYS.index(key)+1}" + (f"    x{row.quantity}" if row else "")
            if row and row.key in self._duplicates:
                name += f" #{row.copy_index+1}"
            if row and anchor == self._armed_anchor:
                loaded, capacity, _, _ = self.last_magazine
                name += f"   {loaded}/{capacity}"
            if key == "Pack":
                name = f"PACK   8 x {bag.rows}"
            selected = anchor is not None and anchor == grid.origin(grid.cursor)
            color = (.34, .16, .029) if selected else (.041, .044, .033)
            if grid.held is not None and key in grid.mounts:
                if anchor == grid.cursor:
                    color = FIT if grid.can_place(anchor) else BLOCKED
                elif self.highlight and grid.can_place(anchor):
                    color = (.018, .057, .046)
            self._shade(panel, color)
            self.set(panel, " " if row or key == "Pack" else "-")
            self.set(label, name)
            icon = bag.role if key == "Pack" else row.key if row else None
            self.picture(image, icon)
            if not icon:
                continue
            gx, gy, width, height = self.GEAR[key]
            cx, cy = gx+width/2, gy+(height+27)/2
            image.set_render_translation(u.Vector2D(cx*(self._fit-1), cy*(self._fit-1)))
            vertical = key in ("Sling", "Back")
            if vertical:
                art_w, art_h, _ = WEAPON_ART[icon]
                length = (height-48)*grid.size(anchor)[0]/8 if not grid.rotated(anchor) else height-48
                scale = min(length/art_w, (width-16)/art_h)
            else:
                scale = min((width-16)/232, (height-38)/160)
            image.set_render_transform_angle(90. if vertical else 0.)
            image.set_render_scale(u.Vector2D(scale*self._fit, scale*self._fit))
            opacity = .4 if anchor is not None and anchor == grid.held else 1.
            image.set_render_opacity(opacity)
            if vertical and row:
                self._assembly(row, image, cx, cy, width-16, length, True, opacity, (cx, cy))

    def _sprite(self, pair, grid, source, dest, ghost):
        image, badge, tile, name = pair
        row = grid.cells[source]
        w, h = grid.size(source)
        turn = grid.rotated(source)
        x, y = self._position(dest)
        # An invalid footprint must not spill into the pouch or side rail.
        r, c = divmod(dest, self._columns)
        limit = self._pack_rows if r < self._pack_rows else self._rows
        width = min(w, self._columns-c)*self.CELL_W-self.CELL_GAP
        height = min(h, limit-r)*self.CELL_H-self.CELL_GAP
        # PackIcons use a 256 x 180 display canvas. Allow narrow upright
        # silhouettes to use the full length of their two-cell footprint.
        art_width = {WATER: 100, EMPTY_BOTTLE: 100, "tool_meg_entity_scanner": 122,
                     "armor_scrap_padded_vest": 160}.get(row.key, 232)
        art_height = 160
        caption = ""
        if row.key in WEAPON_ART:
            art_width, art_height, caption = WEAPON_ART[row.key]
            if row.key in self._duplicates:
                caption += f" #{row.copy_index+1}"
        elif row.key == RIFLE_AMMO:
            caption = "RIFLE"
        iw, ih = (art_height, art_width) if turn else (art_width, art_height)
        scale = min((width-12)/iw, (height-10)/ih)
        center = u.Vector2D((x+width/2)*self._fit, (y+height/2)*self._fit)
        self.set(tile, "" if ghost else " ")
        if not ghost:
            backing = self.widgets[tile][0]
            backing.set_render_scale(u.Vector2D((width-2)*self._fit/80, (height-2)*self._fit/80))
            backing.set_render_translation(center)
            self._shade(tile, (.19,.104,.034) if grid.origin(grid.cursor) == source else (.035,.036,.032))
        image.set_render_scale(u.Vector2D(scale*self._fit, scale*self._fit))
        image.set_render_transform_angle(90. if turn else 0.)
        image.set_render_translation(center)
        image.set_render_opacity(.68 if ghost else 1.)
        self.picture(image, row.key)
        if row.key in WEAPON_ART:
            self._assembly(row, image, x+width/2, y+height/2, width-12, height-10,
                           turn, .68 if ghost else 1.)
        self.widgets[badge][0].set_render_translation(u.Vector2D((x+width-26)*self._fit, (y+height-11)*self._fit))
        quantity = f"x{row.quantity}" if row.quantity > 1 else ""
        if row.key in AMMO_BOXES:
            quantity = f"{AMMO_BOXES[row.key]} rd"
        if source == self._armed_anchor:
            loaded, capacity, _, busy = self.last_magazine
            quantity = "..." if busy else f"{loaded}/{capacity}"
        self.set(badge, quantity)
        show_name = width >= 220 or row.key == RIFLE_AMMO
        if row.key in ATTACHMENTS and not self.icons.get(row.key):
            caption = OPTICS.get(row.key, MUZZLES.get(row.key, "Light"))
            show_name = True
        self.set(name, caption if show_name and not ghost else "")
        self.widgets[name][0].set_render_translation(u.Vector2D((x+width-71)*self._fit, (y+12)*self._fit))

    def _grid(self, grid, origins, focus):
        held = grid.held
        moving = held is not None
        valid = moving and grid.can_place(grid.cursor)
        r, c = divmod(grid.cursor, self._columns)
        w, h = grid.size(held) if moving else (1, 1)
        pack = self._pack_rows*self._columns
        used = sum(v is not None for v in origins[:pack])
        pocket = sum(v is not None for v in origins[pack:grid.SLOTS])
        title = f"02     /     BACKPACK      {used} / {pack} CELLS"
        if moving and grid.cursor < grid.SLOTS:
            title += f"       {w} x {h}     " + ("[+] FITS" if valid else "[X] BLOCKED")
        self.set(self.grid_title, title)
        pocket_y = self._position(pack)[1] - 36
        self.widgets[self.pouch_title][0].set_render_translation(u.Vector2D(161*(self._fit-1), (pocket_y+16)*self._fit-16))
        self.set(self.pouch_title, f"POCKETS      /      1 x 1 ONLY       {pocket} / {self._columns}")
        for i, tile in enumerate(self.cells):
            if i >= grid.SLOTS:
                self.set(tile, "")
                continue
            panel = self.widgets[tile][0]
            x, y = self._position(i)
            edge = self.CELL_W-self.CELL_GAP
            panel.set_render_scale(u.Vector2D(edge*self._fit/80, edge*self._fit/80))
            panel.set_render_translation(u.Vector2D((x+edge/2)*self._fit, (y+edge/2)*self._fit))
            a, b = divmod(i, self._columns)
            owner = origins[i]
            occupied = owner is not None and owner != held
            base = (.028,.035,.033) if occupied else LINER if i >= pack else RIPSTOP
            marker = " "
            if moving:
                if (r <= a < r+h and c <= b < c+w and (i < pack) == (grid.cursor < pack)):
                    base = FIT if valid else BLOCKED
                    marker = "+" if valid else "X"
                elif self.highlight and not occupied and grid.can_place(i):
                    base = (.018, .057, .046)
            elif i == grid.cursor or (focus is not None and owner == focus):
                base = FOCUS
                marker = " +" if not occupied else " "
            self._shade(tile, base)
            self.set(tile, marker)

        draws = [(i, i) for i, row in enumerate(grid.cells[:grid.SLOTS]) if row and i != held]
        if moving and grid.cursor < grid.SLOTS:
            draws.append((held, grid.cursor))
        # One display per actual stack, not per possible cell. The last draw
        # can be a ghost from a mount even when the bag is completely full.
        for i, (source, dest) in enumerate(draws):
            if i == len(self._sprites):
                self._sprites.append(self._new_sprite())
            self._sprite(self._sprites[i], grid, source, dest, source == held)
        for image, *labels in self._sprites[len(draws):self._drawn_sprites]:
            self.picture(image, None)
            for label in labels:
                self.set(label, "")
        self._drawn_sprites = len(draws)

    def _inspect_mounts(self, run, row):
        mounts = sockets(row.key) if row else ()
        fitted = {}
        if mounts:
            parts = run.fittings.get(fit_key(row.key, row.copy_index), ())
            fitted = {slot_for(part): part for part in parts}
        for i, (tile, image, label, title) in enumerate(self.mount_tiles):
            if i >= len(mounts):
                self.picture(image, None)
                for index in (tile, label, title):
                    self.set(index, "")
                continue
            mount = mounts[i]
            part = fitted.get(mount.key)
            free = sum(run._inventory.carried.quantity(key) - run.fitted_count(key)
                       for key in choices(run, row.key, mount))
            self.set(tile, " ")
            self.picture(image, part)
            self.set(label, f"{mount.key.upper()}    /    {free} FREE")
            self.set(title, run._registry.item(part)["display_name"] if part else "Empty")
            self._shade(tile, FIT if part else LINER)
        return bool(mounts)

    def _inspection(self, terminal, focus):
        grid = terminal.layout
        row = grid.cells[focus] if focus is not None else None
        actions = terminal.context_actions
        self.set(self.inspect_title, "03     /     " + ("ACTIONS" if actions else "INSPECTION"))
        self.set(self.pack_side, " ")
        self.picture(self.inspected, row.key if row else None)
        self.inspected.set_render_scale(u.Vector2D(1.145*self._fit, 1.145*self._fit))
        self.inspected.set_render_translation(u.Vector2D(669*(self._fit-1), -233*(self._fit-1)))
        if row and row.key in WEAPON_ART:
            self._assembly(row, self.inspected, 669, -233, 274, 188, origin=(669,-233))
        if row:
            item = terminal.run._registry.item(row.key)
            w, h = grid.size(focus)
            suffix = (f"#{row.copy_index+1}" if row.key in WEAPON_ART and
                      terminal.run._inventory.carried.quantity(row.key)>1 else f"x{row.quantity}")
            self.set(self.item_name, f"{row.name}    {suffix}")
            self.set(self.item_type, f"{item['category']}    /    {item['rarity']}    /    {w} x {h}".upper())
            value = f"{item['weight']:g} kg  /  Base value {item['value_tickets']} T"
            self.set(self.item_value, value)
            description = fill(item["description"], 26)
            ammo, _ = terminal.weapon_status(row.key, row.copy_index)
            if ammo:
                self.set(self.item_type, f"EQUIPPED    /    WEAPON    /    {w} x {h}")
                self.set(self.item_value, ammo)
            elif row.key in ATTACHMENTS:
                status, stock, owners = terminal.attachment_status(row.key)
                self.set(self.item_type, status)
                self.set(self.item_value, stock)
                description = "\n".join(filter(None, (fill(owners, 26), description, value)))
        else:
            self.set(self.item_name, "Empty cell")
            self.set(self.item_type, " ")
            self.set(self.item_value, " ")
            description = " "
        show_mounts = self._inspect_mounts(terminal.run, None if actions else row)
        self.set(self.item_desc, "" if actions or show_mounts else description)
        self._action_count = min(len(actions), len(self._actions))
        self._first_action = max(0, terminal.context_index+1-len(self._actions))
        for i, index in enumerate(self._actions):
            if i >= self._action_count:
                self.set(index, "")
                continue
            n = self._first_action+i
            selected = n == terminal.context_index
            danger = actions[n] == "Confirm discard"
            self._shade(index, (BLOCKED if danger else FOCUS) if selected else WEBBING)
            action = actions[n]
            if action == "Inspect" and row and row.key in MESHES:
                action = "Inspect / Fit"
            self.set(index, (">    " if selected else "      ") + action)

    def _load_strip(self, run):
        inventory = run._inventory
        bag = inventory.backpack
        kg = inventory.carried.total_weight(run._registry)
        speed = run.speed_factor
        status = f"-{(1-speed)*100:.0f}% SPEED" if speed < 1 else "FREE STRIDE"
        self.set(self.load_label, f"LOAD     {kg:.2f} / {bag.limit} KG      SLOW AT {bag.comfort} KG      {status}")
        self._shade(self.load_label, BLOCKED if speed < 1 else LINER)
        # Keep the overload zone visible even before the player reaches it.
        for i, tick in enumerate(self.load_ticks):
            start = i * bag.limit / len(self.load_ticks)
            tint = AMBER if start >= bag.comfort else ASH
            empty = (.085, .034, .012) if start >= bag.comfort else WEBBING
            self._shade(tick, tint if kg > start else empty)
            self.set(tick, " ")

    def draw_pack(self, terminal):
        from expedition_run import TICKET
        grid = terminal.layout
        if not hasattr(self, "pack_text"):
            self.make_pack(grid)
        if not self._surfaces:
            self._dress_pack()
        self._size_grid(grid)
        if self._lined_rows != self._pack_rows:
            for i, tile in enumerate(self.cells[:grid.SLOTS]):
                self._surface(tile, "Lining" if i < self._pack_rows*self._columns else "Pocket")
            self._lined_rows = self._pack_rows
        fit = self.pack_fit()
        if fit != self._fit:
            self._fit_panel(fit)
            self._pack_state = None
        header, _, _, _, prompt = terminal.display()
        inventory = terminal.run._inventory
        equipment = terminal.gear_slots()
        tickets, rounds = inventory.carried.quantity(TICKET), inventory.carried.quantity(AMMO)
        origins = tuple(grid.origin(i) for i in range(len(grid.cells)))
        focus = grid.held if grid.held is not None else origins[grid.cursor]
        self.last_magazine = terminal.magazine()
        active = terminal.equipped_id
        copies = [i for i, row in enumerate(grid.cells) if row and row.key == active
                  and row.copy_index == terminal.field_gun.copy_index]
        self._armed_anchor = copies[0] if len(copies) == 1 else None
        state = (header, prompt, active, self._armed_anchor, terminal.weapon_status(active), self.last_magazine,
                 tuple(terminal.run.fittings.items()),
                 tuple(grid.cells), origins, grid.cursor, grid.held,
                 tuple(grid.rotated(i) for i, row in enumerate(grid.cells) if row),
                 terminal.context_actions, terminal.context_index, tuple(equipment.items()),
                 tickets, rounds, self.highlight, self.operator_portrait)
        if self._pack_state == state:
            return
        self._used_icons.clear()
        self._kits = terminal.run.fittings
        self._layer_count = 0
        self._duplicates = {row.key for row in grid.cells if row and row.key in WEAPON_ART
                            and inventory.carried.quantity(row.key) > 1}
        self.set(self.pack_bg, " ")
        self.set(self.kit_label, "FIELD ISSUE")
        issue = inventory.backpack
        self.set(self.pack_title, f"{issue.faction.upper()}    /    {issue.label.upper()}      "
                                  f"{len(inventory.carried.stacks)} STACKS")
        self._load_strip(terminal.run)
        self.set(self.pack_help, prompt)
        self._operator(terminal, tickets, rounds)
        self._grid(grid, origins, focus)
        self._inspection(terminal, focus)
        for image in self._layers[self._layer_count:]:
            self.picture(image, None)
        for key in self.icons.keys() - self._used_icons:
            del self.icons[key]
        self._pack_state = state

    def clear_portrait(self):
        self.operator_portrait = None
        self._pack_state = None
        if getattr(self, "_portrait_source", None) is not None:
            self.portrait_image.set_visibility(u.SlateVisibility.COLLAPSED)
            self.portrait_image.set_brush(u.SlateBrush())
            self._portrait_source = None

    def hide_pack(self):
        self.clear_portrait()
        self._drawn_sprites = 0
        self._action_count = 0
        for index in self.pack_text:
            self.set(index, "")
        for image in tuple(self._bound_icons):
            self.picture(image, None)
        self.icons.clear()
        self._used_icons.clear()

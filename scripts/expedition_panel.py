"""Selection and transaction rules for the expedition's field terminal."""
from dataclasses import dataclass

from expedition_firearm import PISTOL, projectiles_per_shot
from weapon_model import ammo_for_weapon
from expedition_locker import contents, transfer
from expedition_injury import VEST
from expedition_run import AMMO_BOXES, BATTERY, SCRAP, TICKET, WATER
from field_attachments import ATTACHMENTS, LIGHT, MUZZLES, OPTICS, compatible_parts, fit_key, slot_for
from pack_layout import LONG_GUNS, QUICK_KEYS, PackLayout
from room_model import LOFT_COST, LOFT_KIT, LOFT_PRICE
from starter_packs import ISSUE


FIELD_WEAPONS = LONG_GUNS | {PISTOL}


@dataclass(frozen=True)
class Row:
    key: str
    name: str
    quantity: int
    price: int = 0
    copy_index: int = 0

    @property
    def fit_key(self):
        return fit_key(self.key, self.copy_index)


class Terminal:
    MODES = {"pack": ("Inspect",), "locker": ("Withdraw", "Store"), "trade": ("Buy", "Sell")}
    PAGE = 7
    STOCK_COLUMNS = 3
    STOCK_ROWS = 4

    def __init__(self, run, mode, layout=None, *, field_gun=None, drop_stack=None):
        self.run = run
        self.drop_stack = drop_stack
        self.field_gun = field_gun
        self.inspect_weapon = None
        self.inspect_copy = 0
        self.mode = mode
        self.stock_top = 0
        self.PAGE = self.STOCK_COLUMNS * self.STOCK_ROWS if mode == "trade" else type(self).PAGE
        self.actions = self.MODES[mode]
        self.action = self.actions[0]
        self.index = 0
        self.browsing_packs = False
        self.quantity = 1
        self.layout = None
        self._grabbed = None
        self._close_context()
        if mode == "pack":
            rows = run._inventory.carried.pack_rows
            self.layout = layout.resized(rows) if layout else PackLayout(rows, mounts=True)
            self.layout.handle({"Q"})
            self.layout.sync(self.rows())

    @property
    def equipment(self) -> dict[str, str]:
        inventory = self.run._inventory
        item = self.run._registry.item

        def carried_name(key):
            return item(key)["display_name"] if inventory.carried.quantity(key) else "Empty"

        # A just-looted pistol may not have reached the layout yet. Only hide
        # it from the summary when every owned copy was explicitly packed.
        sidearm = carried_name(PISTOL)
        if self.layout and self.layout.mounts:
            packed = sum(row.quantity for row in self.layout.cells[:self.layout.SLOTS]
                         if row and row.key == PISTOL)
            if packed >= inventory.carried.quantity(PISTOL):
                sidearm = "Empty"

        return {
            "Pack": inventory.backpack.label,
            "Vest": item(VEST)["display_name"] if self.run.vest_equipped else "Empty",
            "Light": carried_name("item_flashlight"),
            "Sidearm": sidearm,
        }

    def gear_slots(self):
        grid = self.layout

        def first(key):
            return next((i for i, row in enumerate(grid.cells) if row and row.key == key), None)

        return {
            **grid.mounts,
            "Vest": first(VEST) if self.run.vest_equipped else None,
            "Light": first("item_flashlight"),
            **{name: grid.pinned(name) for name in QUICK_KEYS},
        }

    def _gear_input(self, slot, right):
        grid = self.layout
        if slot == "Operator":
            source = grid.held
            if source is None:
                return ""
            row = grid.cells[source]
            grid.handle({"Q"})
            grid.select(source)
            if right or self._grabbed != (source, row):
                return "Move cancelled."
            result = self._drink(row)
            grid.sync(self.rows())
            return result
        if slot == "Pack" and grid.held is None:
            bag = self.run._inventory.backpack
            return f"{bag.label}: 8 x {bag.rows} cells. Comfort {bag.comfort} kg / max {bag.limit} kg."
        if grid.held is not None:
            row = grid.cells[grid.held]
            if slot in QUICK_KEYS and grid.pin(slot, grid.held):
                grid.handle({"Q"})
                return f"{row.name} pinned."
            if slot == "Vest" and row.key == VEST:
                grid.handle({"Q"})
                return self.run.set_vest_equipped(True)
            if slot == "Light" and self.gear_slots()[slot] == grid.held:
                grid.handle({"Q"})
                return f"{row.name} already equipped."
            return "Incompatible slot. Q cancels."
        if slot in QUICK_KEYS and right:
            grid.quick.pop(slot, None)
            return "Shortcut cleared."
        focus = self.gear_slots().get(slot)
        if focus is None:
            return "Drag a supply here to pin it." if slot in QUICK_KEYS else "Empty equipment slot."
        grid.select(focus)
        return self._pack_input({"Enter"})

    def _close_context(self):
        self.context_actions: tuple[str, ...] = ()
        self.context_index = 0
        self._target = None

    def _menu_target(self, anchor, row):
        # A part's row can stay put while its target weapon changes.
        target = self.field_gun.fit_key if row and row.key in ATTACHMENTS and self.equipped_id else None
        return anchor, row, target

    @property
    def _field_controls(self):
        gun = self.field_gun
        return self.mode == "pack" and gun is not None and gun.controls and not gun.practice

    @property
    def equipped_id(self):
        """Return the model for compatibility checks, not its copy-specific fit key."""
        gun = self.field_gun
        if self._field_controls and gun.owned:
            return gun.item_id
        return None

    def magazine(self):
        gun = self.field_gun
        if self.equipped_id:
            return gun.loaded, gun.capacity, gun.reserve, gun.reloading
        return None

    def weapon_status(self, key, copy_index=None):
        """Two short inspection lines shared by the text terminal and pack HUD."""
        if key not in FIELD_WEAPONS or key != self.equipped_id:
            return "", ""
        gun = self.field_gun
        if copy_index is not None and gun.copy_index != copy_index:
            return "", ""
        loaded, capacity, reserve, busy = self.magazine()
        state = "LOADING" if busy else "MAG"
        ammo = f"{state} {loaded}/{capacity}   /   {reserve} RESERVE"
        fit = ""
        if key in LONG_GUNS:
            fit = "Light: " + ("fitted" if gun.light else "none") if LIGHT in compatible_parts(key) else ""
            if len(gun.optics) > 1:
                fit = f"Optic: {gun.optic}" + ("   /   "+fit if fit else "")
        return ammo, fit

    def _compatible_parts(self):
        if self.equipped_id not in LONG_GUNS:
            return ()
        return compatible_parts(self.equipped_id)

    def weapon_stock(self):
        """Only list suitable parts, not fittings for unrelated guns."""
        lines = []
        for key in self._compatible_parts():
            owned = self.run._inventory.carried.quantity(key)
            free = owned - self.run.fitted_count(key)
            state = f"{free} free" if free else "in use" if owned else "not owned"
            if key in self.run.fittings.get(self.field_gun.fit_key, ()):
                state = "fitted"
            lines.append(f"{OPTICS.get(key, MUZZLES.get(key, 'Light'))}: {state}")
        return "\n".join(lines)

    def attachment_status(self, key):
        """Name the specific copy that owns each reservation."""
        owned = self.run._inventory.carried.quantity(key)
        fitted = self.run.fitted_count(key)
        stock = f"{owned} owned / {fitted} fitted / {owned-fitted} free"
        models = self.run.attachment_owners(key)
        owners = "Fitted to: " + ", ".join(models.values()) if models else ""
        gun = self.field_gun
        if not self._field_controls:
            status = "Office or expedition only"
        elif not self.equipped_id:
            status = "Equip a weapon first"
        elif gun.fit_key in models:
            status = f"Fitted: {gun.name}"
        elif key not in self._compatible_parts():
            status = f"Incompatible: {gun.name}"
        else:
            status = f"Fits {gun.name}" + (" / in use" if fitted == owned else "")
        return status, stock, owners

    def counter_fit(self, key):
        """Quote compatibility against the carried pack, never the personal stash."""
        if key in ATTACHMENTS:
            hosts = [name for model,name,_ in self.run.pack if key in compatible_parts(model)]
            if not hosts:
                return "NO COMPATIBLE WEAPON IN PACK"
            extra = f"  +{len(hosts)-1}" if len(hosts)>1 else ""
            return f"FITS    /    {hosts[0]}{extra}"
        if key in FIELD_WEAPONS:
            slots = dict.fromkeys(slot_for(part).upper() for part in compatible_parts(key))
            return "MOUNTS    /    " + ("   ".join(slots) or "NONE")
        return "////    EXCHANGE SLIP     /     MOVIE TICKETS"

    def _description(self, row, data):
        if self.mode == "pack" and row.key in ATTACHMENTS:
            return "   /   ".join(filter(None, self.attachment_status(row.key)))
        ammo, fit = self.weapon_status(row.key, row.copy_index)
        if ammo:
            return "   /   ".join(part for part in ("EQUIPPED", ammo, fit) if part)
        return data["description"]

    def _can_discard(self, key):
        reserved = self.run._kit.item_ids.count(key) if self.run.active else 0
        if key in ATTACHMENTS:
            reserved = max(reserved, self.run.fitted_count(key))
        return (self.run._registry.item(key)["can_be_lost_on_death"]
                and self.run._inventory.carried.quantity(key) > reserved)

    def _actions_for(self, row):
        data = self.run._registry.item(row.key)
        actions = ["Inspect"]
        if data["category"] == "Consumable" and row.key == WATER:
            actions.append("Drink")
        if row.key in AMMO_BOXES:
            actions.append("Unpack")
        if (row.key in ATTACHMENTS and self.equipped_id and not self.field_gun.reloading
                and self.run.can_fit(self.field_gun.fit_key, row.key)):
            mounted = row.key in self.run.fittings.get(self.field_gun.fit_key, ())
            actions.append("Remove" if mounted else "Mount")
        if row.key in FIELD_WEAPONS and self._field_controls:
            if row.key != self.equipped_id or row.copy_index != self.field_gun.copy_index:
                actions.append("Equip")
            else:
                loaded, capacity, reserve, busy = self.magazine()
                if not busy and reserve and loaded < capacity:
                    actions.append("Load magazine")
                if not busy and loaded:
                    actions.append("Unload magazine")
                if not busy and row.key in LONG_GUNS:
                    if any(self.run.can_fit(row.fit_key, part) for part in OPTICS):
                        actions.append("Cycle optic")
                    if self.run.can_fit(row.fit_key, LIGHT):
                        actions.append("Remove light" if self.field_gun.light else "Mount light")
        if row.key in FIELD_WEAPONS:
            for slot, index in self.layout.mounts.items():
                if self.layout.cursor != index and self.layout.accepts_mount(index, row.key):
                    actions.append("Move to " + slot)
            if self.layout.cursor in self.layout.mounts.values():
                actions.append("Stow in pack")
        if data["category"] == "Armor" and row.key == VEST:
            actions.append("Unequip" if self.run.vest_equipped else "Equip")
        if self._can_discard(row.key):
            actions.append("Discard one")
        if self.drop_stack and self.run.can_drop(row.key, row.quantity, gun=self.field_gun,
                                                 copy_index=row.copy_index):
            actions.append("Drop stack")
        return tuple(actions)

    def _drink(self, row):
        # One path for both a portrait drop and the Drink context action.
        # Only the run may consume water, change sanity or return a bottle.
        if not row or row.key != WATER or row.quantity < 1 or row not in self.rows():
            return "Drag Almond Water onto the operator to drink."
        return self.run.drink() if self.run.active else self.run.office_drink()

    def _choose(self, row):
        action = self.context_actions[self.context_index]
        self._close_context()
        if action == "Cancel":
            return ""
        if action == "Inspect":
            if row.key in FIELD_WEAPONS:
                self.inspect_weapon = row.key
                self.inspect_copy = row.copy_index
            width, height = self.layout.size(self.layout.cursor)
            data = self.run._registry.item(row.key)
            return f"{row.name}   x{row.quantity}   {width}x{height}   /   {self._description(row, data)}"
        if action == "Drink":
            return self._drink(row)
        if action == "Unpack":
            return self.run.unpack_ammo(row.key)
        if action == "Drop stack":
            before = self.run._inventory.carried.quantity(row.key)
            result = self.drop_stack(row)
            if self.run._inventory.carried.quantity(row.key) < before:
                self.layout.retire(self.layout.cursor)
            return result
        if action.startswith("Move to ") or action == "Stow in pack":
            grid = self.layout
            source = grid.cursor
            grid.handle({"E"})
            target = (next((i for i in range(grid.SLOTS) if grid.can_place(i)), None)
                      if action == "Stow in pack" else grid.mounts[action.removeprefix("Move to ")])
            if target is None or not grid.can_place(target):
                grid.handle({"Q"})
                grid.select(source)
                return "No space. Move the other gun first."
            grid.select(target)
            return grid.handle({"E"})
        if (row.key in FIELD_WEAPONS or row.key in ATTACHMENTS) and action != "Confirm discard":
            # The live selection or reload may have changed while the menu was open.
            if action not in self._actions_for(row):
                return "Weapon changed. Reopen actions."
            if action in ("Mount", "Remove"):
                return self.field_gun.toggle_attachment(row.key)
            if action == "Equip":
                return self.field_gun.equip(row.key, row.copy_index)
            if action == "Load magazine":
                return self.field_gun.reload()
            if action == "Unload magazine":
                return self.field_gun.unload()
            if action == "Cycle optic":
                return self.field_gun.cycle_optic()
            if action in ("Mount light", "Remove light"):
                return self.field_gun.toggle_light()
        if action in ("Equip", "Unequip"):
            return self.run.set_vest_equipped(action == "Equip")
        if action == "Confirm discard":
            if not self._can_discard(row.key):
                return "Item reserved. Discard cancelled."
            before = self.run._inventory.carried.quantity(row.key)
            result = self.run.discard(row.key, row.copy_index)
            if row.quantity == 1 and self.run._inventory.carried.quantity(row.key) < before:
                if self.field_gun and self.field_gun.item_id == row.key:
                    if self.field_gun.copy_index > row.copy_index:
                        self.field_gun.copy_index -= 1
                    elif self.field_gun.copy_index == row.copy_index:
                        self.field_gun.cancel_reload()
                        self.field_gun.unload()
                self.layout.retire(self.layout.cursor)
            return result
        raise ValueError(action)

    def _pack_input(self, pressed):
        grid = self.layout
        grid.sync(self.rows())
        anchor = grid.origin(grid.cursor)
        row = grid.cells[anchor] if anchor is not None else None
        if self.context_actions:
            # Do not apply a pending confirmation to a moved or replenished stack.
            if (pressed.intersection({"Q", "RightMouseButton"}) or
                    self._target != self._menu_target(anchor, row) or grid.held is not None):
                self._close_context()
                return ""
            if "Up" in pressed or "Down" in pressed:
                delta = ("Down" in pressed) - ("Up" in pressed)
                self.context_index = (self.context_index + delta) % len(self.context_actions)
            elif pressed.intersection({"Enter", "E"}):
                if self.context_actions[self.context_index] == "Discard one":
                    self.context_actions = ("Cancel", "Confirm discard")
                    self.context_index = 0
                    return ""
                result = self._choose(row)
                grid.sync(self.rows())
                return result
            return ""
        if "Q" in pressed:
            return grid.handle({"Q"})
        for key in pressed:
            if key.startswith("Gear:"):
                return self._gear_input(key[5:], "RightMouseButton" in pressed)
            if key in QUICK_KEYS:
                return self._gear_input(key, False)
        if pressed.intersection({"RightMouseButton", "Enter"}):
            if grid.held is not None:
                return grid.handle({"Q"})
            if row:
                self._target = self._menu_target(anchor, row)
                self.context_actions = self._actions_for(row)
            return ""
        if "J" in pressed or "K" in pressed:
            occupied = [i for i, cell in enumerate(grid.cells) if cell]
            if occupied:
                delta = 1 if "K" in pressed else -1
                current = occupied.index(anchor) if row else (-1 if delta > 0 else 0)
                self.index = (current + delta) % len(occupied)
                grid.select(occupied[self.index])
            return ""
        previous = grid.held
        result = grid.handle(pressed)
        if previous is None and grid.held is not None:
            self._grabbed = grid.held, grid.cells[grid.held]
        return result

    def rows(self):
        if self.browsing_packs:
            return [Row(b.key, b.label, int(b.rows > self.run._inventory.backpack.rows), b.price)
                    for b in self.run.pack_offers]
        if self.mode == "pack":
            # The trade summary combines identical IDs; the grid must not.
            counts = {}
            rows = []
            for stack in self.run._inventory.carried.stacks:
                key = stack.item_id
                number = counts.get(key, 0)
                if key in FIELD_WEAPONS:
                    counts[key] = number + 1
                rows.append(Row(key, self.run._registry.item(key)["display_name"], stack.quantity,
                                copy_index=number))
            return rows
        if self.action == "Buy":
            stock = [Row(key,name,count,price) for key,name,price,count in self.run.stock]
            if self.run.team == "meg":
                stock.append(Row(LOFT_KIT, "Quarters C loft kit", int(self.run.loft_available), LOFT_PRICE))
            return stock
        if self.action == "Sell":
            return [Row(key,name,count,self.run._registry.item(key)["value_tickets"])
                    for key,name,count in self.run.pack if key in (SCRAP, BATTERY)]
        source = contents(self.run) if self.action == "Withdraw" else self.run.pack
        return [Row(*entry) for entry in source]

    def weapon_stats(self, key):
        registry = self.run._registry
        weapon = registry.weapons.get(f"{key}_v0")
        if not weapon:
            return ""
        ammo = ammo_for_weapon(registry, weapon["weapon_id"])
        rounds = registry.item(ammo["item_id"])["display_name"]
        noise = weapon["noise_level"].replace("VeryLoud", "Very loud")
        count = projectiles_per_shot(weapon)
        shot = "Single projectile" if count == 1 else f"{count} pellets per shot"
        # Encounters stagger; hostile patrols go down once per confirmed hit.
        return "\n".join((
            f'{registry.item(key)["display_name"]}    /    {weapon["weapon_type"]}',
            "Damage    1 hit downs hostile patrol members",
            "Entities    Stagger only",
            f'{rounds}    /    Capacity {weapon["magazine_size"]}',
            f'{shot}    /    Noise    {noise}',
        ))

    def stock_limit(self, count):
        return max(0, (count + self.STOCK_COLUMNS - 1) // self.STOCK_COLUMNS - self.STOCK_ROWS)

    def scroll_stock(self, delta):
        """Move the visible rows without changing the offer or its quantity."""
        count = len(self.rows()) if self.action == "Buy" else len(Terminal(self.run, "trade").rows())
        top = max(0, min(self.stock_limit(count), self.stock_top + delta))
        changed = top != self.stock_top
        self.stock_top = top
        return changed

    def reveal_offer(self):
        if self.mode == "trade" and self.action == "Buy":
            row = self.index // self.STOCK_COLUMNS
            self.stock_top = max(row - self.STOCK_ROWS + 1, min(self.stock_top, row))

    def select_offer(self, action, key):
        """Select a visible stock or buyback lot without authorizing a trade."""
        if self.mode != "trade" or action not in self.actions:
            return
        previous = self.action, self.browsing_packs
        if action != self.action:
            self.action, self.browsing_packs = action, False
        for index, row in enumerate(self.rows()):
            if row.key == key:
                self.index, self.quantity = index, 1
                return
        self.action, self.browsing_packs = previous

    def handle(self, pressed):
        if self.layout:
            return self._pack_input(pressed)
        if self.mode == "trade" and "R" in pressed:
            self.stock_top = 0
            self.browsing_packs = not self.browsing_packs
            self.action, self.index, self.quantity = "Buy", 0, 1
            return ""
        if "F" in pressed and len(self.actions) > 1:
            self.stock_top = 0
            self.browsing_packs = False
            self.action = self.actions[(self.actions.index(self.action)+1) % len(self.actions)]
            self.index, self.quantity = 0, 1
            return ""
        rows = self.rows()
        if not rows:
            return ""
        self.index = min(self.index,len(rows)-1)
        if self.mode == "trade" and pressed.intersection(("Up", "Down")):
            step = self.STOCK_COLUMNS if "Down" in pressed else -self.STOCK_COLUMNS
            self.index = min(len(rows)-1, max(0, self.index+step))
            self.reveal_offer()
            self.quantity = 1
            return ""
        if "J" in pressed or "K" in pressed:
            self.index = (self.index + (1 if "K" in pressed else -1)) % len(rows)
            self.reveal_offer()
            self.quantity = 1
            return ""
        row = rows[self.index]
        if self.action != "Inspect" and ("Left" in pressed or "Right" in pressed):
            delta = 1 if "Right" in pressed else -1
            self.quantity = max(1,min(row.quantity,self.quantity+delta))
            return ""
        if "E" not in pressed or self.action == "Inspect":
            return ""
        if self.browsing_packs:
            result = self.run.buy_pack(row.key)
        elif self.action == "Buy":
            result = self.run.buy(row.key, self.quantity)
        elif self.action == "Sell":
            result = self.run.sell(row.key, self.quantity)
        else:
            result = transfer(self.run, row.key, self.quantity, withdraw=self.action=="Withdraw")
        self.quantity = 1
        self.index = min(self.index,max(0,len(self.rows())-1))
        return result

    def display(self):
        rows = self.rows()
        if self.layout:
            self.layout.sync(rows)
            rows = [row for row in self.layout.cells if row]
            in_pouch = self.layout.PACK_ROWS * self.layout.COLUMNS <= self.layout.cursor < self.layout.SLOTS
            anchor = self.layout.origin(self.layout.cursor)
            focus = self.layout.cells[anchor] if anchor is not None else None
            self.index = sum(r is not None for r in self.layout.cells[:anchor]) if focus else 0
            if self.context_actions and self._target != self._menu_target(anchor, focus):
                self._close_context()
        registry = self.run._registry
        bag = self.run._inventory.carried
        self.index = min(self.index,max(0,len(rows)-1))
        start = self.stock_top * self.STOCK_COLUMNS if self.action == "Buy" else self.index // self.PAGE * self.PAGE
        mode = {"trade": "B.N.T.G.   /   THE TURNSTILE", "locker": ISSUE[self.run.team].faction.upper() + "   /   PERSONAL LOCKER",
                "pack": "FIELD KIT   /   CARRIED ITEMS"}[self.mode]
        header = f"{mode}     +     {bag.quantity(TICKET)} TICKETS     /     {bag.total_weight(registry):.2f} KG"
        if self.mode == "pack":
            issue = self.run._inventory.backpack
            header = (f"{issue.faction.upper()}   /   {issue.label.upper()}      "
                      f"{len(bag.stacks)} STACKS    "
                      f"{bag.total_weight(registry):.2f}/{bag.max_weight:g} KG")
        prompt = "[J / K] Select       [I] Close"
        if self.layout:
            if self.context_actions:
                prompt = "Up/Down  Select     Enter/E  Choose     Q  Cancel"
                if "Confirm discard" in self.context_actions:
                    prompt = f"Discard one {focus.name}?     " + prompt
            elif self.layout.held is not None:
                target = "Pouch: 1x1 only" if in_pouch else "Arrows  Move"
                if self.layout.cells[self.layout.held].key == WATER:
                    target += "     Drag onto operator to drink"
                prompt = target + "     E  Place"
                width, height = self.layout.size(self.layout.held)
                if width != height:
                    prompt += "     R  Rotate"
                if self.layout.can_pin(self.layout.held):
                    prompt += "     1-4  Pin supply"
                prompt += "     Q  Cancel"
            else:
                prompt = "Drag / E  Move     Right-click / Enter  Actions     Tab  Close" if focus else "Arrows  Browse     Tab  Close"
        if len(self.actions) > 1:
            prompt = "[J / K] Select     [F] Switch     [Left / Right] Qty     [E] Confirm     [I] Close"
        if self.mode == "trade":
            prompt = "J/K Select   Up/Down Page   F Buy/Sell   R Packs   Left/Right Qty   E Confirm   I Close"
        if self.browsing_packs:
            bag = self.run.pack_offers[self.index]
            state = (f"FIT    /    {bag.price} T" if rows[self.index].quantity else
                     "EQUIPPED" if bag == self.run._inventory.backpack else "LOWER TIER")
            details = [bag.label, f"{bag.faction}    /    8 x {bag.rows}    /    {8*bag.rows} CELLS",
                       f"Comfort {bag.comfort} kg    /    Max {bag.limit} kg",
                       "Replaces your worn pack. Extract to keep it. Death restores your starter.", state]
            return header, "Packs", [], details, "J/K Select    R Stock    E Buy and fit    I Close"
        items = []
        for i,row in enumerate(rows[start:start+self.PAGE],start):
            label = f"{row.name}    x{row.quantity}"
            if row.price:
                label += f"      {row.price} T"
            items.append((">  " if self.index == i else "    ") + label)
        title = "    /    ".join(f"[ {a.upper()} ]" if a == self.action else a.upper() for a in self.actions)
        title += f"       {self.index+1 if rows else 0} / {len(rows)}"
        if self.layout and not focus:
            details = ["Empty pouch slot" if in_pouch else "Empty slot"]
        elif not rows:
            empty = {"Sell": "No scrap or batteries.", "Withdraw": "No banked items."}
            details = [empty.get(self.action,"Your pack is empty.")]
        elif rows[self.index].key == LOFT_KIT:
            selected = rows[self.index]
            home = self.run.home
            status = ("Loft installed" if home.loft else "Kit secured" if home.loft_kit else
                      "Extract to secure" if not selected.quantity else "One per room")
            materials = ", ".join(f"{n} {k}" for k,n in LOFT_COST.items())
            details = [selected.name, "Room upgrade    /    " + status, "Bank: " + materials,
                       "Extract with the order, then use C in Quarters C. Death voids an unclaimed order.",
                       f"BUY   x1    /    {selected.price} T" if selected.quantity else status]
        else:
            selected = rows[self.index]
            data = registry.item(selected.key)
            cost = f"    /    {self.quantity * selected.price} T" if selected.price else ""
            details = [selected.name, data["category"]+"    /    "+data["rarity"],
                       f'{data["weight"]:g} kg each    /    Value {data["value_tickets"]} T',
                       self._description(selected, data)]
            if self.action != "Inspect":
                details.append(f"{self.action.upper()}   x{self.quantity}{cost}" if selected.quantity else "OUT OF STOCK")
        return header, title, items, details, prompt

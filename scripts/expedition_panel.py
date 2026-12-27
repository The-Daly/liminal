"""Selection and transaction rules for the expedition's field terminal."""
from dataclasses import dataclass

from expedition_locker import contents, transfer
from expedition_injury import VEST
from expedition_run import AMMO_BOXES, BATTERY, SCRAP, TICKET, WATER
from pack_layout import PackLayout


@dataclass(frozen=True)
class Row:
    key: str
    name: str
    quantity: int
    price: int = 0


class Terminal:
    MODES = {"pack": ("Inspect",), "locker": ("Withdraw", "Store"), "trade": ("Buy", "Sell")}
    PAGE = 7

    def __init__(self, run, mode, layout=None):
        self.run = run
        self.mode = mode
        self.actions = self.MODES[mode]
        self.action = self.actions[0]
        self.index = 0
        self.quantity = 1
        self.layout = None
        self._close_context()
        if mode == "pack":
            self.layout = layout or PackLayout()
            self.layout.handle({"Q"})
            self.layout.sync(self.rows())

    @property
    def equipment(self) -> dict[str, str]:
        inventory = self.run._inventory
        item = self.run._registry.item

        def carried_name(key):
            return item(key)["display_name"] if inventory.carried.quantity(key) else "Empty"

        return {
            "Pack": inventory.backpack.label,
            "Vest": item(VEST)["display_name"] if self.run.vest_equipped else "Empty",
            "Light": carried_name("item_flashlight"),
            "Sidearm": carried_name("weapon_service_pistol"),
        }

    def _close_context(self):
        self.context_actions: tuple[str, ...] = ()
        self.context_index = 0
        self._target = None

    def _actions_for(self, row):
        data = self.run._registry.item(row.key)
        actions = ["Inspect"]
        if data["category"] == "Consumable" and row.key == WATER:
            actions.append("Drink")
        if row.key in AMMO_BOXES:
            actions.append("Unpack")
        if data["category"] == "Armor" and row.key == VEST:
            actions.append("Unequip" if self.run.vest_equipped else "Equip")
        reserved = self.run._kit.item_ids.count(row.key) if self.run.active else 0
        if data["can_be_lost_on_death"] and self.run._inventory.carried.quantity(row.key) > reserved:
            actions.append("Discard one")
        return tuple(actions)

    def _choose(self, row):
        action = self.context_actions[self.context_index]
        self._close_context()
        if action == "Cancel":
            return ""
        if action == "Inspect":
            width, height = self.layout.size(self.layout.cursor)
            data = self.run._registry.item(row.key)
            return f"{row.name}   x{row.quantity}   {width}x{height}   /   {data['description']}"
        if action == "Drink":
            return self.run.drink() if self.run.active else self.run.office_drink()
        if action == "Unpack":
            return self.run.unpack_ammo(row.key)
        if action in ("Equip", "Unequip"):
            return self.run.set_vest_equipped(action == "Equip")
        if action == "Confirm discard":
            return self.run.discard(row.key)
        raise ValueError(action)

    def _pack_input(self, pressed):
        grid = self.layout
        grid.sync(self.rows())
        anchor = grid.origin(grid.cursor)
        row = grid.cells[anchor] if anchor is not None else None
        if self.context_actions:
            # Do not apply a pending confirmation to a moved or replenished stack.
            if (pressed.intersection({"Q", "RightMouseButton"}) or
                    self._target != (anchor, row) or grid.held is not None):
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
        if pressed.intersection({"RightMouseButton", "Enter"}):
            if grid.held is not None:
                return grid.handle({"Q"})
            if row:
                self._target = (anchor, row)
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
        return grid.handle(pressed)

    def rows(self):
        if self.mode == "pack":
            # The trade summary combines identical IDs; the grid must not.
            return [Row(s.item_id, self.run._registry.item(s.item_id)["display_name"], s.quantity)
                    for s in self.run._inventory.carried.stacks]
        if self.action == "Buy":
            return [Row(key,name,count,price) for key,name,price,count in self.run.stock]
        if self.action == "Sell":
            return [Row(key,name,count,self.run._registry.item(key)["value_tickets"])
                    for key,name,count in self.run.pack if key in (SCRAP, BATTERY)]
        source = contents(self.run) if self.action == "Withdraw" else self.run.pack
        return [Row(*entry) for entry in source]

    def handle(self, pressed):
        if self.layout:
            return self._pack_input(pressed)
        if "F" in pressed and len(self.actions) > 1:
            self.action = self.actions[(self.actions.index(self.action)+1) % len(self.actions)]
            self.index, self.quantity = 0, 1
            return ""
        rows = self.rows()
        if not rows:
            return ""
        self.index = min(self.index,len(rows)-1)
        if "J" in pressed or "K" in pressed:
            self.index = (self.index + (1 if "K" in pressed else -1)) % len(rows)
            self.quantity = 1
            return ""
        row = rows[self.index]
        if self.action != "Inspect" and ("Left" in pressed or "Right" in pressed):
            delta = 1 if "Right" in pressed else -1
            self.quantity = max(1,min(row.quantity,self.quantity+delta))
            return ""
        if "E" not in pressed or self.action == "Inspect":
            return ""
        if self.action == "Buy":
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
            in_pouch = self.layout.cursor >= self.layout.PACK_ROWS * self.layout.COLUMNS
            anchor = self.layout.origin(self.layout.cursor)
            focus = self.layout.cells[anchor] if anchor is not None else None
            self.index = sum(r is not None for r in self.layout.cells[:anchor]) if focus else 0
            if self.context_actions and self._target != (anchor, focus):
                self._close_context()
        registry = self.run._registry
        bag = self.run._inventory.carried
        self.index = min(self.index,max(0,len(rows)-1))
        start = self.index // self.PAGE * self.PAGE
        mode = {"trade": "B.N.T.G.   /   THE TURNSTILE", "locker": "M.E.G.   /   PERSONAL LOCKER",
                "pack": "FIELD KIT   /   CARRIED ITEMS"}[self.mode]
        header = f"{mode}     +     {bag.quantity(TICKET)} TICKETS     /     {bag.total_weight(registry):.2f} KG"
        if self.mode == "pack":
            issue = self.run._inventory.backpack
            header = (f"{issue.faction.upper()}   /   {issue.label.upper()}      "
                      f"{len(bag.stacks)}/{bag.max_slots} STACKS    "
                      f"{bag.total_weight(registry):.2f}/{bag.max_weight:g} KG")
        prompt = "[J / K] Select       [I] Close"
        if self.layout:
            if self.context_actions:
                prompt = "Up/Down  Select     Enter/E  Choose     Q  Cancel"
                if "Confirm discard" in self.context_actions:
                    prompt = f"Discard one {focus.name}?     " + prompt
            elif self.layout.held is not None:
                target = "Pouch: 1x1 only" if in_pouch else "Arrows  Move"
                prompt = target + "     E  Place / swap 1x1     R  Rotate     Q  Cancel     I  Close"
            else:
                prompt = "Arrows  Focus     J/K  Cycle     Drag / E  Move     Right-click / Enter  Actions     I  Close"
        if len(self.actions) > 1:
            prompt = "[J / K] Select     [F] Switch     [Left / Right] Qty     [E] Confirm     [I] Close"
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
        else:
            selected = rows[self.index]
            data = registry.item(selected.key)
            cost = f"    /    {self.quantity * selected.price} T" if selected.price else ""
            details = [selected.name, data["category"]+"    /    "+data["rarity"],
                       f'{data["weight"]:g} kg each    /    Value {data["value_tickets"]} T',
                       data["description"]]
            if self.action != "Inspect":
                details.append(f"{self.action.upper()}   x{self.quantity}{cost}" if selected.quantity else "OUT OF STOCK")
        return header, title, items, details, prompt

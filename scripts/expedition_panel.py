"""Selection and transaction rules for the expedition's field terminal."""
from dataclasses import dataclass

from expedition_locker import contents, transfer
from expedition_run import BATTERY, SCRAP, TICKET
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
        if mode == "pack":
            self.layout = layout or PackLayout()
            self.layout.held = None
            self.layout.sync(self.rows())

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
            rows = self.rows()
            self.layout.sync(rows)
            if ("J" in pressed or "K" in pressed) and rows:
                self.index = (self.index + (1 if "K" in pressed else -1)) % len(rows)
                occupied = [i for i,r in enumerate(self.layout.cells) if r]
                self.layout.select(occupied[self.index])
                return ""
            return self.layout.handle(pressed)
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
            focus = self.layout.cells[self.layout.cursor]
            self.index = sum(r is not None for r in self.layout.cells[:self.layout.cursor]) if focus else 0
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
                      f"{len(bag.stacks)}/{bag.max_slots} SLOTS    "
                      f"{bag.total_weight(registry):.2f}/{bag.max_weight:g} KG")
        prompt = "[J / K] Select       [I] Close"
        if self.layout:
            prompt = "Arrows   Navigate       Click / E   Move or swap       Q   Cancel       I   Close"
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
            details = ["Empty slot"]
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

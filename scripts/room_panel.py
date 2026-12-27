"""Keyboard personal-room terminal. The run owns all transactions and saves."""

from room_catalog import CATALOG
from room_model import COOKER, LOFT_PRICE, STORAGE


KINDS = ("bedding", "print", "lamp", "lights", "coat", "sweater", "hat", "curio")
TABS = ("workbench", *KINDS, "collection")
BENCH = {
    "storage": "Storage",
    "cooker": "Cooker",
    "cook": "Cook meals",
    "eat": "Eat a meal",
    "refine": "Refine scrap",
    "loft": "Loft",
}
BY_KIND = {kind: tuple(k for k, entry in CATALOG.items() if entry.kind == kind)
           for kind in KINDS}
PROMPT = "[Left/Right] Tab   [Up/Down] Select   [J/K] Page   [E] Confirm   [C] Close"


class RoomPanel:
    mode = "room"
    layout = None
    PAGE = 7

    def __init__(self, run):
        self.run = run
        self.tab = 0
        self.index = 0

    def rows(self):
        tab = TABS[self.tab]
        if tab == "workbench":
            home = self.run.home
            return tuple(k for k in BENCH if k != "loft" or home.loft_kit or home.loft)
        if tab == "collection":
            # Stable category order even when a save restores an unordered set.
            return tuple(k for keys in BY_KIND.values() for k in keys if k in self.run.home.owned)
        return BY_KIND[tab]

    def handle(self, pressed: set) -> str:
        if "Left" in pressed or "Right" in pressed:
            self.tab = (self.tab + (1 if "Right" in pressed else -1)) % len(TABS)
            self.index = 0
            return ""
        keys = self.rows()
        if not keys:
            self.index = 0
            return ""
        self.index = min(self.index, len(keys)-1)
        if "Up" in pressed or "Down" in pressed:
            self.index = (self.index + (1 if "Down" in pressed else -1)) % len(keys)
        elif "J" in pressed or "K" in pressed:
            page, offset = divmod(self.index, self.PAGE)
            pages = (len(keys)-1)//self.PAGE + 1
            page = (page + (1 if "K" in pressed else -1)) % pages
            self.index = min(page*self.PAGE + offset, len(keys)-1)
        elif "E" in pressed:
            return self.run.craft(keys[self.index])
        return ""

    def _pouch(self):
        carried = [f"{n} {name}" for name,n in self.run.pouch.items() if n]
        count = len(self.run.finds)
        if count:
            carried.append(f"{count} find" if count == 1 else f"{count} finds")
        return "Unbanked: " + ", ".join(carried) if carried else "No unbanked materials or finds."

    def _bench_details(self, key, action, cost):
        home = self.run.home
        if key == "loft":
            if home.loft:
                return ["Quarters C", "Sleeping loft", action, "Permanent room upgrade.", "Installed"]
            return ["Quarters C", "Loft kit secured", action,
                    "Uses the kit and banked room stock only.", f"Cost: {cost}"]
        if key == "storage":
            name = STORAGE[home.storage_tier]
            state = f"Storage {home.storage_tier}/{len(STORAGE)-1}   /   +{home.bonus_slots} slots"
        elif key in ("cooker", "cook"):
            name = COOKER[home.cooker_tier]
            state = f"Cooker {home.cooker_tier}/{len(COOKER)-1}   /   {home.cooker_tier+1} per food"
        elif key == "eat":
            name = BENCH[key]
            state = f"Meals ready: {home.meals}"
        else:
            name = BENCH[key]
            state = f"Scrap: {home.stock['scrap']}   /   Wire: {home.stock['wire']}"
        if key == "eat" and home.meals:
            cost = "1 meal"
        return [name, state, action, self._pouch(), f"Cost: {cost}" if cost else "Unavailable"]

    def _item_details(self, key, action, cost):
        home = self.run.home
        item = CATALOG[key]
        current = home.equipped.get(item.kind)
        series = f"Print {item.pattern+1}/4" if item.kind == "print" else item.kind.title()
        info = f"{series}   /   {item.color.title()}   /   Depth {item.depth}+"
        if key in home.owned:
            status = "Equipped" if current == key else "Owned"
            task = f"[E] {action.split()[0]}   /   Free"
        elif item.kind == "print":
            status = "Find only"
            task = "Bank this find first." if key in self.run.finds else action
        else:
            status = "Recipe"
            task = f"[E] Make   /   Cost: {cost}"
        if current == key:
            note = "Remove it without losing it from your collection."
        elif current:
            note = f"Replaces {CATALOG[current].label}. You keep both."
        else:
            note = "Cosmetic only. One selection per category."
        if key in self.run.finds and key not in home.owned:
            note = "Already in your pouch. Bank this find to unlock it without crafting."
        return [item.label, info, f"{status}   /   {len(home.owned)}/{len(CATALOG)} owned", note, task]

    def display(self):
        home = self.run.home
        keys = self.rows()
        self.index = min(self.index, max(0, len(keys)-1))
        page = self.index//self.PAGE
        start = page*self.PAGE
        stock = "   ".join(f"{name.title()} {n}" for name,n in home.stock.items())
        header = f"ROOM STOCK   /   {stock}   Meals {home.meals}"
        title = (f"< {TABS[self.tab-1].title()}    [ {TABS[self.tab].upper()} ]    "
                 f"{TABS[(self.tab+1)%len(TABS)].title()} >      "
                 f"{self.index+1 if keys else 0}/{len(keys)}")
        if len(keys) > self.PAGE:
            title += f"    Page {page+1}/{(len(keys)-1)//self.PAGE+1}"
        if TABS[self.tab] == "workbench" and "loft" not in keys and getattr(self.run, "team", "") == "meg":
            title += f"    Loft kit: Turnstile {LOFT_PRICE} T"
        items = []
        if not keys:
            details = ["Collection empty", f"0/{len(CATALOG)} owned",
                       "Make items or bank finds.", self._pouch(), "Browse with Left / Right"]
            return header, title, items, details, PROMPT
        for i,key in enumerate(keys[start:start+self.PAGE], start):
            # Home.recipe is the public source for both cost and upgrade effect.
            action, _, cost = home.recipe(key).partition(" / ")
            if key in BENCH:
                name = BENCH[key]
                tag = cost or ("1 meal" if key == "eat" and home.meals else "-")
                if key == "loft" and home.loft:
                    tag = "Installed"
            else:
                item = CATALOG[key]
                name = item.label
                if key in home.owned:
                    tag = "In use" if home.equipped.get(item.kind) == key else "Owned"
                else:
                    tag = "Find" if item.kind == "print" else cost
            items.append((">  " if i == self.index else "    ") + f"{name}  {tag}")
            if i == self.index:
                if key in BENCH:
                    details = self._bench_details(key, action, cost)
                else:
                    details = self._item_details(key, action, cost)
        return header, title, items, details, PROMPT

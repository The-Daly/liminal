"""Permanent personal-room state. The expedition owns transfers, saves and sanity."""

from dataclasses import dataclass, field

from room_catalog import CATALOG


STORAGE = ("Room shelf", "Patched footlocker", "Rolling trunk", "Riveted locker", "Freight safe")
COOKER = ("Mess tin", "Tin-can stove", "Enamel hotplate", "Twin-coil oven", "Night shift range")
LOFT_KIT = "loft_kit"
LOFT_PRICE = 40
LOFT_COST = {"scrap": 8, "wire": 3, "cloth": 2}
_SLOTS = (0, 4, 10, 18, 30)
_CAP = 25
_START = {"scrap": 6, "wire": 2, "cloth": 3, "food": 2, "paint": 0}
_STORAGE_COST = (
    {"scrap": 2, "cloth": 1}, {"scrap": 3, "wire": 1},
    {"scrap": 5, "wire": 1, "cloth": 2}, {"scrap": 7, "wire": 3, "cloth": 2},
)
_COOKER_COST = (
    {"scrap": 1, "wire": 1}, {"scrap": 1, "wire": 2},
    {"scrap": 2, "wire": 3}, {"scrap": 3, "wire": 5},
)
_MATERIAL = {
    "hat": "cloth", "coat": "cloth", "sweater": "cloth", "bedding": "cloth",
    "lamp": "wire", "lights": "wire", "curio": "scrap",
}


def _count(value):
    return max(0, value) if type(value) is int else 0


def _cost_text(cost):
    return ", ".join(f"{amount} {name}" for name, amount in cost.items())


@dataclass
class Home:
    stock: dict[str, int] = field(default_factory=_START.copy)
    owned: set[str] = field(default_factory=set)
    equipped: dict[str, str] = field(default_factory=dict)
    storage_tier: int = 0
    cooker_tier: int = 0
    meals: int = 0
    loft_kit: bool = False
    loft: bool = False

    @classmethod
    def from_dict(cls, data: dict) -> "Home":
        home = cls()
        # Only a new room receives the bundle. An empty saved shelf stays empty.
        if "stock" in data:
            stock = data["stock"] if isinstance(data["stock"], dict) else {}
            home.stock = {k: min(_CAP, _count(stock.get(k))) for k in _START}
        owned = data.get("owned")
        if isinstance(owned, (list, set, tuple)):
            home.owned = {k for k in owned if isinstance(k, str) and k in CATALOG}
        equipped = data.get("equipped")
        if isinstance(equipped, dict):
            home.equipped = {
                kind: k for kind, k in equipped.items()
                if isinstance(k, str) and k in home.owned and CATALOG[k].kind == kind
            }
        home.storage_tier = min(_count(data.get("storage_tier")), len(STORAGE) - 1)
        home.cooker_tier = min(_count(data.get("cooker_tier")), len(COOKER) - 1)
        home.meals = _count(data.get("meals"))
        home.loft = data.get("loft") is True
        home.loft_kit = not home.loft and data.get("loft_kit") is True
        return home

    def to_dict(self) -> dict:
        return {
            "stock": self.stock.copy(), "owned": sorted(self.owned),
            "equipped": self.equipped.copy(), "storage_tier": self.storage_tier,
            "cooker_tier": self.cooker_tier, "meals": self.meals,
            "loft_kit": self.loft_kit, "loft": self.loft,
        }

    @property
    def bonus_slots(self) -> int:
        return _SLOTS[self.storage_tier]

    def claim(self, materials: dict, keys: list[str]) -> tuple[dict, list]:
        """Return unbanked quantities and finds in pouch order, without editing inputs."""
        overflow = {}
        for name, amount in materials.items():
            if name not in self.stock or type(amount) is not int or amount < 0:
                overflow[name] = amount
                continue
            taken = min(amount, _CAP - self.stock[name])
            self.stock[name] += taken
            if amount > taken:
                overflow[name] = amount - taken
        remaining = []
        for key in keys:
            if not isinstance(key, str) or key not in CATALOG or key in self.owned:
                remaining.append(key)
            else:
                self.owned.add(key)
        return overflow, remaining

    def _plan(self, key: str):
        """None blocks an action; an empty cost is a free action, not a failure."""
        if key == "loft":
            if self.loft:
                return "Loft already built.", None
            if not self.loft_kit:
                return "Extract a Turnstile loft kit first.", None
            return "Build the sleeping loft", LOFT_COST
        if key == "storage":
            tier = self.storage_tier
            if tier == len(STORAGE) - 1:
                return "Storage fully upgraded.", None
            gain = _SLOTS[tier + 1] - self.bonus_slots
            return f"{STORAGE[tier+1]} (+{gain} slots)", _STORAGE_COST[tier]
        if key == "cooker":
            tier = self.cooker_tier
            if tier == len(COOKER) - 1:
                return "Cooker fully upgraded.", None
            return f"{COOKER[tier+1]} ({tier+2} meals per food)", _COOKER_COST[tier]
        if key == "cook":
            meals = self.cooker_tier + 1
            return f"Cook {meals} {'meal' if meals == 1 else 'meals'}", {"food": 1}
        if key == "eat":
            return ("Eat one meal", {}) if self.meals else ("Cook a meal first.", None)
        if key == "refine":
            if self.stock["wire"] >= _CAP:
                return "Wire storage full.", None
            return "Recover 1 wire", {"scrap": 2}
        entry = CATALOG.get(key) if isinstance(key, str) else None
        if entry is None:
            return "Unknown room item.", None
        if key in self.owned:
            if self.equipped.get(entry.kind) == key:
                return f"Remove {entry.label}", {}
            action = "Wear" if entry.kind in ("hat", "coat", "sweater") else "Place"
            return f"{action} {entry.label}", {}
        if entry.kind == "print":
            return "Find this print on an expedition.", None
        return f"Make {entry.label}", {_MATERIAL[entry.kind]: entry.cost}

    def recipe(self, key: str) -> str:
        action, cost = self._plan(key)
        return f"{action} / {_cost_text(cost)}" if cost else action

    def craft(self, key: str) -> str:
        action, cost = self._plan(key)
        if cost is None:
            return action
        if any(self.stock[k] < n for k, n in cost.items()):
            return f"Need {_cost_text(cost)}."
        for material, amount in cost.items():
            self.stock[material] -= amount

        if key == "loft":
            self.loft_kit = False
            self.loft = True
            return "Built the Quarters C loft."
        if key == "storage":
            self.storage_tier += 1
            return f"Built {STORAGE[self.storage_tier]}. +{self.bonus_slots} slots total."
        if key == "cooker":
            self.cooker_tier += 1
            return f"Built {COOKER[self.cooker_tier]}."
        if key == "cook":
            self.meals += self.cooker_tier + 1
            return f"Meals ready: {self.meals}."
        if key == "eat":
            self.meals -= 1
            return "Ate one meal."
        if key == "refine":
            self.stock["wire"] += 1
            return "Recovered 1 wire."

        entry = CATALOG[key]
        if self.equipped.get(entry.kind) == key:
            del self.equipped[entry.kind]
            return f"Removed {entry.label}."
        self.owned.add(key)
        self.equipped[entry.kind] = key
        return f"Equipped {entry.label}."

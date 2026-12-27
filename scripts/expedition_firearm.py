"""Service Halls pistol state for one deployment. Recreate on each deploy."""

import math

from expedition_run import ExpeditionRun
from inventory_model import InventoryContainer
from item_registry import RegistryError
from weapon_model import ammo_for_weapon, consume_round, roll_noise_response


_WEAPON = "weapon_service_pistol_v0"
RELOAD_SECONDS = 1.0  # Prototype timing; the weapon seed only defines capacity.


class Firearm:
    def __init__(self, run: ExpeditionRun, *, practice=False):
        self._run = run
        registry = run._registry
        self._weapon = registry.weapons[_WEAPON]
        ammo = ammo_for_weapon(registry, _WEAPON)
        if not ammo or ammo["rounds_per_item"] != 1:
            raise RegistryError("Service Pistol requires single-round inventory items.")
        self._ammo_id = ammo["item_id"]
        self._loan = None
        if practice:
            self._loan = InventoryContainer("range_only", max_slots=1 + self.capacity * 2)
            self._loan.add_item(registry, self._weapon["item_id"])
            self._loan.add_item(registry, self._ammo_id, self.capacity * 2)
        self._noise_id = next(
            key for key, table in registry.noise_responses.items()
            if table["level_id"] == run._run["level_id"] and table["source_type"] == "Gunshot"
        )
        self._loaded = 0
        self._remaining = 0.0
        self._noise = ""

    @property
    def _pack(self) -> InventoryContainer:
        # Loot and trade can replace the entire carried container.
        return self._loan if self._loan is not None else self._run._inventory.carried

    @property
    def owned(self) -> bool:
        return self._pack.quantity(self._weapon["item_id"]) > 0

    @property
    def capacity(self) -> int:
        return self._weapon["magazine_size"]

    @property
    def _total(self) -> int:
        return self._pack.quantity(self._ammo_id)

    @property
    def loaded(self) -> int:
        # Loaded rounds are a subset of the pack, never a second ammo pool.
        if not self._run.active or not self.owned:
            return 0
        return min(self._loaded, self._total)

    @property
    def reserve(self) -> int:
        return self._total - self.loaded

    @property
    def reloading(self) -> bool:
        return self._remaining > 0 and self._run.active and self.owned

    @property
    def noise(self) -> str:
        return self._noise if self._run.active else ""

    def _blocked(self) -> str:
        if not self._run.active:
            return "No active expedition."
        if not self.owned:
            return "No Service Pistol in pack."
        if self.reloading:
            return "Already reloading."
        return ""

    def reload(self) -> str:
        if reason := self._blocked():
            return reason
        if self.loaded >= self.capacity:
            return "Already full."
        if not self.reserve:
            return "No spare ammo."
        self._remaining = RELOAD_SECONDS
        return "Reloading."

    def unload(self) -> str:
        """Release the loaded subset. Rounds already belong to the inventory."""
        if reason := self._blocked():
            return reason
        count = self.loaded
        if not count:
            return "Magazine empty."
        self._loaded = 0
        return f"Unloaded {count}. All rounds in reserve."

    def tick(self, dt: float) -> None:
        if not self._run.active or not self.owned:
            self._loaded = 0
            self._remaining = 0.0
            self._noise = ""
            return
        self._loaded = min(self._loaded, self._total)
        if self._remaining <= 0 or dt <= 0 or not math.isfinite(dt):
            return
        self._remaining -= dt
        if self._remaining <= 1e-9:
            self._remaining = 0.0
            self._loaded = min(self.capacity, self._total)

    def fire(self) -> str:
        """Only an empty result issues a shot; read noise immediately afterward."""
        self._noise = ""
        if reason := self._blocked():
            return reason
        loaded = self.loaded
        if not loaded:
            return "Reload required." if self.reserve else "Out of ammo."
        consume_round(self._run._registry, _WEAPON, self._pack)
        self._loaded = loaded - 1
        if self._loan is not None:
            return ""
        response = roll_noise_response(self._run._registry, self._noise_id)
        self._noise = response["response_type"]
        return ""

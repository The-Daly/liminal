"""One active magazine. The run owns all field ammo and mounted parts."""

import math
from copy import deepcopy
from typing import TYPE_CHECKING

from armory_catalog import FIXED_FEED, PORTABLE
from field_attachments import LIGHT, OPTICS, SIGHT_ZOOM, compatible_parts, fit_key
from inventory_model import InventoryContainer
from item_registry import RegistryError
from weapon_model import ammo_for_weapon, consume_round, roll_noise_response

if TYPE_CHECKING:
    from expedition_run import ExpeditionRun


PISTOL = "weapon_service_pistol"
_OPTICS = {
    PISTOL: ("None",),
    "weapon_survey_rifle": ("None", "Reflex", "Scope"),
    "weapon_pipe_shotgun": ("None", "Reflex"),
    "weapon_sawed_off": ("None",),
}
_SIGHTS = {name: part for part, name in OPTICS.items()}
_OPTICS.update({key: ("None", *(OPTICS[p] for p in compatible_parts(key) if p in OPTICS))
                for key in PORTABLE})
RELOAD_SECONDS = 1.0  # Prototype timing; the weapon seed only defines capacity.
SHELL_SEATED = .65
SHELL_REPEAT = .88  # Repeat the wrist track from .06 to .94, not the gun lift.
INDIVIDUAL_LOAD = FIXED_FEED | {"weapon_sawed_off"}


def projectiles_per_shot(weapon):
    return 5 if weapon["weapon_type"] == "Shotgun" else 1


class Firearm:
    def __init__(self, run: "ExpeditionRun", *, practice=False):
        self._run = run
        self._cycle = (run.cycle, run.active)
        self._select(PISTOL)
        registry = run._registry
        self._loan = None
        if practice:
            self._loan = InventoryContainer("range_only", max_slots=1 + self.capacity * 2)
            if run.active:
                self._loan.add_item(registry, self.item_id)
                self._loan.add_item(registry, self._ammo_id, self.capacity * 2)
        self._noise_id = next(
            key for key, table in registry.noise_responses.items()
            if table["level_id"] == run._run["level_id"] and table["source_type"] == "Gunshot"
        )

    @property
    def fit_key(self):
        return fit_key(self.item_id, self.copy_index)

    def _select(self, item_id: str, copy_index=0) -> None:
        self.copy_index = copy_index
        registry = self._run._registry
        weapon_id = item_id + "_v0"
        ammo = ammo_for_weapon(registry, weapon_id)
        weapon = registry.weapons[weapon_id]
        if (weapon["item_id"] != item_id or not ammo or ammo["rounds_per_item"] != 1
                or weapon_id not in ammo["compatible_weapon_ids"]):
            raise RegistryError(f"Invalid single-round ammunition for {item_id}.")
        self._weapon = weapon
        self._ammo_id = ammo["item_id"]
        self._clear_magazine()

    def _clear_magazine(self) -> None:
        # Switching releases the loaded subset, never adds rounds to the pack.
        self._loaded = 0
        self._remaining = 0.0
        self._reload_duration = RELOAD_SECONDS
        self._rounds_pending = 0
        self._repeats = 0
        self._noise = ""

    @property
    def item_id(self) -> str:
        return self._weapon["item_id"]

    @property
    def name(self) -> str:
        return self._run._registry.item(self.item_id)["display_name"]

    @property
    def optics(self) -> tuple[str, ...]:
        return _OPTICS[self.item_id]

    @property
    def practice(self) -> bool:
        return self._loan is not None

    @property
    def controls(self) -> bool:
        return self._run.active or (not self.practice and getattr(self._run, "in_office", False))

    @property
    def _parts(self) -> tuple[str, ...]:
        if self.item_id == PISTOL:
            return ()
        return self._run.fittings.get(self.fit_key, ())

    @property
    def optic(self) -> str:
        return next((OPTICS[part] for part in self._parts if part in OPTICS), "None")

    @property
    def light(self) -> bool:
        return LIGHT in self._parts

    @property
    def aim_zoom(self) -> float:
        return 1.0 if self.item_id == PISTOL else SIGHT_ZOOM[self.optic]

    @property
    def pellets(self) -> int:
        return projectiles_per_shot(self._weapon)

    @property
    def _pack(self) -> InventoryContainer:
        # Loot and trade can replace the entire carried container.
        return self._loan if self._loan is not None else self._run._inventory.carried

    @property
    def owned(self) -> bool:
        return self._pack.quantity(self.item_id) > self.copy_index

    @property
    def capacity(self) -> int:
        return self._weapon["magazine_size"]

    @property
    def _total(self) -> int:
        return self._pack.quantity(self._ammo_id)

    @property
    def loaded(self) -> int:
        # Loaded rounds are a subset of the pack, never a second ammo pool.
        if not self.controls or not self.owned:
            return 0
        return min(self._loaded, self._total)

    @property
    def reserve(self) -> int:
        return self._total - self.loaded

    @property
    def reloading(self) -> bool:
        return self._remaining > 0 and self.controls and self.owned

    @property
    def reload_progress(self) -> float:
        """Normalized animation time, including an immediate reset on cancellation."""
        return 1. - self._remaining / self._reload_duration if self.reloading else 0.

    @property
    def pose_progress(self) -> float:
        """Raise once, hold through additional hand passes, lower on the last."""
        if not self.reloading:
            return 0.
        elapsed = (self._reload_duration - self._remaining) / RELOAD_SECONDS
        return min(elapsed, max(.5, 1. - self._remaining / RELOAD_SECONDS))

    @property
    def hand_progress(self) -> float:
        """Wrap only between passes so the final recovery reaches rest."""
        elapsed = self.reload_progress * self._reload_duration / RELOAD_SECONDS
        passes = max(0, math.floor((elapsed-.06) / SHELL_REPEAT))
        return elapsed - min(passes, self._repeats)*SHELL_REPEAT

    @property
    def noise(self) -> str:
        return self._noise if self._run.active else ""

    def _blocked(self) -> str:
        self.sync()
        if not self.controls:
            return "No active expedition."
        if not self.owned:
            return f"No {self.name} in pack."
        if self.reloading:
            return "Already reloading."
        return ""

    def equip(self, item_id: str, copy_index=0) -> str:
        self.sync()
        if not self.controls:
            return "No active expedition."
        if self.practice:
            return "Practice loan: Service Pistol only."
        if not isinstance(item_id, str) or item_id not in _OPTICS:
            return "Not a field firearm."
        if type(copy_index) is not int or not 0 <= copy_index < self._pack.quantity(item_id):
            return f"No {self._run._registry.item(item_id)['display_name']} in pack."
        if item_id == self.item_id and copy_index == self.copy_index:
            return f"{self.name} already equipped."
        self._select(item_id, copy_index)
        return f"Equipped {self.name}."

    def cycle_optic(self) -> str:
        if reason := self._blocked():
            return reason
        choices = self.optics
        if len(choices) == 1:
            return f"{self.name} has no optic mount."
        current = self.optic
        for name in choices[choices.index(current) + 1:]:
            part = _SIGHTS[name]
            if self._run.can_fit(self.fit_key, part):
                # Replacing the previous optic must be a single saved operation.
                return self._run.set_attachment(self.fit_key, part, True)
        if current != "None":
            return self._run.set_attachment(self.fit_key, _SIGHTS[current], False)
        return "No spare compatible sight in pack."

    def toggle_light(self) -> str:
        return self.toggle_attachment(LIGHT)

    def toggle_attachment(self, attachment_id: str) -> str:
        if reason := self._blocked():
            return reason
        if self.practice:
            return "Practice loan cannot be modified."
        enabled = attachment_id not in self._parts
        return self._run.set_attachment(self.fit_key, attachment_id, enabled)

    def reload(self) -> str:
        if reason := self._blocked():
            return reason
        if self.loaded >= self.capacity:
            return "Already full."
        if not self.reserve:
            return "No spare ammo."
        self._rounds_pending = (min(self.capacity-self.loaded, self.reserve)
                                if self.item_id in INDIVIDUAL_LOAD else 0)
        self._repeats = max(0, self._rounds_pending-1)
        self._reload_duration = RELOAD_SECONDS * (1 + SHELL_REPEAT * self._repeats)
        self._remaining = self._reload_duration
        return "Reloading."

    def cancel_reload(self) -> str:
        self.sync()
        if not self.reloading:
            return "Not reloading."
        self._remaining = 0.0
        return "Reload cancelled."

    def unload(self) -> str:
        """Release the loaded subset. Rounds already belong to the inventory."""
        if reason := self._blocked():
            return reason
        count = self.loaded
        if not count:
            return "Magazine empty."
        self._loaded = 0
        return f"Unloaded {count}. All rounds in reserve."

    def sync(self) -> None:
        """Reconcile pack changes without advancing a pending reload."""
        self.tick(0.0)

    def tick(self, dt: float) -> None:
        # A reused controller may not have ticked between exit and redeploy.
        cycle = (self._run.cycle, self._run.active)
        reset = not self.controls or self._cycle != cycle
        self._cycle = cycle
        if reset and self.practice:
            self._loan.stacks.clear()
        if reset or not self.owned:
            if self.item_id != PISTOL:
                self._select(PISTOL)
            else:
                self._clear_magazine()
            return
        total = self._total
        self._loaded = min(self._loaded, total)
        # After seating the last available round, let the glove return to rest.
        recovering = self.item_id in INDIVIDUAL_LOAD and not self._rounds_pending and self._loaded
        if self._loaded == total and not recovering:
            self._remaining = 0.0
        if self._remaining <= 0 or dt <= 0 or not math.isfinite(dt):
            return
        self._remaining -= dt
        # A low frame rate can carry a single tick across multiple seat events.
        while self._rounds_pending:
            threshold = 1-SHELL_SEATED + SHELL_REPEAT*(self._rounds_pending-1)
            if self._remaining > threshold*RELOAD_SECONDS + 1e-9:
                break
            self._loaded = min(self._loaded+1, self.capacity, total)
            self._rounds_pending -= 1
        if self._remaining <= 1e-9:
            self._remaining = 0.0
            if self.item_id not in INDIVIDUAL_LOAD:
                self._loaded = min(self.capacity, total)

    def fire(self) -> str:
        """Only an empty result issues a shot; read noise immediately afterward."""
        self._noise = ""
        if reason := self._blocked():
            return reason
        loaded = self.loaded
        if not loaded:
            return "Reload required." if self.reserve else "Out of ammo."
        # Office loot is already safe. A failed save must not spend a round
        # or authorize a hit. Field inventory and practice remain transient.
        office = not self._run.active
        pack = deepcopy(self._pack) if office else self._pack
        consume_round(self._run._registry, self._weapon["weapon_id"], pack)
        if office and not self._run.commit_office_pack(pack):
            return "Could not save. Shot cancelled."
        self._loaded = loaded - 1
        if self.practice or office:
            return ""
        response = roll_noise_response(self._run._registry, self._noise_id)
        self._noise = response["response_type"]
        return ""

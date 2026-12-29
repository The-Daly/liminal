"""World stacks share the carried pack's lifetime; the scene owns reach and placement."""

from copy import deepcopy
from dataclasses import dataclass, replace
from hashlib import sha256
from re import fullmatch
from uuid import uuid4

from armory_catalog import PORTABLE
from expedition_injury import VEST
from field_attachments import (
    ATTACHMENTS, DRIFT, HUSH, LIGHT, REFLEX, SCOPE, compatible_parts, fit_key, slot_for,
)
from inventory_model import InventoryError


@dataclass(frozen=True)
class WorldDrop:
    id: str
    item_id: str
    quantity: int
    x: float
    y: float
    z: float
    layer: int
    fittings: tuple[str, ...] = ()


def _position(x, y, z, layer):
    # Metres, not actor centimetres. Exclude booleans, NaNs and infinities.
    return (type(layer) is int and 0 <= layer <= 3
            and all(type(v) in (int, float) and -100_000 <= v <= 100_000 for v in (x, y, z)))


def _stack(registry, item_id, quantity):
    item = registry.items.get(item_id) if isinstance(item_id, str) else None
    return (item is not None and item["can_be_lost_on_death"]
            and type(quantity) is int and 1 <= quantity <= item["max_stack"])


def load_drops(registry, rows) -> tuple[WorldDrop, ...]:
    """A malformed or duplicate record must never authorize another pickup."""
    clean = {}
    if isinstance(rows, list):
        for row in rows:
            if not isinstance(row, dict):
                continue
            try:
                drop = WorldDrop(**row)
            except TypeError:
                continue
            if (isinstance(drop.id, str) and fullmatch("[0-9a-f]{32}", drop.id)
                    and _stack(registry, drop.item_id, drop.quantity)
                    and _position(drop.x, drop.y, drop.z, drop.layer)):
                parts = drop.fittings
                allowed = compatible_parts(drop.item_id)
                if (not isinstance(parts, (list, tuple)) or len(parts) > len(allowed)
                        or any(part not in allowed for part in parts)
                        or len({slot_for(part) for part in parts}) != len(parts)
                        or (parts and drop.quantity != 1)):
                    continue
                clean.setdefault(drop.id, replace(drop, fittings=tuple(parts)))
    return tuple(clean.values())


_FIRST_FINDS = ("weapon_ld_m4a1", "weapon_ld_ak74u", "weapon_ld_svds", "weapon_ld_mosin")
_ROTATION = _FIRST_FINDS + tuple(sorted(
    PORTABLE.keys() - set(_FIRST_FINDS), key=lambda key: sha256(key.encode()).digest()))


def outpost_part(cycle):
    """The cabinet floor holds a loose part on the visit after a weapon."""
    visit, phase = divmod(cycle, 4)
    return ATTACHMENTS[visit % len(ATTACHMENTS)] if phase == 3 else None


def outpost_weapon(cycle):
    """One sparse slot. Flip bare/fitted on the next lap through the catalogue."""
    visit = cycle // 4
    lap, index = divmod(visit, len(_ROTATION))
    item = _ROTATION[index]
    if cycle % 4 != 2:
        return item, None
    if (index + lap) % 2:
        return item, ()
    available = compatible_parts(item)
    optic = next((p for p in (REFLEX, SCOPE) if p in available), None)
    # One of every three fitted finds can carry a muzzle. A model gets
    # another fitted turn every two laps; swap variants on that next turn.
    group, position = divmod(index, 6)
    muzzle = (HUSH, DRIFT)[(group + lap // 2) % 2] if position >= 4 else None
    return item, tuple(p for p in (optic, LIGHT, muzzle) if p in available)


class DropMixin:
    drops: tuple[WorldDrop, ...]
    loose_items: dict[str, str]

    def loose_fittings(self, key):
        """None means absent; () means a plain find. Never reroll on layer entry."""
        if key == "outpost_part" and not outpost_part(self.cycle):
            return None
        if key != "outpost_rifle":
            return ()
        return outpost_weapon(self.cycle)[1]

    def _drop_error(self, item_id, quantity, gun, copy_index=None):
        if not _stack(self._registry, item_id, quantity):
            return "Not a droppable stack."
        pack = self._inventory.carried
        if not any(s.item_id == item_id and s.quantity == quantity for s in pack.stacks):
            return "Stack changed. Reopen the pack."
        left = pack.quantity(item_id) - quantity
        if copy_index is not None and (type(copy_index) is not int or not 0 <= copy_index < pack.quantity(item_id)):
            return "Stack changed. Reopen the pack."
        if self.active and left < self._kit.item_ids.count(item_id):
            return "Issued equipment cannot be dropped."
        if left < self.fitted_count(item_id):
            return "Remove fitted attachments first."
        number = left if copy_index is None else copy_index
        for part in self.fittings.get(fit_key(item_id, number), ()):
            issued = self._kit.item_ids.count(part) if self.active else 0
            if pack.quantity(part) < max(issued+1, self.fitted_count(part)):
                return "Remove issued or unavailable attachments first."
        if not left and item_id == VEST and self.vest_equipped:
            return "Stow the vest first."
        if self.active or self.in_office:
            # The selected model and loaded subset live on the field controller,
            # not in the save. A range loan cannot vouch for the field pack.
            if getattr(gun, "_run", None) is not self or gun.practice:
                if self._registry.item(item_id)["category"] == "Weapon" or any(
                        ammo["item_id"] == item_id and any(
                            pack.quantity(self._registry.weapons[key]["item_id"])
                            for key in ammo["compatible_weapon_ids"])
                        for ammo in self._registry.ammo.values()):
                    return "Check the equipped weapon first."
            elif gun.item_id == item_id and (copy_index is None or gun.copy_index == copy_index):
                return "Switch weapons before dropping this gun."
            elif gun._ammo_id == item_id and (gun.reloading or left < gun.loaded):
                return "Cancel reload or unload the magazine first."
        return ""

    def can_drop(self, item_id: str, quantity: int, *, gun=None, copy_index=None) -> bool:
        return not self._drop_error(item_id, quantity, gun, copy_index)

    def drop(self, item_id: str, quantity: int, x: float, y: float, z: float,
             layer: int = 0, *, gun=None, copy_index=None) -> str:
        """Move exactly one grid stack; stale rows may not drain a different stack."""
        if not _position(x, y, z, layer):
            return "Invalid drop position."
        if reason := self._drop_error(item_id, quantity, gun, copy_index):
            return reason
        pack = deepcopy(self._inventory.carried)
        index = next(i for i, s in enumerate(pack.stacks)
                     if s.item_id == item_id and s.quantity == quantity)
        pack.stacks.pop(index)
        # Unspecified drops take the last copy, preserving legacy spare-first behavior.
        number = pack.quantity(item_id) if copy_index is None else copy_index
        parts = self.fittings.get(fit_key(item_id, number), ())
        fittings = self.without_copy(item_id, number)
        for part in parts:
            pack.remove_item(part)
        row = WorldDrop(uuid4().hex, item_id, quantity, x, y, z, layer, parts)
        if not self._commit(_inventory=replace(self._inventory, carried=pack), fittings=fittings,
                            drops=self.drops + (row,)):
            return "Could not save. Stack retained."
        if getattr(gun, "_run", None) is self and gun.item_id == item_id and gun.copy_index > number:
            gun.copy_index -= 1
        return f"Dropped {self._registry.item(item_id)['display_name']} x{quantity}."

    def _take_loose(self, item_id, quantity, parts=(), **changes):
        pack = deepcopy(self._inventory.carried)
        try:
            pack.add_item(self._registry, item_id, quantity)
            for part in parts:
                pack.add_item(self._registry, part)
            if parts:
                key = fit_key(item_id, pack.quantity(item_id)-1)
                changes["fittings"] = {**self.fittings, key: tuple(parts)}
        except InventoryError:
            return "Not enough pack space or weight capacity."
        if not self._commit(_inventory=replace(self._inventory, carried=pack), **changes):
            return "Could not save. Pickup left in place."
        return f"Picked up {self._registry.item(item_id)['display_name']} x{quantity}."

    def pickup(self, drop_id: str) -> str:
        row = next((d for d in self.drops if d.id == drop_id), None)
        if row is None:
            return "Drop no longer available."
        return self._take_loose(row.item_id, row.quantity, row.fittings,
                                drops=tuple(d for d in self.drops if d.id != drop_id))

    def loose_claimed(self, key: str) -> bool:
        return isinstance(key, str) and key in self._loose_claims

    def claim_loose(self, key: str) -> str:
        """Outpost props have independent once-per-office-cycle claims, no cache rolls."""
        if self.active or not isinstance(key, str) or key not in self.loose_items:
            return "No outpost pickup here."
        if self.loose_claimed(key):
            return "Already picked up."
        parts = self.loose_fittings(key)
        if parts is None:
            return "No outpost pickup here."
        return self._take_loose(self.loose_items[key], 1, parts,
                                _loose_claims=self._loose_claims | {key})

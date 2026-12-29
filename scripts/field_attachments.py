"""Each carried weapon reserves its own parts. Legacy saves name copy zero."""
from armory_catalog import PORTABLE

REFLEX = "attachment_reflex"
SCOPE = "attachment_scope"
LIGHT = "attachment_light"
HUSH = "attachment_hush"
DRIFT = "attachment_drift"
OPTICS = {REFLEX: "Reflex", SCOPE: "Scope"}
MUZZLES = {HUSH: "Hush", DRIFT: "Drift"}
SIGHT_ZOOM = {"None": 1.22, "Reflex": 1.45, "Scope": 2.3}
DRIFT_LIFT = .8  # Presentation only; never change the camera or shot trace.
_SLOTS = {**dict.fromkeys(OPTICS, "optic"), LIGHT: "light", **dict.fromkeys(MUZZLES, "muzzle")}
ATTACHMENTS = tuple(_SLOTS)

_COMPATIBLE = {
    "weapon_survey_rifle": ATTACHMENTS,
    "weapon_pipe_shotgun": (REFLEX, LIGHT),
    "weapon_sawed_off": (LIGHT,),
}
_SOCKET = {"R": REFLEX, "S": SCOPE, "L": LIGHT}
# These studies have a fixed or unusual silhouette. Keep their original slots.
_FIXED_ENDS = {"val", "vss", "vsk94", "dvl10", "tkpd", "ak50"}
_COMPATIBLE.update({
    key: tuple(_SOCKET[code] for code in entry.sockets)
    + (() if key.removeprefix("weapon_ld_") in _FIXED_ENDS else tuple(MUZZLES))
    for key, entry in PORTABLE.items()
})
_NAMES = {REFLEX: "Reflex Sight", SCOPE: "Survey Scope", LIGHT: "Field Light",
          HUSH: "Hush Suppressor", DRIFT: "Drift Dampener"}


def slot_for(part):
    return _SLOTS.get(part) if isinstance(part, str) else None


def compatible_parts(weapon):
    return _COMPATIBLE.get(weapon, ())


def fit_key(model, copy_index=0):
    return model if copy_index == 0 else f"{model}#{copy_index}"


def fit_identity(key):
    model, sep, suffix = key.partition("#")
    if not sep:
        return model, 0
    if not suffix.isascii() or not suffix.isdecimal() or len(suffix) > 4 or suffix.startswith("0"):
        return model, -1
    return model, int(suffix)


class FittingMixin:
    fittings: dict[str, tuple[str, ...]]

    def valid_fittings(self, raw) -> dict[str, tuple[str, ...]]:
        """Reconcile a save or a changed pack. First valid reservation wins."""
        if not isinstance(raw, dict):
            return {}
        quantity = self._inventory.carried.quantity
        free = {part: quantity(part) for part in ATTACHMENTS}
        clean = {}
        for weapon, parts in raw.items():
            if not isinstance(weapon, str):
                continue
            model, index = fit_identity(weapon)
            allowed = _COMPATIBLE.get(model)
            if not allowed or not isinstance(parts, (list, tuple)) or not 0 <= index < quantity(model):
                continue
            # Check tuple membership before using untrusted JSON values as keys.
            chosen = {}
            for part in parts:
                if part in allowed and free[part] > 0:
                    chosen.setdefault(slot_for(part), part)
            if chosen:
                clean[weapon] = tuple(p for p in ATTACHMENTS if p in chosen.values())
                for part in clean[weapon]:
                    free[part] -= 1
        return clean

    def without_copy(self, model, index):
        """Close the gap in stack order after removing a specific weapon."""
        result = {}
        for key, parts in self.fittings.items():
            item, number = fit_identity(key)
            if item != model or number < index:
                result[key] = parts
            elif number > index:
                result[fit_key(item, number-1)] = parts
        return result

    def fitted_count(self, attachment_id: str) -> int:
        return sum(attachment_id in parts for parts in self.fittings.values())

    def attachment_owners(self, part):
        """Display names keyed by weapon copy, shared by pack and workbench."""
        owners = {}
        for key, parts in self.fittings.items():
            if part in parts:
                model, index = fit_identity(key)
                suffix = f" #{index+1}" if self._inventory.carried.quantity(model) > 1 else ""
                owners[key] = self._registry.item(model)["display_name"] + suffix
        return owners

    def _fit_error(self, weapon_id, attachment_id):
        if not isinstance(weapon_id, str):
            return "Attachment not compatible with this weapon."
        model, index = fit_identity(weapon_id)
        if attachment_id not in _COMPATIBLE.get(model, ()):
            return "Attachment not compatible with this weapon."
        quantity = self._inventory.carried.quantity
        if not 0 <= index < quantity(model):
            return "Weapon not in pack."
        count = quantity(attachment_id)
        if count < 1:
            return f"No {_NAMES[attachment_id]} in pack."
        if (attachment_id not in self.fittings.get(weapon_id, ())
                and self.fitted_count(attachment_id) >= count):
            return f"{_NAMES[attachment_id]} already fitted to another weapon."
        return ""

    def can_fit(self, weapon_id: str, attachment_id: str) -> bool:
        """An existing fit may use its own copy, but not another model's."""
        return (self.active or self.in_office) and not self._fit_error(weapon_id, attachment_id)

    def set_attachment(self, weapon_id: str, attachment_id: str, enabled: bool) -> str:
        if not (self.active or self.in_office):
            return "Use the inventory workbench at the station."
        return self.fit_at_bench(weapon_id, attachment_id, enabled)

    def fit_at_bench(self, weapon_id: str, attachment_id: str, enabled: bool) -> str:
        """Fit owned pack items even when the station has stowed the field weapon."""
        if not isinstance(enabled, bool):
            return "Invalid fitting request."
        if error := self._fit_error(weapon_id, attachment_id):
            return error
        current = self.fittings.get(weapon_id, ())
        name = _NAMES[attachment_id]
        if enabled == (attachment_id in current):
            return f"{name} already fitted." if enabled else f"{name} not fitted."

        # Stage the whole slot replacement so a failed save keeps the old fit.
        slot = slot_for(attachment_id)
        parts = {p for p in current if slot_for(p) != slot}
        if enabled:
            parts.add(attachment_id)
        updated = self.fittings.copy()
        if parts:
            updated[weapon_id] = tuple(p for p in ATTACHMENTS if p in parts)
        else:
            del updated[weapon_id]

        if self.active:
            self.fittings = updated
        elif not self._commit(fittings=updated):
            return "Could not save. Fitting unchanged."
        return f"{name} {'mounted' if enabled else 'removed'}."

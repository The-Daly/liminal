"""Field fittings reserve carried items per weapon model, never extra loot."""

REFLEX = "attachment_reflex"
SCOPE = "attachment_scope"
LIGHT = "attachment_light"
OPTICS = {REFLEX: "Reflex", SCOPE: "Scope"}
ATTACHMENTS = (*OPTICS, LIGHT)

_COMPATIBLE = {
    "weapon_survey_rifle": ATTACHMENTS,
    "weapon_pipe_shotgun": (REFLEX, LIGHT),
    "weapon_sawed_off": (LIGHT,),
}
_NAMES = {REFLEX: "Reflex Sight", SCOPE: "Survey Scope", LIGHT: "Field Light"}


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
            allowed = _COMPATIBLE.get(weapon)
            if not allowed or not isinstance(parts, (list, tuple)) or quantity(weapon) < 1:
                continue
            # Check tuple membership before using untrusted JSON values as keys.
            chosen = {}
            for part in parts:
                if part in allowed and free[part] > 0:
                    chosen.setdefault("light" if part == LIGHT else "optic", part)
            if chosen:
                clean[weapon] = tuple(p for p in ATTACHMENTS if p in chosen.values())
                for part in clean[weapon]:
                    free[part] -= 1
        return clean

    def fitted_count(self, attachment_id: str) -> int:
        return sum(attachment_id in parts for parts in self.fittings.values())

    def _fit_error(self, weapon_id, attachment_id):
        if not (self.active or self.in_office):
            return "Fit equipment in the offices or on an expedition."
        if not isinstance(weapon_id, str) or attachment_id not in _COMPATIBLE.get(weapon_id, ()):
            return "Attachment not compatible with this weapon."
        quantity = self._inventory.carried.quantity
        if quantity(weapon_id) < 1:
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
        return not self._fit_error(weapon_id, attachment_id)

    def set_attachment(self, weapon_id: str, attachment_id: str, enabled: bool) -> str:
        if not isinstance(enabled, bool):
            return "Invalid fitting request."
        if error := self._fit_error(weapon_id, attachment_id):
            return error
        current = self.fittings.get(weapon_id, ())
        name = _NAMES[attachment_id]
        if enabled == (attachment_id in current):
            return f"{name} already fitted." if enabled else f"{name} not fitted."

        # Stage the whole slot replacement so a failed save keeps the old optic.
        parts = set(current)
        if enabled:
            if attachment_id in OPTICS:
                parts.difference_update(OPTICS)
            parts.add(attachment_id)
        else:
            parts.remove(attachment_id)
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

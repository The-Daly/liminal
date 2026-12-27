"""Convert pointer transitions to the same commands used by keyboard navigation."""


class PackPointer:
    def __init__(self):
        self.last = None
        self.down_at = None

    def update(self, terminal, hud, pressed, held):
        """Return commands and a repaint flag. A click grabs, a drag drops on release."""
        grid = terminal.layout
        keys = set(pressed)
        click = "LeftMouseButton" in keys
        if terminal.context_actions:
            self.down_at = None
            if click:
                action = hud.pack_action_hit()
                if action is None:
                    keys.add("Q")
                else:
                    terminal.context_index = action
                    keys.add("Enter")
            return keys, bool(keys)

        index = hud.pack_hit()
        slot = hud.pack_gear_hit() if index is None else None
        if not isinstance(slot, str):
            slot = None
        if slot in grid.mounts:
            index = grid.mounts[slot]
        target = index if index is not None else slot
        changed = self.last != target
        self.last = target
        if slot == "Operator":
            # A right-click over the portrait never uses the selected item or
            # opens the menu of the last grid cell the pointer crossed.
            if "RightMouseButton" in keys or "RightMouseButton" in held:
                keys.discard("RightMouseButton")
                if grid.held is not None:
                    keys.add("Q")
                self.down_at = None
            elif click or (self.down_at is not None and "LeftMouseButton" not in held):
                if grid.held is not None:
                    keys.add("Gear:Operator")
                self.down_at = None
            return keys, changed or bool(keys)
        if index is not None and (changed or click or "RightMouseButton" in keys):
            grid.select(index)
        if click and index is not None:
            self.down_at = index if grid.held is None else None
            keys.add("E")
        elif slot and (click or "RightMouseButton" in keys):
            self.down_at = None
            keys.add("Gear:" + slot)
        elif self.down_at is not None and "LeftMouseButton" not in held:
            if grid.held is not None and index != self.down_at:
                if slot and index is None:
                    keys.add("Gear:" + slot)
                else:
                    keys.add("E" if index is not None else "Q")
            self.down_at = None
        return keys, changed or bool(keys)

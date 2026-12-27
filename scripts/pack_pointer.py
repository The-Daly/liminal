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
        changed = self.last != index
        self.last = index
        if index is not None and (changed or click or "RightMouseButton" in keys):
            grid.select(index)
        if click and index is not None:
            self.down_at = index if grid.held is None else None
            keys.add("E")
        elif self.down_at is not None and "LeftMouseButton" not in held:
            if grid.held is not None and index != self.down_at:
                keys.add("E" if index is not None else "Q")
            self.down_at = None
        return keys, changed or bool(keys)

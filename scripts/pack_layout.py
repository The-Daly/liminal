"""Presentation-only positions for the expedition terminal's carried stacks."""

from __future__ import annotations

from typing import TYPE_CHECKING, Sequence

if TYPE_CHECKING:
    from expedition_panel import Row


class PackLayout:
    COLUMNS = 4
    ROWS = 3
    SLOTS = COLUMNS * ROWS

    def __init__(self):
        self.cells: list[Row | None] = [None] * self.SLOTS
        self.cursor = 0
        self.held: int | None = None

    def sync(self, rows: Sequence[Row]) -> None:
        """Keep existing positions, consuming each incoming stack exactly once."""
        pending = [row for row in rows if row.quantity > 0]
        if len(pending) > self.SLOTS:
            raise ValueError(f"Pack has {len(pending)} stacks for {self.SLOTS} slots")

        cells = [None] * self.SLOTS
        # Row has no stack ID. Reserve unchanged stacks before matching partial
        # ones so spending from one stack doesn't displace another of its kind.
        for exact in (True, False):
            for index, old in enumerate(self.cells):
                if old is None or cells[index] is not None:
                    continue
                for pos, row in enumerate(pending):
                    if row.key == old.key and (not exact or row.quantity == old.quantity):
                        cells[index] = pending.pop(pos)
                        break

        # Cancel before filling gaps: a replacement must not inherit the grab.
        if self.held is not None and cells[self.held] is None:
            self.held = None
        free = (i for i, cell in enumerate(cells) if cell is None)
        for index, row in zip(free, pending):
            cells[index] = row
        self.cells[:] = cells

    def select(self, index: int) -> None:
        """Mouse focus only. Ignore misses outside the grid."""
        if type(index) is int and 0 <= index < self.SLOTS:
            self.cursor = index

    def handle(self, pressed: set[str]) -> str:
        if "Q" in pressed:
            if self.held is None:
                return ""
            self.held = None
            return "Move cancelled."

        row, column = divmod(self.cursor, self.COLUMNS)
        column += ("Right" in pressed) - ("Left" in pressed)
        row += ("Down" in pressed) - ("Up" in pressed)
        self.cursor = (max(0, min(row, self.ROWS - 1)) * self.COLUMNS
                       + max(0, min(column, self.COLUMNS - 1)))
        if "E" not in pressed:
            return ""

        target = self.cells[self.cursor]
        if self.held is None:
            if target is None:
                return "Empty slot."
            self.held = self.cursor
            return f"Moving {target.name}. E place / Q cancel."

        source = self.held
        self.held = None
        if source == self.cursor:
            return "Move cancelled."
        self.cells[source], self.cells[self.cursor] = target, self.cells[source]
        return "Stacks swapped." if target is not None else "Stack moved."

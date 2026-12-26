import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_panel import Row
from pack_layout import PackLayout


WATER = Row("water", "Almond Water", 2)
TICKETS = Row("ticket", "Movie Ticket", 8)
BATTERY = Row("battery", "Battery Pack", 1)


class PackLayoutTests(unittest.TestCase):
    def setUp(self):
        self.grid = PackLayout()

    def press(self, key):
        result = self.grid.handle({key})
        self.assertIsInstance(result, str)

    def move(self, source, target):
        self.grid.select(source)
        self.press("E")
        self.grid.select(target)
        self.press("E")

    def test_empty_and_arrow_boundaries(self):
        grid = self.grid
        self.assertEqual(grid.cells, [None] * 12)
        self.assertEqual(grid.cursor, 0)
        self.press("E")
        self.assertIsNone(grid.held)
        for key, expected in (("Left", 0), ("Up", 0), ("Right", 1),
                              ("Down", 5), ("Down", 9), ("Down", 9),
                              ("Right", 10), ("Right", 11), ("Right", 11),
                              ("Up", 7), ("Left", 6)):
            self.press(key)
            self.assertEqual(grid.cursor, expected)
        for miss in (-1, 12, None, False, 1.5):
            grid.select(miss)
            self.assertEqual(grid.cursor, 6)

    def test_mouse_only_focuses_and_cancel_never_moves_loot(self):
        grid = self.grid
        grid.sync([WATER, TICKETS])
        before = grid.cells.copy()
        self.press("E")
        grid.select(1)
        self.assertEqual((grid.held, grid.cursor), (0, 1))
        self.assertEqual(grid.cells, before)
        grid.handle({"Q", "E"})
        self.assertIsNone(grid.held)
        self.assertEqual(grid.cells, before)
        self.press("E")
        self.press("E")
        self.assertIsNone(grid.held)
        self.assertEqual(grid.cells, before)

    def test_keyboard_move_and_refresh_while_held(self):
        grid = self.grid
        rows = [WATER, TICKETS]
        grid.sync(rows)
        self.press("E")
        self.press("Down")
        self.press("Right")
        updated = Row("water", "Almond Water", 1, 25)
        grid.sync([TICKETS, updated])
        self.assertEqual((grid.held, grid.cursor), (0, 5))
        self.press("E")
        self.assertIsNone(grid.held)
        for _ in range(3):
            grid.sync([updated, TICKETS])
            self.assertIs(grid.cells[5], updated)
            self.assertIsNone(grid.cells[0])
            self.assertIs(grid.cells[1], TICKETS)
            self.assertCountEqual(filter(None, grid.cells), [updated, TICKETS])
        self.assertEqual(rows, [WATER, TICKETS])

    def test_removed_grab_does_not_attach_to_new_item(self):
        grid = self.grid
        grid.sync([WATER, TICKETS])
        self.press("E")
        grid.select(9)
        grid.sync([TICKETS, BATTERY])
        self.assertEqual((grid.held, grid.cursor), (None, 9))
        self.assertEqual(grid.cells[:2], [BATTERY, TICKETS])
        self.press("E")
        self.assertIsNone(grid.cells[9])
        grid.sync([Row("battery", "Battery Pack", 0), TICKETS])
        self.assertIsNone(grid.cells[0])
        self.assertEqual(grid.cells[1], TICKETS)
        grid.sync([])
        self.assertEqual(grid.cells, [None] * 12)

    def test_repeated_keys_and_identical_rows_preserve_multiplicity(self):
        grid = self.grid
        full = Row("ticket", "Movie Ticket", 100)
        partial = Row("ticket", "Movie Ticket", 3)
        grid.sync([TICKETS, full, BATTERY, BATTERY])
        self.move(1, 10)
        grid.sync([BATTERY, full, partial, BATTERY])
        self.assertEqual(grid.cells[0], partial)
        self.assertEqual(grid.cells[10], full)
        self.assertEqual(grid.cells[2:4], [BATTERY, BATTERY])
        self.press("E")
        grid.sync([BATTERY, partial])
        self.assertIsNone(grid.held)
        self.assertIsNone(grid.cells[10])
        self.assertCountEqual(filter(None, grid.cells), [BATTERY, partial])

    def test_full_pack_swap_and_overflow_are_lossless(self):
        rows = [Row(str(i), f"Stack {i}", i + 1) for i in range(12)]
        grid = self.grid
        cells = grid.cells
        grid.sync(rows)
        self.move(0, 11)
        grid.sync(rows[::-1])
        self.assertIs(cells, grid.cells)
        self.assertEqual(cells, [rows[11], *rows[1:11], rows[0]])
        self.press("E")
        with self.assertRaises(ValueError):
            grid.sync([*rows, WATER])
        self.assertEqual(grid.held, 11)
        self.assertEqual(len(cells), 12)
        self.assertCountEqual(cells, rows)


if __name__ == "__main__":
    unittest.main()

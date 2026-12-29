import copy
import json
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_panel import Row
from pack_layout import FOOTPRINTS, PackLayout, can_pack


WATER = Row("consumable_almond_water", "Almond Water", 2)
TICKETS = Row("currency_old_movie_ticket", "Movie Ticket", 8)
BATTERY = Row("item_battery_pack", "Battery Pack", 1)
VEST = Row("armor_scrap_padded_vest", "Padded vest", 1)
FLASH = Row("item_flashlight", "Flashlight", 1)
SCANNER = Row("tool_meg_entity_scanner", "Scanner", 1)
PISTOL = Row("weapon_service_pistol", "Service Pistol", 1)
LONG = Row("weapon_survey_rifle", "Survey Rifle", 1)
PIPE = Row("weapon_pipe_shotgun", "Pipe Shotgun", 1)
SHORT = Row("weapon_sawed_off", "Sawed-Off", 1)
SMALL = Row("ammo_box_9mm_small", "Small box", 1)
LARGE = Row("ammo_box_9mm_large", "Large box", 1)
LOOSE = Row("ammo_9mm_crude", "Loose rounds", 60)


class PackLayoutTests(unittest.TestCase):
    def test_holster_is_not_a_third_rifle_slot(self):
        grid = PackLayout(mounts=True)
        grid.sync([LONG, LONG, PISTOL])
        holster = grid.mounts["Sidearm"]
        self.assertEqual(grid.cells[holster], PISTOL)
        self.assertFalse(any(grid.cells[:grid.SLOTS]))
        grid.select(holster)
        grid.handle({"E"})
        self.assertFalse(grid.can_place(grid.mounts["Sling"]))
        grid.select(0)
        grid.handle({"E"})
        self.assertEqual(sum(grid.origin(i) == 0 for i in range(grid.SLOTS)), 6)
        saved = grid.snapshot()
        restored = PackLayout(mounts=True)
        self.assertTrue(restored.restore(saved))
        restored.sync([LONG, LONG, PISTOL])
        self.assertIsNone(restored.cells[holster])
        self.assertEqual(restored.cells[0], PISTOL)
        restored.select(restored.mounts["Back"])
        restored.handle({"E"})
        self.assertFalse(restored.can_place(holster))

    def test_full_pack_has_one_holster_and_no_extra_grid_cells(self):
        full = [BATTERY.key]*56 + [LONG.key]*2
        self.assertTrue(can_pack(full+[PISTOL.key], mounts=True))
        self.assertFalse(can_pack(full+[PISTOL.key]*2, mounts=True))
        self.assertFalse(can_pack(full+[LONG.key], mounts=True))
        spare = Row(PISTOL.key, PISTOL.name, 1, copy_index=1)
        grid = PackLayout(mounts=True)
        grid.sync([PISTOL, spare])
        self.assertEqual(grid.cells[grid.mounts["Sidearm"]], PISTOL)
        self.assertEqual(grid.cells[0], spare)
        bigger = grid.resized(8)
        bigger.sync([PISTOL, spare])
        self.assertEqual(bigger.cells[bigger.mounts["Sidearm"]], PISTOL)
        self.assertEqual(bigger.cells[0], spare)

    def test_reordered_saved_placements_keep_the_same_weapon_copies(self):
        other = Row(LONG.key, LONG.name, 1, copy_index=1)
        grid = PackLayout(mounts=True)
        grid.sync([LONG, other])
        saved = grid.snapshot()
        saved["stacks"].reverse()
        restored = PackLayout(mounts=True)
        self.assertTrue(restored.restore(saved))
        restored.sync([LONG, other])
        self.assertEqual(restored.cells, grid.cells)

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
        self.assertEqual((grid.COLUMNS, grid.PACK_ROWS, grid.ROWS, grid.SLOTS), (8, 6, 7, 56))
        self.assertEqual(grid.cells, [None] * 56)
        self.assertEqual(grid.cursor, 0)
        self.press("E")
        self.assertIsNone(grid.held)
        for key, expected in (("Left", 0), ("Up", 0), ("Right", 1),
                              ("Down", 9), ("Down", 17), ("Down", 25),
                              ("Down", 33), ("Down", 41), ("Down", 49), ("Down", 49),
                              ("Right", 50), ("Right", 51), ("Right", 52),
                              ("Right", 53), ("Right", 54), ("Right", 55), ("Right", 55),
                              ("Up", 47), ("Left", 46)):
            self.press(key)
            self.assertEqual(grid.cursor, expected)
        for miss in (-1, 56, None, False, 1.5):
            grid.select(miss)
            self.assertEqual(grid.cursor, 46)
            self.assertIsNone(grid.origin(miss))
            self.assertFalse(grid.can_place(miss))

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
        updated = Row(WATER.key, "Almond Water", 1, 25)
        grid.sync([TICKETS, updated])
        self.assertEqual((grid.held, grid.cursor), (0, 9))
        self.press("E")
        self.assertIsNone(grid.held)
        for _ in range(3):
            grid.sync([updated, TICKETS])
            self.assertIs(grid.cells[9], updated)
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
        grid.sync([Row(BATTERY.key, "Battery Pack", 0), TICKETS])
        self.assertIsNone(grid.cells[0])
        self.assertEqual(grid.cells[1], TICKETS)
        grid.sync([])
        self.assertEqual(grid.cells, [None] * 56)

    def test_repeated_keys_and_identical_rows_preserve_multiplicity(self):
        grid = self.grid
        full = Row(TICKETS.key, "Movie Ticket", 100)
        partial = Row(TICKETS.key, "Movie Ticket", 3)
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
        grid = self.grid
        rows = [Row(str(i), f"Stack {i}", i + 1) for i in range(grid.SLOTS)]
        cells = grid.cells
        grid.sync(rows)
        self.move(0, 11)
        grid.sync(rows[::-1])
        self.assertIs(cells, grid.cells)
        self.assertEqual(cells, [rows[11], *rows[1:11], rows[0], *rows[12:]])
        self.press("E")
        with self.assertRaises(ValueError):
            grid.sync([*rows, WATER])
        self.assertEqual(grid.held, 11)
        self.assertEqual(len(cells), 56)
        self.assertCountEqual(filter(None, cells), rows)

    def assert_layout(self, rows):
        grid = self.grid
        self.assertCountEqual(filter(None, grid.cells), rows)
        self.assertEqual([len(line) for line in grid.occupancy], [8] * 7)
        ids = set()
        expected = [None] * 56
        for anchor, item in enumerate(grid.cells):
            if not item:
                continue
            y, x = divmod(anchor, 8)
            uid = grid.occupancy[y][x]
            self.assertIs(type(uid), int)
            self.assertNotIn(uid, ids)
            ids.add(uid)
            w, h = grid.size(anchor)
            self.assertLessEqual(x+w, 8)
            if y == 6:
                self.assertEqual((w,h), (1,1))
            else:
                self.assertLessEqual(y+h, 6)
            for dy in range(h):
                for dx in range(w):
                    i = anchor + 8*dy + dx
                    self.assertIsNone(expected[i])
                    self.assertEqual(grid.origin(i), anchor)
                    expected[i] = uid
        self.assertEqual(sum(grid.occupancy, []), expected)

    def test_footprints_resolve_covered_cells_and_keep_distinct_stack_ids(self):
        rows = [WATER, FLASH, SCANNER, VEST, TICKETS, BATTERY,
                Row("item_scrap_metal", "Scrap", 3), Row("ammo_9mm_crude", "Ammo", 4)]
        g = self.grid
        g.sync(rows)
        for i, size in enumerate([(1,2)]*3 + [(2,2)] + [(1,1)]*4):
            self.assertEqual(g.size(g.cells.index(rows[i])), size)
        self.assert_layout(rows)
        self.assertIsNone(g.cells[12])
        self.assertEqual(g.origin(12), 3)
        self.assertEqual(g.size(12), (2, 2))
        self.move(12, 35)
        self.assertEqual(g.origin(44), 35)
        self.assert_layout(rows)

    def test_approved_dimensions_and_rotated_ghosts(self):
        for row, size in ((PISTOL, (3, 2)), (LONG, (8, 2)), (SMALL, (2, 2)),
                          (PIPE, (6, 1)), (SHORT, (4, 1)),
                          (LARGE, (3, 2)), (WATER, (1, 2)), (LOOSE, (1, 1)),
                          (Row("ammo_shell_crude", "Shells", 2), (1, 1))):
            with self.subTest(row=row.key):
                g = self.grid = PackLayout()
                g.sync([row])
                self.assertEqual(g.size(0), size)
                self.assert_layout([row])
                self.press("E")
                self.assertEqual(g.can_place(48), size == (1, 1))
                self.press("R")
                self.assertEqual(g.size(0), size[::-1])
                self.assertEqual(g.can_place(0), row != LONG)
                self.press("E")
                if row == LONG:
                    self.assertEqual(g.held, 0)
                    self.press("Q")
                    self.assertFalse(g.rotated(0))
                else:
                    self.assertIsNone(g.held)
                self.assert_layout([row])

    def test_capacity_counts_stacks_and_uses_pouch_only_for_singles(self):
        self.assertTrue(can_pack([]))
        self.assertTrue(can_pack([LOOSE.key]*56))
        self.assertFalse(can_pack([LOOSE.key]*57))
        self.assertFalse(can_pack([LONG.key]*4))
        self.assertFalse(can_pack([LONG.key]*3+[WATER.key]))
        rows = [LOOSE]*6 + [LONG]*3
        keys = [r.key for r in rows]
        self.assertTrue(can_pack(keys))
        self.assertEqual(keys, [r.key for r in rows])
        for order in (rows, rows[::-1]):
            self.grid = PackLayout()
            self.grid.sync(order)
            self.assert_layout(rows)
            self.assertEqual(self.grid.cells[::16][:3], [LONG]*3)
            self.assertEqual(self.grid.cells[48:], [LOOSE]*6+[None]*2)

    def test_compaction_rotates_large_items_when_required_and_roundtrips(self):
        # Three pairs of 3x2 leave a 2x6 strip: two more must turn.
        rows = [PISTOL]*4 + [LARGE]*4 + [TICKETS, BATTERY]
        g = self.grid
        self.assertTrue(can_pack([r.key for r in rows]))
        g.sync(rows)
        self.assert_layout(rows)
        self.assertTrue(any(g.size(i) == (2, 3) for i in range(48)))
        self.assertFalse(can_pack([PISTOL.key]*9))
        restored = PackLayout()
        self.assertTrue(restored.restore(json.loads(json.dumps(g.snapshot()))))
        restored.sync(rows[::-1])
        self.assertEqual(restored.cells, g.cells)
        self.assertEqual(restored.occupancy, g.occupancy)

    def test_impossible_geometry_rejects_without_changing_state_or_ids(self):
        # Two rifles leave two rows. Two 6x1s leave no 3x2 opening.
        rows = [LONG]*2 + [PIPE]*2 + [LARGE]
        self.assertFalse(can_pack([r.key for r in rows]))
        g = self.grid
        g.sync([PISTOL, WATER])
        self.press("E")
        self.press("R")
        before = g.snapshot()
        ids = copy.deepcopy(g.occupancy)
        with self.assertRaises(ValueError):
            g.sync(rows)
        self.assertEqual(g.snapshot(), before)
        self.assertEqual(g.occupancy, ids)
        self.assertEqual(g.held, 0)
        self.assertTrue(g.rotated(0))
        self.press("Q")
        g.sync([PISTOL, WATER, LOOSE])
        self.assertEqual(g.occupancy[0][4], 3)
        self.assert_layout([PISTOL, WATER, LOOSE])

    def test_stale_smaller_weapon_footprint_cannot_overwrite_inventory(self):
        g = self.grid
        g.sync([TICKETS, LOOSE])
        old = g.snapshot()
        old["stacks"][0].update(key=LONG.key, anchor=2)
        self.assertFalse(g.restore(old))
        self.assert_layout([TICKETS, LOOSE])
        g.sync([LONG, LOOSE])
        self.assert_layout([LONG, LOOSE])

    def test_preview_overlaps_own_source_but_never_another_stack(self):
        g = self.grid
        g.sync([WATER, TICKETS])
        initial = copy.deepcopy(g.occupancy)
        self.press("R")
        self.assertFalse(g.rotated(0))
        g.select(8)
        self.press("E")
        self.assertEqual((g.held, g.cursor), (0, 0))
        self.assertTrue(g.can_place(8))
        self.press("R")
        g.sync([TICKETS, WATER])
        self.assertEqual(g.size(0), (2, 1))
        self.assertTrue(g.rotated(0))
        for target in (0, 1, 7, 47, 48, 55):
            self.assertFalse(g.can_place(target))
            g.select(target)
            self.press("E")
            self.assertEqual(g.held, 0)
            self.assertEqual(g.occupancy, initial)
        self.press("Q")
        self.assertEqual(g.size(0), (1, 2))
        self.assertFalse(g.rotated(0))
        self.assertFalse(g.can_place(2))
        self.move(0, 8)
        self.assert_layout([WATER,TICKETS])
        self.press("E")
        self.press("R")
        self.press("E")
        self.assertTrue(g.rotated(9))
        self.assertIsNone(g.origin(16))
        self.assertEqual(g.origin(9), 8)
        self.assert_layout([WATER,TICKETS])

    def test_pouch_accepts_only_singles_and_swaps_keep_ids(self):
        g = self.grid
        g.sync([WATER, BATTERY, TICKETS])
        self.assertEqual(g.occupancy[6], [None]*8)
        uid = g.occupancy[0][1]
        self.move(1,55)
        self.move(55,2)
        self.assertEqual(g.occupancy[0][2], uid)
        self.assertEqual(g.cells[55], TICKETS)
        self.move(55,8)
        self.assertEqual(g.held, 55)
        self.press("Q")
        self.move(0,40)
        self.assertEqual(g.held, 0)
        self.assertTrue(g.can_place(39))
        self.assertFalse(g.can_place(48))
        self.press("R")
        self.assertFalse(g.can_place(48))
        self.assertTrue(g.can_place(46))
        self.assertFalse(g.can_place(47))
        self.press("Q")
        self.assert_layout([WATER, BATTERY, TICKETS])

    def test_twelve_vests_fill_pack_not_pouch_and_fragmentation_repacks(self):
        g = self.grid
        g.sync([VEST]*12)
        self.assert_layout([VEST]*12)
        self.assertNotIn(None, sum(g.occupancy[:6], []))
        self.assertEqual(g.occupancy[6], [None]*8)
        # An off-tile vest straddles four 2x2 tiles. The final eleven
        # cannot fit without moving it, even with an otherwise empty pack.
        g.sync([VEST])
        self.move(0, 9)
        uid = g.occupancy[1][1]
        self.press("E")
        g.sync([VEST]*12)
        self.assertNotEqual(g.held, 9)
        self.assertEqual(g.occupancy[g.held//8][g.held%8], uid)
        self.assert_layout([VEST]*12)
        self.press("Q")
        g.sync([VEST, BATTERY])
        self.move(2, 52)
        self.move(0, 9)
        g.sync([BATTERY]+[VEST]*11)
        self.assertEqual(g.cells[52], BATTERY)
        self.assert_layout([BATTERY]+[VEST]*11)

    def test_json_roundtrip_before_or_after_sync_uses_only_authoritative_items(self):
        g = self.grid
        rows = [SCANNER, TICKETS, WATER, WATER]
        g.sync(rows)
        self.move(1,53)
        g.select(0)
        self.press("E")
        self.press("R")
        g.select(46)
        self.press("E")
        self.press("E")
        self.press("R")
        g.select(9)
        data = json.loads(json.dumps(g.snapshot()))
        for prefill in (True, False):
            other = PackLayout()
            if prefill:
                other.sync(rows[::-1])
            self.assertTrue(other.restore(data))
            if not prefill:
                self.assertFalse(any(other.cells))
                other.sync(rows[::-1])
            self.assertEqual(other.occupancy, g.occupancy)
            self.assertEqual(other.cells, g.cells)
            self.assertEqual(other.cursor, 9)
            self.assertIsNone(other.held)
            self.assertTrue(other.rotated(46))
            other.sync([BATTERY])
            self.assertCountEqual(filter(None, other.cells), [BATTERY])
        other = PackLayout()
        other.restore(data)
        other.sync([Row(TICKETS.key, "Fresh quantity", 1)])
        self.assertEqual(other.cells[53].quantity, 1)
        self.assertEqual(sum(bool(row) for row in other.cells), 1)

    def test_bad_snapshots_are_atomic(self):
        g = self.grid
        g.sync([WATER, BATTERY])
        self.press("E")
        before = g.snapshot()
        invalid = [None, [], {}, "bad", dict(before,version=2), dict(before,cursor=True),
                   dict(before,stacks=[None]), dict(before,stacks=before["stacks"]*7)]
        for changes in ({"anchor":1}, {"anchor":40}, {"anchor":48}, {"uid":2},
                        {"quantity":0}, {"rotated":1}, {"key":[]}, {"anchor":False}):
            data = copy.deepcopy(before)
            data["stacks"][0].update(changes)
            invalid.append(data)
        for data in invalid:
            self.assertFalse(g.restore(data))
            self.assertEqual(g.snapshot(), before)
            self.assertEqual(g.held, 0)

    def test_mixed_legacy_loadouts_and_repeated_moves_never_lose_a_stack(self):
        rng = random.Random(137)
        g = self.grid
        # Sample shapes uniformly, then select a model. Sampling 60 rifles
        # alongside a handful of supplies makes a packable draw very unlikely.
        choices = {}
        for key, size in FOOTPRINTS.items():
            choices.setdefault(size, []).append(Row(key, key, 1))
        choices.setdefault((1, 1), []).extend((TICKETS, BATTERY))

        def loadout():
            return [rng.choice(group) for group in rng.choices(list(choices.values()), k=12)]

        for _ in range(120):
            rows = loadout()
            while not can_pack([r.key for r in rows]):
                before = g.snapshot()
                with self.assertRaises(ValueError):
                    g.sync(rows)
                self.assertEqual(g.snapshot(), before)
                rows = loadout()
            g.sync(rows)
            self.assert_layout(rows)
            for _ in range(4):
                g.select(rng.choice([i for i,r in enumerate(g.cells) if r]))
                self.press("E")
                if rng.randrange(2):
                    self.press("R")
                g.select(rng.randrange(56))
                allowed = g.can_place(g.cursor)
                self.press("E")
                self.assertEqual(g.held is None, allowed)
                self.press("Q")
                self.assert_layout(rows)
            before = copy.deepcopy(g.occupancy)
            g.sync(rows[::-1])
            self.assertEqual(g.occupancy, before)


if __name__ == "__main__":
    unittest.main()

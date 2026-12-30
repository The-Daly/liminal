import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_panel import Terminal
from expedition_injury import VEST
from expedition_run import AMMO, BATTERY, EMPTY_BOTTLE, SCRAP, TICKET, WATER, ExpeditionRun


class PanelTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.run = ExpeditionRun(Path(folder.name) / "meg.json")
        self.run.deploy()
        self.run.loot("arrival")

    def focus(self, panel, key):
        grid = panel.layout
        anchor = next(i for i, row in enumerate(grid.cells) if row and row.key == key)
        grid.select(anchor)
        return anchor

    def open_actions(self, panel, key):
        self.focus(panel, key)
        panel.handle({"RightMouseButton"})
        self.assertEqual(panel.context_index, 0)
        self.assertEqual(panel.context_actions[0], "Inspect")
        return panel.context_actions

    def test_weapon_hover_uses_live_stock_without_changing_the_quote(self):
        panel = Terminal(self.run, "trade")
        weapons = [row.key for row in panel.rows() if row.key + "_v0" in self.run._registry.weapons]
        self.assertGreaterEqual(len(weapons), 64)
        for key in weapons:
            weapon = self.run._registry.weapons[key + "_v0"]
            stats = panel.weapon_stats(key)
            self.assertIn(f'Capacity {weapon["magazine_size"]}', stats)
            self.assertIn("5 pellets" if weapon["weapon_type"] == "Shotgun" else "Single projectile", stats)
        self.assertFalse(panel.weapon_stats(WATER))
        self.assertEqual((panel.action, panel.index, panel.quantity), ("Buy", 0, 1))

    def test_scroll_keeps_quote_and_covers_every_offer(self):
        panel = Terminal(self.run, "trade")
        panel.handle({"Right"})
        quote = panel.index, panel.quantity
        self.assertFalse(panel.scroll_stock(-1))
        rows = panel.rows()
        seen = set()
        while True:
            start = panel.stock_top * panel.STOCK_COLUMNS
            seen.update(row.key for row in rows[start:start+panel.PAGE])
            if not panel.scroll_stock(1):
                break
        self.assertEqual(seen, {row.key for row in rows})
        self.assertEqual((panel.index, panel.quantity), quote)
        panel.handle({"Down"})
        self.assertEqual((panel.index, panel.stock_top), (3, 1))
        panel.handle({"R"})
        self.assertEqual(panel.stock_top, 0)
        self.assertFalse(panel.scroll_stock(1))

    def test_trade_slip_reports_only_carried_compatible_models(self):
        panel = Terminal(self.run, "trade")
        part = "attachment_scope"
        self.assertIn("NO COMPATIBLE", panel.counter_fit(part))
        for key in ("weapon_ld_m4a1", "weapon_ld_ak74"):
            self.run._inventory.carried.add_item(self.run._registry, key)
            self.assertIn("OPTIC", panel.counter_fit(key))
        self.assertIn("+1", panel.counter_fit(part))
        self.assertIn("NONE", panel.counter_fit("weapon_service_pistol"))

    def test_pack_navigation_does_not_change_inventory(self):
        panel = Terminal(self.run,"pack")
        before = self.run.pack
        for _ in range(len(before)):
            self.assertIn("Inspect",panel.actions)
            self.assertIn(panel.rows()[panel.index].name,panel.display()[3])
            for key in ("F","E","K"):
                panel.handle({key})
        self.assertEqual(self.run.pack,before)
        self.assertEqual(panel.index,0)

    def test_counter_selection_never_commits_or_switches_to_an_invalid_sale(self):
        panel = Terminal(self.run, "trade")
        before = tuple(self.run.pack)
        panel.select_offer("Buy", BATTERY)
        panel.handle({"Right"})
        panel.select_offer("Sell", "unknown")
        self.assertEqual((panel.action, panel.rows()[panel.index].key, panel.quantity),
                         ("Buy", BATTERY, 2))
        panel.select_offer("Sell", SCRAP)
        self.assertEqual((panel.action, panel.rows()[panel.index].key, panel.quantity),
                         ("Sell", SCRAP, 1))
        panel.handle({"R"})
        panel.select_offer("Buy", self.run.pack_offers[-1].key)
        self.assertTrue(panel.browsing_packs)
        self.assertEqual(panel.index, len(self.run.pack_offers)-1)
        self.assertEqual(tuple(self.run.pack), before)

    def test_sale_and_quantity(self):
        panel = Terminal(self.run,"trade")
        self.assertIn("Need",panel.handle({"E"}))
        panel.handle({"F"})
        self.assertEqual(panel.rows()[0].key,SCRAP)
        self.assertIn("Sold",panel.handle({"E"}))
        self.assertEqual(panel.rows(),[])
        self.assertIn("No scrap",panel.display()[3][0])
        panel.handle({"F"})
        panel.handle({"K"})
        self.assertEqual(panel.rows()[panel.index].key,BATTERY)
        panel.handle({"Right"})
        self.assertIn("16 T",panel.display()[3][-1])
        self.assertIn("Need",panel.handle({"E"}))
        self.assertIn("Bought",panel.handle({"E"}))
        self.assertEqual(self.run._inventory.carried.quantity(TICKET),0)

    def test_grid_tracks_individual_stacks_and_ignores_cancelled_moves(self):
        panel = Terminal(self.run, "pack")
        before = self.run.pack
        first = panel.layout.cells[0]
        self.assertIn("MILITARY RUCKSACK", panel.display()[0])
        panel.handle({"E"})
        panel.handle({"Down"})
        panel.handle({"Down"})
        panel.handle({"Q"})
        self.assertEqual(panel.layout.cells[0], first)
        panel.handle({"Up"})
        panel.handle({"Up"})
        panel.handle({"E"})
        panel.handle({"Down"})
        panel.handle({"Down"})
        panel.handle({"E"})
        reopened = Terminal(self.run, "pack", panel.layout)
        target = 2 * reopened.layout.COLUMNS
        self.assertEqual(reopened.layout.cells[target], first)
        self.assertIsNone(reopened.layout.cells[0])
        self.assertEqual(reopened.display()[3][0], first.name)
        self.assertEqual(self.run.pack, before)

    def test_covered_cell_inspects_anchor_and_rotates_when_held(self):
        panel = Terminal(self.run, "pack")
        grid = panel.layout
        anchor = self.focus(panel, "tool_meg_entity_scanner")
        width, height = grid.size(anchor)
        self.assertGreater(width * height, 1)
        other = anchor + (grid.COLUMNS if height > 1 else 1)
        self.assertIsNone(grid.cells[other])
        grid.select(other)
        self.assertEqual(panel.display()[3][0], grid.cells[anchor].name)
        panel.handle({"RightMouseButton"})
        self.assertEqual(panel.context_actions, ("Inspect",))
        self.assertIn(grid.cells[anchor].name, panel.handle({"Enter"}))
        self.assertEqual(panel.context_actions, ())
        panel.handle({"E"})
        self.assertEqual(grid.held, anchor)
        self.assertIn("Rotate", panel.display()[-1])
        grid.select(3 * grid.COLUMNS)
        panel.handle({"R"})
        panel.handle({"E"})
        self.assertEqual(grid.size(grid.cursor), (height, width))

    def test_context_toggle_cancel_and_empty_cell(self):
        panel = Terminal(self.run, "pack")
        self.assertFalse(panel.context_actions)
        self.open_actions(panel, WATER)
        panel.handle({"RightMouseButton"})
        self.assertFalse(panel.context_actions)
        before = self.run.pack
        self.open_actions(panel, WATER)
        panel.handle({"Up"})
        self.assertEqual(panel.context_index, len(panel.context_actions)-1)
        panel.handle({"Q", "E"})
        self.assertEqual(panel.context_actions, ())
        self.assertEqual(panel.context_index, 0)
        self.assertIsNone(panel.layout.held)
        panel.layout.select(len(panel.layout.cells)-1)
        panel.handle({"RightMouseButton"})
        self.assertFalse(panel.context_actions)
        self.assertEqual(self.run.pack, before)

    def test_pouch_accepts_single_cells_and_keeps_swap_and_focus(self):
        panel = Terminal(self.run, "pack")
        grid = panel.layout
        before = self.run.pack
        pouch = grid.PACK_ROWS * grid.COLUMNS
        self.assertEqual(grid.SLOTS - pouch, 8)
        self.assertEqual(len(grid.cells) - grid.SLOTS, 3)
        self.assertEqual(set(grid.mounts), {"Sling", "Back", "Sidearm"})
        source = self.focus(panel, WATER)
        panel.handle({"E"})
        grid.select(pouch)
        self.assertIn("1x1", panel.display()[-1])
        panel.handle({"E"})
        self.assertIsNone(grid.origin(pouch))
        self.assertEqual(grid.cells[source].key, WATER)
        panel.handle({"Q"})
        self.focus(panel, SCRAP)
        panel.handle({"E"})
        grid.select(pouch)
        panel.handle({"E"})
        self.assertEqual(panel.display()[3][0], "Scrap Metal")
        tickets = self.focus(panel, TICKET)
        panel.handle({"E"})
        grid.select(pouch)
        panel.handle({"E"})
        self.assertEqual(grid.cells[tickets].key, SCRAP)
        self.assertEqual(grid.cells[pouch].key, TICKET)
        panel.handle({"RightMouseButton"})
        self.assertIn("Old Movie Ticket", panel.handle({"Enter"}))
        self.assertEqual(before, self.run.pack)

    def test_drink_uses_live_rules_and_refreshes_field_and_office(self):
        panel = Terminal(self.run, "pack")
        self.open_actions(panel, WATER)
        panel.handle({"Down"})
        self.assertIn("full", panel.handle({"Enter"}))
        self.run.tick(10)
        self.open_actions(panel, WATER)
        panel.handle({"Down"})
        self.assertIn("Drank", panel.handle({"E"}))
        self.assertEqual(panel.layout.cells[panel.layout.cursor].key, EMPTY_BOTTLE)
        self.assertFalse(self.run._inventory.carried.quantity(WATER))
        self.assertFalse(panel.context_actions)
        self.run.extract(False)
        self.run.search_office(1, "test-cache")
        self.run.office_tick(10, 1)
        panel = Terminal(self.run, "pack")
        self.open_actions(panel, WATER)
        panel.handle({"Down"})
        self.assertIn("Drank", panel.handle({"Enter"}))
        self.assertFalse(self.run._inventory.carried.quantity(WATER))
        self.assertEqual(self.run._inventory.carried.quantity(EMPTY_BOTTLE), 2)

    def test_metadata_limits_equipment_to_issued_tools_and_active_vest(self):
        panel = Terminal(self.run, "pack")
        self.assertEqual(panel.equipment["Pack"], self.run._inventory.backpack.label)
        self.assertEqual(panel.equipment["Light"], "Flashlight")
        self.assertEqual(tuple(panel.equipment), ("Pack", "Vest", "Light", "Sidearm"))
        self.assertEqual(panel.equipment["Sidearm"], "Empty")
        self.assertEqual(panel.equipment["Vest"], "Empty")
        self.assertEqual(self.open_actions(panel, "item_flashlight"), ("Inspect",))
        panel.handle({"Q"})
        self.assertEqual(self.open_actions(panel, SCRAP), ("Inspect", "Discard one"))
        panel.handle({"Q"})
        self.run._inventory.carried.add_item(self.run._registry, VEST)
        panel.display()
        for _ in range(2):
            was_worn = self.run.vest_equipped
            actions = self.open_actions(panel, VEST)
            self.assertEqual(actions[1], "Unequip" if was_worn else "Equip")
            panel.handle({"Down"})
            panel.handle({"E"})
            self.assertEqual(self.run.vest_equipped, not was_worn)
            name = self.run._registry.item(VEST)["display_name"]
            self.assertEqual(panel.equipment["Vest"], "Empty" if was_worn else name)
        self.run.extract(False)
        self.assertEqual(panel.equipment["Light"], "Empty")
        self.open_actions(panel, VEST)
        panel.handle({"Down"})
        panel.handle({"Enter"})
        self.assertEqual(panel.equipment["Vest"], name if was_worn else "Empty")

    def test_sidearm_follows_carried_pistol_only(self):
        panel = Terminal(self.run, "pack")
        bag = self.run._inventory.carried
        registry = self.run._registry
        bag.add_item(registry, "weapon_pipe_shotgun")
        self.assertEqual(panel.equipment["Sidearm"], "Empty")
        bag.add_item(registry, "weapon_service_pistol")
        self.assertEqual(panel.equipment["Sidearm"], registry.item("weapon_service_pistol")["display_name"])
        bag.remove_item("weapon_service_pistol")
        self.assertEqual(panel.equipment["Sidearm"], "Empty")

    def test_unpack_routes_box_id_once_and_refreshes_layout(self):
        registry = self.run._registry
        bag = self.run._inventory.carried
        boxes = ("ammo_box_9mm_small", "ammo_box_9mm_large")
        records = {key: dict(registry.item(AMMO), item_id=key, display_name=key) for key in boxes}

        def unpack(key):
            bag.remove_item(key)
            bag.add_item(registry, AMMO)
            return "Unpacked."

        with patch.dict(registry.items, records), patch.object(
                self.run, "unpack_ammo", create=True, side_effect=unpack) as callback:
            for key, button in zip(boxes, ("Enter", "E")):
                bag.add_item(registry, key)
                panel = Terminal(self.run, "pack")
                self.assertEqual(self.open_actions(panel, key)[1], "Unpack")
                panel.handle({"Down"})
                self.assertEqual(panel.handle({button}), "Unpacked.")
                callback.assert_called_once_with(key)
                callback.reset_mock()
                self.assertFalse(panel.context_actions)
                self.assertFalse(any(row and row.key == key for row in panel.layout.cells))
                self.assertNotIn("Unpack", self.open_actions(panel, AMMO))

    def test_discard_one_requires_separate_positive_confirmation(self):
        panel = Terminal(self.run, "pack")
        count = self.run._inventory.carried.quantity(TICKET)
        for confirm in (False, True):
            self.open_actions(panel, TICKET)
            panel.handle({"Up"})
            panel.handle({"E"})
            self.assertEqual(panel.context_actions, ("Cancel", "Confirm discard"))
            self.assertIn("Old Movie Ticket", panel.display()[-1])
            self.assertEqual(self.run._inventory.carried.quantity(TICKET), count)
            if confirm:
                panel.handle({"Down"})
            panel.handle({"Enter"})
            self.assertFalse(panel.context_actions)
            self.assertEqual(self.run._inventory.carried.quantity(TICKET), count-int(confirm))

    def test_confirmation_cannot_follow_mouse_to_another_stack(self):
        panel = Terminal(self.run, "pack")
        before = self.run.pack
        self.open_actions(panel, SCRAP)
        for key in ("Up", "Enter", "Down"):
            panel.handle({key})
        self.focus(panel, TICKET)
        panel.handle({"E"})
        self.assertFalse(panel.context_actions)
        self.assertIsNone(panel.layout.held)
        self.assertEqual(self.run.pack, before)

    def test_locker_clamps_selection_and_restores_quantity(self):
        self.run.extract(False)
        panel = Terminal(self.run,"locker")
        self.assertFalse(panel.rows())
        panel.handle({"F"})
        row = next(i for i,r in enumerate(panel.rows()) if r.key == TICKET)
        for _ in range(row):
            panel.handle({"K"})
        for _ in range(20):
            panel.handle({"Right"})
        self.assertEqual(panel.quantity,5)
        panel.handle({"Left"})
        self.assertIn("Stored",panel.handle({"E"}))
        self.assertEqual(panel.quantity,1)
        panel.handle({"F"})
        self.assertEqual(panel.rows()[0].quantity,4)
        self.assertIn("Withdrew",panel.handle({"E"}))
        self.assertEqual(panel.rows()[0].quantity,3)

    def test_seeded_container_tables_not_tool_gated_crate(self):
        with patch("expedition_run.roll_loot",return_value=SCRAP) as roll:
            for site,table in (("utility_room_cluster","loot_level1_locker_security"),
                               ("fogged_storage_bay","loot_level1_cabinet_survival"),
                               ("bntg_broken_trader_kiosk","loot_level1_basic")):
                self.run.loot(site)
                roll.assert_called_with(self.run._registry,table)
                self.run.loot(site)
            self.assertEqual(roll.call_count,3)

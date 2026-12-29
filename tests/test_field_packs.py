"""Field pack economy, physical mounts and loss across the three local profiles."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from expedition_panel import Terminal
from expedition_run import AMMO, SCRAP, SURVEY_CASES, TICKET, WATER, ExpeditionRun
from inventory_model import InventoryError
from pack_layout import PackLayout, can_carry
from pack_pointer import PackPointer
from starter_packs import CATALOG, ISSUE
from threshold_stack import fixtures

RIFLE = "weapon_survey_rifle"


class FieldPackTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_starters_and_all_upgrades(self):
        labels = set()
        for team, offers in CATALOG.items():
            run = ExpeditionRun(self.root / (team + ".json"))
            self.assertEqual(run._inventory.backpack, ISSUE[team])
            self.assertEqual(len(offers), 6)
            run.deploy()
            bag = run._inventory.carried
            bag.add_item(run._registry, TICKET, 800)
            panel = Terminal(run, "trade")
            panel.handle({"R"})
            for model in offers:
                labels.add(model.label)
                previous = run._inventory.backpack
                self.assertIn(model.label, panel.display()[3])
                self.assertEqual(model.rows, previous.rows + 1)
                self.assertGreater(model.comfort, previous.comfort)
                self.assertGreater(model.limit, previous.limit)
                balance = bag.quantity(TICKET)
                self.assertIn("Fitted", panel.handle({"E"}))
                self.assertEqual(run._inventory.backpack, model)
                self.assertEqual((bag.pack_rows, bag.max_weight), (model.rows, model.limit))
                self.assertNotIn("Fitted", panel.handle({"E"}))
                self.assertEqual(bag.quantity(TICKET), balance - model.price)
                panel.handle({"K"})
            run.extract(False)
            saved = ExpeditionRun(run._path)
            self.assertEqual(saved._inventory.backpack, offers[-1])
            saved.deploy()
            saved.die()
            self.assertEqual(saved._inventory.backpack, ISSUE[team])
            self.assertEqual(ExpeditionRun(run._path)._inventory.backpack, ISSUE[team])
        self.assertEqual(len(labels), 18)

    def test_wrong_team_insufficient_funds_and_unsheltered_loss(self):
        run = ExpeditionRun(self.root / "clippers.json")
        good = run.pack_offers[0]
        self.assertNotIn("Fitted", run.buy_pack(good.key))
        run.deploy()
        self.assertIn("Need", run.buy_pack(good.key))
        run._inventory.carried.add_item(run._registry, TICKET, good.price)
        self.assertNotIn("Fitted", run.buy_pack(CATALOG["meg"][0].key))
        self.assertIn("Fitted", run.buy_pack(good.key))
        self.assertEqual(ExpeditionRun(run._path)._inventory.backpack, ISSUE["clippers"])
        run.extract(False)
        self.assertEqual(run._inventory.backpack, good)
        run.leave_field(sheltered=False)
        self.assertEqual(ExpeditionRun(run._path)._inventory.backpack, ISSUE["clippers"])

    def test_actual_three_case_route_plus_supplies_reload_and_bank(self):
        for team in ISSUE:
            run = ExpeditionRun(self.root / (team + ".json"))
            for layer, key in SURVEY_CASES.items():
                self.assertIn(key, {k for kind, k, _, _ in fixtures(layer) if kind == "case"})
                self.assertIn("Survey Rifle", run.search_office(layer, key))
                self.assertIn("already", run.search_office(layer, key))
            self.assertIn("Deployed", run.deploy())
            bag = run._inventory.carried
            for key in (AMMO, "ammo_box_9mm_large", "weapon_service_pistol", "item_trail_string_spool",
                        "item_chalk_bundle", "item_gunpowder_pouch", "armor_scrap_padded_vest",
                        "item_spent_casings", "ammo_shell_crude", "ammo_box_9mm_small"):
                bag.add_item(run._registry, key)
            grid = Terminal(run, "pack").layout
            self.assertEqual(bag.quantity("ammo_rifle_crude"), 18)
            self.assertEqual(len(bag.stacks), 20)
            self.assertTrue(all(grid.cells[grid.mounts[k]].key == RIFLE for k in ("Sling", "Back")))
            self.assertEqual(grid.cells[grid.mounts["Sidearm"]].key, "weapon_service_pistol")
            self.assertEqual(sum(bool(r and r.key == RIFLE) for r in grid.cells[:grid.SLOTS]), 1)
            run.save_pack_positions(grid.snapshot())
            self.assertIn("Extracted", run.extract(False))
            run = ExpeditionRun(run._path)
            self.assertEqual(run._inventory.carried.quantity(RIFLE), 3)
            run.deposit()
            self.assertEqual(ExpeditionRun(run._path)._inventory.personal.quantity(RIFLE), 3)

    def test_weight_penalty_and_hard_stop(self):
        run = ExpeditionRun(self.root / "meg.json")
        bag = run._inventory.carried
        bag.add_item(run._registry, SCRAP, 125)
        self.assertEqual(run.speed_factor, 1)
        bag.add_item(run._registry, SCRAP, 50)
        self.assertTrue(.6 < run.speed_factor < 1)
        bag.add_item(run._registry, SCRAP, 25)
        self.assertAlmostEqual(run.speed_factor, .6)
        with self.assertRaises(InventoryError):
            bag.add_item(run._registry, WATER)
        self.assertEqual(bag.quantity(WATER), 0)
        bag.remove_item(SCRAP, 75)
        self.assertEqual(run.speed_factor, 1)

    def test_mount_drag_gear_filter_and_quick_reference_after_resize(self):
        run = ExpeditionRun(self.root / "bntg.json")
        for item in (WATER, RIFLE, "weapon_sawed_off"):
            run._inventory.carried.add_item(run._registry, item)
        panel, pointer = Terminal(run, "pack"), PackPointer()
        grid = panel.layout
        before = run.pack

        def drag(source, dest):
            class Hit:
                def pack_gear_hit(self):
                    return target if isinstance(target, str) else None

                def pack_hit(self):
                    return target if isinstance(target, int) else None

            for target, keys in ((source, {"LeftMouseButton"}), (dest, set())):
                commands, _ = pointer.update(panel, Hit(), keys, keys)
                panel.handle(commands)

        drag("Sling", 16)
        self.assertEqual(grid.cells[16].key, RIFLE)
        drag(0, "Sling")
        self.assertIsNotNone(grid.held)
        panel.handle({"Q"})
        drag(16, "Sling")
        drag("Sling", "Back")
        self.assertEqual(grid.cells[grid.mounts["Back"]].key, RIFLE)
        drag(0, "One")
        drag(0, 3)
        self.assertEqual(grid.pinned("One"), 3)
        self.assertEqual(run.pack, before)
        bigger = grid.resized(12)
        bigger.sync(panel.rows())
        self.assertEqual(bigger.cells[bigger.mounts["Back"]].key, RIFLE)
        self.assertEqual(bigger.pinned("One"), 3)
        self.assertFalse(bigger.pin("Two", bigger.mounts["Back"]))
        run._inventory.carried.remove_item(WATER)
        bigger.sync(panel.rows())
        self.assertIsNone(bigger.pinned("One"))

    def test_maximum_volume_is_available_and_no_mount_takes_supplies(self):
        for rows in range(6, 13):
            keys = [RIFLE]*3 + [AMMO]*(8*rows-16+8)
            self.assertTrue(can_carry(keys, rows))
            self.assertFalse(can_carry(keys + [AMMO], rows))
            self.assertFalse(can_carry([AMMO]*(8*rows+9), rows))
        grid = PackLayout(mounts=True)
        self.assertFalse(grid.restore({"cursor": 0, "version": 1, "stacks": [
            {"uid": 1, "key": WATER, "quantity": 1, "anchor": grid.mounts["Sling"]}
        ]}))

    def test_discard_removes_selected_rifle_not_an_identical_copy(self):
        run = ExpeditionRun(self.root / "meg.json")
        for _ in range(3):
            run._inventory.carried.add_item(run._registry, RIFLE)
        panel = Terminal(run, "pack")
        self.assertIn("8 x 6", panel.handle({"Gear:Pack"}))
        grid = panel.layout
        grid.select(grid.mounts["Sling"])
        for key in ("Enter", "Up", "E", "Down", "E"):
            panel.handle({key})
        self.assertIsNone(grid.cells[grid.mounts["Sling"]])
        self.assertEqual(grid.cells[grid.mounts["Back"]].key, RIFLE)
        self.assertEqual(grid.cells[0].key, RIFLE)
        self.assertEqual(run._inventory.carried.quantity(RIFLE), 2)

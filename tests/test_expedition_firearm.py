import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_firearm import Firearm, RELOAD_SECONDS
from expedition_panel import Terminal
from expedition_locker import transfer
from expedition_run import SCRAP, TICKET, ExpeditionRun
from weapon_model import roll_noise_response


PISTOL = "weapon_service_pistol"
AMMO = "ammo_9mm_crude"
NOISE = "noise_level1_gunshot_flicker_v0"


class FirearmTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"
        self.run = ExpeditionRun(self.path)
        self.run.deploy()
        self.gun = Firearm(self.run)

    def give(self, item_id, quantity=1):
        self.run._inventory.carried.add_item(self.run._registry, item_id, quantity)

    def assert_counts(self, loaded, reserve):
        self.assertEqual((self.gun.loaded, self.gun.reserve), (loaded, reserve))
        carried = {key: n for key, _, n in self.run.pack}
        self.assertEqual(carried.get(AMMO, 0), loaded + reserve)

    def finish_reload(self):
        self.assertTrue(self.gun.reload())
        self.assertTrue(self.gun.reloading)
        self.gun.tick(RELOAD_SECONDS)
        self.assertFalse(self.gun.reloading)

    def test_office_pistol_cancels_at_hub_and_saves_only_real_shots(self):
        self.give(PISTOL)
        self.give(AMMO, 9)
        self.give("attachment_light")
        self.run.extract(False)
        self.assertFalse(self.gun.controls)
        self.run.in_office = True
        self.assertTrue(self.gun.controls)
        self.assertTrue(self.gun.toggle_attachment("attachment_light"))
        self.assertFalse(self.gun.light)
        self.assertNotIn(PISTOL, self.run.fittings)
        self.gun.reload()
        self.gun.tick(RELOAD_SECONDS / 2)
        self.assertTrue(self.gun.reloading)
        self.run.in_office = False
        self.gun.sync()
        self.assertTrue(self.gun.fire())
        self.run.in_office = True
        self.gun.tick(RELOAD_SECONDS)
        self.assertFalse(self.gun.reloading)
        self.assert_counts(0, 9)
        self.finish_reload()
        self.assertEqual(self.gun.fire(), "")
        self.assert_counts(7, 1)
        restored = ExpeditionRun(self.path)
        self.assertFalse(restored.in_office)
        self.assertEqual(restored._inventory.carried.quantity(AMMO), 8)

    def test_field_pack_load_unload_cycle_cannot_mint_ammo(self):
        self.give(PISTOL)
        self.give(AMMO, 10)
        terminal = Terminal(self.run, "pack", field_gun=self.gun)
        grid = terminal.layout
        grid.select(next(i for i,r in enumerate(grid.cells) if r and r.key == PISTOL))
        def invoke(action):
            terminal.handle({"Enter"})
            terminal.context_index = terminal.context_actions.index(action)
            terminal.handle({"Enter"})
        invoke("Load magazine")
        self.assertEqual(terminal.magazine(), (0,8,10,True))
        self.assertIn("reloading", self.gun.unload())
        self.gun.tick(RELOAD_SECONDS)
        self.assertEqual(self.gun.fire(), "")
        self.assertEqual(terminal.magazine(), (7,8,2,False))
        invoke("Unload magazine")
        self.assert_counts(0,9)
        self.assertIn("empty", self.gun.unload())
        self.assert_counts(0,9)
        invoke("Load magazine")
        self.gun.tick(RELOAD_SECONDS)
        self.assert_counts(8,1)

    def test_loan_cannot_debit_real_rounds_trigger_a_hunt_or_leave_the_range(self):
        self.give(PISTOL)
        self.give(AMMO, 3)
        self.finish_reload()
        loan = Firearm(self.run, practice=True)
        with patch("expedition_firearm.roll_noise_response") as roll:
            for _ in range(2):
                loan.reload()
                loan.tick(RELOAD_SECONDS)
                for _ in range(8):
                    self.assertEqual(loan.fire(), "")
            self.assertEqual(loan.fire(), "Out of ammo.")
            roll.assert_not_called()
        self.assert_counts(3, 0)
        self.run.extract(False)
        pack = ExpeditionRun(self.path)._inventory.carried
        self.assertEqual((pack.quantity(PISTOL), pack.quantity(AMMO)), (1,3))

    def test_no_free_gear_or_substitutions(self):
        self.assertFalse(self.gun.owned)
        self.assert_counts(0, 0)
        self.assertEqual(self.gun.noise, "")
        self.give("weapon_pipe_shotgun")
        self.give("ammo_shell_crude")
        before = self.run.pack
        self.assertTrue(self.gun.reload())
        self.gun.tick(30)
        self.assertTrue(self.gun.fire())
        self.assertFalse(self.gun.owned)
        self.assertEqual(self.run.pack, before)
        self.give(PISTOL)
        self.assertTrue(self.gun.owned)
        self.assertTrue(self.gun.reload())
        self.assertFalse(self.gun.reloading)
        self.assertTrue(self.gun.fire())
        self.assert_counts(0, 0)

    def test_reload_is_timed_and_never_spends_inventory(self):
        self.give(PISTOL)
        self.give(AMMO, 10)
        self.assertEqual(self.gun.capacity, 8)
        self.assertTrue(self.gun.fire())
        self.assert_counts(0, 10)
        self.gun.reload()
        for dt in (0, -1, float("nan"), float("inf")):
            self.gun.tick(dt)
        self.gun.tick(RELOAD_SECONDS / 2)
        self.assertTrue(self.gun.reloading)
        self.assertTrue(self.gun.fire())
        self.assertTrue(self.gun.reload())  # Must not restart the timer.
        self.assert_counts(0, 10)
        self.gun.tick(RELOAD_SECONDS / 2)
        self.assert_counts(8, 2)
        self.assertTrue(self.gun.reload())
        self.assertFalse(self.gun.reloading)
        self.assertEqual(self.gun.fire(), "")
        self.assert_counts(7, 2)
        self.gun.reload()
        self.assertTrue(self.gun.fire())
        self.assert_counts(7, 2)
        for _ in range(60):
            self.gun.tick(RELOAD_SECONDS / 60)
        self.assert_counts(8, 1)
        for _ in range(8):
            self.assertEqual(self.gun.fire(), "")
        self.assertTrue(self.gun.fire())
        self.assert_counts(0, 1)
        self.finish_reload()
        self.assert_counts(1, 0)
        self.assertTrue(self.gun.reload())
        self.assertFalse(self.gun.reloading)
        self.assertEqual(self.gun.fire(), "")
        self.assertTrue(self.gun.fire())
        self.assert_counts(0, 0)

    def test_only_live_shots_roll_the_seeded_level_response(self):
        self.give(PISTOL)
        self.give(AMMO, 2)
        rng = random.Random(2)
        with patch("expedition_firearm.roll_noise_response",
                   side_effect=lambda reg, key: roll_noise_response(reg, key, rng)) as roll:
            self.assertTrue(self.gun.fire())
            self.finish_reload()
            roll.assert_not_called()
            self.assertEqual(self.gun.fire(), "")
            roll.assert_called_once_with(self.run._registry, NOISE)
            self.assertEqual(self.gun.noise, "EntityApproach")
            self.assertEqual(self.gun.fire(), "")
            self.assertTrue(self.gun.fire())
            self.assertEqual(roll.call_count, 2)
            self.assertEqual(self.gun.noise, "")

    def test_trades_use_current_pack_and_sales_cannot_duplicate_ammo(self):
        self.give(TICKET, 300)
        self.give(SCRAP)
        self.assertTrue(self.run.buy(AMMO, 6).startswith("Bought "))
        self.assertTrue(self.gun.reload())
        self.assertFalse(self.gun.reloading)
        self.assertTrue(self.run.buy(PISTOL).startswith("Bought "))
        self.finish_reload()
        before = self.run.pack
        for item in (PISTOL, AMMO):
            self.assertFalse(self.run.sell(item).startswith("Sold "))
        self.assertEqual(self.run.pack, before)
        self.assertTrue(self.run.sell(SCRAP).startswith("Sold "))
        self.assertTrue(self.run.buy(AMMO, 4).startswith("Bought "))
        self.assert_counts(6, 4)
        self.assertEqual(self.gun.fire(), "")
        self.assert_counts(5, 4)

    def test_live_pack_limits_loaded_count_and_pending_reload(self):
        self.give(PISTOL)
        self.give(AMMO, 9)
        self.finish_reload()
        self.run._inventory.carried.remove_item(AMMO, 8)
        self.assert_counts(1, 0)
        self.assertEqual(self.gun.fire(), "")
        self.assertTrue(self.gun.fire())
        self.assert_counts(0, 0)
        self.give(AMMO, 4)
        self.gun.reload()
        self.run._inventory.carried.remove_item(PISTOL)
        self.gun.tick(10)
        self.assertFalse(self.gun.reloading)
        self.assertTrue(self.gun.fire())
        self.assert_counts(0, 4)

    def test_extraction_preserves_unspent_ammo_not_reload_state(self):
        self.give(PISTOL)
        self.give(AMMO, 10)
        self.finish_reload()
        self.assertEqual(self.gun.fire(), "")
        self.gun.reload()
        self.run.extract(False)
        self.assertFalse(self.gun.reloading)
        self.assertTrue(self.gun.fire())
        self.assertTrue(self.gun.reload())
        self.gun.tick(10)
        self.assert_counts(0, 9)
        self.run = ExpeditionRun(self.path)
        self.run.deploy()
        self.gun = Firearm(self.run)
        self.assertTrue(self.gun.owned)
        self.assertTrue(self.gun.fire())
        self.assert_counts(0, 9)
        self.finish_reload()
        self.assert_counts(8, 1)

    def test_death_cancels_reload_and_never_draws_from_locker(self):
        self.give(PISTOL)
        self.give(AMMO, 12)
        self.run.extract(False)
        self.run.deposit()
        transfer(self.run, PISTOL)
        transfer(self.run, AMMO, 2)
        self.run.deploy()
        self.gun = Firearm(self.run)
        self.assert_counts(0, 2)
        self.gun.reload()
        self.run.die()
        self.gun.tick(10)
        self.assertFalse(self.gun.owned)
        self.assertFalse(self.gun.reloading)
        self.assertTrue(self.gun.fire())
        self.assert_counts(0, 0)
        restored = ExpeditionRun(self.path)
        self.assertEqual(restored.pack, [])
        self.assertEqual(restored._inventory.personal.quantity(AMMO), 10)


if __name__ == "__main__":
    unittest.main()

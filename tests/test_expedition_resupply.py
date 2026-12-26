import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_firearm import Firearm, RELOAD_SECONDS
from expedition_injury import VEST
from expedition_run import AMMO, BATTERY, RESUPPLY, SCRAP, TICKET, WATER, ExpeditionRun
from service_halls_plan import WINGS


class ResupplyTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "profile.json"
        self.run = ExpeditionRun(self.path)

    def test_exact_sites_award_fixed_bundles_once_without_rolling_or_trading(self):
        run = self.run
        self.assertEqual(RESUPPLY.keys(), WINGS.keys())
        self.assertEqual(run.resupply("Sump Gallery"), "Deploy first.")
        run.deploy()
        before, stock = run.pack, run.stock
        for invalid in ("", "arrival", "sump gallery", "Sump Gallery ", None, []):
            self.assertIn("Unknown", run.resupply(invalid))
            self.assertFalse(run.resupplied(invalid))
        self.assertEqual(run.pack, before)
        with patch("expedition_run.roll_loot") as roll:
            for zone, bundle in RESUPPLY.items():
                with self.subTest(zone=zone):
                    self.assertGreaterEqual(bundle[WATER], 1)
                    self.assertIn(bundle[AMMO], range(2, 6))
                    self.assertTrue({BATTERY, SCRAP}.intersection(bundle))
                    self.assertFalse(run.resupplied(zone))
                    old = dict((key, n) for key, _, n in run.pack)
                    self.assertIn("Crude 9mm", run.resupply(zone))
                    self.assertTrue(run.resupplied(zone))
                    self.assertFalse(run.searched(zone))
                    delta = {key: n - old.get(key, 0) for key, _, n in run.pack
                             if n != old.get(key, 0)}
                    self.assertEqual(delta, bundle)
                    after = run.pack
                    self.assertIn("already", run.resupply(zone))
                    self.assertEqual(run.pack, after)
            roll.assert_not_called()
        self.assertEqual(run.stock, stock)

    def test_normal_cache_and_resupply_are_independent_in_either_order(self):
        run = self.run
        run.deploy()
        with patch("expedition_run.roll_loot", return_value=TICKET) as roll:
            for zone, first in (("Sump Gallery", run.loot), ("Relay Choir", run.resupply)):
                first(zone)
                self.assertEqual(run.searched(zone), first == run.loot)
                self.assertEqual(run.resupplied(zone), first == run.resupply)
                run.loot(zone)
                run.resupply(zone)
                self.assertTrue(run.searched(zone))
                self.assertTrue(run.resupplied(zone))
            self.assertEqual(roll.call_count, 2)
        self.assertEqual(run._inventory.carried.quantity(TICKET), 2)
        self.assertEqual(run._inventory.carried.quantity(AMMO), 6)

    def test_slot_and_weight_failures_allow_a_complete_retry(self):
        run = self.run
        run.deploy()
        zone = "Lost Parcel Bay"
        pack = run._inventory.carried
        before = run.pack
        slots, weight = pack.max_slots, pack.max_weight
        # Leave room for all but the final stack to exercise rollback.
        pack.max_slots = len(pack.stacks) + len(RESUPPLY[zone]) - 1
        self.assertIn("full", run.resupply(zone))
        self.assertEqual(run.pack, before)
        self.assertFalse(run.resupplied(zone))
        pack.max_slots = slots
        pack.max_weight = pack.total_weight(run._registry)
        self.assertIn("full", run.resupply(zone))
        self.assertFalse(run.resupplied(zone))
        self.assertEqual(run.pack, before)
        pack.max_weight = weight
        self.assertTrue(run.resupply(zone).startswith("Looted"))
        self.assertTrue(run.resupplied(zone))
        for item, count in RESUPPLY[zone].items():
            self.assertEqual(run._inventory.carried.quantity(item), count)

    def test_office_tags_persist_and_field_claims_reset_on_new_deployment(self):
        zone = "Condensate Court"
        self.run.search_office(1, " desk ")
        run = ExpeditionRun(self.path)
        self.assertTrue(run.office_searched("desk"))
        self.assertFalse(run.searched("desk"))
        run.deploy()
        self.assertFalse(run.office_searched("desk"))
        run.loot("arrival")
        run.resupply(zone)
        run.deploy()  # Not a new run.
        self.assertTrue(run.searched("arrival"))
        self.assertTrue(run.resupplied(zone))
        run.extract(False)
        run.deposit()
        run.deploy()
        self.assertFalse(run.searched("arrival"))
        self.assertFalse(run.resupplied(zone))
        self.assertTrue(run.resupply(zone).startswith("Looted"))
        run.die()
        self.assertEqual(ExpeditionRun(self.path)._inventory.personal.quantity(AMMO), 3)
        run.deploy()
        self.assertFalse(run.resupplied(zone))

    def test_loaded_rounds_remain_part_of_carried_total_after_resupply(self):
        run = self.run
        run.deploy()
        run._inventory.carried.add_item(run._registry, "weapon_service_pistol")
        gun = Firearm(run)
        run.resupply("Lost Parcel Bay")
        gun.reload()
        gun.tick(RELOAD_SECONDS)
        self.assertEqual((gun.loaded, gun.reserve), (5, 0))
        self.assertEqual(gun.fire(), "")
        run.resupply("Relay Choir")
        self.assertEqual((gun.loaded, gun.reserve), (4, 4))
        self.assertEqual(run._inventory.carried.quantity(AMMO), 8)
        gun.reload()
        gun.tick(RELOAD_SECONDS)
        self.assertEqual((gun.loaded, gun.reserve), (8, 0))
        run.extract(False)
        restored = ExpeditionRun(self.path)
        restored.deploy()
        fresh = Firearm(restored)
        self.assertEqual((fresh.loaded, fresh.reserve), (0, 8))

    def test_named_strikes_share_vest_damage_and_hard_loss_with_stalker(self):
        run = self.run
        self.assertEqual(run.encounter_strike("Hound", 0), "")
        run.deploy()
        run.resupply("Sump Gallery")
        run._inventory.carried.add_item(run._registry, VEST)
        first = run.encounter_strike("Hound", 0)
        self.assertTrue(first.startswith("Hound:"))
        self.assertIn("Vest front", first)
        self.assertIn("Stalker:", run.strike(0))
        self.assertTrue(run.active)
        final = run.encounter_strike("Clump", 0)
        self.assertIn("You died", final)
        self.assertIn("Clump:", final)
        self.assertNotIn("Stalker", final)
        self.assertFalse(run.active)
        self.assertEqual(run.pack, [])
        self.assertEqual(ExpeditionRun(self.path).pack, [])
        self.assertEqual(run.encounter_strike("Hound", 0), "")


if __name__ == "__main__":
    unittest.main()

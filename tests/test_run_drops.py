"""World and pack ownership change together, including across save failures."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_firearm import Firearm, PISTOL, RELOAD_SECONDS
from expedition_run import AMMO, BATTERY, SCRAP, VEST, WATER, ExpeditionRun
from field_attachments import DRIFT, HUSH, LIGHT, REFLEX, SCOPE, compatible_parts, fit_key
from expedition_drops import load_drops, outpost_weapon
from armory_catalog import PORTABLE
from dataclasses import asdict


RIFLE = "weapon_survey_rifle"
XYZ = (10.25, -23.5, -6.0)


class RunDropsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"
        self.run = ExpeditionRun(self.path)

    @property
    def pack(self):
        return self.run._inventory.carried

    def give(self, key, quantity=1):
        self.pack.add_item(self.run._registry, key, quantity)

    def drop(self, key, quantity=1, layer=0, gun=None):
        self.assertTrue(self.run.can_drop(key, quantity, gun=gun))
        result = self.run.drop(key, quantity, *XYZ, layer, gun=gun)
        self.assertTrue(result.startswith("Dropped"), result)
        return self.run.drops[-1]

    def test_exact_stack_and_location_saved_once_across_reloads(self):
        self.run.in_office = True
        self.give(AMMO, 64)
        row = self.drop(AMMO, 4, layer=2)
        self.assertEqual([s.quantity for s in self.pack.stacks], [60])
        self.assertEqual((row.item_id, row.quantity, row.layer), (AMMO, 4, 2))
        self.assertEqual((row.x, row.y, row.z), XYZ)
        self.run = ExpeditionRun(self.path)
        self.assertEqual(self.run.drops, (row,))
        self.assertEqual(self.pack.quantity(AMMO), 60)
        self.assertTrue(self.run.pickup(row.id).startswith("Picked up"))
        self.run = ExpeditionRun(self.path)
        self.assertFalse(self.run.drops)
        self.assertFalse(self.run.pickup(row.id).startswith("Picked up"))
        self.assertEqual(self.pack.quantity(AMMO), 64)
        again = self.drop(AMMO, 4)
        self.assertNotEqual(again.id, row.id)
        self.run.pickup(row.id)
        self.assertEqual(self.run.drops, (again,))

    def test_identical_drops_have_independent_claims_and_no_salvage(self):
        for _ in range(2):
            self.give(LIGHT)
        first, second = self.drop(LIGHT), self.drop(LIGHT)
        self.assertNotEqual(first.id, second.id)
        self.run.pickup(second.id)
        self.run.pickup(second.id)
        self.assertEqual(self.run.drops, (first,))
        self.assertEqual(self.pack.quantity(LIGHT), 1)
        self.run.pickup(first.id)
        self.assertEqual(self.pack.quantity(LIGHT), 2)
        self.assertEqual((self.run.pouch, self.run.finds, self.run._looted), ({}, [], []))

    def test_reject_invalid_stack_and_position_without_mutation(self):
        self.give(SCRAP, 3)
        self.run._save()
        before = self.path.read_bytes()
        for key, qty in (("unknown", 1), (None, 1), (SCRAP, 2), (SCRAP, 4), (SCRAP, 3.0),
                         (SCRAP, True), (SCRAP, 0), (SCRAP, -1), (WATER, 1)):
            self.assertFalse(self.run.can_drop(key, qty))
            self.assertFalse(self.run.drop(key, qty, *XYZ).startswith("Dropped"))
        for bad in (float("nan"), float("inf"), "x", 10**90, False):
            self.run.drop(SCRAP, 3, 0, bad, 0)
        for layer in (-1, 4, True, 1.0):
            self.run.drop(SCRAP, 3, *XYZ, layer)
        self.assertEqual(self.pack.quantity(SCRAP), 3)
        self.assertFalse(self.run.drops)
        self.assertEqual(self.path.read_bytes(), before)

    def test_capacity_and_weight_failure_allow_whole_stack_retry(self):
        self.give(WATER, 3)
        row = self.drop(WATER, 3)
        self.give(WATER, 9)
        self.pack.max_slots = 1
        self.run.pickup(row.id)
        self.assertEqual(self.pack.quantity(WATER), 9)
        self.assertEqual(self.run.drops, (row,))
        self.run.claim_loose("battery")
        self.assertFalse(self.run.loose_claimed("battery"))
        self.pack.max_slots = 10
        self.pack.max_weight = self.pack.total_weight(self.run._registry)
        self.run.pickup(row.id)
        self.assertEqual(self.pack.quantity(WATER), 9)
        self.assertEqual(self.run.drops, (row,))
        self.pack.max_weight = 40
        self.run.pickup(row.id)
        self.run.claim_loose("battery")
        self.assertEqual(self.pack.quantity(WATER), 12)
        self.assertEqual(self.pack.quantity(BATTERY), 1)
        self.assertFalse(self.run.drops)

    def test_save_failure_restores_both_sides_and_claim_state(self):
        self.run.claim_loose("water")
        self.give(SCRAP, 2)
        row = self.drop(SCRAP, 2)
        before = self.path.read_bytes()
        original = self.pack
        with patch.object(self.run, "_save", side_effect=OSError("disk full")):
            for call, args in ((self.run.drop, (WATER, 1, *XYZ)), (self.run.pickup, (row.id,)),
                               (self.run.claim_loose, ("battery",)), (self.run.deploy, ())):
                self.assertIn("Could not save", call(*args))
                self.assertIs(self.pack, original)
                self.assertEqual(self.run.drops, (row,))
                self.assertTrue(self.run.loose_claimed("water"))
                self.assertFalse(self.run.loose_claimed("battery"))
                self.assertFalse(self.run.active)
                self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.pack.quantity(WATER), 1)
        self.assertEqual(self.pack.quantity(SCRAP), 0)
        self.assertEqual(self.pack.quantity(BATTERY), 0)
        self.run.pickup(row.id)
        self.assertEqual(self.pack.quantity(SCRAP), 2)

    def test_outpost_is_once_per_office_cycle_not_an_office_cache(self):
        for key in ("water", "battery"):
            self.assertTrue(self.run.claim_loose(key).startswith("Picked up"))
            self.assertFalse(self.run.office_searched(key))
        self.run = ExpeditionRun(self.path)
        for key in ("water", "battery"):
            self.assertTrue(self.run.loose_claimed(key))
            self.assertFalse(self.run.claim_loose(key).startswith("Picked up"))
        self.run.claim_loose("unknown")
        self.assertEqual((self.pack.quantity(WATER), self.pack.quantity(BATTERY)), (1, 1))
        self.assertEqual((self.run.pouch, self.run.finds), ({}, []))
        row = self.drop(WATER)
        self.run.deploy()
        self.assertTrue(self.run.active)
        self.assertFalse(self.run.drops)
        self.run.pickup(row.id)
        self.run.claim_loose("water")
        self.assertEqual(self.pack.quantity(WATER), 0)
        self.run.extract(False)
        self.run = ExpeditionRun(self.path)
        self.assertFalse(self.run.loose_claimed("water"))
        self.run.claim_loose("water")
        self.assertEqual(self.pack.quantity(WATER), 1)

    def test_outpost_rotation_is_sparse_and_compatible(self):
        for lap in range(4):
            finds = []
            muzzles = set()
            for i in range(len(PORTABLE)*4):
                cycle = lap*len(PORTABLE)*4+i
                item, parts = outpost_weapon(cycle)
                self.assertEqual(parts is None, cycle%4 != 2)
                if parts is not None:
                    finds.append(item)
                    self.assertTrue(set(parts).issubset(compatible_parts(item)))
                    fitted = set(parts) & {HUSH, DRIFT}
                    self.assertLessEqual(len(fitted), 1)
                    muzzles.update(fitted)
                    if fitted:
                        _, next_parts = outpost_weapon(cycle + 4*len(PORTABLE))
                        self.assertEqual(next_parts, ())
                        _, later_parts = outpost_weapon(cycle + 8*len(PORTABLE))
                        self.assertEqual(set(later_parts) & {HUSH, DRIFT}, {HUSH, DRIFT} - fitted)
            self.assertEqual(muzzles, {HUSH, DRIFT})
            self.assertCountEqual(finds, list(PORTABLE))

    def test_full_kit_on_second_copy_is_atomic_and_removable(self):
        key = "outpost_rifle"
        self.run.cycle = 42
        model = "weapon_ld_mdr"
        self.give(model)
        self.give(DRIFT)
        limit = self.pack.max_slots
        self.pack.max_slots = 1
        self.assertFalse(self.run.claim_loose(key).startswith("Picked up"))
        self.assertFalse(self.run.loose_claimed(key))
        self.assertEqual([self.pack.quantity(p) for p in (model, REFLEX, LIGHT, DRIFT)], [1,0,0,1])
        self.pack.max_slots = limit
        self.assertTrue(self.run.claim_loose(key).startswith("Picked up"))
        second = fit_key(model, 1)
        saved = ExpeditionRun(self.path)
        self.assertNotIn(model, saved.fittings)
        self.assertEqual(saved.fittings[second], (REFLEX, LIGHT, DRIFT))
        self.assertEqual(saved.fitted_count(DRIFT), 1)
        saved.fit_at_bench(second, DRIFT, False)
        restored = ExpeditionRun(self.path)
        self.assertEqual(restored.fittings[second], (REFLEX, LIGHT))
        self.assertEqual(restored._inventory.carried.quantity(DRIFT), 2)
        self.assertEqual(restored.fitted_count(DRIFT), 0)
        self.assertEqual(restored.claim_loose(key), "Already picked up.")

    def test_loose_parts_rotate_separately_and_cannot_be_claimed_twice(self):
        from field_attachments import ATTACHMENTS
        key = "outpost_part"
        for cycle in range(4*len(ATTACHMENTS)):
            run = ExpeditionRun(self.path.with_name(f"part-{cycle}.json"))
            run.cycle = cycle
            if cycle%4 != 3:
                self.assertNotIn(key, run.loose_items)
                self.assertFalse(run.claim_loose(key).startswith("Picked up"))
                continue
            part = ATTACHMENTS[cycle//4]
            self.assertIsNone(run.loose_fittings("outpost_rifle"))
            self.assertEqual(run.loose_items[key], part)
            self.assertTrue(run.claim_loose(key).startswith("Picked up"))
            saved = ExpeditionRun(run._path)
            self.assertEqual(saved.claim_loose(key), "Already picked up.")
            self.assertEqual(saved._inventory.carried.quantity(part), 1)
            self.assertEqual(saved.fitted_count(part), 0)

    def test_every_outpost_find_survives_save_without_respawning(self):
        for visit in range(len(PORTABLE)):
            cycle = 4*visit + 2
            item, parts = outpost_weapon(cycle)
            with self.subTest(item=item):
                path = self.path.with_name(f"visit-{visit}.json")
                run = ExpeditionRun(path)
                run.cycle = cycle
                self.assertTrue(run.claim_loose("outpost_rifle").startswith("Picked up"))
                saved = ExpeditionRun(path)
                self.assertEqual(saved.loose_items["outpost_rifle"], item)
                self.assertEqual(saved.fittings.get(item, ()), parts)
                self.assertEqual(saved.claim_loose("outpost_rifle"), "Already picked up.")
                for key in (item, *parts):
                    self.assertEqual(saved._inventory.carried.quantity(key), 1)

    def test_outpost_weapon_is_atomic_and_cycle_specific(self):
        key = "outpost_rifle"
        weapon = self.run.loose_items[key]
        self.assertFalse(self.run.claim_loose(key).startswith("Picked up"))
        self.run.cycle = 2
        limit = self.pack.max_slots
        self.pack.max_slots = 1
        self.assertFalse(self.run.claim_loose(key).startswith("Picked up"))
        self.assertFalse(self.run.loose_claimed(key))
        self.assertFalse(self.pack.quantity(weapon))
        self.pack.max_slots = limit
        self.assertTrue(self.run.claim_loose(key).startswith("Picked up"))
        self.run = ExpeditionRun(self.path)
        self.assertEqual(self.run.fittings[weapon], (REFLEX,LIGHT))
        self.assertFalse(self.run.claim_loose(key).startswith("Picked up"))
        for item in (weapon,REFLEX,LIGHT):
            self.assertEqual(self.pack.quantity(item),1)
        self.run = ExpeditionRun(self.path.with_name("bare.json"))
        self.run.cycle = 6
        self.assertTrue(self.run.claim_loose(key).startswith("Picked up"))
        self.assertFalse(self.run.fittings)
        self.assertEqual(self.pack.quantity("weapon_ld_ak74u"),1)
        self.assertFalse(self.pack.quantity(weapon))
        self.assertFalse(self.pack.quantity(REFLEX) or self.pack.quantity(LIGHT))

    def test_issued_gear_and_equipment_protected_but_spares_can_move(self):
        self.run.deploy()
        gun = Firearm(self.run)
        for item in self.run._kit.item_ids:
            self.assertFalse(self.run.can_drop(item, 1, gun=gun))
        for key in (VEST, PISTOL, RIFLE, LIGHT, LIGHT):
            self.give(key)
        self.assertIn("mounted", self.run.set_attachment(RIFLE, LIGHT, True))
        self.drop(LIGHT, gun=gun)
        for key in (VEST, PISTOL, LIGHT):
            self.assertFalse(self.run.can_drop(key, 1, gun=gun))
            self.assertFalse(self.run.drop(key, 1, *XYZ, gun=gun).startswith("Dropped"))
            self.assertEqual(self.pack.quantity(key), 1)
        self.assertEqual(self.run.fittings, {RIFLE: (LIGHT,)})
        self.run.set_vest_equipped(False)
        self.drop(VEST, gun=gun)
        row = self.drop(RIFLE, gun=gun)
        self.assertEqual(row.fittings, (LIGHT,))
        self.assertNotIn(RIFLE, self.run.fittings)
        self.assertEqual(self.pack.quantity(LIGHT), 0)
        self.run.pickup(row.id)
        self.assertEqual(self.run.fittings[RIFLE], (LIGHT,))

    def test_fitted_drop_persists_and_pickup_is_atomic(self):
        self.run.in_office = True
        gun = Firearm(self.run)
        self.give(RIFLE)
        parts = (REFLEX, LIGHT, HUSH)
        for part in parts:
            self.give(part)
            self.run.set_attachment(RIFLE, part, True)
        with patch.object(self.run, "_save", side_effect=OSError()):
            self.assertIn("Could not save", self.run.drop(RIFLE, 1, *XYZ, gun=gun))
        self.assertEqual(self.run.fittings[RIFLE], parts)
        row = self.drop(RIFLE, gun=gun)
        self.run = ExpeditionRun(self.path)
        self.assertEqual(self.run.drops, (row,))
        self.pack.max_slots = 3
        self.assertIn("Not enough", self.run.pickup(row.id))
        self.pack.max_slots = 10
        with patch.object(self.run, "_save", side_effect=OSError()):
            self.assertIn("Could not save", self.run.pickup(row.id))
        self.assertFalse(self.run.fittings)
        self.assertEqual(self.run.drops, (row,))
        self.assertIn("Picked up", self.run.pickup(row.id))
        self.assertEqual(self.run.fittings[RIFLE], parts)
        self.run.pickup(row.id)
        for key in (RIFLE,*parts):
            self.assertEqual(self.pack.quantity(key), 1)
        for bad in ([LIGHT,LIGHT], [REFLEX,SCOPE], [WATER], [None], LIGHT):
            self.assertFalse(load_drops(self.run._registry,[dict(asdict(row), fittings=bad)]))

    def test_spare_drops_bare_and_conflicting_optics_stay_on_each_copy(self):
        self.run.in_office = True
        gun = Firearm(self.run)
        for key in (RIFLE,RIFLE,REFLEX,SCOPE):
            self.give(key)
        self.run.set_attachment(RIFLE, REFLEX, True)
        spare = self.drop(RIFLE, gun=gun)
        self.assertFalse(spare.fittings)
        loaded = self.drop(RIFLE, gun=gun)
        self.run.pickup(spare.id)
        self.run.set_attachment(RIFLE, SCOPE, True)
        self.run.pickup(loaded.id)
        self.assertEqual(self.run.fittings[RIFLE], (SCOPE,))
        self.assertEqual(self.run.fittings[RIFLE+"#1"], (REFLEX,))
        self.assertEqual(self.pack.quantity(REFLEX), 1)
        self.run = ExpeditionRun(self.path)
        self.run.in_office = True
        gun = Firearm(self.run)
        gun.equip(RIFLE, 1)
        self.assertEqual(gun.optic, "Reflex")
        gun.equip(RIFLE)
        self.assertEqual(gun.optic, "Scope")
        self.assertFalse(self.run.can_drop(RIFLE,1,gun=gun,copy_index=0))
        gun.equip(RIFLE,1)
        with patch.object(self.run, "_save", side_effect=OSError):
            self.assertIn("retained", self.run.drop(RIFLE,1,*XYZ,gun=gun,copy_index=0))
        self.assertEqual(gun.copy_index, 1)
        self.assertEqual(self.run.fittings, {RIFLE:(SCOPE,), RIFLE+"#1":(REFLEX,)})
        self.assertTrue(self.run.drop(RIFLE,1,*XYZ,gun=gun,copy_index=0).startswith("Dropped"))
        self.assertEqual(self.run.drops[-1].fittings, (SCOPE,))
        self.assertEqual(self.run.fittings, {RIFLE:(REFLEX,)})
        self.assertEqual(gun.copy_index, 0)
        self.assertEqual(gun.optic, "Reflex")

    def test_bare_pickup_never_inherits_existing_kit(self):
        self.run.in_office = True
        self.give(RIFLE)
        self.give(LIGHT)
        self.run.set_attachment(RIFLE,LIGHT,True)
        self.assertTrue(self.run._take_loose(RIFLE,1).startswith("Picked up"))
        gun = Firearm(self.run)
        gun.equip(RIFLE,1)
        self.assertFalse(gun.light)
        self.assertFalse(self.run.can_fit(gun.fit_key,LIGHT))
        name = self.run._registry.item(RIFLE)["display_name"]
        self.assertEqual(self.run.attachment_owners(LIGHT), {RIFLE: name + " #1"})
        self.assertEqual(self.run.valid_fittings({RIFLE+"#2":[LIGHT], RIFLE+"#01":[LIGHT]}), {})

    def test_loaded_ammo_requires_real_field_controller_and_unload(self):
        self.run.in_office = True
        self.give(PISTOL)
        self.give(AMMO, 64)
        gun = Firearm(self.run)
        gun.reload()
        self.assertFalse(self.run.can_drop(AMMO, 4, gun=gun))
        gun.tick(RELOAD_SECONDS)
        self.assertEqual(gun.loaded, 8)
        self.assertFalse(self.run.can_drop(PISTOL, 1))
        self.assertFalse(self.run.can_drop(AMMO, 4))
        self.assertFalse(self.run.can_drop(AMMO, 4, gun=Firearm(self.run, practice=True)))
        self.assertFalse(self.run.can_drop(AMMO, 60, gun=gun))
        self.drop(AMMO, 4, gun=gun)
        self.assertEqual((gun.loaded, gun.reserve), (8, 52))
        gun.unload()
        self.drop(AMMO, 60, gun=gun)
        self.assertEqual((gun.loaded, gun.reserve), (0, 0))

    def test_raid_drops_never_become_safe_loot_or_resume_on_restart(self):
        for batteries, survivors in ((1, 1), (2, 0)):
            exit_run = (lambda: self.run.extract(False)) if survivors else self.run.die
            self.run.deploy()
            self.give(WATER, 2)
            self.give(BATTERY)
            row = self.drop(WATER, 2)
            kept = self.drop(BATTERY, batteries)
            self.run.pickup(kept.id)
            self.assertEqual(self.pack.quantity(BATTERY), batteries)
            self.assertFalse(ExpeditionRun(self.path).drops)
            with patch.object(self.run, "_save", side_effect=OSError("busy")):
                self.assertIn("Could not save", exit_run())
            self.assertTrue(self.run.active)
            self.assertEqual(self.run.drops, (row,))
            exit_run()
            self.assertFalse(self.run.active)
            self.assertFalse(self.run.drops)
            self.run = ExpeditionRun(self.path)
            self.assertFalse(self.run.drops)
            self.assertEqual(self.pack.quantity(WATER), 0)
            self.assertEqual(self.pack.quantity(BATTERY), survivors)

    def test_bad_save_rows_cannot_duplicate_or_issue_fake_items(self):
        self.give(WATER)
        row = self.drop(WATER)
        data = json.loads(self.path.read_text())
        record = data["drops"][0]
        data["drops"].extend([record, None, {}, dict(record, id=[]),
                              dict(record, id="a" * 32, quantity=True),
                              dict(record, id="b" * 32, quantity=11),
                              dict(record, id="c" * 32, item_id="fake"),
                              dict(record, id="d" * 32, layer=-1)])
        self.path.write_text(json.dumps(data))
        self.run = ExpeditionRun(self.path)
        self.assertEqual(self.run.drops, (row,))
        self.run.pickup(row.id)
        self.assertEqual(self.pack.quantity(WATER), 1)


if __name__ == "__main__":
    unittest.main()

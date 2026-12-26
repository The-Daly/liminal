import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_run import ExpeditionRun, SCRAP, WATER
from inventory_model import InventoryError
from party_model import Member
from persistence_model import profile_from_dict
from room_catalog import CATALOG, find


class RunHomeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "run.json"
        self.run = ExpeditionRun(self.path)

    def saved(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def snapshot(self):
        r = self.run
        self.assertIs(r._profile.personal, r._inventory.personal)
        return (r.home.to_dict(), dict(r.pouch), list(r.finds), r.cycle, r.active, r.sanity,
                r.pack, r._profile.personal.max_slots, self.path.read_bytes())

    def test_old_profiles_and_bounded_safe_loot(self):
        data = self.saved()
        for key in ("home", "cycle", "pouch", "finds"):
            del data[key]
        self.path.write_text(json.dumps(data), encoding="utf-8")
        r = ExpeditionRun(self.path)
        self.assertEqual((r.team, r.cycle, r.pouch, r.finds), ("meg", 0, {}, []))
        for team in ("meg", "bntg", "clippers"):
            with patch.object(r._profile, "faction_id", team):
                self.assertEqual(r.team, team)
        keys = list(CATALOG)[:12]
        data.update(home={"owned": keys[:1]}, cycle=-2,
                    pouch={"paint": 32, "wire": True, "food": -2, "cloth": 4, "junk": 2},
                    finds=[[], "bad", keys[1], *keys])
        self.path.write_text(json.dumps(data), encoding="utf-8")
        r = ExpeditionRun(self.path)
        self.assertEqual(r.pouch, {"paint": 9, "cloth": 4})
        self.assertEqual(r.finds, keys[1:9])
        self.assertEqual(r.cycle, 0)

    def test_storage_bonus_is_applied_before_rehydrating_stacks(self):
        r = self.run
        base = r._profile.personal.max_slots
        for bonus in (4, 10):
            self.assertIn("Built", r.craft("storage"))
            self.assertEqual(r._inventory.personal.max_slots, base+bonus)
        relic = "relic_golden_admit_one_ticket"
        for _ in range(base+10):
            r._profile.personal.add_item(r._registry, relic)
        r._save()
        with self.assertRaises(InventoryError):
            profile_from_dict(r._registry, self.saved())
        restored = ExpeditionRun(self.path)
        self.assertIs(restored._inventory.personal, restored._profile.personal)
        self.assertEqual(restored._inventory.personal.quantity(relic), base+10)
        self.assertEqual(restored._inventory.personal.max_slots, base+10)

    def test_craft_and_meal_only_commit_on_success(self):
        r = self.run
        r.office_tick(100, 2)
        self.assertLess(r.sanity, 100)
        self.assertIn("Cook", r.craft("eat"))
        self.assertLess(r.sanity, 100)
        r.craft("cook")
        before = self.snapshot()
        with patch.object(r, "_save", side_effect=OSError):
            for key in ("eat", "storage", "cook"):
                self.assertIn("Could not save", r.craft(key))
                self.assertEqual(self.snapshot(), before)
        self.assertIn("Ate", r.craft("eat"))
        self.assertEqual(r.sanity, 100)
        self.assertEqual(ExpeditionRun(self.path).home.meals, 0)

    def test_office_rewards_are_repeatable_and_layer_aware(self):
        for depth in (1, 2, 3):
            token = f"drawer-{depth}"
            other = ExpeditionRun(self.path.with_name(f"layer{depth}.json"))
            r = ExpeditionRun(self.path)
            self.assertTrue(r.search_office(depth, token).startswith("Looted"))
            other.search_office(depth, token)
            self.assertEqual((r.pouch, r.finds), (other.pouch, other.finds))
            self.assertIn(find(depth, token, r.cycle), r.finds)
            self.assertTrue(r.pouch)
            if depth > 1:
                self.assertTrue(any(CATALOG[k].kind == "print" for k in r.finds))
            restored = ExpeditionRun(self.path)
            self.assertIn("already", restored.search_office(depth, token))
            self.assertEqual((restored.pouch, restored.finds), (r.pouch, r.finds))
            self.assertEqual(r.deposit(), "Loot deposited.")
            self.assertEqual(r.deposit(), "Nothing to deposit.")

    def test_bank_preserves_pack_and_returns_only_overflow(self):
        r = self.run
        r.search_office(1, "desk")
        key = r.finds[0]
        r.finds.append(key)
        r.home.stock["wire"] = 24
        r.pouch = {"wire": 4, "food": 1}
        pack = r.pack
        r.bank()
        self.assertEqual(r.home.owned, {key})
        self.assertEqual(r.home.stock["wire"], 25)
        self.assertEqual((r.pouch, r.finds, r.pack), ({"wire": 3}, [], pack))
        before = self.snapshot()
        r.bank()
        self.assertEqual(self.snapshot(), before)
        restored = ExpeditionRun(self.path)
        self.assertEqual((restored.pouch, restored.pack), (r.pouch, pack))
        self.assertEqual(restored.home, r.home)

    def test_office_failures_preserve_loot_claims_and_sanity(self):
        r = self.run
        before = self.snapshot()
        with patch.object(r, "_save", side_effect=OSError):
            self.assertIn("Could not save", r.search_office(3, "desk"))
        self.assertFalse(r.office_searched("desk"))
        self.assertEqual(self.snapshot(), before)
        r.search_office(3, "desk")
        before = self.snapshot()
        with patch.object(r, "_save", side_effect=OSError):
            for action in (r.bank, r.deposit, lambda: r.office_tick(9999, 3)):
                self.assertIn("Could not save", action())
                self.assertEqual(self.snapshot(), before)
                self.assertFalse(r._profile.personal.stacks)
        self.assertIn("died", r.office_tick(9999, 3))
        for state in (r, ExpeditionRun(self.path)):
            self.assertEqual((state.pouch, state.finds, state.pack), ({}, [], []))
            self.assertTrue(state.office_searched("desk"))

    def test_paint_auto_load_cycle_and_hard_loss(self):
        r = self.run
        r.home.stock["paint"] = 3
        r._save()
        before = self.snapshot()
        with patch.object(r, "_save", side_effect=OSError):
            self.assertFalse(r.spend_paint())
            self.assertIn("cancelled", r.deploy())
            self.assertEqual(self.snapshot(), before)
        self.assertTrue(r.spend_paint())
        self.assertEqual(ExpeditionRun(self.path).home.stock["paint"], 2)
        r.deploy()
        self.assertEqual((r.cycle, r.pouch, r.home.stock["paint"]), (1, {"paint": 1}, 1))
        self.assertTrue(r.spend_paint())
        self.assertFalse(r.spend_paint())
        r.loot("arrival")
        before = self.snapshot()
        r.deploy()
        r.bank()
        r.deposit()
        r.craft("storage")
        self.assertEqual(self.snapshot(), before)
        self.assertNotIn("pouch", self.saved())
        self.assertNotIn("finds", self.saved())
        restored = ExpeditionRun(self.path)
        self.assertEqual((restored.cycle, restored.pouch, restored.finds), (1, {}, []))
        self.assertEqual(restored.home, r.home)
        r.die()
        self.assertEqual((r.pouch, r.finds), ({}, []))
        r.deploy()
        self.assertEqual(r.cycle, 2)
        self.assertEqual(r.pouch, {"paint": 1})
        r.die()
        self.assertFalse(ExpeditionRun(self.path).spend_paint())

    def test_extract_and_deposit_save_the_whole_transfer_once(self):
        r = self.run
        r.deploy()
        r.loot("arrival")
        before = self.snapshot()
        with patch.object(r, "_save", side_effect=OSError):
            self.assertIn("Could not save", r.extract(False))
            self.assertEqual(self.snapshot(), before)
            self.assertFalse(r._profile.run_history)
        r.extract(False)
        r = ExpeditionRun(self.path)
        self.assertEqual((r.pouch, r.finds), before[1:3])
        with patch.object(r, "_save", wraps=r._save) as save:
            self.assertEqual(r.deposit(), "Loot deposited.")
            save.assert_called_once()
        self.assertTrue(r.home.owned.issuperset(before[2]))
        self.assertEqual((r.pack, r.pouch, r.finds), ([], {}, []))
        self.assertEqual(r.home, ExpeditionRun(self.path).home)

    def test_party_claim_requires_dead_member_and_full_fit(self):
        r = self.run
        member = Member(0, 0, 0, "melee", {WATER: 1, SCRAP: 1})
        self.assertIn("Deploy", r.search_party(0, member))
        r.deploy()
        before = self.snapshot()
        self.assertIn("alive", r.search_party(0, member))
        member.alive = False
        pack = r._inventory.carried
        pack.max_slots = len(pack.stacks)+1
        self.assertIn("full", r.search_party(0, member))
        self.assertFalse(member.looted)
        self.assertEqual(self.snapshot(), before)
        pack.max_slots += 1
        self.assertTrue(r.search_party(0, member).startswith("Looted"))
        self.assertTrue(member.looted)
        self.assertTrue(r.finds and r.pouch)
        once = self.snapshot()
        self.assertIn("already", r.search_party(0, member))
        other = Member(0, 0, 0, "melee", {WATER: 1}, alive=False)
        self.assertIn("already", r.search_party(0, other))
        self.assertEqual(once, self.snapshot())
        self.assertTrue(r.search_party(1, other).startswith("Looted"))

    def test_repeated_pickups_respect_both_pouch_caps(self):
        r = self.run
        r.deploy()
        with patch("expedition_run.roll_loot", return_value=SCRAP):
            for i in range(12):
                self.assertTrue(r.loot(str(i)).startswith("Looted"))
        self.assertEqual(len(r.finds), 8)
        self.assertEqual(len(set(r.finds)), 8)
        r.pouch = dict.fromkeys(r.home.stock, 9)
        r.resupply("Sump Gallery")
        self.assertEqual(r.pouch, dict.fromkeys(r.home.stock, 9))


if __name__ == "__main__":
    unittest.main()

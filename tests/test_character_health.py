import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from character_health import Health


HOSTILE = {"friendly": False, "squad": False}
POOLS = {"head", "thorax", "stomach", "arm_l", "arm_r", "leg_l", "leg_r"}


class CharacterHealthTests(unittest.TestCase):
    def test_fresh_characters_have_independent_pools(self):
        first, second = Health(), Health()
        self.assertEqual(set(first.hp), POOLS)
        self.assertTrue(all(hp > 0 for hp in first.hp.values()))
        self.assertFalse(first.bleeding | first.fractured | first.blacked)
        self.assertEqual((first.handling_penalty, first.movement_penalty), (0, 0))
        first.apply("eyes", 12, **HOSTILE)
        self.assertEqual(second.hp, Health().hp)

    def test_every_surface_and_direct_pool_debits_exactly_one_pool(self):
        details = {
            "head": ("crown", "nape", "ears", "eyes", "jaws"),
            "thorax": ("throat", "neck", "upper_back", "armpit_l", "armpit_r"),
            "stomach": ("lower_back", "groin", "buttocks"),
            "arm_l": ("shoulder_l",),
            "arm_r": ("shoulder_r",),
        }
        for pool in sorted(POOLS):
            for zone in (pool, *details.get(pool, ())):
                with self.subTest(zone=zone):
                    health = Health()
                    expected = health.hp.copy()
                    expected[pool] -= 2.5
                    self.assertEqual(health.apply(zone, 2.5, **HOSTILE), 2.5)
                    self.assertEqual(health.hp, expected)

    def test_either_guard_blocks_damage_and_status_changes(self):
        for friendly, squad in ((True, False), (False, True), (True, True)):
            with self.subTest(friendly=friendly, squad=squad):
                health = Health()
                health.apply("arm_l", 30, **HOSTILE)
                before = health.hp.copy()
                for zone in ("shoulder_l", "leg_r", "head"):
                    self.assertEqual(health.apply(zone, 999, friendly=friendly, squad=squad), 0)
                self.assertEqual(health.hp, before)
                self.assertEqual(health.fractured, {"arm_l"})
                self.assertEqual(health.bleeding, {"arm_l"})
                self.assertFalse(health.blacked)

    def test_partial_hits_cross_thresholds_and_blackout_replaces_fracture_cost(self):
        health = Health()
        health.apply("shoulder_r", 14.5, **HOSTILE)
        self.assertFalse(health.bleeding)
        health.apply("arm_r", 0.5, **HOSTILE)
        self.assertEqual(health.bleeding, {"arm_r"})
        self.assertFalse(health.fractured)
        health.apply("shoulder_r", 15, **HOSTILE)
        self.assertEqual(health.fractured, {"arm_r"})
        self.assertEqual(health.handling_penalty, 0.15)
        self.assertEqual(health.apply("arm_r", 999, **HOSTILE), 30)
        self.assertEqual(health.blacked, {"arm_r"})
        self.assertEqual(health.handling_penalty, 0.35)
        self.assertEqual(health.movement_penalty, 0)
        before = health.hp.copy()
        self.assertEqual(health.apply("shoulder_r", 999, **HOSTILE), 0)
        self.assertEqual(health.hp, before)

    def test_locomotion_and_handling_are_independent_and_bounded(self):
        health = Health()
        health.apply("leg_l", 35, **HOSTILE)
        self.assertEqual(health.movement_penalty, 0.15)
        self.assertEqual(health.handling_penalty, 0)
        health.apply("leg_r", 200, **HOSTILE)
        self.assertEqual(health.movement_penalty, 0.50)
        for pool in sorted(POOLS):
            health.apply(pool, 200, **HOSTILE)
        self.assertEqual(health.hp, dict.fromkeys(POOLS, 0.0))
        self.assertEqual(health.bleeding, POOLS)
        self.assertEqual(health.blacked, {"leg_l", "leg_r", "arm_l", "arm_r"})
        self.assertEqual(health.fractured, health.blacked)
        self.assertEqual((health.handling_penalty, health.movement_penalty), (0.7, 0.7))

    def test_zero_and_invalid_hits_cannot_heal_or_corrupt_state(self):
        health = Health()
        health.apply("crown", 9, **HOSTILE)
        before = health.hp.copy()
        self.assertEqual(health.apply("nape", 0, **HOSTILE), 0)
        for damage in (-1, float("nan"), float("inf"), True, "3", None):
            with self.subTest(damage=damage), self.assertRaises(ValueError):
                health.apply("head", damage, **HOSTILE)
        with self.assertRaises(ValueError):
            health.apply("unknown", 1, **HOSTILE)
        with self.assertRaises(ValueError):
            health.apply("head", 1, friendly=None, squad=False)
        self.assertEqual(health.hp, before)


if __name__ == "__main__":
    unittest.main()

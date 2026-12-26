import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from character_health import MAX_HP, Health
from expedition_dummy import Dummy


CHEST = ((-.5, 0, 1.289), (.5, 0, 1.289))
CROWN = ((-.5, 0, 1.734), (.5, 0, 1.734))
SHOULDER = ((-.5, .202, 1.369), (.5, .202, 1.369))


class ExpeditionDummyTests(unittest.TestCase):
    def test_same_probe_stopped_reduced_then_unprotected(self):
        dummy = Dummy()
        self.assertIsInstance(dummy.health, Health)
        self.assertEqual(dummy.label, "Hard + soft + helmet")
        hard = dummy.equipped
        self.assertIn("helmet", hard)
        self.assertIn("front", hard)
        self.assertIn("soft_front", hard)
        self.assertEqual(dummy.strike(*CHEST), "Thorax: front plate stopped the hit. 100/100 HP, stable.")
        self.assertEqual(dummy.health.hp, MAX_HP)

        self.assertEqual(dummy.reset(), "Soft vest")
        self.assertEqual(dummy.equipped, {"soft_front", "soft_back", "soft_l", "soft_r"})
        self.assertEqual(dummy.strike(*CHEST), "Thorax: soft front panel, 4 HP lost. 96/100 HP, stable.")
        self.assertEqual(dummy.health.hp["thorax"], 96)

        self.assertEqual(dummy.reset(), "Bare")
        self.assertFalse(dummy.equipped)
        self.assertEqual(dummy.health.hp, MAX_HP)
        self.assertEqual(dummy.strike(*CHEST), "Thorax: uncovered, 20 HP lost. 80/100 HP, stable.")
        self.assertEqual(dummy.health.hp["thorax"], 80)
        self.assertEqual(dummy.reset(), "Hard + soft + helmet")
        self.assertEqual(dummy.equipped, hard)
        self.assertEqual(dummy.health.hp, MAX_HP)

    def test_short_plate_backing_and_rear_entry(self):
        dummy = Dummy()
        self.assertIn("Upper back: back plate stopped", dummy.strike(*reversed(CHEST)))
        self.assertIn("Stomach: soft front panel, 4 HP lost",
                      dummy.strike((-.5, 0, 1.07), (.5, 0, 1.07)))
        self.assertEqual(dummy.health.hp, {**MAX_HP, "stomach": 76})
        dummy.reset()
        rear = dummy.strike(*reversed(CHEST))
        self.assertIn("Upper back: soft back panel", rear)
        self.assertIn("Thorax 96/100 HP", rear)

    def test_helmet_and_empty_pool_do_not_confuse_block_with_zero_loss(self):
        dummy = Dummy()
        self.assertIn("Crown: helmet stopped the hit. Head 40/40 HP", dummy.strike(*CROWN))
        dummy.reset()
        self.assertIn("Head 20/40 HP, bleeding", dummy.strike(*CROWN))
        self.assertIn("Head 0/40 HP, depleted", dummy.strike(*CROWN))
        repeat = dummy.strike(*CROWN)
        self.assertIn("0 HP lost", repeat)
        self.assertNotIn("stopped", repeat)
        self.assertEqual(dummy.health.hp, {**MAX_HP, "head": 0})

    def test_side_panels_do_not_protect_nearer_limbs(self):
        for direction, side, pool in ((1, "left", "arm_l"), (-1, "right", "arm_r")):
            with self.subTest(side=side):
                dummy = Dummy()
                panel = dummy.strike((-.065, direction, 1.18), (-.065, -direction, 1.18))
                self.assertIn(f"{side} plate stopped", panel)
                arm = dummy.strike((0, direction, 1.18), (0, -direction, 1.18))
                self.assertIn(f"{side.capitalize()} arm: uncovered", arm)
                self.assertEqual(dummy.health.hp, {**MAX_HP, pool: 40})

    def test_limb_state_and_reset_are_station_local(self):
        dummy, other = Dummy(), Dummy()
        self.assertIn("Left arm 40/60 HP, bleeding", dummy.strike(*SHOULDER))
        self.assertIn("fractured", dummy.strike(*SHOULDER))
        self.assertIn("Left arm 0/60 HP, blacked out", dummy.strike(*SHOULDER))
        self.assertEqual(other.health.hp, MAX_HP)
        dummy.reset()
        self.assertEqual(dummy.health.hp, MAX_HP)
        self.assertFalse(dummy.health.bleeding | dummy.health.fractured | dummy.health.blacked)
        self.assertNotEqual(dummy.label, other.label)
        self.assertIn("stopped", other.strike(*CHEST))

    def test_miss_and_truncated_segment_leave_fixture_unchanged(self):
        dummy = Dummy()
        self.assertEqual(dummy.strike((-.5, 0, 2.3), (.5, 0, 2.3)), "")
        self.assertEqual(dummy.strike(CHEST[0], (-.17, 0, 1.289)), "")
        with self.assertRaises(ValueError):
            dummy.strike((0, float("nan"), 0), CHEST[1])
        self.assertEqual(dummy.health.hp, MAX_HP)


if __name__ == "__main__":
    unittest.main()

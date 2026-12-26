import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from character_health import Health
from expedition_injury import VEST, Injuries
from expedition_threat import Stalker
from item_registry import load_registry


class ExpeditionInjuryTests(unittest.TestCase):
    def test_seed_and_fresh_deployments(self):
        self.assertEqual(VEST, "armor_scrap_padded_vest")
        self.assertEqual(load_registry().item(VEST)["category"], "Armor")
        first, second = Injuries(), Injuries()
        self.assertIsInstance(first.health, Health)
        self.assertFalse(first.fatal)
        self.assertIn("HP 100/100", first.summary(False))
        self.assertNotEqual(first.summary(False), first.summary(True))
        first.strike(0, False)
        self.assertEqual(second.health.hp, Health().hp)
        self.assertFalse(second.health.bleeding)

    def test_direct_contacts_use_the_near_panel_only(self):
        for angle, zone, panel in ((0, "Thorax", "front"), (180, "Upper back", "back")):
            with self.subTest(angle=angle):
                bare, padded = Injuries(), Injuries()
                self.assertIn(f"{zone} -52 HP | No vest", bare.strike(angle, False))
                self.assertIn(f"{zone} -39 HP | Vest {panel}", padded.strike(angle, True))
                self.assertEqual(bare.health.hp["thorax"], 48)
                self.assertEqual(padded.health.hp["thorax"], 61)
                self.assertFalse(bare.fatal or padded.fatal)
                self.assertIn("Bleeding", padded.summary(True))
                self.assertIn("-48 HP", bare.strike(angle, False))
                self.assertTrue(bare.fatal)
                padded.strike(angle, True)
                self.assertFalse(padded.fatal)
                self.assertIn("-22 HP", padded.strike(angle, True))
                self.assertTrue(padded.fatal)

    def test_oblique_panel_edges_and_uncovered_gaps(self):
        for side in (-1, 1):
            for angle, panel, hp in ((45, "front", 61), (49, "front", 61), (50, "gap", 48),
                                     (60, "gap", 48), (120, "gap", 48), (129, "gap", 48),
                                     (130, "back", 61), (135, "back", 61)):
                with self.subTest(angle=side * angle):
                    injury = Injuries()
                    self.assertIn(f"Vest {panel}", injury.strike(side * angle, True))
                    self.assertEqual(injury.health.hp["thorax"], hp)
                    self.assertEqual(injury.health.hp["arm_l"], 60)
                    self.assertEqual(injury.health.hp["arm_r"], 60)

    def test_side_wounds_matching_arm_then_continues_after_blackout(self):
        for angle, arm, opposite, label in ((90, "arm_r", "arm_l", "Right"),
                                            (-90, "arm_l", "arm_r", "Left")):
            for vest in (False, True):
                with self.subTest(angle=angle, vest=vest):
                    injury = Injuries()
                    first = injury.strike(angle, vest)
                    self.assertIn(f"{label} arm -52 HP", first)
                    self.assertIn(f"{label} armpit -26 HP", first)
                    self.assertIn("Vest gap" if vest else "No vest", first)
                    self.assertEqual(injury.health.fractured, {arm})
                    self.assertEqual(injury.health.bleeding, {arm, "thorax"})
                    self.assertIn(f"{label} arm fractured", injury.summary(vest))
                    self.assertEqual(injury.health.handling_penalty, 0.15)
                    self.assertIn("arm -8 HP", injury.strike(angle, vest))
                    self.assertEqual(injury.health.blacked, {arm})
                    self.assertIn(f"{label} arm blacked", injury.summary(vest))
                    self.assertEqual(injury.health.handling_penalty, 0.35)
                    self.assertIn("-26 HP", injury.strike(angle, vest))
                    self.assertEqual(injury.health.hp["thorax"], 22)
                    self.assertFalse(injury.fatal)
                    self.assertIn("Fatal", injury.strike(angle, vest))
                    self.assertTrue(injury.fatal)
                    self.assertEqual(injury.health.hp["thorax"], 0)
                    self.assertEqual(injury.health.hp[opposite], 60)
                    self.assertEqual(injury.health.movement_penalty, 0)

    def test_off_axis_flanks_still_hit_the_near_arm_outside_the_vest(self):
        for angle in (79.5, 100.5):
            for side, arm in ((1, "arm_r"), (-1, "arm_l")):
                with self.subTest(angle=angle * side):
                    bare, padded = Injuries(), Injuries()
                    bare.strike(angle * side, False)
                    self.assertIn("Vest gap", padded.strike(angle * side, True))
                    self.assertEqual(bare.health.hp, padded.health.hp)
                    self.assertEqual(padded.health.fractured, {arm})
                    self.assertIn("Bleeding x2", padded.summary(True))

    def test_every_bearing_wounds_then_proves_fatal_in_at_most_four_warnings(self):
        for angle in range(-180, 180):
            for vest in (False, True):
                with self.subTest(angle=angle, vest=vest):
                    injury = Injuries()
                    for hit in range(4):
                        before = injury.health.hp["thorax"]
                        message = injury.strike(angle, vest)
                        self.assertLess(injury.health.hp["thorax"], before)
                        self.assertIn(" HP", message)
                        if hit == 0:
                            self.assertFalse(injury.fatal)
                        if injury.fatal:
                            break
                    self.assertTrue(injury.fatal)

    def test_wrapped_bearings_and_changing_gear(self):
        injury = Injuries()
        self.assertIn("Left arm", injury.strike(270, True))
        self.assertIn("Right arm", injury.strike(-270, True))
        self.assertIn("Vest front", injury.strike(720, True))
        self.assertEqual(injury.health.hp["thorax"], 9)
        self.assertIn("No vest", injury.strike(-180, False))
        self.assertTrue(injury.fatal)
        before = injury.health.hp.copy()
        injury.strike(90, False)
        self.assertEqual(injury.health.hp, before)

    def test_invalid_bearings_do_not_mutate_health(self):
        injury = Injuries()
        for angle in (float("nan"), float("inf"), -float("inf")):
            with self.assertRaises(ValueError):
                injury.strike(angle, True)
        self.assertEqual(injury.health.hp, Health().hp)

    def test_only_a_completed_stalker_warning_spends_a_contact(self):
        hunter, injury = Stalker(), Injuries()
        for dt in (0.01, 1.0):
            self.assertFalse(hunter.tick(dt, 0, 0, 100))
            self.assertTrue(hunter.warning)
        self.assertTrue(hunter.tick(0.25, 0, 0, 100))
        injury.strike(0, False)
        self.assertFalse(hunter.tick(3, 0, 0, 100))
        self.assertFalse(injury.fatal)
        self.assertEqual(injury.health.hp["thorax"], 48)


if __name__ == "__main__":
    unittest.main()

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from hall_encounters import Encounter, KINDS


# Player X, Y, aim, flashlight, noise. Each escape changes one relevant input.
EXPOSED = (1., 0., 0., True, True)
ESCAPE = {
    "Hound": (1., 0., 180., True, True),
    "Clump": (1., 0., 0., True, False),
    "Duller": (1.5, 0., 0., True, True),
    "Smiler": (1., 0., 0., False, True),
    "Weaver": (2.3, 0., 0., True, True),
    "Mimic": (3., 0., 0., True, True),
}


class HallEncounterTests(unittest.TestCase):
    def test_den_pivots_tells_and_reset(self):
        self.assertEqual(KINDS, tuple(ESCAPE))
        with self.assertRaises(ValueError):
            Encounter("Stalker")
        for kind in KINDS:
            with self.subTest(kind=kind):
                e = Encounter(kind)
                self.assertEqual((e.x, e.y, e.yaw, e.phase, e.warning), (0, 0, 0, "idle", ""))
                self.assertEqual(e.z, 3.9 if kind == "Weaver" else 0)
                self.assertIs(e.tick(.1, 0, 7, 90, True, True), False)
                self.assertEqual(e.yaw, 90)
                self.assertIn(kind, e.warning)
                self.assertTrue(e.phase.islower())
                self.assertFalse(e.tick(2, 0, 11, 0, False, False))
                self.assertEqual((e.x, e.y, e.yaw, e.phase, e.warning), (0, 0, 0, "idle", ""))

    def test_each_counter_cancels_an_armed_strike(self):
        for kind, safe in ESCAPE.items():
            with self.subTest(kind=kind):
                e = Encounter(kind)
                self.assertFalse(e.tick(.1, *EXPOSED))
                self.assertEqual(e.phase, "windup")
                self.assertFalse(e.tick(1., *EXPOSED))
                for _ in range(40):
                    self.assertFalse(e.tick(.1, *safe))
                    self.assertNotEqual(e.phase, "windup")
                self.assertFalse(e.tick(.5, *EXPOSED))
                self.assertFalse(e.tick(1., *EXPOSED))

    def test_hitch_single_contact_recovery_and_fresh_warning(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                e = Encounter(kind)
                self.assertIs(e.tick(20, *EXPOSED), False)
                self.assertEqual(e.phase, "windup")
                self.assertTrue(e.warning)
                self.assertIs(e.tick(2, *EXPOSED), True)
                self.assertEqual(e.phase, "cooldown")
                for _ in range(25):
                    self.assertIs(e.tick(.1, *EXPOSED), False)
                self.assertFalse(e.tick(.1, *EXPOSED))
                self.assertEqual(e.phase, "windup")
                self.assertTrue(e.tick(2, *EXPOSED))

    def test_hit_interrupts_without_extending_or_killing(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                e = Encounter(kind)
                e.tick(.1, *EXPOSED)
                e.tick(1., *EXPOSED)
                for _ in range(20):
                    self.assertIn("stagger", e.hit())
                    self.assertFalse(e.tick(.1, *EXPOSED))
                self.assertFalse(e.tick(.1, *EXPOSED))
                self.assertEqual(e.phase, "windup")
                self.assertFalse(e.tick(1., *EXPOSED))
                self.assertTrue(e.tick(.7, *EXPOSED))

    def test_no_attack_beyond_den_even_in_melee_range(self):
        for kind in KINDS:
            e = Encounter(kind)
            for x, y in ((0, 4.81), (3, 4), (-3, -4), (0, -4.81)):
                for _ in range(40):
                    self.assertFalse(e.tick(.2, x, y, 0, True, True))
                    self.assertLessEqual(math.hypot(e.x, e.y), 3.5)
                    self.assertNotEqual(e.phase, "windup")
        hound = Encounter("Hound")
        hound.tick(1., 4.8, 0, 0, False, False)
        hound.tick(.1, 4.8, 0, 0, False, False)
        self.assertEqual(hound.phase, "windup")
        self.assertFalse(hound.tick(3., 4.81, 0, 0, False, False))

    def test_hound_checks_gaze_against_moving_mesh_not_den(self):
        e = Encounter("Hound")
        e.tick(1., 0, 4, 90, False, False)
        self.assertGreater(e.y, 3)
        self.assertFalse(e.tick(.1, 1, e.y, -179, False, False))
        self.assertEqual(e.phase, "cowed")
        self.assertFalse(e.tick(.1, 1, e.y, 0, False, False))
        self.assertEqual(e.phase, "windup")

    def test_clump_tracks_last_noise_not_silent_player(self):
        e = Encounter("Clump")
        e.tick(.1, 4, 0, 0, False, True)
        x = e.x
        e.tick(.25, 0, 4, 0, False, False)
        self.assertGreater(e.x, x)
        self.assertEqual(e.y, 0)
        self.assertEqual(e.phase, "investigate")
        e.tick(1., 0, 4, 0, False, False)
        self.assertEqual((e.x, e.y, e.phase), (0, 0, "listen"))

    def test_partition_web_and_lure_have_distinct_footprints(self):
        duller, weaver, mimic = map(Encounter, ("Duller", "Weaver", "Mimic"))
        for e in (duller, weaver, mimic):
            self.assertFalse(e.tick(.5, 1, 3, 0, True, True))
        self.assertEqual(duller.x, 0)
        self.assertGreater(duller.y, 0)
        self.assertEqual((weaver.x, weaver.y, weaver.z), (0, 0, 3.9))
        self.assertEqual((mimic.x, mimic.y, mimic.phase), (0, 0, "lure"))
        self.assertIn("Help", mimic.warning)
        mimic.tick(.25, 2.5, 0, 0, False, False)
        self.assertGreater(mimic.x, 0)
        self.assertEqual(mimic.phase, "lunge")

    def test_smiler_breaks_pursuit_in_dark_even_if_noisy(self):
        e = Encounter("Smiler")
        e.tick(.5, -4, 0, 180, True, False)
        self.assertLess(e.x, 0)
        e.tick(1., -4, 0, 180, False, True)
        self.assertEqual((e.x, e.y, e.phase), (0, 0, "watch"))


if __name__ == "__main__":
    unittest.main()

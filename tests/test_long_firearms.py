"""Field weapon transitions against the same carried stacks as the pack UI."""
import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_firearm import Firearm, RELOAD_SECONDS
from expedition_run import ExpeditionRun
from expedition_viewmodel import pattern


PISTOL = "weapon_service_pistol"
RIFLE = "weapon_survey_rifle"
PIPE = "weapon_pipe_shotgun"
SHORT = "weapon_sawed_off"
ROUNDS = "ammo_rifle_crude"
SHELLS = "ammo_shell_crude"
NINE = "ammo_9mm_crude"


class LongFirearmTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"
        self.session = ExpeditionRun(self.path)
        self.session.deploy()
        self.gun = Firearm(self.session)

    @property
    def pack(self):
        return self.session._inventory.carried

    def give(self, key, count=1):
        self.pack.add_item(self.session._registry, key, count)

    def equip(self, key):
        self.assertTrue(self.gun.equip(key))
        self.assertEqual(self.gun.item_id, key)
        self.assertTrue(self.gun.owned)

    def reload(self, expected):
        self.gun.reload()
        self.assertTrue(self.gun.reloading)
        self.gun.tick(RELOAD_SECONDS)
        self.assertFalse(self.gun.reloading)
        self.assertEqual(self.gun.loaded, expected)

    def test_trace_patterns_keep_centre_and_tighten_under_aim(self):
        radii = {}
        for key in (PISTOL, RIFLE, PIPE, SHORT):
            self.give(key)
            self.equip(key)
            hip = list(pattern(self.gun, 0))
            ads = list(pattern(self.gun, 1))
            self.assertEqual(hip[0], (0, 0))
            self.assertEqual(ads[0], hip[0])
            if key in (PISTOL, RIFLE):
                self.assertEqual(hip, [(0, 0)])
                self.assertEqual(hip, ads)
                continue
            self.assertEqual(len(set(hip)), 5)
            self.assertEqual(len(set(ads)), 5)
            for offsets in (hip, ads):
                for axis in zip(*offsets):
                    self.assertAlmostEqual(sum(axis), 0)
            radii[key] = math.hypot(*hip[1])
            for aimed, loose in zip(ads[1:], hip[1:]):
                self.assertLess(math.hypot(*aimed), math.hypot(*loose))
        self.assertGreater(radii[SHORT], radii[PIPE])

    def test_model_compatibility_and_independent_fittings(self):
        g = self.gun
        for key in (PISTOL, RIFLE, PIPE, SHORT):
            self.give(key)
        before = self.session.pack
        for key, name, capacity, optics, pellets in (
            (PISTOL, "Service Pistol", 8, ("None",), 1),
            (RIFLE, "Survey Rifle", 12, ("None", "Reflex", "Scope"), 1),
            (PIPE, "Pipe Shotgun", 1, ("None", "Reflex"), 5),
            (SHORT, "Sawed-Off", 2, ("None",), 5),
        ):
            with self.subTest(item=key):
                self.equip(key)
                self.assertEqual((g.name, g.capacity, g.optics, g.pellets),
                                 (name, capacity, optics, pellets))
                self.assertEqual((g.optic, g.light), ("None", False))
                self.assertTrue(g.toggle_light())
                self.assertEqual(g.light, key != PISTOL)
                for optic in optics:
                    self.assertEqual(g.optic, optic)
                    self.assertEqual(g.aim_zoom, {"None": 1.0 if key == PISTOL else 1.22,
                                                  "Reflex": 1.45, "Scope": 2.3}[optic])
                    self.assertTrue(g.cycle_optic())
                self.assertEqual(g.optic, "None")
                self.assertEqual(g.light, key != PISTOL)
        self.equip(RIFLE)
        g.cycle_optic()
        g.cycle_optic()
        g.toggle_light()
        self.equip(PIPE)
        g.cycle_optic()
        self.equip(RIFLE)
        self.assertEqual((g.optic, g.light), ("Scope", False))
        self.equip(PIPE)
        self.assertEqual((g.optic, g.light), ("Reflex", True))
        self.assertEqual(self.session.pack, before)

    def test_only_current_ammo_fires_once_per_shot_not_per_pellet(self):
        g = self.gun
        for key in (RIFLE, PIPE, SHORT):
            self.give(key)
        self.give(NINE, 8)
        self.equip(RIFLE)
        self.give(SHELLS, 3)
        self.assertTrue(g.reload())
        self.assertFalse(g.reloading)
        self.give(ROUNDS, 14)
        with patch("expedition_firearm.roll_noise_response", return_value={"response_type": "Scream"}) as roll:
            self.reload(12)
            self.assertEqual(g.fire(), "")
            self.assertEqual((g.loaded, g.reserve, g.noise), (11, 2, "Scream"))
            self.equip(PIPE)
            self.assertEqual((g.loaded, g.reserve, g.noise), (0, 3, ""))
            self.assertEqual(self.pack.quantity(ROUNDS), 13)
            self.reload(1)
            self.equip(SHORT)
            self.assertEqual((g.loaded, g.reserve), (0, 3))
            self.reload(2)
            self.assertEqual(g.fire(), "")
            self.equip(PIPE)
            self.assertEqual((g.loaded, g.reserve), (0, 2))
            self.reload(1)
            self.assertEqual(g.fire(), "")
            self.assertTrue(g.fire())
            self.assertEqual(roll.call_count, 3)
        self.assertEqual(self.pack.quantity(SHELLS), 1)
        self.assertEqual(self.pack.quantity(NINE), 8)
        self.equip(RIFLE)
        self.assertEqual((g.loaded, g.reserve), (0, 13))
        self.reload(12)
        g.unload()
        self.assertEqual((g.loaded, g.reserve), (0, 13))

    def test_cancel_or_switch_during_partial_reload(self):
        g = self.gun
        self.give(RIFLE)
        self.give(ROUNDS, 4)
        self.give(PIPE)
        self.give(SHELLS)
        self.equip(RIFLE)
        self.reload(4)
        self.give(ROUNDS, 8)
        g.reload()
        g.tick(RELOAD_SECONDS / 2)
        self.assertTrue(g.reloading)
        self.assertTrue(g.fire())
        self.assertTrue(g.cancel_reload())
        g.tick(10)
        self.assertEqual((g.loaded, g.reserve), (4, 8))
        g.reload()
        for wrong in (SHORT, "tool_bntg_crowbar", "not_found", None):
            self.assertTrue(g.equip(wrong))
            self.assertEqual(g.item_id, RIFLE)
            self.assertTrue(g.reloading)
        self.equip(PIPE)
        g.tick(10)
        self.assertFalse(g.reloading)
        self.assertEqual((g.loaded, g.reserve), (0, 1))
        self.assertEqual(self.pack.quantity(ROUNDS), 12)

    def test_replaced_pack_last_copy_lost_and_no_stale_ammo(self):
        g = self.gun
        self.give(PISTOL)
        self.give(NINE, 6)
        self.give(PIPE)
        self.give(PIPE)
        self.give(SHELLS)
        self.equip(PIPE)
        g.reload()
        self.session.discard(PIPE)
        g.sync()
        self.assertTrue(g.reloading)
        self.session.discard(SHELLS)
        g.sync()
        self.assertFalse(g.reloading)
        self.give(SHELLS)
        g.tick(10)
        self.assertEqual((g.loaded, g.reserve), (0, 1))
        g.reload()
        self.session.discard(PIPE)
        g.sync()
        self.assertEqual((g.item_id, g.owned, g.reloading), (PISTOL, True, False))
        g.tick(10)
        self.assertEqual((g.loaded, g.reserve), (0, 6))
        self.assertTrue(g.fire())
        self.assertEqual(self.pack.quantity(SHELLS), 1)

    def test_practice_and_inactive_pack_cannot_equip_found_guns(self):
        self.give(SHORT)
        self.give(SHELLS, 2)
        loan = Firearm(self.session, practice=True)
        self.assertTrue(loan.equip(SHORT))
        loan.toggle_light()
        self.assertEqual((loan.item_id, loan.light, loan.reserve), (PISTOL, False, 16))
        self.assertEqual(self.pack.quantity(SHELLS), 2)
        self.session.extract(False)
        loan.sync()
        self.assertFalse(loan.owned)
        self.assertTrue(self.gun.equip(SHORT))
        self.assertEqual(self.gun.item_id, PISTOL)
        self.assertTrue(self.gun.reload())
        self.assertFalse(self.gun.reloading)

    def test_death_and_immediate_redeploy_reset_model_fit_and_reload(self):
        g = self.gun
        self.give(RIFLE)
        self.give(ROUNDS, 3)
        self.equip(RIFLE)
        g.cycle_optic()
        g.toggle_light()
        self.reload(3)
        self.assertEqual(g.fire(), "")
        self.session.extract(False)
        self.assertEqual(ExpeditionRun(self.path)._inventory.carried.quantity(ROUNDS), 2)
        self.session.deploy()  # No intervening tick in the safe room.
        g.sync()
        self.assertEqual((g.item_id, g.owned), (PISTOL, False))
        self.equip(RIFLE)
        self.assertEqual((g.loaded, g.reserve, g.optic, g.light), (0, 2, "None", False))
        g.cycle_optic()
        g.toggle_light()
        g.reload()
        self.session.die()
        g.tick(RELOAD_SECONDS)
        self.assertEqual((g.item_id, g.owned, g.reloading), (PISTOL, False, False))
        self.assertEqual((g.loaded, g.reserve, g.noise), (0, 0, ""))
        self.session.deploy()
        self.give(RIFLE)
        self.equip(RIFLE)
        self.assertEqual((g.loaded, g.reserve, g.optic, g.light), (0, 0, "None", False))


if __name__ == "__main__":
    unittest.main()

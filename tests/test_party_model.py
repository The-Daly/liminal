import math
from pathlib import Path
import sys
import unittest
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import expedition_scene as scene
import service_halls_plan as plan
from field_sites import DENS
from item_registry import load_registry
from party_model import Party, ROUTES, TEAMS


class PartyTests(unittest.TestCase):
    def test_seeded_population_and_packs(self):
        registry = load_registry()
        sizes, items, teams = Counter(), Counter(), set()
        for seed in range(5000):
            party = Party(seed)
            sizes[len(party.members)] += 1
            if not party.members:
                self.assertEqual(party.team, "")
                self.assertEqual(party.tick(.1, 0, 0, "meg", True, {0}), [])
                continue
            self.assertEqual(party.members, Party(seed).members)
            teams.add(party.team)
            for member in party.members:
                self.assertIn(member.weapon, ("pistol", "melee"))
                self.assertTrue(member.alive)
                self.assertFalse(member.looted)
                self.assertIn("consumable_almond_water", member.loot)
                items.update(member.loot)
                for key, qty in member.loot.items():
                    self.assertTrue(1 <= qty <= registry.item(key)["max_stack"])
        self.assertEqual(teams, set(TEAMS))
        self.assertEqual(set(sizes), set(range(6)))
        self.assertTrue(.72 < sizes[0]/5000 < .78)
        self.assertGreater(sizes[1]+sizes[2], 2*(sizes[3]+sizes[4]+sizes[5]))
        for key in ("item_flashlight", "ammo_9mm_crude", "weapon_service_pistol",
                    "relic_golden_admit_one_ticket"):
            self.assertGreater(items[key], 0)
        self.assertLess(items["relic_golden_admit_one_ticket"], items["weapon_service_pistol"])
        for force in (("meg", 0), ("meg", 6), ("unknown", 1)):
            with self.assertRaises(ValueError):
                Party(1, force)

    def test_corridor_envelopes_clear_of_walls_main_routes_stations_and_dens(self):
        cells, _ = plan.build_plan()
        base, _ = plan._base_plan()
        obstacles = [(x,y,w,d) for x,y,z,w,d,h,_ in scene.structure(collision_only=True)
                     if z + h/2 > .04 and z - h/2 < 2]
        for (a,b), (c,d) in ROUTES:
            self.assertTrue(a == c or b == d)
            self.assertGreaterEqual(math.hypot(c-a, d-b)*plan.CELL, 40)
            for i in range(a,c+1):
                for j in range(b,d+1):
                    self.assertIn((i,j), cells)
                    self.assertGreater(min(math.dist((i,j), p) for p in base), 2)
                    pos = i*plan.CELL, j*plan.CELL
                    self.assertGreater(min(math.dist(pos, den.xy) for den in DENS.values()), 40)
                    self.assertGreater(min(math.dist(pos, (p.x,p.y)) for p in scene.stations()), 30)
            # Entire continuous route, including lateral sway and capsule radius.
            left, right = a*plan.CELL-1.4, c*plan.CELL+1.4
            low, high = b*plan.CELL-1.4, d*plan.CELL+1.4
            self.assertFalse(any(x+w/2 > left and x-w/2 < right and
                                 y+d/2 > low and y-d/2 < high for x,y,w,d in obstacles))

    def test_patrol_turns_and_stays_on_floor(self):
        cells, _ = plan.build_plan()
        for seed in range(10):
            party = Party(seed, ("meg", 5))
            first = party.members[0]
            coords = []
            for _ in range(160):
                self.assertFalse(party.tick(1, 0, 0, "clippers", True, set(range(5))))
                coords.append((first.x,first.y))
                for m in party.members:
                    self.assertIn((round(m.x/plan.CELL), round(m.y/plan.CELL)), cells)
                    self.assertTrue(-180 <= m.yaw <= 180)
            self.assertGreater(max(math.dist(coords[0], q) for q in coords), 12)
            self.assertLess(max(math.dist(p,q) for p,q in zip(coords, coords[1:])), 1)

    def test_noise_warning_silence_and_uninterrupted_sight(self):
        voices = set()
        for seed in range(20):
            party = Party(seed, ("clippers", 1))
            m = party.members[0]
            heard = party.tick(.1,m.x+1,m.y,"meg",True,set())
            self.assertIn(heard, ([], [(0,"heard")]))
            events = [e for _ in range(40) for _,e in party.tick(.1,m.x+1,m.y,"meg",True,set())]
            self.assertFalse(events)
            voices.add(bool(heard))
            self.assertEqual(party.tick(.1,m.x+1,m.y,"meg",False,{0}), [(0,"discover")] if heard else [])
            self.assertEqual(party.tick(.1,m.x+1,m.y,"meg",False,{0}), [(0,"warn")] if heard else [])
            for _ in range(9):
                self.assertFalse(party.tick(.1,m.x+1,m.y,"meg",False,{0}))
            self.assertFalse(party.tick(.1,m.x+1,m.y,"meg",False,set()))
            self.assertFalse(party.tick(.7,m.x+1,m.y,"meg",False,{0}))
            self.assertFalse(party.tick(.7,m.x+1,m.y,"meg",False,{0}))
            self.assertAlmostEqual(abs(m.yaw), 180)
        self.assertEqual(voices, {True, False})

    def test_visible_living_enemies_only_and_group_cooldown(self):
        party = Party(11, ("bntg", 5))
        for m in party.members:
            m.weapon = "pistol"
        x,y = m.x,m.y
        shots = []
        for frame in range(140):
            for i,event in party.tick(.1,x,y,"meg",False,{0,2,4}):
                if event == "fire":
                    self.assertIn(i, (0,2,4))
                    shots.append(frame)
        self.assertGreater(len(shots), 2)
        self.assertGreaterEqual(shots[0], 12)
        self.assertTrue(all(b-a >= 18 for a,b in zip(shots, shots[1:])))
        for _ in range(50):
            self.assertFalse(party.tick(.1,x,y,"meg",False,set()))

    def test_friendly_protection_melee_death_and_loot_ownership(self):
        party = Party(2, force=("clippers", 1))
        m = party.members[0]
        m.weapon = "melee"
        for team in ("clippers", "", "unknown"):
            self.assertTrue(party.hit(0, team))
            self.assertTrue(m.alive)
            for _ in range(50):
                for _,e in party.tick(.1, m.x, m.y+1, team, True, {0}):
                    self.assertNotIn(e, ("fire", "swing", "warn"))
        for _ in range(30):
            self.assertNotIn((0, "swing"), party.tick(.1,m.x,m.y+3,"meg",False,{0}))
        events = [e for _ in range(20) for e in party.tick(.1,m.x,m.y+1,"meg",False,{0})]
        self.assertIn((0, "swing"), events)
        self.assertAlmostEqual(m.yaw, -90)
        pos = m.x, m.y, m.yaw
        self.assertFalse(party.hit(-1, "meg"))
        self.assertTrue(party.hit(0, "meg"))
        self.assertFalse(m.alive)
        self.assertFalse(party.hit(0, "meg"))
        self.assertFalse(party.tick(.25,m.x,m.y,"meg",True,{0}))
        self.assertTrue(0 < m.fall < 1)
        m.looted = True
        m.loot.clear()
        self.assertFalse(party.tick(12,m.x,m.y,"meg",True,{0}))
        self.assertEqual(m.fall, 1.)
        self.assertEqual((m.x,m.y,m.yaw), pos)
        self.assertTrue(m.looted)
        self.assertEqual(m.loot, {})


if __name__ == "__main__":
    unittest.main()

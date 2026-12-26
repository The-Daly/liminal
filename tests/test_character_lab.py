import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from character_lab import COST, HARD, SOFT, VOLUMES, ZONE_TO_POOL, Health, compare, resolve
from character_regions import VOLUMES as BODY


class FittingBenchTests(unittest.TestCase):
    def setUp(self):
        self.health = Health()
        self.a, self.b = (-.5,0,1.289), (.5,0,1.289)

    def probe(self, kit, budget=0, reverse=False):
        a,b = (self.b,self.a) if reverse else (self.a,self.b)
        return resolve(self.health,a,b,kit,points=20,budget=budget,friendly=False,squad=False)

    def test_all_shapes_have_a_rule(self):
        self.assertEqual(set(VOLUMES),set(COST))
        self.assertFalse(HARD & SOFT)
        self.assertEqual(set(BODY),set(ZONE_TO_POOL))

    def test_insert_lengths_are_distinct(self):
        self.assertEqual([c.lost for c in compare()],[20,4,4,0])
        self.assertEqual(self.probe({"front","soft_front"}),[("thorax",("front",),0)])

    def test_order_and_single_pool_charge(self):
        kit = {"front","back","soft_front","soft_back"}
        self.assertEqual(self.probe(kit,2),[("thorax",("front","soft_front"),3)])
        self.assertEqual(self.probe(kit,8,True),[("upper_back",("back","soft_back"),11.25)])
        self.assertEqual(self.health.hp["thorax"],85.75)

    def test_rear_panel_does_not_protect_front(self):
        self.assertEqual(self.probe({"back","soft_back"}),[("thorax",(),20)])
        self.a,self.b = (-.5,0,2.3),(.5,0,2.3)
        self.assertEqual(self.probe({"helmet"}),[])

    def test_near_limb_precedes_side_gear(self):
        self.a,self.b = (0,-.5,1.18),(0,.5,1.18)
        self.assertEqual(self.probe({"side_r","soft_r"},4),[
            ("arm_r",(),20),("thorax",("side_r","soft_r"),5.625)])

    def test_invalid_sets_and_team_guard_are_atomic(self):
        before = self.health.hp.copy()
        for kit in ({"front","extended_front"},{"not_a_slot"}):
            with self.assertRaises(ValueError):
                self.probe(kit)
        for friendly,squad in ((True,False),(False,True),(True,True)):
            self.assertEqual(resolve(self.health,self.a,self.b,set(),points=100,budget=8,
                                     friendly=friendly,squad=squad),[])
        self.assertEqual(self.health.hp,before)


if __name__ == "__main__":
    unittest.main()

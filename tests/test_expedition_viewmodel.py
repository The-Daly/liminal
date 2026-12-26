"""Check actual model sources without making Blender a runtime dependency."""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from expedition_viewmodel import MUZZLE, SIGHT, aim_fraction
import model_glove
import model_pistol
import model_respirator
import model_stalker
import model_uniform
import model_webbing


class Probe:
    def __init__(self):
        self.colors = set()
        self.points = []

    def record(self, p, color):
        assert len(p)==3 and all(map(math.isfinite,p))
        self.colors.add(color)
        self.points.append(p)

    def box(self, center, size, color, bevel=0, rot=None):
        assert min(size)>0 and bevel>=0
        self.record(center,color)

    def ell(self, center, radii, color, rot=None, n=20):
        assert min(radii)>0
        self.record(center,color)

    def rod(self, start, end, radius, color, r2=None, n=16):
        assert radius>0 and start!=end
        self.record(start,color)
        self.record(end,color)

    def tube(self, points, radius, color, n=10):
        assert radius>0
        for p in points:
            self.record(p,color)

    def loft(self, rings, color, axis="z", n=24):
        for x,y,z,r1,r2 in rings:
            assert min(r1,r2)>0
            self.record((x,y,z),color)


class ExpeditionModels(unittest.TestCase):
    def test_aim_travel_independent_of_frame_rate(self):
        for hz in (30,60,120):
            pose = 0
            for _ in range(hz//3):
                pose = aim_fraction(pose, True, 1/hz)
            self.assertEqual(pose,1)
            for _ in range(hz//3):
                pose = aim_fraction(pose, False, 1/hz)
            self.assertEqual(pose,0)

    def test_front_sight_anchor(self):
        pistol = Probe()
        model_pistol.build(pistol)
        self.assertIn(SIGHT,pistol.points)
        self.assertEqual(SIGHT[1], MUZZLE[1])

    def verify(self, name, model):
        folder = ROOT/"Content/Expedition/Models"
        self.assertGreater((folder/f"SM_LD_{name}.uasset").stat().st_size, 50000)
        for key in model.colors:
            self.assertTrue((folder/f"M_Field_{key}.uasset").is_file(), key)
        self.assertGreater(len(model.points), 100)

    def test_service_pistol_and_hand(self):
        pistol, hand = Probe(), Probe()
        model_pistol.build(pistol)
        model_glove.build(hand)
        self.verify("ServicePistol",pistol)
        self.verify("FieldGlove",hand)
        self.assertTrue({"gunmetal","mint","leather"} <= pistol.colors)
        self.assertTrue({"glove","canvas","rubber"} <= hand.colors)
        for x,y,z in pistol.points + hand.points:
            self.assertGreater(x,.10)
            self.assertGreater(y,.04)
            self.assertLess(z,0)
        self.assertLess(min(math.dist(p,MUZZLE) for p in pistol.points),.004)

    def test_fitted_crew(self):
        for i,name in enumerate(("Patrol","Worker","Scout")):
            actor = Probe()
            for module in (model_uniform,model_respirator,model_webbing):
                module.build(actor,i)
            self.verify(name,actor)
            self.assertTrue({"fabric","trim","glass","patch","sole"} <= actor.colors)
            self.assertTrue(1.70 < max(p[2] for p in actor.points) < 1.90)
            self.assertLess(min(p[2] for p in actor.points),.05)
            self.assertLess(max(abs(p[1]) for p in actor.points),.4)

    def test_stalker_model(self):
        actor = Probe()
        model_stalker.build(actor)
        self.verify("Flicker",actor)
        self.assertIn("mint",actor.colors)
        self.assertAlmostEqual(max(p[2] for p in actor.points),2.47,places=2)


if __name__ == "__main__":
    unittest.main()

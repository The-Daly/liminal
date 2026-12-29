"""Check actual model sources without making Blender a runtime dependency."""
import math
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from expedition_viewmodel import MUZZLE, SIGHT, aim_fraction
from hall_encounters import KINDS
import model_glove
import model_pistol
import model_respirator
import model_stalker
import model_uniform
import model_webbing


class Probe:
    def __init__(self):
        self.colors = set()
        self.samples = []
        self.points = []

    def record(self, p, color):
        assert len(p)==3 and all(map(math.isfinite,p))
        self.colors.add(color)
        self.points.append(p)
        self.samples.append((p,color))

    def _surface(self, color, points, polygons, bevel=0, smooth=True):
        assert points and polygons and bevel >= 0
        for point in points:
            self.record(point, color)
        for face in polygons:
            assert len(face) == len(set(face)) >= 3
            assert all(0 <= index < len(points) for index in face)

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
    @classmethod
    def setUpClass(cls):
        # Exercise the actual slot routing without loading the editor.
        media = Mock(ROOT="/Game/Expedition")
        media.ASSETS.load_asset.side_effect = lambda path: path
        with patch.dict(sys.modules, unreal_expedition_media=media):
            import unreal_entity_surfaces
            cls.surfaces = unreal_entity_surfaces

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
        models = folder.parent/"Entities" if name == "Flicker" or name in KINDS else folder
        self.assertGreater((models/f"SM_LD_{name}.uasset").stat().st_size, 50000)
        for key in model.colors:
            if name == "Flicker" or name in KINDS:
                ref = self.surfaces.finish(name, key)
                material = ROOT/"Content"/(ref.removeprefix("/Game/") + ".uasset")
            else:
                material = folder/f"M_Field_{key}.uasset"
            self.assertTrue(material.is_file(), material)
        self.assertGreater(len(model.points), 100)

    def test_entity_material_paths_and_shared_slot_fallback(self):
        for slot in self.surfaces.SKINS:
            with self.subTest(slot=slot):
                self.assertEqual(self.surfaces.finish("Flicker", slot),
                                 f"/Game/Expedition/Entities/M_Field_Entity_{slot}")
                material = ROOT/"Content/Expedition/Entities"/f"M_Field_Entity_{slot}.uasset"
                self.assertTrue(material.is_file(), material)
        self.assertEqual(self.surfaces.finish("Duller", "hide"),
                         "/Game/Expedition/Entities/M_Field_Entity_ash")
        self.assertEqual(self.surfaces.finish("Flicker", "mint"),
                         "/Game/Expedition/Models/M_Field_mint")

    def test_encounter_meshes_reference_entity_finishes(self):
        for name in ("Flicker", *KINDS):
            with self.subTest(name=name):
                mesh = ROOT/"Content/Expedition/Entities"/f"SM_LD_{name}.uasset"
                self.assertGreater(mesh.stat().st_size, 50000)
                # Check package references, not the raw FBX slot names.
                slots = {slot.decode("ascii") for slot in re.findall(
                    rb"/Game/Expedition/Entities/M_Field_Entity_(\w+)", mesh.read_bytes()
                )}
                self.assertTrue(slots, name)
                self.assertFalse(slots.difference(self.surfaces.SKINS), slots)
                if name == "Duller":
                    self.assertIn("ash", slots)
                    self.assertNotIn("hide", slots)

    def test_service_pistol_and_hand(self):
        pistol, hand = Probe(), Probe()
        model_pistol.build(pistol)
        model_glove.build(hand)
        self.verify("ServicePistol",pistol)
        self.verify("FieldGlove",hand)
        self.assertTrue({"gunmetal","mint","leather"} <= pistol.colors)
        self.assertTrue({"glove","canvas","rubber"} <= hand.colors)
        for x,y,z in pistol.points:
            self.assertGreater(x,.10)
            self.assertGreater(y,.04)
            self.assertLess(z,0)
        support = Probe()
        model_glove.build(support,support=True)
        self.verify("SupportGlove",support)
        self.assertIn("mint",hand.colors)
        self.assertNotIn("mint",support.colors)
        # The support index wraps round the front instead of pointing past it.
        self.assertLess(max(x for x,_,_ in support.points), max(x for x,_,_ in hand.points)-.025)
        self.assertTrue(any(x > .418 and y < .14 and -.16 < z < -.143
                            for x,y,z in support.points))
        closed = Probe()
        model_glove.build(closed, closed=True)
        self.verify("CycleGlove",closed)
        self.assertEqual(closed.colors, hand.colors)
        self.assertLess(max(x for x,_,_ in closed.points), max(x for x,_,_ in hand.points)-.025)
        self.assertTrue(any(x > .418 and y < .14 and -.16 < z < -.143
                            for x,y,z in closed.points))
        for glove in (hand,support,closed):
            # The rear sleeve continues behind the eye for extended reloads.
            # Only jacket material may cross the near plane, below and outside it.
            self.assertLess(min(p[0] for p in glove.points),0.)
            for (x,y,z),color in glove.samples:
                self.assertGreater(y,.04)
                self.assertLess(z,0)
                if x <= .10:
                    self.assertIn(color, ("fabric","trim"))
                    self.assertGreater(y,.14)
                    self.assertLess(z,-.15)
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
        self.assertTrue({"mint", "shroud", "strand", "shell", "tendon"} <= actor.colors)
        self.assertAlmostEqual(max(p[2] for p in actor.points),2.47,places=2)


if __name__ == "__main__":
    unittest.main()

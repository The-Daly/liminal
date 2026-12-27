"""Level 0 travel against the generated office geometry, without Unreal."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import threshold as floor
import threshold_stack as stack
import threshold_travel as travel


LOWER = (1, 2, 3)


def drops(layer):
    """World-space openings above this landing, including the shifted middle deck."""
    dx = floor.OFFSETS[layer-1]
    return [(w+dx, e+dx, s, n) for w,e,s,n in floor.OPENINGS]


class ThresholdTravelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        top = list(floor.walls())
        for cell in floor.CELLS:
            top.extend(floor.slab(cell, -.095, .19, "carpet"))
        cls.geometry = [top, *(list(stack.landing(i)) for i in LOWER)]

    def assert_landing(self, layer, x, y):
        base = -layer * floor.DEPTH
        carpet = False
        for a,b,z,w,d,h,finish in self.geometry[layer]:
            dx, dy = abs(x-a)-w/2, abs(y-b)-d/2
            if dx > .35 or dy > .35:
                continue
            if finish == "carpet" and max(dx,dy) <= 0 and math.isclose(z+h/2, base):
                carpet = True
            # The pawn is a 35 cm sphere at eye height, not a point on the floor.
            dz = abs(base+1.58-z)-h/2
            self.assertGreater(math.hypot(max(dx,0), max(dy,0), max(dz,0)), .35,
                               (layer,x,y,finish,a,b,z))
        self.assertTrue(carpet, (layer,x,y))

    def test_walk_and_shift_speeds_in_metres_per_second(self):
        self.assertEqual(travel.WALK/100, 2.5)
        self.assertEqual(travel.SPRINT/100, 5.5)

    def test_soffits_back_every_ceiling_cut_but_not_the_return_hatches(self):
        self.assertEqual(len(floor.OPENINGS), 13)
        for layer in LOWER:
            caps = list(floor.soffits(layer))
            self.assertEqual(len(caps), len(floor.OPENINGS))
            for w,e,s,n in drops(layer):
                with self.subTest(layer=layer, opening=(w,s)):
                    covering = [(z,h) for x,y,z,width,depth,h in caps
                                if x-width/2 < w < e < x+width/2
                                and y-depth/2 < s < n < y+depth/2]
                    self.assertEqual(len(covering), 1)
                    z,h = covering[0]
                    self.assertGreater(h, 0)
                    self.assertGreater(z-h/2, floor.HEIGHT-layer*floor.DEPTH)
                    self.assertLess(z+h/2, -(layer-1)*floor.DEPTH)
            for a,b in floor.ladders(layer):
                self.assertFalse(any(abs(a-x) < w/2 and abs(b-y) < d/2
                                     for x,y,_,w,d,_ in caps))

    def test_ladders_are_remote_even_from_nearest_drop_edge(self):
        self.assertEqual(list(floor.ladders(0)), [])
        for layer in LOWER:
            ladders = list(floor.ladders(layer))
            self.assertEqual(len(set(ladders)), 2)
            for a,b in ladders:
                distance = min(math.hypot(max(w-a,0,a-e),max(s-b,0,b-n))
                               for w,e,s,n in drops(layer))
                self.assertGreater(distance, 30, (layer,a,b))
                stripes = [y for x,y,_,w,_,_,key in self.geometry[layer]
                           if key == "amber" and abs(x-a) < w/2 and abs(y-b) < 2]
                self.assertTrue(any(y < b for y in stripes))
                self.assertTrue(any(y > b for y in stripes))

    def test_target_requires_facing_visible_rungs_within_two_metres(self):
        for layer in LOWER:
            for a,b in floor.ladders(layer):
                for side,yaw in ((-1,0),(1,180)):
                    with self.subTest(layer=layer, ladder=(a,b), side=side):
                        x = a+side*2
                        self.assertEqual(travel.ladder_target(layer,x,b,yaw,0), (a,b))
                        self.assertIsNone(travel.ladder_target(layer,x+side*.01,b,yaw,0))
                        x = a+side
                        self.assertIsNone(travel.ladder_target(layer,x,b,yaw+180,0))
                        self.assertIsNone(travel.ladder_target(layer,x,b,90,0))
                        self.assertIsNone(travel.ladder_target(layer,x,b+.55,yaw,0))
                        for pitch in (-70,70):
                            self.assertIsNone(travel.ladder_target(layer,x,b,yaw,pitch))

    def test_fall_looks_up_and_lands_on_next_floor_without_input(self):
        self.assertEqual(travel.FALL_TIME, 1.35)
        for layer in LOWER:
            dx = floor.OFFSETS[layer-1]
            for w,e,s,n in drops(layer):
                with self.subTest(layer=layer, opening=(w,s)):
                    x,y = w+.05,(s+n)/2
                    a,b = floor.fall_target(x-dx,y)
                    trip = travel.Travel(x,y,a+dx,b,layer-1,90,-22,False)
                    self.assertEqual(trip.visible, layer-1)
                    mid = trip.advance(.66*travel.FALL_TIME, False)
                    self.assertEqual(trip.visible, layer)
                    self.assertEqual(mid[4], 1)
                    self.assertFalse(trip.advance(.33*travel.FALL_TIME, False)[-1])
                    u,v,depth,pitch,fade,done = trip.advance(.011*travel.FALL_TIME, False)
                    self.assertTrue(done)
                    self.assertEqual((u,v,depth,fade), (a+dx,b,layer,0))
                    self.assertGreater(pitch, 80)
                    self.assert_landing(layer,u,v)

    def test_forward_climb_steps_onto_solid_carpet_from_either_side(self):
        self.assertEqual(travel.CLIMB_TIME, 2.75)
        for layer in LOWER:
            for a,b in floor.ladders(layer):
                for side,yaw in ((-1,0),(1,180)):
                    with self.subTest(layer=layer, ladder=(a,b), side=side):
                        trip = travel.Travel(a+side,b,a,b,layer,yaw,12,True)
                        self.assertEqual(trip.visible, layer)
                        self.assertEqual(trip.advance(.66*travel.CLIMB_TIME,1)[4], 1)
                        self.assertEqual(trip.visible, layer-1)
                        self.assertFalse(trip.advance(.33*travel.CLIMB_TIME,1)[-1])
                        x,y,depth,pitch,fade,done = trip.advance(.011*travel.CLIMB_TIME,1)
                        self.assertTrue(done)
                        self.assertFalse(trip.cancel)
                        self.assertEqual((depth,pitch,fade), (layer-1,12,0))
                        self.assertLess((x-a)*side, 0)
                        self.assert_landing(layer-1,x,y)

    def test_mount_rest_reverse_resume_and_auto_dismount(self):
        for layer in LOWER:
            for a,b in floor.ladders(layer):
                for side,yaw in ((-1,0),(1,180)):
                    x,y = a+side*1.2,b+.1
                    trip = travel.Travel(x,y,a,b,layer,yaw,-8,True)
                    mount = trip.advance(1., 0)
                    self.assertEqual(mount, trip.advance(2., 0))
                    self.assertEqual(mount[:3], (a+side*.48,b,layer))
                    self.assertFalse(mount[-1])
                    raised = trip.advance(.55, 1)
                    self.assertLess(raised[2], layer)
                    self.assertEqual(raised, trip.advance(5., 0))
                    lower = trip.advance(.2, -1)
                    self.assertGreater(lower[2], raised[2])
                    self.assertEqual(lower, trip.advance(.6, 0))
                    self.assertAlmostEqual(trip.advance(.2, 1)[2], raised[2])
                    self.assertFalse(trip.cancel)
                    self.assertFalse(trip.advance(.6, -1)[-1])
                    self.assertEqual(trip.advance(1., 0), (x,y,layer,-8,0,True))
                    self.assert_landing(layer,x,y)

    def test_neutral_input_clears_the_hatch_in_both_directions(self):
        trip = travel.Travel(-25,-171,-24,-171,1,0,0,True)
        up = trip.advance(.66*travel.CLIMB_TIME, 1)
        self.assertEqual((up[4],trip.visible), (1,0))
        upper = trip.advance(1., 0)
        self.assertEqual((upper[4],upper[-1],trip.visible), (0,False,0))
        self.assertEqual(upper, trip.advance(1., 0))
        down = trip.advance(.17*travel.CLIMB_TIME, -1)
        self.assertEqual((down[4],trip.visible), (1,1))
        lower = trip.advance(1., 0)
        self.assertEqual((lower[4],lower[-1],trip.visible), (0,False,1))
        self.assertEqual(lower, trip.advance(1., 0))
        self.assertTrue(trip.advance(travel.CLIMB_TIME, 1)[-1])

    def test_frame_rate_independent_stops_and_hidden_crossing(self):
        for fps in (24, 30, 60, 120, 144):
            with self.subTest(fps=fps):
                trip = travel.Travel(-25,-171,-24,-171,1,0,0,True)
                trip.advance(1., 0)
                for drive in (1, -1):
                    for _ in range(fps):
                        trip.advance(1/fps, drive)
                self.assertTrue(trip.advance(1., 0)[-1])
                trip = travel.Travel(-25,-171,-24,-171,1,0,0,True)
                previous = trip.start
                for _ in range(math.ceil(fps*travel.CLIMB_TIME)):
                    _,_,depth,_,fade,done = trip.advance(1/fps, 1)
                    self.assertLessEqual(depth, previous)
                    previous = depth
                    if fade < 1.:
                        eye = 1.58+(trip.visible-depth)*floor.DEPTH
                        self.assertTrue(.35 < eye < floor.HEIGHT)
                self.assertTrue(done)

    def test_manual_cancel_early_in_hatch_or_late_overrides_forward(self):
        for layer in LOWER:
            for a,b in floor.ladders(layer):
                for fraction in (.2,.66,.9):
                    with self.subTest(layer=layer, ladder=(a,b), cancel=fraction):
                        x,y = a-1.2,b+.1
                        trip = travel.Travel(x,y,a,b,layer,0,-8,True)
                        trip.advance(fraction*travel.CLIMB_TIME, 1)
                        self.assertEqual(trip.visible, layer if fraction < .5 else layer-1)
                        trip.cancel = True
                        self.assertFalse(trip.advance(.03, 0)[-1])
                        self.assertTrue(trip.cancel)
                        self.assertLess(trip.progress, fraction)
                        self.assertEqual(trip.advance(1, 1), (x,y,layer,-8,0,True))
                        self.assertEqual(trip.visible, layer)
                        self.assert_landing(layer,x,y)


if __name__ == "__main__":
    unittest.main()

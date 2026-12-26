import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import threshold as floor
import threshold_atlas as atlas


class ThresholdTest(unittest.TestCase):
    def test_safe_return_from_every_intact_tile(self):
        routes = floor.route_home()
        self.assertEqual(set(routes),{c for c in floor.CELLS if not floor.cuts(c)})
        self.assertEqual(floor.center(floor.ORIGIN),floor.START)
        for start in routes:
            cell = start
            visited = set()
            while cell != floor.LANDING:
                self.assertNotIn(cell,visited)
                visited.add(cell)
                self.assertIn(routes[cell],floor.layout()[cell])
                cell = routes[cell]
        for a,b in zip(floor.HOME,floor.HOME[1:]):
            self.assertEqual(routes[a],b)

    def test_shafts_open_to_floor_without_hidden_collision(self):
        boxes = list(floor.scenery())
        for node in floor.SHAFTS:
            a,b = floor.center(node)
            self.assertEqual(floor.fall_target(a,b),(a,b))
            self.assertIsNone(floor.fall_target(a-2.2,b))
            def surfaces(px,py):
                return [z+h/2 for x,y,z,w,d,h,_ in boxes
                        if abs(x-px)<w/2 and abs(y-py)<d/2 and z<1]
            self.assertAlmostEqual(max(surfaces(a,b)),-floor.DEPTH)
            self.assertAlmostEqual(max(surfaces(a-2.2,b)),0.)
            self.assertIn("opening",floor.heading(a,b,0))

    def test_pit_clearance_and_crossing(self):
        self.assertEqual(len(floor.OPENINGS),13)
        self.assertLess(floor.BRIDGE_WIDTH,.7)
        for x in range(28,39):
            self.assertIsNone(floor.fall_target(x,floor.BRIDGE_Y))
            for side in (-1,1):
                self.assertTrue(floor.fall_target(x,floor.BRIDGE_Y+side*.32))
        boxes = [(x,y,w,d) for x,y,z,w,d,h,_ in floor.scenery()
                 if z+h/2 > -4 and z-h/2 < 0]
        for w,e,s,n in floor.PITS+floor.SMALL:
            for px in (w+.01,(e+w)/2,e-.01):
                for py in (s+.01,(s+n)/2,n-.01):
                    a,b = floor.fall_target(px,py)
                    for x,y,width,depth in boxes:
                        self.assertFalse(abs(x-a)<width/2+.35 and abs(y-b)<depth/2+.35,
                                         f"Collision at {a},{b} with {x},{y}")
        slabs = (floor.slab(c,-.095,.19,"carpet") for c in floor.CELLS)
        area = sum(w*d for parts in slabs for _,_,_,w,d,_,_ in parts)
        voids = sum((e-w)*(n-s) for w,e,s,n in floor.OPENINGS)
        self.assertAlmostEqual(area+voids,len(floor.CELLS)*36)

    def test_breakaway_is_local_to_each_grid(self):
        for layer,offset in enumerate(floor.OFFSETS):
            for bounds in floor.SMALL:
                w,e,s,n = bounds
                self.assertEqual(floor.weak_floor(offset+(w+e)/2,(s+n)/2,layer),
                                 bounds==floor.BREAKAWAY)
            self.assertFalse(floor.weak_floor(offset+21,-135.56,layer))
            w,e,s,n = floor.BREAKAWAY
            before = list(floor.panel_parts(layer,0))
            self.assertEqual(len(before),2)
            self.assertTrue(all(abs(z+h/2+layer*floor.DEPTH)<1e-6
                                for _,x,y,z,a,b,h,pitch in before))
            for frame in range(1,83):
                now = list(floor.panel_parts(layer,frame/100))
                for old,(tag,x,y,z,a,b,h,pitch) in zip(before,now):
                    self.assertLessEqual(z,old[3])
                    self.assertGreaterEqual(abs(pitch),abs(old[-1]))
                    self.assertLess(abs(x-offset-21),.94)
                before = now
            self.assertTrue(all(leaf[3]<-layer*floor.DEPTH-3 for leaf in before))
        self.assertFalse(floor.weak_floor(21,-136.8,3))

    def test_shaft_occlusion_and_exposure(self):
        shells = list(floor.darkness())
        self.assertEqual(len(shells),5*len(floor.OPENINGS))
        self.assertGreater(floor.FADE_DEPTH,3)
        for i,(w,e,s,n) in enumerate(floor.OPENINGS):
            cap,*walls = shells[i*5:i*5+5]
            x,y,z,width,depth,h = cap
            self.assertGreaterEqual(width,e-w)
            self.assertGreaterEqual(depth,n-s)
            self.assertLess(z+h/2,-floor.FADE_DEPTH)
            self.assertGreater(z-h/2,-floor.DEPTH)
            for _,_,a,_,_,b in walls:
                self.assertLessEqual(a-b/2,z)
                self.assertAlmostEqual(a+b/2,0,delta=.01)
            for layer,offset in enumerate(floor.OFFSETS):
                self.assertEqual(floor.pit_exposure(x+offset,y,layer),1)
            self.assertEqual(floor.pit_exposure(x,y,3),0)
        self.assertEqual(floor.pit_exposure(*floor.START,0),0)
        self.assertEqual(floor.pit_exposure(11,-123,0),.5)
        self.assertEqual(floor.pit_exposure(24,-72,0),0)

    def test_office_atlas(self):
        self.assertEqual(atlas.OUT.read_text(encoding="utf8"),atlas.render())

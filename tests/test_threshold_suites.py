"""Physical clearance of the three lower landing suites, independent of PIE."""
from itertools import combinations
import math
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scripts"), str(HERE)]

import threshold as floor
import threshold_stack as stack
import threshold_suites as suites
from test_office_sites import blockers


VIEWS = {1: ((41.9,-145.8,-137), (-15,-181,-132)),
         2: ((-7,-167.6,179), (42,-185,171)),
         3: ((44,-183.6,178), (-8,-123,-160))}


def overlaps(a, b):
    return all(abs(a[i]-b[i]) < (a[i+3]+b[i+3])/2-1e-6 for i in range(3))


def reachable(layer, geometry):
    # Flood the carpet on a half-metre grid with the same 5 cm spare
    # clearance as the office walk. Include projecting caps and furniture.
    free = {(x,y) for x in range(-112,113) for y in range(-454,-169)}

    def block(west, south, east, north):
        for i in range(math.ceil(2*(west-.4)), math.floor(2*(east+.4))+1):
            for j in range(math.ceil(2*(south-.4)), math.floor(2*(north+.4))+1):
                free.discard((i,j))

    base = -layer*floor.DEPTH
    for x,y,z,w,d,h,_ in geometry:
        if z+h/2 > base+.02 and z-h/2 < base+2.:
            block(x-w/2, y-d/2, x+w/2, y+d/2)
    for _, *bounds in blockers(layer):
        block(*bounds)
    if layer < len(floor.OFFSETS):
        for west,east,south,north in floor.OPENINGS:
            block(west+floor.OFFSETS[layer], south, east+floor.OFFSETS[layer], north)

    pending = [(0,-454)]
    free.remove(pending[0])
    for x,y in pending:
        for point in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if point in free:
                free.remove(point)
                pending.append(point)
    return {(x/2,y/2) for x,y in pending}


class SuiteTests(unittest.TestCase):
    def test_lower_landings_only_and_world_height(self):
        self.assertEqual(list(suites.pieces(0)), [])
        for bad in (-1, 4, True, 1.25):
            with self.assertRaises(ValueError):
                list(suites.pieces(bad))
        for layer in VIEWS:
            parts = list(suites.pieces(layer))
            self.assertEqual(parts, list(suites.pieces(layer)))
            self.assertTrue(0 < len(parts) < 160)
            keys = {p[-1] for p in parts}
            self.assertTrue({"wallpaper","paper_pale","skirting","trim_zero"} <= keys)
            self.assertEqual(keys - {"wallpaper","paper_pale","skirting","trim_zero"},
                             {1: {"office_glass"}, 2: {"acoustic"}, 3: set()}[layer])
            for x,y,z,w,d,h,key in parts:
                self.assertGreater(min(w,d,h), .01)
                self.assertGreater(abs(x)-w/2, 6)  # central aisle
                self.assertLess(abs(x)+w/2, 51)  # switchbacks
                self.assertTrue(-224 < y-d/2 < y+d/2 < floor.EDGE)
                bottom = z-h/2+layer*floor.DEPTH
                self.assertGreaterEqual(bottom, -1e-6)
                self.assertLessEqual(bottom+h, floor.HEIGHT+1e-6)
                if bottom > 2:
                    self.assertGreater(bottom, 2.2)

    def test_caps_frames_and_ceiling_fit_without_intersections(self):
        for layer in VIEWS:
            parts = list(suites.pieces(layer))
            for a,b in combinations(parts, 2):
                self.assertFalse(overlaps(a,b), (layer,a,b))
            for existing in stack.landing(layer):
                for part in parts:
                    self.assertFalse(overlaps(existing,part), (layer,existing,part))

    def test_keep_drops_hatches_and_interactions_clear(self):
        for layer in VIEWS:
            parts = list(suites.pieces(layer))
            # Both the incoming ceiling openings and the outgoing pit rooms.
            for offset in floor.OFFSETS[layer-1:layer+1]:
                for west,east,south,north in floor.OPENINGS:
                    for x,y,_,w,d,_,_ in parts:
                        self.assertGreater(max(west+offset-x-w/2, x-w/2-east-offset,
                                               south-y-d/2, y-d/2-north), 2.)
            targets = [(x,y) for _,_,x,y in stack.fixtures(layer) if y > -228]
            targets.extend(floor.ladders(layer))
            targets.extend(floor.ladders(layer+1))
            for a,b in targets:
                for x,y,_,w,d,_,_ in parts:
                    self.assertGreater(max(abs(x-a)-w/2, abs(y-b)-d/2), 2., (layer,a,b))

    def test_walk_from_annex_to_suites_and_existing_routes(self):
        for layer, views in VIEWS.items():
            parts = list(suites.pieces(layer))
            landing = list(stack.landing(layer))
            reached = reachable(layer, landing + parts)
            # A new enclosure can strand walkable carpet without blocking
            # a named destination. Only the new walls' footprints may vanish.
            for a,b in reachable(layer, landing) - reached:
                self.assertTrue(any(abs(x-a) <= w/2+.400001 and abs(y-b) <= d/2+.400001
                                    and z-h/2+layer*floor.DEPTH < 2.
                                    for x,y,z,w,d,h,_ in parts), (layer,a,b))
            targets = [(54,stack.RAMPS[layer-1]+6)]
            if layer < len(stack.RAMPS):
                targets.append((54, stack.RAMPS[layer]))
            for x,y,yaw in views:
                for step in range(5):
                    targets.append((x+step*.5*math.cos(math.radians(yaw)),
                                    y+step*.5*math.sin(math.radians(yaw))))
            for x,y in (*floor.ladders(layer), *floor.ladders(layer+1)):
                targets.extend(((x-1.5,y),(x+1.5,y)))
            for kind,_,x,y in stack.fixtures(layer):
                if y > -228:
                    targets.append((x+1,y) if kind == "gate" else (x,y-1))
            for x,y in targets:
                self.assertTrue((round(x*2)/2,round(y*2)/2) in reached, (layer,x,y))


if __name__ == "__main__":
    unittest.main()

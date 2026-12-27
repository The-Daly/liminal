import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import radiator_sites as sites
import threshold as floor
import threshold_returns as returns
from threshold_furniture import offices


def _bounds(x, y, w, d, yaw):
    if yaw % 180:
        w, d = d, w
    return x-w/2, x+w/2, y-d/2, y+d/2


def _separate(a, b, gap):
    return (a[1]+gap <= b[0] or b[1]+gap <= a[0] or
            a[3]+gap <= b[2] or b[3]+gap <= a[2])


class RadiatorSitesTest(unittest.TestCase):
    def test_sparse_upper_only(self):
        entries = tuple(sites.radiators())
        self.assertEqual(len(entries), 3)
        self.assertFalse(any(list(sites.radiators(i)) for i in (1,2,3)))
        self.assertLess(math.dist(entries[0][1:3], floor.START), 6)
        for i, (name,x,y,yaw) in enumerate(entries):
            self.assertEqual(name, "OfficeRadiator")
            for _,a,b,_ in entries[:i]:
                self.assertGreater(math.hypot(x-a, y-b), 35)
            for _,a,b,_ in offices(0):
                self.assertGreater(math.hypot(x-a, y-b), 3)

    def test_wall_backing_and_pawn_offset(self):
        walls = [(x,y,w,d) for x,y,z,w,d,h,key in (*floor.walls(), *returns._approach())
                 if key in ("wallpaper","paper_pale") and z+h/2 >= 2.777 and z-h/2 < .198]
        contacts = tuple(sites.footprints(1.58))
        self.assertEqual(len(contacts), len(sites.SITES))
        for (x,y,yaw), (px,py,z,w,d,angle) in zip(sites.SITES, contacts):
            a = math.radians(yaw)
            self.assertEqual((z,angle), (1.58,yaw))
            self.assertAlmostEqual(px, x+d*.5*math.sin(a))
            self.assertAlmostEqual(py, y-d*.5*math.cos(a))
            self.assertGreaterEqual(d, .202)
            self.assertGreaterEqual(w, 1.094)
            # Check the cable and both risers, not just the centre of the bank.
            for dx in (-.72, 0, .55):
                for dy, inside in ((.002,True),(-.002,False)):
                    tx = x+dx*math.cos(a)-dy*math.sin(a)
                    ty = y+dx*math.sin(a)+dy*math.cos(a)
                    self.assertEqual(any(abs(tx-u) < sw/2 and abs(ty-v) < sd/2
                                         for u,v,sw,sd in walls), inside, (tx,ty))

    def test_clear_routes_and_pits(self):
        for x,y,_,w,d,yaw in sites.footprints(1.58):
            contact = _bounds(x,y,w,d,yaw)
            for opening in floor.OPENINGS:
                self.assertTrue(_separate(contact, opening, 1.5))
            for cell, edges in floor.layout().items():
                a,b = floor.center(cell)
                for other in edges:
                    c,e = floor.center(other)
                    walk = min(a,c),max(a,c),min(b,e),max(b,e)
                    self.assertTrue(_separate(contact, walk, .75), (cell,other))

    def test_spawn_cable_and_bank_clear_low_return_and_bulkhead(self):
        x,y,yaw = sites.SITES[0]
        self.assertEqual((x,yaw),(-2.52,90))
        envelope = x+.001,x+.218,y-.72,y+.55
        for u,v,z,w,d,h,_ in returns._approach():
            if z+h/2 >= .198 and u+w/2 > x+.001:
                self.assertTrue(_separate(envelope, _bounds(u,v,w,d,0), .05))

    def test_reference_sightlines(self):
        walls = [(x,y,w,d) for x,y,z,w,d,h,k in (*floor.walls(), *returns._approach())
                 if k in ("wallpaper","paper_pale","skirting") and z-h/2 < 1.58 and z+h/2 > .5]
        cameras = ((.35,-117.52), (-19.75,-173.86), (35.16,-169.44))
        for (cx,cy),(x,y,yaw) in zip(cameras, sites.SITES):
            self.assertIsNone(floor.fall_target(cx,cy))
            a = math.radians(yaw)
            for j in range(51):
                t = j/50
                tx = cx+(x+.13*math.sin(a)-cx)*t
                ty = cy+(y-.13*math.cos(a)-cy)*t
                self.assertFalse(any(abs(tx-u)<w/2+.04 and abs(ty-v)<d/2+.04
                                     for u,v,w,d in walls), (tx,ty))


if __name__ == "__main__":
    unittest.main()

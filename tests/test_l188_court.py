"""Check the same structural boxes used by the saved map."""
import math
import unittest
from scripts.levels.l188 import court


class CourtTest(unittest.TestCase):
    def test_envelope(self):
        pieces = court.layout()
        self.assertEqual(pieces, court.layout())
        self.assertIn(('hotel_ceiling',1500,0,1810,3000,2400,20,True,0,0), pieces)
        lights = {((y+1200)//600, z) for m,x,y,z,*_ in pieces if m=='hotel_lit'}
        self.assertEqual(lights, {(0,1617),(3,897),(2,537)})
        self.assertEqual({z for m,x,y,z,*_ in pieces if m=='hotel_curtain'},
                         {177+360*i for i in range(5)})

    def test_connections(self):
        self.assertEqual(court.ROUTE[0], (-2280,0,360))
        self.assertEqual(court.ROUTE.count((140,40,360)),2)
        self.assertIn((1610,0,0),court.LOOP)
        for sign in (-1,1):
            self.assertIn((140,1060*sign,360),court.LOOP)
            self.assertIn((1150,1060*sign,0),court.LOOP)

    def test_stairs(self):
        for y in (-1060,1060):
            flight = sorted((x,z+h/2) for m,x,v,z,w,d,h,solid,_,_ in court.layout()
                            if solid and v==y and w==30)
            self.assertEqual(flight,[(315+i*30,360-i*15) for i in range(24)])

    def test_clearance(self):
        boxes = []
        for _,x,y,z,w,d,h,solid,a,pitch in court.layout():
            if solid:
                self.assertEqual(pitch,0)
                if a%180:
                    w,d = d,w
                boxes.append((x,y,w/2,d/2,z-h/2,z+h/2))
        self.assertEqual(court.ROUTE[0],court.ROUTE[-1])
        previous = 360
        for start,end in zip(court.ROUTE,court.ROUTE[1:]):
            n = math.ceil(math.dist(start,end)/10)
            for i in range(n+1):
                x,y = [a+(b-a)*i/n for a,b in zip(start[:2],end)]
                # Require ground under the centre as well as clearance
                # around a 42 cm radius capsule. Check every 10 cm.
                support = [hi for cx,cy,w,d,lo,hi in boxes
                           if abs(x-cx)<=w and abs(y-cy)<=d and hi<=previous+20]
                self.assertTrue(support,(x,y))
                hits = [(lo,hi) for cx,cy,w,d,lo,hi in boxes
                        if abs(x-cx)<=w+42 and abs(y-cy)<=d+42]
                floor = max(hi for lo,hi in hits if hi<=previous+20)
                self.assertLessEqual(abs(floor-previous),16)
                self.assertFalse(any(hi>floor and lo<floor+200 for lo,hi in hits),(x,y))
                previous = floor
            self.assertLessEqual(abs(previous-end[2]),1)

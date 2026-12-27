"""Check the joined HQ, not just the per-room geometry."""
from collections import deque
from math import floor, ceil
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import expedition_scene as scene
from field_exit import shelter
from interaction_sight import nearest
import meg_plan as plan


def reachable():
    """Flood the arrival ring at 10 cm resolution with the 35 cm PIE pawn."""
    blocked = set()
    for x, y, z, w, d, height, key in plan.shell():
        if abs(z-scene.EYE) > height/2+.35:
            continue
        for i in range(ceil(10*(x-w/2-.35)), floor(10*(x+w/2+.35))+1):
            for j in range(ceil(10*(y-d/2-.35)), floor(10*(y+d/2+.35))+1):
                dx = max(0., abs(i/10-x)-w/2)
                dy = max(0., abs(j/10-y)-d/2)
                if dx*dx+dy*dy <= .35**2:
                    blocked.add((i,j))
    queue = deque([(0,0)])
    visited = set()
    while queue:
        i,j = queue.popleft()
        if (i,j) in visited or (i,j) in blocked:
            continue
        if not (-150 < i < 195 and -130 < j < 120):
            raise AssertionError(f"open outside wall at {i/10}, {j/10}")
        visited.add((i,j))
        queue.extend(((i-1,j),(i+1,j),(i,j-1),(i,j+1)))
    return visited


class Headquarters(unittest.TestCase):
    def test_spawn_to_each_wing_with_no_escape_through_shell(self):
        visited = reachable()
        stops = [(-6.9,-.3),(-2.3,-4.3),(-4.2,-6.),(0,-9.),(8.,-7.),
                 (15.5,-11.5),(10.8,-3.1),(12.,1.),(1.2,-.9),(-13.6,3.)]
        stops.extend((x-1.1,7.2) for x in plan.BEDROOMS)
        self.assertEqual([(x,y) for x,y in stops if (round(x*10),round(y*10)) not in visited], [])
        self.assertNotIn((155,-91),visited)

    def test_private_and_safe_are_different(self):
        for cx, label in zip(plan.BEDROOMS,"ABCDEF"):
            x,y = plan.X+cx,8.
            private = plan.private(x,y)
            self.assertEqual(private, label=="C")
            self.assertTrue(shelter(x,y,active=False,layer=0,private_room=private))
            self.assertFalse(shelter(x,y,active=True,layer=0,private_room=private))

    def test_talk_before_face_hits_collision_shell(self):
        p = next(p for p in scene.stations() if p.action=="talk")
        actor, dist = nearest((p.x-1,p.y,scene.EYE),(1,0,0),[p],scene.cabinet)
        self.assertIs(actor,p)
        self.assertLessEqual(dist,1.-.245)
        self.assertIsNone(nearest((p.x-1,p.y,2.),(1,0,0),[p],scene.cabinet)[0])

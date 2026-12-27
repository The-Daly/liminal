"""Upper office routes and the exact instance delta for an existing station map."""
from collections import Counter, deque
from itertools import pairwise
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import threshold as floor
import threshold_returns


# Walk both sides without retracing the central tape route or crossing a pit.
WEST = ((0,0), (-1,0), (-1,1), (-2,1), (-2,2), (-3,2), (-3,3), (-3,4),
        (-2,4), (-1,4), (-1,5), (-1,6), (-1,7), (0,7), (0,6))
EAST = ((0,0), (1,0), (2,0), (3,0), (4,0), (4,1), (4,2), (3,2),
        (3,3), (2,3), (2,4), (2,5), (2,6), (1,6), (0,6))


class StationLoopsTests(unittest.TestCase):
    def test_only_selected_full_bays_and_their_trim_are_removed(self):
        with patch.object(floor, "_STATION_LINKS", ()):
            original = list(floor.walls())
        self.assertEqual(len(original), 3126)  # Includes both station side entrances.
        removed = list(floor.removed_walls())
        self.assertEqual(Counter(box[-1] for box in removed),
                         {"wallpaper": 8, "skirting": 8, "trim_zero": 16})
        self.assertEqual(len(set(removed)), len(removed))
        # A map patch must have a unique match. All other descriptors must
        # remain in the same order, including randomly rolled returns.
        counts = Counter(original)
        for box in removed:
            self.assertEqual(counts[box], 1, box)
        retired = set(removed)
        self.assertEqual(list(floor.walls()), [b for b in original if b not in retired])

    def test_links_match_the_retired_instances_in_both_directions(self):
        old, new = floor._original_layout(), floor.layout()
        self.assertEqual(old.keys(), new.keys())
        bays = set()
        for p, neighbors in new.items():
            self.assertLessEqual(old[p], neighbors)
            for q in neighbors - old[p]:
                self.assertIn(p, new[q])
                self.assertIsNone(floor.room(p))
                self.assertIsNone(floor.room(q))
                x,y = floor.center(p)
                u,v = floor.center(q)
                self.assertEqual(abs(x-u)+abs(y-v), floor.STEP)
                bays.add(((x+u)/2, (y+v)/2, abs(y-v)+.16, abs(x-u)+.16))
        self.assertEqual(len(bays), 8)
        self.assertCountEqual(floor.removed_bays(), bays)
        self.assertTrue(all(y < floor.EDGE for _,y,_,_ in bays))

    def test_two_independent_walks_to_spawn(self):
        graph = floor.layout()
        self.assertEqual(set(WEST) & set(EAST), {floor.LANDING, floor.ORIGIN})
        pieces = [*floor.walls(), *threshold_returns.pieces(0)]
        for route in (WEST, EAST):
            self.assertEqual((route[0], route[-1]), (floor.LANDING, floor.ORIGIN))
            self.assertFalse(set(route[1:-1]) & set(floor.HOME))
            for p,q in pairwise(route):
                self.assertIn(q, graph[p], (p,q))
                self.assertFalse(floor.cuts(q))
                x,y = floor.center(p)
                u,v = floor.center(q)
                for a,b,z,w,d,h,key in pieces:
                    if z-h/2 >= 2 or z+h/2 <= 0:
                        continue
                    if (abs(a-(x+u)/2) <= (w+abs(x-u))/2+.4 and
                            abs(b-(y+v)/2) <= (d+abs(y-v))/2+.4):
                        self.fail(f"{p} to {q} blocked by {key} at {(a,b,z)}")

    def test_old_return_tree_and_dogleg_are_intact(self):
        graph = floor._original_layout()
        parent = {floor.LANDING: None}
        queue = deque(parent)
        while queue:
            p = queue.popleft()
            for q in sorted(graph[p]):
                if q not in parent and not floor.cuts(q):
                    parent[q] = p
                    queue.append(q)
        self.assertEqual(floor.route_home(), parent)
        for p,q in pairwise(floor.HOME):
            self.assertEqual(parent[p], q)
        self.assertTrue(floor.layout()[0,3].isdisjoint({(0,2), (0,4)}))


if __name__ == "__main__":
    unittest.main()

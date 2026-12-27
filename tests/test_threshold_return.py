import sys
import unittest
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import threshold
import threshold_maze as maze
from threshold_return import waypoint


class ThresholdReturnTests(unittest.TestCase):
    def test_every_upper_bay_follows_open_edges_to_entry(self):
        graph, _, _ = maze._plan(0, Random(maze._SEEDS[0]))
        centers = {maze.center(cell): cell for cell in graph}
        routes = {}
        for cell, neighbors in graph.items():
            if cell != maze.ENTRY:
                parent = centers[waypoint(*maze.center(cell))]
                self.assertIn(parent, neighbors)
                routes[cell] = parent
        reached = {maze.ENTRY}
        for cell in routes:
            path = set()
            while cell not in reached:
                self.assertNotIn(cell, path)
                path.add(cell)
                cell = routes[cell]
            reached.update(path)
        self.assertEqual(reached, set(graph))

    def test_court_aligns_on_either_side_of_gap_before_crossing(self):
        for y in (-231, -244):
            self.assertEqual(waypoint(3, y), (3, -237))
        self.assertEqual(threshold.heading(3,-231,0), "Left")
        self.assertEqual(threshold.heading(3,-244,0), "Right")
        for x in (3, 1.25, .8):
            self.assertEqual(waypoint(x,-237), (0,-237))
            self.assertEqual(threshold.heading(x,-237,180), "Ahead")
            self.assertEqual(threshold.heading(x,-237,0), "Turn around")

    def test_exit_and_first_small_office(self):
        self.assertEqual(waypoint(-5,-237), (0,-237))
        for y in (-237, -232, -228.01, -228):
            self.assertEqual(threshold.heading(0,y,90), "Ahead")
        self.assertIsNone(waypoint(0,-227.99))
        self.assertIn((1,23),threshold.layout()[0,23])
        self.assertEqual(threshold.route_home()[0,23], (1,23))
        self.assertEqual(threshold.heading(0,-225,90), "Left")

    def test_other_areas_keep_their_own_guidance(self):
        self.assertEqual(threshold.heading(61,-123,0), "Back through the west passage")
        self.assertEqual(threshold.heading(*threshold.START,90), "Ahead")
        self.assertEqual(threshold.heading(18,-117,0), "Skirt the floor opening")
        self.assertEqual(threshold.heading(0,-80,90), "Follow the warm light to the station")
        self.assertIsNone(waypoint(maze.WEST-1,-237))
        self.assertIsNone(waypoint(0,maze.SOUTH-1))


if __name__ == "__main__":
    unittest.main()

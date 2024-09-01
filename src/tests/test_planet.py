#!/usr/bin/env python3

import unittest
from planet import Direction, Planet


class ExampleTestPlanet(unittest.TestCase):
    def setUp(self):
        """
        Instantiates the planet data structure and fills it with paths

        +--+
        |  |
        +-0,3------+
           |       |
          0,2-----2,2 (target)
           |      /
        +-0,1    /
        |  |    /
        +-0,0-1,0
           |
        (start)

        """
        # Initialize your data structure here
        self.planet = Planet()
        self.planet.add_path(((0, 0), Direction.NORTH), ((0, 1), Direction.SOUTH), 1)
        self.planet.add_path(((0, 1), Direction.WEST), ((0, 0), Direction.WEST), 1)

    @unittest.skip('Example test, should not count in final test results')
    def test_target_not_reachable_with_loop(self):
        """
        This test should check that the shortest-path algorithm does not get stuck in a loop between two points while
        searching for a target not reachable nearby

        Result: Target is not reachable
        """
        self.assertIsNone(self.planet.shortest_path((0, 0), (1, 2)))


class TestRoboLabPlanet(unittest.TestCase):
    def setUp(self):
        """
        Instantiates the planet data structure and fills it with paths

        MODEL YOUR TEST PLANET HERE (if you'd like):

        """
        # Initialize your data structure here
        self.planet = Planet()
        # self.planet.add_path(...)
        self.planet.add_path(((5, 0), Direction.NORTH), ((5, 1), Direction.SOUTH), 2)
        self.planet.add_path(((5, 1), Direction.NORTH), ((5, 2), Direction.SOUTH), 2)
        self.planet.add_path(((5, 2), Direction.WEST), ((5, 3), Direction.SOUTH), 7)
        self.planet.add_path(((5, 2), Direction.EAST), ((6, 3), Direction.SOUTH), 4)
        self.planet.add_path(((6, 3), Direction.WEST), ((5, 3), Direction.WEST), 2)

    def test_integrity(self):
        """
        This test should check that the dictionary returned by "planet.get_paths()" matches the expected structure
        """
        paths = self.planet.get_paths()
        expected_paths = {
            (5, 0): {Direction.NORTH: ((5, 1), Direction.SOUTH, 2)},
            (5, 1): {Direction.SOUTH: ((5, 0), Direction.NORTH, 2),
                    Direction.NORTH: ((5, 2), Direction.SOUTH, 2)},
            (5, 2): {Direction.SOUTH: ((5, 1), Direction.NORTH, 2),
                    Direction.WEST: ((5, 3), Direction.SOUTH, 7),
                    Direction.EAST: ((6, 3), Direction.SOUTH, 4)},
            (5, 3): {Direction.SOUTH: ((5, 2), Direction.WEST, 7),
                    Direction.WEST: ((6, 3), Direction.WEST, 2)},
            (6, 3): {Direction.WEST: ((5, 3), Direction.EAST, 2),
                    Direction.SOUTH: ((5, 2), Direction.EAST, 4)}}
        print("Actual Paths:", paths)
        print("Expected Paths:", expected_paths)

        self.assertEqual(self.planet.get_paths(), expected_paths)
        #self.fail('implement me!')

    def test_empty_planet(self):
        """
        This test should check that an empty planet really is empty
        """
        empty_planet = Planet()
        self.assertEqual(empty_planet.get_paths(), {})
        #self.fail('implement me!')

    def test_target(self):
        """
        This test should check that the shortest-path algorithm implemented works.

        Requirement: Minimum distance is three nodes (two paths in list returned)
        """
        expected_path = [((5, 0), Direction.NORTH),((5, 1), Direction.NORTH),((5, 2), Direction.EAST)]
        self.assertEqual(self.planet.shortest_path((5, 0), (6, 3)), expected_path)
        #self.fail('implement me!')

    def test_target_not_reachable(self):
        """
        This test should check that a target outside the map or at an unexplored node is not reachable
        """
        self.assertIsNone(self.planet.shortest_path((5, 0), (10, 10)))
        #self.fail('implement me!')

    def test_same_length(self):
        """
        This test should check that the shortest-path algorithm implemented returns a shortest path even if there
        are multiple shortest paths with the same length.

        Requirement: Minimum of two paths with same cost exists, only one is returned by the logic implemented
        """
        self.planet.add_path(((5, 2), Direction.NORTH), ((5, 4), Direction.SOUTH), 4)
        path1 = self.planet.shortest_path((5, 0), (5, 3))
        path2 = self.planet.shortest_path((5, 0), (6, 3))

        self.assertIn(path1, [[((5, 0), Direction.NORTH), ((5, 1), Direction.NORTH), ((5, 2), Direction.WEST)],
                                [((5, 0), Direction.NORTH), ((5, 1), Direction.NORTH), ((5, 2), Direction.EAST)],
                            [((5, 0), Direction.NORTH), ((5, 1), Direction.NORTH), ((5, 2), Direction.EAST), ((6, 3), Direction.WEST)]])
        self.assertIn(path2, [[((5, 0), Direction.NORTH), ((5, 1), Direction.NORTH), ((5, 2), Direction.WEST)],
                                [((5, 0), Direction.NORTH), ((5, 1), Direction.NORTH), ((5, 2), Direction.EAST)]])
        #self.fail('implement me!')

    def test_target_with_loop(self):
        """
        This test should check that the shortest-path algorithm does not get stuck in a loop between two points while
        searching for a target nearby

        Result: Target is reachable
        """
        self.planet.add_path(((6, 3), Direction.NORTH), ((5, 4), Direction.SOUTH), 5)
        self.assertIsNotNone(self.planet.shortest_path((5, 0), (5, 4)))
        #self.fail('implement me!')

    def test_target_not_reachable_with_loop(self):
        """
        This test should check that the shortest-path algorithm does not get stuck in a loop between two points while
        searching for a target not reachable nearby

        Result: Target is not reachable
        """
        self.planet.add_path(((5, 4), Direction.SOUTH), ((5, 2), Direction.NORTH), -1)
        self.assertIsNone(self.planet.shortest_path((5, 0), (5, 4)))

        #self.fail('implement me!')


if __name__ == "__main__":
    unittest.main()

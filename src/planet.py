#!/usr/bin/env python3

# Attention: Do not import the ev3dev.ev3 module in this file
from enum import IntEnum, unique
from typing import Optional, List, Tuple, Dict


@unique
class Direction(IntEnum):
    """ Directions in shortcut """
    NORTH = 0
    EAST = 90
    SOUTH = 180
    WEST = 270


Weight = int
"""
Weight of a given path (received from the server)

Value:  -1 if blocked path
        >0 for all other paths
        never 0
"""

Node = Tuple[int, int]
"""
Node represented by a tuple of two integers

First integer: x-coordinate
Second integer: y-coordinate
"""

OutgoingPaths = Dict[Direction, Tuple[Node, Direction, Weight]]
"""
Dictionary with all paths starting at a Node

Key: Direction of the path
Value: Tuple with (End-)Node, (End-)Direction and Weight of the path
"""

ShortestPath = List[Tuple[Node, Direction]]
"""
Path represented by a list of tuples, each with a Node and a Direction
"""

class Planet:
    """
    Contains the representation of the map and provides certain functions to manipulate or extend
    it according to the specifications
    """

    # DO NOT EDIT THE METHOD SIGNATURE
    def __init__(self):
        """ Initializes the data structure """
        self.paths = {}


    # DO NOT EDIT THE METHOD SIGNATURE
    def add_path(self, start: Tuple[Node, Direction], target: Tuple[Node, Direction],
                 weight: Weight):
        """
         Adds a bidirectional path defined between the start and end coordinates to the map and assigns the weight to it

        Example:
            add_path(((0, 3), Direction.NORTH), ((0, 3), Direction.WEST), 1)
        :param start: 2-Tuple
        :param target:  2-Tuple
        :param weight: Integer
        :return: void
        """

        # YOUR CODE FOLLOWS (remove pass, please!)
        self.start = start
        self.target = target
        self.weight = weight

        s_point = start
        t_point = target

        if weight == -1:
            #blockierter Pfad
            #Falls Startpunkt und Targetpunkt schon enthalten sind --> pass
            if s_point in self.paths.keys() and t_point in self.paths.keys():
                pass

            #Falls Startpunkt und Targetpunkt nicht enthalten --> fuegt Punkte mit Richtung und Gewicht hinzu
            if s_point not in self.paths.keys() and t_point not in self.paths.keys():
                new_path = {[start][target]:weight}
                self.paths.update(new_path)
           
        elif weight > 0:
            #Falls Startpunkt und Targetpunkt schon enthalten sind --> pass
            if s_point in self.paths.keys() and t_point in self.paths.keys():
                pass

            #Falls Startpunkt und Targetpunkt nicht enthalten --> fuegt Punkte mit Richtung und Gewicht hinzu
            if s_point not in self.paths.keys() and t_point not in self.paths.keys():
                new_path = {[start][target]:weight}
                self.paths.update(new_path)



    # DO NOT EDIT THE METHOD SIGNATURE
    def get_paths(self) -> Dict[Node, OutgoingPaths]:
        """
        Returns all paths

        Example:
            {
                (0, 3): {
                    Direction.NORTH: ((0, 3), Direction.WEST, 1),
                    Direction.EAST: ((1, 3), Direction.WEST, 2),
                    Direction.WEST: ((0, 3), Direction.NORTH, 1)
                },
                (1, 3): {
                    Direction.WEST: ((0, 3), Direction.EAST, 2),
                    ...
                },
                ...
            }
        :return: Dict
        """

        # YOUR CODE FOLLOWS (remove pass, please!)

        #aendern? --> [Node, OutgoingPaths]
        return self.paths                           #gibt Dictionary mit allen Pfaden zurueck
    
    #Erzeugen einer Adjazenzmatrix fuer den shortest Path --> ueberarbeiten
    def create_adjacent(self, adjacent_1: Node, adjacent_2: Node):
        discovered_paths = {adjacent_1:adjacent_2}
        adjacent_matrix = []

        while True:
            for discovered in discovered_paths:
                if adjacent_1 not in self.paths.keys() and adjacent_2 not in self.paths.keys():
                    #Knoten nicht enthalten/noch nicht entdeckt
                    pass
                elif adjacent_1 in self.paths.keys() and adjacent_2 in self.paths.keys():
                    #Knoten bereits entdeckt und in paths{} aufgenommen
                    distance = self.paths.value(adjacent_1, adjacent_2)             #Distance = Weight (Value aus dem paths-dictionary)
                    adjacent_matrix.append([distance])
                

    # DO NOT EDIT THE METHOD SIGNATURE
    def shortest_path(self, start: Node, target: Node) -> Optional[ShortestPath]:
        """
        Returns a shortest path between two nodes

        Examples:
            shortest_path((0,0), (2,2)) returns: [((0, 0), Direction.EAST), ((1, 0), Direction.NORTH)]
            shortest_path((0,0), (1,2)) returns: None
        :param start: 2-Tuple
        :param target: 2-Tuples
        :return: None, List[] or List[Tuple[Tuple[int, int], Direction]]
        """

        # YOUR CODE FOLLOWS (remove pass, please!)
        #shortest path mit Dijkstra-Algorithmus

        shortest_path = []

        if start == target:
            return shortest_path
        
        if start not in self.paths:
            return None
        if target not in self.paths:
            return None
        
        
            
#!/usr/bin/env python3

# Attention: Do not import the ev3dev.ev3 module in this file
from enum import IntEnum, unique
from typing import Optional, List, Tuple, Dict

infinity = float('inf')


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

        #Falls Startpunkt und Targetpunkt schon enthalten sind wird gepassed
        if start in self.paths and target in self.paths:
            pass

        #Falls Startpunkt nicht in self.paths
        if start[0] not in self.paths:
            self.paths[start[0]] = {}                                       #leeres Dictionary für Startpunkt
        self.paths[start[0]][start[1]] = (target[0], target[1], weight)     #tripel aus Targetpunkt, Targetdirection und Gewicht

        #Falls Targetpunkt nicht in self.paths
        if target[0] not in self.paths:
            self.paths[target[0]] = {}                                      #leeres Dictionary für Targetpunkt
        self.paths[target[0]][target[1]] = (start[0], start[1], weight)     #tripel aus Startpunkt, Startrichtung und Gewicht

        #was bei blockiertem Pfad?

           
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
        return self.paths                    #gibt Dictionary mit allen Pfaden zurück
                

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

        shortest_path = None    #Variable um shortest_path zu sichern 
        unvisited_nodes = []    #Liste mit Knoten die noch geprüft werden müssen
        distances = {}          #Dictionary für Knoten und Gewicht des Pfades zu ihnen
        distances[start] = 0

        if start not in self.paths.keys() or target not in self.paths.keys():
            pass

        for node in self.path.keys():
            distances[node] = infinity

        #Knoten zu unvisited_nodes hinzufügen
        for k in self.paths.keys():
            if self.paths[start][k][2] != -1:                                     #falls Pfad nicht blockiert              
                unvisited_nodes.append(self.paths[start][k][0])                   #Nachfolgerknoten zu unvisited hinzufügen
                distances[self.paths[start][k][0]] = self.paths[start][k][2]      #Distanz aktualisieren (zum Nachfolger)
                

        while unvisited_nodes:
            for node in unvisited_nodes:
                for k in self.paths.keys():
                    if self.paths[node][k][2] != -1:
                        new_distance = distances[node] + self.paths[node][k][2]   #Gewicht aktualisieren
        

            

            
           
            




        
            
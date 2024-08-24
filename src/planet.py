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

        s_point = start
        s_direction = start
        t_point = target
        t_direction = target

        #Bei nicht blockiertem Pfad:
        if weight != -1:
            #Falls Startpunkt und Targetpunkt schon enthalten sind wird gepassed
            if s_point in self.paths and t_point in self.paths:
                pass

            #Falls Startpunkt nicht in self.paths
            if s_point not in self.paths:
                self.paths[s_point] = {}                                       #leeres Dictionary für Startpunkt
            self.paths[s_point][s_direction] = (t_point, t_direction, weight)  #tripel aus Targetpunkt, Targetdirection und Gewicht

            #Falls Targetpunkt nicht in self.paths
            if t_point not in self.paths:
                self.paths[t_point] = {}                                      #leeres Dictionary für Targetpunkt
            self.paths[t_point][t_direction] = (s_point, s_direction, weight) #tripel aus Startpunkt, Startrichtung und Gewicht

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

        distances = {node: float('inf') for node in self.paths}     #Distanz von jedem Knoten auf unendlich setzen, außer start
        distances[start] = 0
        unvisited_nodes = list(self.path.keys())                    #noch nicht besichtigte Knoten (Anfangs alle)

        previous_nodes = {}                                         #Dictionary für den kürzesten Weg zu einem Knoten

        if start not in self.paths or target not in self.paths:
            return None

        while unvisited_nodes:
            #Knoten mit kleinster Distanz wählen
            current_node = min(unvisited_nodes, key = lambda node: distances[node])

            #aktueller Knoten = Target:
            if current_node == target:
                path = []
                while current_node in previous_nodes:
                    pre_node = previous_nodes[current_node]         #holt Vorgängerknoten und richtung des aktuellen Knotens
                    direction = previous_nodes[current_node]

                    path.append((pre_node, direction))

                    current_node = pre_node                         #current_node wird auf aktuellen Knoten gesetzt
                return path[::-1]                                   #umkehren um vom Start zum Ziel zu führen
            
            unvisited_nodes.remove(current_node)                    #entfernt Knoten aus unvisited_nodes


            #Nachbarn überprüfen
            #Dictionary mit allen Pfaden die vom aktuellen Knoten ausgehen --> item() liefert Key-Wert-Tupel
            # _ ist Richtung am Zielknoten
            for direction, (neighbor, _, weight) in self.paths[current_node].items():
                if neighbor in unvisited_nodes:
                    #Neue Distanz zum Nachbarn
                    new_distance = distances[current_node] + weight

                    if new_distance < distances[neighbor]:
                        distances[neighbor] = new_distance
                        previous_nodes[neighbor] = (current_node, direction)
        
        return None                                                 #wenn Zielknoten nicht erreicht wurde

            

            
           
            




        
            
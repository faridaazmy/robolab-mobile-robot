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
        self.com = None
        self.target = None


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

    def update_target(self, server_instructions):
        if server_instructions:
            self.target = server_instructions.pop(0)
            return self.target
        else:
            print("No more targets in the list")
 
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
        return self.paths                               # gibt Dictionary mit allen Pfaden zurück 
        #print(self.paths)                       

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

        if start == target:
            return []

        if start not in self.paths or target not in self.paths:  
            return None
        
        distances = {node: infinity for node in self.paths}      # Distanzen initialisieren
        distances[start] = 0
        previous_nodes = {node: None for node in self.paths}     # Vorgänger für jeden Knoten

        unvisited_node = list(self.paths.keys())                 # Liste für noch nicht einbezogen Knoten

        while unvisited_node:
            current_node = min(unvisited_node, key=lambda node: distances[node])     # Knoten mit der kleinsten Distanz 

            if current_node == target:                           # Falls aktueller Knoten = Ziel --> break
                break                                        
            if distances[current_node] == infinity:              # Falls distanz aktueller Knoten = unendlich --> break
                break
            unvisited_node.remove(current_node)                  # Knoten aus unvisited entfernen

            # Nachbarn des aktuellen Knotens prüfen
            for direction, (neighbor, _, weight) in self.paths[current_node].items():
                if weight == -1:  
                    continue
                
                new_distance = distances[current_node] + weight  # Distanz aktualisieren

                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    previous_nodes[neighbor] = (current_node, direction)

        if distances[target] == infinity:                        # Wenn Ziel nicht erreicht gibt es keinen Pfad
            return None                       # oder []

        path = []
        current_node = target

        while current_node != start:
            previous_node, direction = previous_nodes[current_node]
            path.append((previous_node, direction))              # Pfadliste aktualisieren
            current_node = previous_node

        path.reverse()                                           # Umkehren um Pfad von Start zu Ziel zu erhalten
        return path
        #print(path)


    #Tiefensuche/Logik in main.py
    def explore(self, interesting_nodes, current_x, current_y):

        minimum_path = None
        minimum_weight = float('inf')
        
        for node in interesting_nodes:
            path = self.shortest_path((current_x, current_y), (node[0], node[1]))
            print("Shortest Path: ", path)

            if path != None:

                weight = self.path_to_weight(path)
                print("Path Weight: ", weight)
                if weight < minimum_weight:
                    minimum_weight = weight
                    minimum_path = path

        if minimum_path == None:
            return None             #exploration completed
        
        elif minimum_path == []:
            
            for node in interesting_nodes:
                if node[0] == current_x and node[1] == current_y:
                    return node[2]              

        else:
            return minimum_path[0][1]           
 

    def path_to_weight(self, path):
        weight = 0

        for node in path:
            weight += self.paths[node[0]][node[1]][2]
        return weight   


        #return int(input("Next_direction"))
        

        
                        
                        
        
        
            

         

    
            
        


       
       
            
        
        

            

            
           
            




        
            
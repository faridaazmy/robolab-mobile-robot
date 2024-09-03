#!/usr/bin/env python3

# import ev3dev.ev3 as ev3
import logging
import os
import paho.mqtt.client as mqtt
import uuid
import signal
import time

from communication import *

from odometry import Odometry
from planet import Direction, Planet
from Movement import Movement
from communication import Communication

client = None  # DO NOT EDIT


def run():
    # DO NOT CHANGE THESE VARIABLES
    #
    # The deploy-script uses the variable "client" to stop the mqtt-client after your program stops or crashes.
    # Your script isn't able to close the client after crashing.
    global client

    client_id = '217' + str(uuid.uuid4())  # Replace YOURGROUPID with your group ID
    client = mqtt.Client(client_id=client_id,  # Unique Client-ID to recognize our program
                         clean_session=True,  # We want a clean session after disconnect or abort/crash
                         protocol=mqtt.MQTTv311  # Define MQTT protocol version
                         )
    # Setup logging directory and file
    curr_dir = os.path.abspath(os.getcwd())
    if not os.path.exists(curr_dir + '/../logs'):
        os.makedirs(curr_dir + '/../logs')
    log_file = curr_dir + '/../logs/project.log'
    logging.basicConfig(filename=log_file,  # Define log file
                        level=logging.DEBUG,  # Define default mode
                        format='%(asctime)s: %(message)s'  # Define default logging format
                        )
    logger = logging.getLogger('RoboLab')

    # THE EXECUTION OF ALL CODE SHALL BE STARTED FROM WITHIN THIS FUNCTION.
    # ADD YOUR OWN IMPLEMENTATION HEREAFTER.
    #Tiefensuche
    print("Application Started")
    odo = Odometry()
    move = Movement()
    planet = Planet()
    com = Communication(client, logger)
    move.odo = odo
    odo.move = move
    move.com = com
    com.move = move
    planet.com = com
    com.planet = planet 
    odo.com = com
    com.odo = odo 
    
    interesting_nodes = []

    # Pfad als Tupel (node, direction speichern)
    move.color_calibriation()                  #Farben kalibrieren

    #zum ersten Knoten fahren
    move.follow_line_to_1st()
    time.sleep(3)

    #ready-message und Start-Infos bekommen mit folgendem Methodenaufruf
    com.connect_to_server()   
    #com.on_message()      

    time.sleep(3)
    #start_node = von communication
    #unveiled_nodes.append(start_node)

    #path_select für Tiefensuche   
    #dfs(start_node, set())
    next_direction = None

    first_node = True

    explored_nodes = []

    while True:
        print("in Loop")
        print(interesting_nodes)
        print(planet.get_paths())
        

        """
        interesting_nodes_temp = []
        print("Planet paths: ", planet.get_paths())
        for node in interesting_nodes:
            if node[2] not in planet.get_paths().get((node[0], node[1]), []):
                interesting_nodes_temp.append(node)
                
            else: 
                print("Node removed: ", node)

        interesting_nodes = interesting_nodes_temp
        """
        print(interesting_nodes)

        if first_node == True:
            if (com.current_x, com.current_y) not in explored_nodes:
                for path in move.search_for_paths():
                    #((com.orientation + path + 180) % 360)
                    direction = (com.orientation + path) % 360    #eventuell 180 weg
                    print("Direction for interesting nodes: " ,direction)    
                       
                    interesting_nodes.append(((com.current_x, com.current_y), Direction(direction)))
                    print("Append Interesting Node", (com.current_x, com.current_y, Direction(direction)))
                    explored_nodes.append((com.current_x, com.current_y))
                    print(explored_nodes)

            node_ = ((com.current_x, com.current_y), (com.orientation +180) %360)
            interesting_nodes.remove(node_)
            print("Remove interesting Node", node_)
            first_node = False
        
                   
        else:
            if (com.current_x, com.current_y) not in explored_nodes:
                for path in move.search_for_paths():
                    #((com.orientation + path + 180) % 360)
                    direction = (com.orientation + path) % 360    #eventuell 180 weg
                    print("Direction for interesting nodes: " ,direction)    
                    if Direction(direction) not in planet.get_paths()[(com.current_x, com.current_y)]:   
                        interesting_nodes.append(((com.current_x, com.current_y), Direction(direction)))
                        print("Append Interesting Node", (com.current_x, com.current_y, Direction(direction)))
                    if (com.current_x, com.current_y) not in explored_nodes:
                        explored_nodes.append((com.current_x, com.current_y))
                    print(explored_nodes)

                    if ((com.current_x, com.current_y), None) in interesting_nodes:
                        interesting_nodes.remove(((com.current_x, com.current_y), None))
            else:
                move.drive_forward()

        if com.targetX and com.targetY:
            print("Starting exploration")
            path_to_target = planet.shortest_path((com.current_x, com.current_y), (com.targetX, com.targetY))

            if path_to_target == None:
                next_direction = planet.explore(interesting_nodes, com.current_x, com.current_y)    
                print("Next Direction:", next_direction)
                if next_direction == None:           #self
                    com.exploration_completed()  #self
                    break
            elif path_to_target == []:

                #target_reached
                com.target_reached()
                break
            else:
                next_direction = path_to_target[0][1]
        
        else:
            print("Starting exploration")
            next_direction = planet.explore(interesting_nodes, com.current_x, com.current_y)
            print("Next Direction:", next_direction)

            if next_direction == None:               #self
                com.exploration_completed()      #self
                break
        
        print("select new path")
            
        com.path_select(com.current_x, com.current_y, next_direction)
        com.wait_for_messages()
        odo.update_viewingangle(com.selected_startDirection)
        odo.set_initial_coordinates(com.current_x, com.current_y, com.selected_startDirection)
        print("Direction to drive: ", com.selected_startDirection)
        print ("turn to new angle")
        move.turn_to_angle((com.selected_startDirection - com.orientation) % 360)
        move.follow_line()           #oder follow_line()
        
        for path in com.paths:
            
            #fügt ersten knoten mit direction none hinzu
            if path[0][0] not in explored_nodes and (path[0][0], None) not in interesting_nodes:
                interesting_nodes.append((path[0][0], None))
                print("Append Interesting Node", (path[0][0], None))

            #fügt zweiten knoten mit direction none hinzu
            if path[1][0] not in explored_nodes and (path[1][0], None) not in interesting_nodes:
                interesting_nodes.append((path[1][0], None))
                print("Append Interesting Node", (path[1][0], None))

            #falls erster teil des pfades in interesting nodes... entfernen
            print(path)
            if path[0] in interesting_nodes:
                interesting_nodes.remove(path[0])
                print("Remove interesting node", path[0])
            #falls zweiter teil in interesting nodes... entfernen
            if path[1] in interesting_nodes:
                interesting_nodes.remove(path[1])
                print("Remove interesting node", path[1])

        com.paths = []
        time.sleep(3)
        """
        if move.stop_on_vertex() == True:   #oder follow line
            #odo.send_mothership_coordinates()
            time.sleep(3)
            com.current_path(com.current_x, com.current_y, com.orientation, com.current_x, com.current_y, com.orientation, "free")
        """
        if move.turn_when_obstacle() == True:
            if move.stop_on_vertex() == True:
                com.current_path(com.current_x, com.current_y, com.selected_startDirection, com.current_x, com.current_y, (com.selected_startDirection + 180) % 360, 'blocked')
                com.wait_for_messages()

        """



     
    
    MoveModule = Movement
    MoveModule.ComModulePtr = Com
    com.MoveModulePtr =MoveModule
    """

# DO NOT EDIT
def signal_handler(sig=None, frame=None, raise_interrupt=True):
    if client and client.is_connected():
        client.disconnect()
    if raise_interrupt:
        raise KeyboardInterrupt()


if __name__ == '__main__':
    signal.signal(signal.SIGINT, signal_handler)
    try:
        run()
        signal_handler(raise_interrupt=False)
    except Exception as e:
        signal_handler(raise_interrupt=False)
        raise e

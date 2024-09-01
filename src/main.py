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
    # logger.log(logging.NFO,"Application Started")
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


    while True:
        for path in move.search_for_paths():
            ((com.orientation + path + 180) % 360)
            direction = (com.orientation + path) % 360
            print("Interesting nodes empty")
            if direction == 0:
                direction = Direction.NORTH
            elif direction == 90: 
                direction = Direction.EAST
            elif direction == 180:
                direction = Direction.SOUTH
            elif direction == 270:
                direction = Direction.WEST
            print("after if case")
            
            interesting_nodes.append((com.current_x, com.current_y, direction))     
           

        for node in interesting_nodes:
            if node[2] in planet.get_paths().get((node[0], node[1]), []):
                interesting_nodes.remove(node)
        print(interesting_nodes)

        if com.targetX and com.targetY:
            print("Starting exploration")
            path_to_target = planet.shortest_path((com.current_x, com.current_y), (com.targetX, com.targetY))

            if path_to_target == None:
                next_direction = planet.explore(interesting_nodes, com.current_x, com.current_y)    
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
            if next_direction == None:               #self
                com.exploration_completed()      #self
                break
        
        print("select new path")
    
        time.sleep(5)
            
        com.path_select(com.current_x, com.current_y, next_direction)
        time.sleep(5)
        print ("turn to new angle")
        move.turn_to_angle((com.selected_startDirection - com.orientation) % 360)
        move.follow_line()           #oder follow_line()
        """
        if move.stop_on_vertex() == True:   #oder follow line
            #odo.send_mothership_coordinates()
            time.sleep(5)
            com.current_path(com.current_x, com.current_y, com.orientation, com.current_x, com.current_y, com.orientation, "free")
        """
        if move.turn_when_obstacle() == True:
            if move.stop_on_vertex() == True:
                com.current_path(com.current_x, com.current_y, com.selected_startDirection, com.current_x, com.current_y, (com.selected_startDirection + 180) % 360, 'blocked')
                time.sleep(5)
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

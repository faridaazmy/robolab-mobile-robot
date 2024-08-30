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
    print("Application Started")
    Odo = Odometry()

    Com = Communication(client, logger)
    Odo.Com = Com
    Com.Odo = Odo 

    print ("Card angle="+ str(Odo.cardinal_points(0.56747374892)))

    return
    move = Movement()
    move.Odo = Odo 
    planet = Planet()
    #Odo.calculations(200,40)

    #Tiefensuche
    
    print("Application Started")
    odo = Odometry()
    move = Movement()
    planet = Planet()
    com = Communication(client, logger)
    odo.com = com
    com.odo = odo 
    odo.calculations()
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

            interesting_nodes.append((com.current_x, com.current_y, direction))


        for node in interesting_nodes:
            if node[2] in planet.get_paths().get((node[0], node[1]), default = []):
                interesting_nodes.remove(node)
        print(interesting_nodes)

        if com.targetX and com.targetY:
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
            next_direction = planet.explore(interesting_nodes, com.current_x, com.current_y)
            if next_direction == None:               #self
                com.exploration_completed()      #self
                break

        com.path_select(com.current_x, com.current_y, next_direction)
        time.sleep(3)
        move.turn_to_angle((com.selected_startDirection - com.orientation) % 360)
        move.follow_line()
      


    
    




   

        if move.follow_line() == True:
            odo.send_mothership_coordinates()
    

        else:
            com.current_path(com.current_x, com.current_y, com.selected_startDirection, com.current_x, com.current_y, (com.selected_startDirection + 180) % 360, 'blocked')
        
        time.sleep(3)
    






    # if Richtung vorgegeben(Direction):
        # move.motor_left.run_direct(duty_cycle_sp=20)
        # move.motor_right.run_direct(duty_cycle_sp=20)
        # move.turn_to_angle(Direction)
        # move.follow_line_to_1st()
        # com.send_current_position()
        # Knoten in unveiled speichern
        # erkundeten Pfad in Planet.add_path()
    # else:
        # move.stop_on_vertex
        # move.search_for_paths()
        # unexplored_directions = [move.paths_on_vertex]
        # angle_to_explore = (min(unexplored_directions))
        # move.turn_to_angle(angle_to_explore)
        # unexplored_directions.remove(angle_to_explore)
        # move.follow_line_to_1st()
        # com.send_current_position()
        # Knoten in unveiled speichern
        # erkundeten Pfad in Planet.add_path()
    
    # if odo.current_position = target:
        # com.target_reached()
        # break



     
    """
    MoveModule = Movement
    MoveModule.ComModulePtr = Com
    com.MoveModulePtr =MoveModule
    """


def explore():
    return int(input("Next_direction"))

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

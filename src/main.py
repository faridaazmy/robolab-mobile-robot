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
    move = Movement()
    planet = Planet()
    #Odo.calculations()
    #Com = Communication(client, logger)
    #Odo.Com = Com
    #Com.Odo = Odo 

    move.color_calibriation()                  #Farben kalibrieren
    time.sleep(5)                      

    #ersten Knoten suchen
    search_1st_node = True
    while search_1st_node:
        move.follow_line()               

        if move.check_for_Vertex():
            search_1st_node = False

    #ready-message
    #Startkoordinaten von Com
    #path_select für Tiefensuche

    def dfs(node, visited):
        visited.add(node)

        paths = move.search_for_paths()

        for direction in paths:
            move.turn_to_angle(direction)
            move.follow_line()
            if move.check_for_Vertex():
                next_node = Odo.current_position()  #current position 

                if next_node not in visited:
                    # Add path to planet 
                    planet.add_path((node, direction), (next_node, (direction + 180) % 360), """weigth""")
                    dfs(next_node, visited)
                else:
                    # Falls Knoten schon besucht... zurück mit shortest_path
                    shortest_path = planet.shortest_path(next_node, node)
                    for step_node, step_direction in shortest_path:
                        move.turn_to_angle(step_direction)
                        move.follow_line()
                    return

        # wenn alle pfade erkundet sind fahren wir zum vorgänger zurück mit dem shortest_path
        previous_node = Odo.previous_position()
        if previous_node:
            shortest_path = planet.shortest_path(node, previous_node)
            for step_node, step_direction in shortest_path:
                move.turn_to_angle(step_direction)
                move.follow_line()

    start_node = Odo.set_initial_coordinates() 
    dfs(start_node, set())


    #Tiefensuche starten
    

    #Com.connect_to_server()                 #ready-message + Erhalten der start-infos
    #start_point = Odo.set_initial_coordinates()
    #start_node = start_point([0], [1])
    #move.search_for_paths()                 

    #Jetzt Tiefensuche starten


    
    """
    #"Tiefensuche"

    queue = [start_node]                            #Stack
    visited = set()                                 

    while queue:
        node = queue.pop()
        if node not in visited:
            visited.add(node)
        for neighbor in Planet.self.paths[node].keys():
            if neighbor not in visited:
                queue.append(neighbor)

        #blockierten Pfad und shortest_path mit einsetzen
    
    """
            

     
    """
    MoveModule = Movement
    MoveModule.ComModulePtr = Com
    Com.MoveModulePtr =MoveModule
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

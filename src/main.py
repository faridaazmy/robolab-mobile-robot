#!/usr/bin/env python3

import ev3dev.ev3 as ev3
import logging
import os
import paho.mqtt.client as mqtt
import uuid
import signal

from communication import Communication
from odometry import Odometry
from planet import Direction, Planet

client = None  # DO NOT EDIT


def run():
    # DO NOT CHANGE THESE VARIABLES
    #
    # The deploy-script uses the variable "client" to stop the mqtt-client after your program stops or crashes.
    # Your script isn't able to close the client after crashing.
    global client

    client_id = 'YOURGROUPID-' + str(uuid.uuid4())  # Replace YOURGROUPID with your group ID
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

    print("App Started")
    Odo = Odometry()
    Planet = Planet()
    Odo.calculations()
    Com = Communication(client, logger)
    Com.connect_to_server()
    Odo.Com = Com
    Com.Odo = Odo

    def menu():
        print("1. Move to a new node")
        print("2. Robot selects new path")
        print("3. Target reached")
        print("4. Exploration complete")

    # "Tiefensuche"
    queue = []                              #queue = Stack mit Knoten für Tiefensuche
    explored_nodes = set()

    start_node_x = Com.self.planet[1]       #Koordinaten aus Com fuer Startknoten (Korrektur)
    start_node_y = Com.self.planet[2]
    start_node = (start_node_x, start_node_y)
    queue.append(start_node)                #Startknoten wird als 1. hinzugefügt und steht damit am Anfang der Liste

    for node in Planet.self.paths.keys():   #Knoten aus self.paths zu unvisited_nodes hinzufuegen.. ÄNDERN/KORRIGIEREN !!!
        if node not in queue:
            queue.append(node)
    
    while queue:
        node = queue.pop(0)                  #oberstes Element des Stack wird gepopt
        if node not in Planet.self.paths.keys():
            explored_nodes.append(node)
            if node == start_node:
                break
            queue.extend(Planet.self.paths[node])   #Knoten ans Ende der Liste anfuegen

            #[...] fortsetzen


    # Was bei blockiertem Pfad/Gewicht = -1?
    
        

    

    while True:
        menu()
        choice = input("Enter your choice (1-4):")

        if choice == '1':
            Com.current_path()
        elif choice == '2':
            Com.path_select()
        elif choice == '4':
            Com.target_reached()
        elif choice == '4':
            Com.exploration_completed()
            break
        else:
            print("Invalid choice")
            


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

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
    def dfs(node, visited):
        visited.add(node)

        paths = move.search_for_paths()

        for direction in paths:
            move.turn_to_angle(direction)
            move.follow_line()
            if move.check_for_Vertex():
                next_node = Odo.GetXY()  #current position 

                if next_node not in visited:
                    # Add path to planet 
                    planet.add_path((node, direction), (next_node, (direction + 180) % 360), """weigth""")  #Weight vom Mutterschiff
                    dfs(next_node, visited)
                else:
                    # Falls Knoten schon besucht... zurück mit shortest_path
                    shortest_path = planet.shortest_path(next_node, node)
                    for step_direction in shortest_path:
                        move.turn_to_angle(step_direction)
                        move.follow_line()
                    return

        # wenn alle pfade erkundet sind fahren wir zum vorgänger zurück mit dem shortest_path
        previous_node = Odo.previous_position()
        if previous_node:
            shortest_path = planet.shortest_path(node, previous_node)
            for step_direction in shortest_path:
                move.turn_to_angle(step_direction)
                move.follow_line()

    print("Application Started")
    Odo = Odometry()
    move = Movement()
    planet = Planet()
    #Odo.calculations()
    Com = Communication(client, logger)
    #Odo.Com = Com
    #Com.Odo = Odo 
    interesting_nodes = []
    # Pfad als Tupel (node, direction speichern)


    move.color_calibriation()                  #Farben kalibrieren

    #zum ersten Knoten fahren
    move.follow_line_to_1st()
    time.sleep(3)

    #ready-message und Start-Infos bekommen mit folgendem Methodenaufruf
    Com.connect_to_server()   
    #Com.on_message()      
    Com.connect_to_server()
    
    #ready-message

    time.sleep(3)
    #start_node = von communication
    #unveiled_nodes.append(start_node)

    #path_select für Tiefensuche   
    #dfs(start_node, set())
    next_direction = None

    while True:
        for path in move.search_for_paths():
            ((Com.orientation + path + 180) % 360)
            direction = (Com.orientation + path) % 360

            interesting_nodes.append((Com.current_x, Com.current_y, direction))


        for node in interesting_nodes:
            if node[2] in Planet.get_paths().get((node[0], node[1]), default = []):
                interesting_nodes.remove(node)
        print(interesting_nodes)

        if Com.targetX and Com.targetY:
            path_to_target = Planet.shortest_path((Com.current_x, Com.current_y), (Com.targetX, Com.targetY))

            if path_to_target == None:
                next_direction = explore()
                if explore() == None:
                    Com.exploration_complete()
            elif path_to_target == []:
                #target_reached
                Com.target_reached()
                break
            else:
                next_direction = path_to_target[0][1]
        
        else:
            next_direction = explore()
            if explore() == None:               #self
                Com.exploration_complete()      #self

        Com.path_select(Com.current_x, Com.current_y, next_direction)
        time.sleep(3)
        move.turn_to_angle((Com.selected_startDirection - Com.orientation) % 360)
        move.follow_line()
    move.stop_on_vertex()


    # make sure path select
    




    move.follow_line()    

        if move.follow_line() == True:
            Odo.send_mothership_coordinates()

        else:
            Com.current_path(Com.current_x, Com.current_y, Com.selected_startDirection, Com.current_x, Com.current_y, (Com.selected_startDirection + 180) % 360, 'blocked')
        
        time.sleep(3)






    # if Richtung vorgegeben(Direction):
        # move.motor_left.run_direct(duty_cycle_sp=20)
        # move.motor_right.run_direct(duty_cycle_sp=20)
        # move.turn_to_angle(Direction)
        # move.follow_line_to_1st()
        # Com.send_current_position()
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
        # Com.send_current_position()
        # Knoten in unveiled speichern
        # erkundeten Pfad in Planet.add_path()
    
    # if odo.current_position = target:
        # com.target_reached()
        # break



     
    """
    MoveModule = Movement
    MoveModule.ComModulePtr = Com
    Com.MoveModulePtr =MoveModule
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

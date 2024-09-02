#!/usr/bin/env python3

# Attention: Do not import the ev3dev.ev3 module in this file
import json
import ssl
import paho.mqtt.client as mqtt
import logging #nices Feedback
import time
import threading



class Communication:
    """
    Class to hold the MQTT client communication
    Feel free to add functions and update the constructor to satisfy your requirements and
    thereby solve the task according to the specifications
    """
    logging.basicConfig(level=logging.DEBUG)


    # DO NOT EDIT THE METHOD SIGNATURE
    def __init__(self, mqtt_client, logger):
        """
        Initializes communication module, connect to server, subscribe, etc.
        :param mqtt_client: paho.mqtt.client.Client
        :param logger: logging.Logger
        """


        # DO NOT CHANGE THE SETUP HERE
        self.client = mqtt_client
        self.client.tls_set(tls_version=ssl.PROTOCOL_TLS)
        self.client.on_message = self.safe_on_message_handler

        #client setup
        self.logger = logger        #tryen, obs Feedback gibt
        self.client.enable_logger()
        #self.client = mqtt.Client(clean_session=True, reconnect_on_failure=True)
        self.client.username_pw_set(username='217', password='lerMKa4a64')
        #self.client.tls_set(tls_version=ssl.PROTOCOL_TLS)
        ##Callback Funktionen

        self.client.on_connect = self.on_connect

        self.planet_name = " "
        self.paths = []
        self.curr_selected_startDirection =0
        self.currpath = []
        self.unveiled_paths = []
        self.server_instructions = []
        self.targetX = None 
        self.targetY = None

        self.odo = None
        self.move = None
        self.planet = None 

        self.path_select_response_recevied = False
        self.selected_startDirection = 0 
    
    def listener(self):
        pass


    # DO NOT EDIT THE METHOD SIGNATURE
    def on_message(self, client, data, message):
        """
        Handles the callback if any message arrived
        :param client: paho.mqtt.client.Client
        :param data: Object
        :param message: Object
        :return: void
        """
        self.receiving_messages = True
        payload = json.loads(message.payload.decode('utf-8'))
        self.logger.debug(json.dumps(payload, indent=2))
        print("message received")
        if payload['from'] == 'client':
            pass
        if payload['from'] == 'server':
            print("message sent from server")
            if payload['type'] == 'planet': 
                self.planet_name = payload['payload']['planetName']
                self.current_x = payload['payload']['startX']
                self.current_y = payload['payload']['startY']
                self.orientation = payload['payload']['startOrientation']
                self.odo.set_initial_coordinates(self.current_x, self.current_y, self.orientation)

                
                self.client.subscribe('planet/'+ self.planet_name +'/217')
                print(payload['type']+': Planetenname gesetzt zu : ' + str(self.planet_name) + "\n Startkoordinate X  : " + str(self.current_x) +
                  " \nStartkoordinate Y : " + str(self.current_y) + "\nZiel:" + str(self.orientation))

            elif payload['type'] == 'path' or payload['type'] == 'pathUnveiled':
                """
                    {
                    "from": "server",
                    "type": "path",
                    "payload": {
                        "startX": <Xs>,
                        "startY": <Ys>,
                        "startDirection": <Ds>,
                        "endX": <Xc>,
                        "endY": <Yc>,
                        "endDirection": <Dc>,
                        "pathStatus": "free|blocked",
                        "pathWeight": <weight>
                    }
                    }
                """
                self.start_x = payload['payload']['startX']
                self.start_y = payload['payload']['startY']
                self.start_direction = payload['payload']['startDirection']
                self.end_x = payload['payload']['endX']
                self.end_y = payload['payload']['endY']
                self.end_direction = payload['payload']['endDirection']
                self.path_status = payload['payload']['pathStatus']
                self.path_weight = payload['payload']['pathWeight']
                self.currpath = [self.start_x, self.start_y, self.start_direction, self.end_x, self.end_y, self.end_direction, self.path_status, self.path_weight]
                self.paths.append(self.currpath)
                self.planet.add_path(((self.start_x, self.start_y) , self.start_direction), ((self.end_x, self.end_y), self.end_direction), self.path_weight)
                print(payload['type'] +': Xs: ' + str(self.currpath[0]) + '\nYs' + str(self.currpath[1]) + '\nDs: ' + str(self.currpath[2])
                      + '\nXe: ' + str(self.currpath[3]) + '\nYe: ' + str(self.currpath[4]) + '\nDe: ' + str(self.currpath[5])
                      + '\nPfadstatus: ' + str(self.currpath[6]) + '\n Pfadgewicht: ' + str(self.currpath[7]))
                if payload['type'] == 'path':
                    self.current_x = self.end_x
                    self.current_y = self.end_y
                    print("Current Updated X:" + str(self.current_x) + "Current Updated Y: " + str(self.current_y))
                    self.orientation = (self.end_direction + 180) % 360
                    self.odo.set_initial_coordinates(self.current_x, self.current_y, self.orientation)
                if payload['type'] == 'pathUnveiled':
                    self.unveiled_paths.append(self.currpath)
                     
            elif payload['type'] == 'pathSelect':
                """
                    {
                        "from": "server",
                        "type": "pathSelect",
                        "payload": {
                            "startDirection": <Dc>
                        }
                    }
                """
                self.received_startDirection = payload['payload']['startDirection']
                print("received direction :" + str(self.received_startDirection))
                if self.received_startDirection != self.selected_startDirection:
                    self.selected_startDirection = self.received_startDirection
                    print (payload['type'] +': From_Server_startDirection '+ str(self.received_startDirection))
                else :
                    print (payload['type'] +': From_Server_startDirection '+ str(self.selected_startDirection))
                self.path_select_response_received = True


            elif payload['type'] == 'target' :
                """     
                {
                    "from": "server",
                    "type": "target",
                    "payload": {
                        "targetX": <Xt>,
                        "targetY": <Yt>
                    }
                }
                """
                self.targetX = payload['payload']['targetX']
                self.targetY = payload['payload']['targetY']
                currInstruction = [self.targetX, self.targetY]
                self.server_instructions.append(currInstruction)
                self.planet.update_target(self.server_instructions)

                """
                  Call planet method to the robot the order to travel to the specified coordinates using the shortest route , 
                  provided that it can calculate these using its current map. If this is not possible, the destination is noted 
                  and exploration continues normally until such a calculation is possible or the destination is reached. 
                  If the destination is outside the explorable map, a success message can be sent to the mother ship after 
                  successful planet exploration.
                """
                # self.PlantModulePtr.NotifyNewInstructionReceivedFromServer(currInstruction)
                print(payload['type']+': targetX : ' + str(self.targetX )+ "\n targetY  : " + str(self.targetY))

            elif payload['type'] == 'done':
                """
                {
                        "from": "server",
                        "type": "done",
                        "payload": {
                            "message": "<TEXT>"
                        }
                    }
                """
                message = payload['payload']['message']
                print(payload['type']+': message : ' + message)

        if payload['from'] == 'debug': 
            if payload['type'] == 'error':
                """
                {
                        "from": "server",
                        "type": "done",
                        "payload": {
                            "message": "<TEXT>"
                        }
                    }
                """
                message = payload['payload']['message']
                print(payload['type']+':jsonPayload : ' +  message)

    def wait_for_messages(self): 
        if self.sent_message:
            t = time.time()
            while (time.time() - t) < 3:
                if self.receiving_messages:
                    t = time.time(); self.receiving_messages = False 
                    time.sleep(0.1)
            
                
    def connect_to_server(self):
            print("Connect_to_server")
            URL = 'mothership.inf.tu-dresden.de'
            port = 8883
            self.client.connect(host=URL, port=port)
            self.client.subscribe(topic='explorer/217', qos=2)
            self.client.loop_start()
            print("Loop")
            self.set_test_planet()
            time.sleep(3)
            self.ready_msg()

    def disconnect_from_server(self):
        self.client.loop_stop()
        self.client.disconnect()
        print(" Verbindung beendet! :( ")

    def on_connect(self, client, userdata, flags, rc):    #Spielfunktion
        print("connected")
        print("Verbindung zum Server hergestellt! :D" + str(rc))

    # DO NOT EDIT THE METHOD SIGNATURE
    #
    # In order to keep the logging working you must provide a topic string and
    # an already encoded JSON-Object as message.
    def send_message(self, topic, message):
        """
        Sends given message to specified channel
        :param topic: String
        :param message: Object
        :return: void
        """
        self.sent_message = True 
        self.logger.debug('Send to: ' + topic)
        self.logger.debug(json.dumps(message, indent=2))

        # YOUR CODE[] FOLLOWS (remove pass, please!)
        msg = json.dumps(message)
        self.client.publish(topic, msg, qos=2)

    # DO NOT EDIT THE METHOD SIGNATURE OR BODY
    #
    # This helper method encapsulated the original "on_message" method and handles
    # exceptions thrown by threads spawned by "paho-mqtt"
    def safe_on_message_handler(self, client, data, message):
        """
        Handle exceptions thrown by the paho library
        :param client: paho.mqtt.client.Client
        :param data: Object
        :param message: Object
        :return: void
        """
        try:
            self.on_message(client, data, message)
        except:
            import traceback
            traceback.print_exc()
            raise

    def ready_msg(self):
        print('ready')
        ready = {
                    "from": "client",
                    "type": "ready"
                }
        self.send_message('explorer/217', ready)
        time.sleep(3)

    def set_test_planet(self):
        planet_name = input("Planetname eingeben:")
        testplanet ={
                        "from": "client",
                        "type": "testPlanet",
                        "payload": {
                                    "planetName": planet_name #Testplanetename einfügen
                                }
                    }
        self.send_message('explorer/217', testplanet)

    def path_select(self, Xs, Ys, Ds) :  #, Xs, Ys, Ds #Variablen von Odo bekommen--> Absprache !
        self.path_select_response_received = False
        self.selected_startDirection = Ds
        selectedPath ={
                             "from": "client",
                             "type": "pathSelect",
                             "payload": {
                                        "startX": Xs,
                                        "startY": Ys,
                                        "startDirection": Ds
                                        }
                        }
        
        self.send_message('planet/'+self.planet_name+'/217', selectedPath)

    def target_reached(self):
        target_reached ={
                            "from": "client",
                            "type": "targetReached",
                            "payload": {
                                        "message": "Target reached !"
                                       }
                        }
        self.send_message('explorer/217', target_reached)

    def exploration_completed(self):
        complete = {
            "from": "client",
            "type": "explorationCompleted",
            "payload": {
                "message": "Exploration complete !"
            }
        }
        self.send_message('explorer/217', complete)

    def current_path(self, start_x, start_y, start_orientation, end_x, end_y, end_orientation, path_status):
        #TODO: MIT self.start_x, self.start_y, self.start_direction, self.end_x, self.end_y, self.end_direction, self.path_status, self.path_weight FLEXIBEL MACHEN
        path = {
                "from": "client",
                "type": "path",
                "payload": {
                            "startX": start_x,
                            "startY": start_y,
                            "startDirection": start_orientation,
                            "endX": end_x,
                            "endY": end_y,
                            "endDirection": end_orientation,
                            "pathStatus": path_status      #info = free | blocked
                            }
                }
        self.send_message('planet/'+self.planet_name+'/217', path)

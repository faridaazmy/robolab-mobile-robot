#!/usr/bin/env python3

# Attention: Do not import the ev3dev.ev3 module in this file
import json
import ssl
import paho.mqtt.client as mqtt
import logging #nices Feedback
import time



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
        self.client = mqtt.Client(clean_session=True, reconnect_on_failure=True)
        self.client.username_pw_set(username='217', password='lerMKa4a64')

        ##Callback Funktionen

        self.client.on_message = self.on_message
        self.client.on_connect = self.on_connect
        self.planet_name = " "
        self.planet = []
        self.paths = []
        self.curr_selected_startDirection =0
        self.server_instructions = []

        self.MoveModulePtr = None  # Property to hold pointer Movement class
        self.PlantModulePtr = None  # Property to hold pointer Planet class



    # DO NOT EDIT THE METHOD SIGNATURE
    def on_message(self, client, data, message):
        """
        Handles the callback if any message arrived
        :param client: paho.mqtt.client.Client
        :param data: Object
        :param message: Object
        :return: void
        """
        payload = json.loads(message.payload.decode('utf-8'))
        self.logger.debug(json.dumps(payload, indent=2))

        if payload['from'] == 'server':
            if payload['type'] == 'planet':
                planet_name = payload['payload']['planetName']
                start_x = payload['payload']['startX']
                start_y = payload['payload']['startY']
                start_orientation = payload['payload']['startOrientation']
                self.planet = [planet_name, start_x, start_y, start_orientation]

                self.client.subscribe('planet/'+ self.planet_name +'/217')
                print(payload['type']+': Planetenname gesetzt zu : ' + self.planet[0] + "\n Startkoordinate X  : " + self.planet[1] +
                  " \nStartkoordinate Y : " + self.planet[2] + "\nZiel:" + self.planet[3])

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
                start_x = payload['payload']['startX']
                start_y = payload['payload']['startY']
                start_direction = payload['payload']['startDirection']
                end_x = payload['payload']['endX']
                end_y = payload['payload']['endY']
                end_direction = payload['payload']['endDirection']
                path_status = payload['payload']['pathStatus']
                path_weight = payload['payload']['pathWeight']
                currpath = [start_x, start_y, start_direction, end_x, end_y, end_direction, path_status, path_weight]
                self.paths.append(currpath)
                
                print(payload['type'] +': Xs: ' + str(self.path[0]) + '\nYs' + str(self.path[1]) + '\nDs: ' + str(self.path[2])
                      + '\nXe: ' + str(self.path[3]) + '\nYe: ' + str(self.path[4]) + '\nDe: ' + str(self.path[5])
                      + '\nPfadstatus: ' + str(self.path[6]) + '\n Pfadgewicht: ' + str(self.path[7]))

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
                From_Server_startDirection = payload['payload']['startDirection']
                if From_Server_startDirection != self.curr_selected_startDirection:
                   # Robot should change direction to From_Server_startDirection
                   # self.MoveModulePtr.MoveInDirection(From_Server_startDirection)
                    print (payload['type'] +': From_Server_startDirection != self.curr_selected_startDirection')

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
                targetX = payload['payload']['targetX']
                targetY = payload['payload']['targetY']
                currInstruction = [targetX, targetY]
                self.server_instructions.append(currInstruction)

                """
                  Call planet method to the robot the order to travel to the specified coordinates using the shortest route , 
                  provided that it can calculate these using its current map. If this is not possible, the destination is noted 
                  and exploration continues normally until such a calculation is possible or the destination is reached. 
                  If the destination is outside the explorable map, a success message can be sent to the mother ship after 
                  successful planet exploration.
                """
                # self.PlantModulePtr.NotifyNewInstructionReceivedFromServer(currInstruction)
                print(payload['type']+': targetX : ' + targetX + "\n targetY  : " + targetY)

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
                print(payload['type']+':jsonPayload : ' + message.payload.decode('utf-8'))
                
    def connect_to_server(self):
            print("On Connect Aufgerufen")
            URL = 'mothership.inf.tu-dresden.de'
            port = 8883
            self.client.connect(host='mothership.inf.tu-dresden.de', port=8883)
            self.client.subscribe(topic='explorer/217', qos=2)
            self.client.loop_start()
            self.ready_msg()
    def disconnect_from_server(self):
        self.client.loop_stop()
        self.client.disconnect()
        print(" Verbindung beendet! :( ")

    def on_connect(self,rc):    #Spielfunktion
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
        self.logger.debug('Send to: ' + topic)
        self.logger.debug(json.dumps(message, indent=2))

        # YOUR CODE FOLLOWS (remove pass, please!)
        msg = json.dumps(message)
        self.client.publish(topic, msg, 2)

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
        testplanet ={
                        "from": "client",
                        "type": "testPlanet",
                        "payload": {
                                    "planetName": "Conway" #Testplanetename einfügen
                                }
                    }
        self.send_message('explorer/217', testplanet)

    def path_select(self, Xs, Ys, Ds): #Variablen von Odo bekommen--> Absprache !
        self.curr_selected_startDirection = Ds
        selectedPath ={
                             "from": "client",
                             "type": "pathSelect",
                             "payload": {
                                        "startX": Xs,
                                        "startY": Ys,
                                        "startDirection": Ds
                                        }
                        }
        self.send_message('explorer/217', selectedPath)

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
        self.send_message('planet/' + self.planet_name + '/217', complete)

    def current_path(self, Xs, Ys, Ds, Xe, Ye, De, info):
        path = {
                "from": "client",
                "type": "path",
                "payload": {
                            "startX": Xs,
                            "startY": Ys,
                            "startDirection": Ds,
                            "endX": Xe,
                            "endY": Ye,
                            "endDirection": De,
                            "pathStatus": info      #info = free | blocked
                            }
                }
        self.send_message('planet/'+self.planet_name+'/217', path)
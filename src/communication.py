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
        self.client = mqtt.Client(clean_session=True,reconnect_on_failure=True)
        self.client.username_pw_set(password="lerMKa4a64", username='217')

        ##Callback Funktionen

        self.client.on_message = self.on_message()
        self.client.on_connect = self.on_connect()

        self.planet_name = " "  # beinhaltet Name des aktuellen Planeten
        self.start = []  # enthält Startkoordinaten nach Rdy-Msg
        self.path_corr = []  # enthält korrigierte Pfaddaten auf current_path -Msg mit Pfadstatus
        self.new_path = []  # deckt Pfad auf mit allen Koordinaten + Gewicht + Status
        self.direction_mothership = 0  # Antwort auf path-select enthält zu fahrende Ds
        self.explored_paths = []  # Liste mit allen new-paths vom Server → Dict in Planeten
        self.cord_target = []  # enthält Zielkoordinaten
        self.target = False  # False solange kein Ziel → Wenn True, kürzester Weg dort hin
        self.done = False  # True beendet Kommunikation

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
                print('\n\n\n\n\n################################################')
                self.start = list(payload['payload'].values())   # .values() inhalt des dicts in eine Liste
                print('Daten vom Mutterschiff erhalten!')
                print('#################################################')
                self.planet_name = self.start[0]
                self.client.subscribe('planet/'+self.planet_name+'/135')
                print('Planetenname gesetzt zu : ' + self.planet_name + "\n Startkoordinate X  : " + str(self.start[1]) +
                  " \nStartkoordinate Y : " + str(self.start[2]) + "\nZiel:" + str(self.start[3]))
                print('#################################################')


            elif payload['type'] == 'path':
                print('#################################################')
                self.path_corr = list(payload['payload'].values())
                print('Pfadkorrektur erhalten!')
                print('Xs: ' + str(self.path_corr[0]) + '\nYs' + str(self.path_corr[1]) + '\nDs: ' + str(self.path_corr[2])
                      + '\nXe: ' + str(self.path_corr[3]) + '\nYe: ' + str(self.path_corr[4]) + '\nDe: ' + str(self.path_corr[5])
                      + '\nPfadstatus: ' + str(self.path_corr[6]) + '\n Pfadgewicht: ' + str(self.path_corr[7]))

                # If Path = Blocked bleibt Xs=Xs und Ys=Ys
                # Nachricht erneut an Mutterschiff mit pathStatus=blocked → Muss vom Client kommen

                print('#################################################')


            elif payload['type'] == 'pathSelect':
                print('#################################################')
                direction_mothership = payload['payload']['startDirection']
                print('Startrichtung geändert Zu: ' + str(direction_mothership))
                print('#################################################')


            elif payload['type'] == 'pathUnveiled':
                print('#################################################')
                self.new_path = list(payload['payload'].values())
                print('Neuer Pfad aufgedeckt! ')
                print('Xs: ' + str(self.new_path[0]) + '\nYs' + str(self.new_path[1]) + '\nDs: ' + str(self.new_path[2]) + '\nXe: ' + str(self.new_path[3]) + '\nYe: ' + str(self.new_path[4]) + '\nDe: ' + str(self.new_path[5]) + '\nPfadstatus: ' + str(self.new_path[6]) + 'Pfadgewicht' + str(self.new_path[7]))
                self.explored_paths = self.explored_paths.append(self.new_path)
                print('Pfad in Datenbank aufgenommen! ')
                print('#################################################')


            elif payload['type'] == 'target' : #Panet/name/135 subscribed
                print('#################################################')
                self.target = True
                self.cord_target = list(payload['payload'].values())
                print('Ziel gesetzt! ' + "\n Xt: " + str(self.cord_target[0]) + "\n Yt: " + str(self.cord_target[1]))
                print('#################################################')


            elif payload['type'] == 'done':
                print('#################################################')
                self.done = True
                print("done")
                print('#################################################')



    def connect_to_server(self):
            URL = 'mothership.inf.tu-dresden.de'
            port = 8883
            self.client.connect(host=URL, port=port)
            self.client.subscribe(topic='explorer/217', qos=2)
            self.client.loop_start()
            self.ready_msg()
    def disconnect_from_server(self):
        self.client.loop_stop()
        self.client.disconnect()
        print(" Verbindung beendet! :( ")

    def on_connect(self,rc):    #Spielfunktion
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
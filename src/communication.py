#!/usr/bin/env python3

# Attention: Do not import the ev3dev.ev3 module in this file
import json
import ssl
import paho.mqtt.client as mqtt
import logging #nices Feedback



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

        # YOUR CODE FOLLOWS (remove pass, please!)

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

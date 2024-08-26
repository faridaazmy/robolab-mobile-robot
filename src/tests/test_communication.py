#!/usr/bin/env python3

import unittest.mock
import paho.mqtt.client as mqtt
import uuid

from communication import Communication

"""
IMPORTANT: THOSE TESTS ARE NOT REQUIRED FOR THE EXAM AND USED ONLY FOR DEVELOPMENT
ASK YOUR TUTOR FOR SPECIFIC DETAILS ABOUT THIS!
"""


class TestRoboLabCommunication(unittest.TestCase):
    @unittest.mock.patch('logging.Logger')
    def setUp(self, mock_logger):
        """
        Instantiates the communication class
        """
        client_id = '217' + str(uuid.uuid4())  # Replace YOURGROUPID with your group ID
        client = mqtt.Client(client_id=client_id,  # Unique Client-ID to recognize our program
                             clean_session=False,  # We want to be remembered
                             protocol=mqtt.MQTTv311, # Define MQTT protocol version
                             callback_api_version= 5 )

        # Initialize your data structure here
        self.communication = Communication(client, mock_logger)
        self.communication.planet_name = 'Chadwick'


    def test_message_ready(self):
        """
        This test should check the syntax of the message type "ready"
        """
        ready = {
            "from": "client",
            "type": "ready"
        }
        self.communication.send_message('explorer/217', ready)



    def test_message_path(self):
        """
        This test should check the syntax of the message type "path"
        """
        path = {
            "from": "client",
            "type": "path",
            "payload": {
                "startX": 0,
                "startY": 90,
                "startDirection": 90,
                "endX": 90,
                "endY": 180,
                "endDirection": 180,
                "pathStatus": 'free'
            }
        }
        self.communication.send_message('planet/' + self.communication.planet_name + '/217', path)




    def test_message_path_invalid(self):
        """
        This test should check the syntax of the message type "path" with errors/invalid data
        """
        path = {
            "from": "client",
            "type": "path",
            "payload": {
                "startX": 0,
                "startY": 0,
                "startDirection": 0,
                "endX": 0,
                "endY": 0,
                "endDirection": 0,
                "pathStatus": 'blocked'
            }
        }
        self.communication.send_message('planet/' + self.communication.planet_name + '/217', path)




    def test_message_select(self):
        """
        This test should check the syntax of the message type "pathSelect"
        """
        selectedPath = {
            "from": "client",
            "type": "pathSelect",
            "payload": {
                "startX": 90,
                "startY": 180,
                "startDirection": 0
            }
        }
        self.communication.send_message('planet/' + self.communication.planet_name + '/217', selectedPath)


    def test_message_complete(self):
        """
        This test should check the syntax of the message type "explorationCompleted" or "targetReached"
        """
        complete = {
            "from": "client",
            "type": "explorationCompleted",
            "payload": {
                "message": "Exploration complete !"
            }
        }
        self.communication.send_message('planet/' + self.communication.planet_name + '/217', complete)



if __name__ == "__main__":
    unittest.main()

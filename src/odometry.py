# !/usr/bin/env python3
import math
from communication import Communication
import paho.mqtt.client as mqtt
import logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)
mqtt_client = mqtt.Client()

# Create an instance of Communication
com = Communication(mqtt_client, logger)

class Odometry:
    def __init__(self, current_x, current_y, current_viewingangle, com):
        self.current_x = current_x
        self.current_y = current_y
        self.current_viewingangle = current_viewingangle
        self.com = com  # Store the communication instance

    def set_initial_coordinates(self):
        coordinate_to_cm = 5  # 5 cm 
        self.current_x = self.com.planet[1] * coordinate_to_cm
        self.current_y = self.com.planet[2] * coordinate_to_cm
        self.current_viewingangle = self.com.planet[3] * coordinate_to_cm

    def calculations(self, ticks_right=1.5, ticks_left=0):
        # wheel_diameter = 5.8
        distance_per_tick = 5  # (math.pi* wheel_diameter)/360, measure using movement class
        distance_traveled_r = (ticks_right * distance_per_tick)
        distance_traveled_l = (ticks_left * distance_per_tick)
        wheel_distance = 11.8  # measure later distance between the right and left wheel and change this
        alpha = ((distance_traveled_r - distance_traveled_l) / wheel_distance) * (180 / math.pi)

        if alpha == 0:
            # distance_traveled_r = distance_traveled_l
            s = distance_traveled_r or distance_traveled_l
        else:
            s = wheel_distance * ((distance_traveled_r + distance_traveled_l) / (
                        distance_traveled_r - distance_traveled_l)) * math.sin(
                (distance_traveled_r - distance_traveled_l) / (2 * wheel_distance))

        difference_x = (math.sin(alpha / 2)) * s
        difference_y = (math.cos(alpha / 2)) * s
        print("current x is : " + str(self.current_x) + "\n current y is : " + str(
            self.current_y) + "\n current viewing angle is :" + str(self.current_viewingangle))
        self.current_x = self.current_x + difference_x
        self.current_y = self.current_y + difference_y
        self.current_viewingangle = self.current_viewingangle + alpha
        print("current x is : " + str(self.current_x) + "\n current y is : " + str(
            self.current_y) + "\n current viewing angle is :" + str(self.current_viewingangle))

    def cardinal_points(self):
        cardinal_points = [0, 90, 180, 270]  # North, East, South, West

        if self.current_viewingangle > 0 and self.current_viewingangle < 45:
            return cardinal_points[0]
        elif self.current_viewingangle >= 45 and self.current_viewingangle < 135:
            return cardinal_points[1]
        elif self.current_viewingangle >= 135 and self.current_viewingangle < 225:
            return cardinal_points[2]
        elif self.current_viewingangle >= 225 and self.current_viewingangle < 315:
            return cardinal_points[3]
        elif self.current_viewingangle > 315:
            return cardinal_points[4]

        

        # self.left_motor = ev3.LargeMotor("outA")
        # self.right_motor = ev3.LargeMotor("outB")
        # self.ticks_left_motor = left_motor.position
        # self.ticks_right_motor = right_motor.position

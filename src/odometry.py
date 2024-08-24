# !/usr/bin/env python3
import math 

class Odometry:
    def __init__(self, tick_per_revolution, wheel_diameter):
        self.tick_per_revolution = tick_per_revolution
        self.wheel_diameter = wheel_diameter 

        self.distance_per_tick = ((math.pi * wheel_diameter) / tick_per_revolution)


        """
        Initializes odometry module
        """

        # YOUR CODE FOLLOWS (remove pass, please!)
        pass

# !/usr/bin/env python3
import math

class Odometry:
    def __init__(self):
        self.current_x = 0 #cm
        self.current_y = 0 #cm
        self.current_viewingangle = 0 #
        self.last_node_x = 0
        self.last_node_y = 0
        self.last_node_viewingangle = 0
        self.start_coordinates = [] 
        self.Com = None
        self.Mov = None

    def set_initial_coordinates(self, start_x, start_y, start_orientation):
        coordinate_to_cm = 5
        self.current_x = start_x * coordinate_to_cm
        self.current_y = start_y * coordinate_to_cm
        self.current_viewingangle = start_orientation * (180 / math.pi)
        
        self.last_node_x = self.current_x
        self.last_node_y = self.current_y
        self.last_node_viewingangle = self.current_viewingangle

        self.coordinate_x = start_x
        self.coordinate_y = start_y 
        self.coordinate_orientation = start_orientation
        self.start_coordinates = [self.coordinate_x, self.coordinate_y, self.coordinate_orientation]
        return self.start_coordinates 
        print("current x is : " + str(self.current_x) + "\n current y is : " + str(
            self.current_y) + "\n current viewing angle is :" + str(self.current_viewingangle))
        
    def calculations(self, ticks_right= 100, ticks_left= 50):
        # wheel_diameter = 5.8
        distance_per_tick = (29/1800)*math.pi  # (math.pi* wheel_diameter)/360, measure using movement class
        distance_traveled_r = (ticks_right * distance_per_tick)
        distance_traveled_l = (ticks_left * distance_per_tick)
        wheel_distance = 11.8  # measure later distance between the right and left wheel and change this
        alpha = ((distance_traveled_r - distance_traveled_l) / wheel_distance) 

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
        self.current_x = (self.current_x + difference_x)
        self.current_y = (self.current_y + difference_y) 
        # new_viewingangle = self.current_viewingangle + alpha
        # self.current_viewingangle = self.cardinal_points(new_viewingangle)
        self.current_viewingangle =  self.current_viewingangle + alpha 
        print("current x is : " + str(self.current_x) + "\n current y is : " + 
              str(self.current_y) + "\n current viewing angle is :" + str(self.current_viewingangle))
        
    def send_mothership_coordinates(self, path_status):
        coordinate_to_cm = 5
        self.Com.current_path(self.last_node_x / coordinate_to_cm, self.last_node_y / coordinate_to_cm, self.last_node_viewingangle / (180 / math.pi),  
                              self.current_x / coordinate_to_cm, self.current_y / coordinate_to_cm, self.cardinal_points(self.current_viewingangle) / (180 / math.pi), 
                              path_status )
        self.last_node_x = self.current_x
        self.last_node_y = self.current_y
        self.last_node_viewingangle = self.cardinal_points(self.current_viewingangle)
    

        print("current x is : " + str(self.current_x) + "\n current y is : " + 
              str(self.current_y) + "\n current viewing angle is :" + 
              str(self.current_viewingangle) + "\n start x is :" + str(self.last_node_x) + "\n start y is: " + str(self.last_node_y))
        
    def cardinal_points(self, viewing_angle):
        cardinal_points = [0, 90, 180, 270]  # North, East, South, West
        viewing_angle = viewing_angle % 360

        if 0 <= viewing_angle < 45 or viewing_angle >= 315:
            return cardinal_points[0] # North
        elif 45 <= viewing_angle < 135:
            return cardinal_points[1]  # East
        elif 135 <= viewing_angle < 225:
            return cardinal_points[2]  # South
        elif 225 <= viewing_angle < 315:
            return cardinal_points[3] # West
    """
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

    
    
    """
        

        # self.left_motor = ev3.LargeMotor("outA")
        # self.right_motor = ev3.LargeMotor("outB")
        # self.ticks_left_motor = left_motor.position
        # self.ticks_right_motor = right_motor.position

import time
import ev3dev.ev3 as ev3

class Movement:

    def __init__(self):

        #Motoren Initialisieren

        self.motor_right    = ev3.LargeMotor("outA")
        self.motor_left     = ev3.LargeMotor("outD")

        self.motor_left.reset()
        self.motor_right.reset()

        self.button = ev3.Button()

    def start(self):
        print("Start")
        while True:

            if self.button.any():
                print("Knopfdruck erkannt! BREAK")
                break

            Speed_l = 10
            Speed_r = 10
            self.motor_left.run_direct(duty_cycle_sp=Speed_l)
            self.motor_right.run_direct(duty_cycle_sp=Speed_r)

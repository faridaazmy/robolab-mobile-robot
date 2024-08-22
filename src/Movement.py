import time
import ev3dev.ev3 as ev3

class Movement:

    def __init__(self):

        #Motoren Initialisieren

        self.motor_right    = ev3.LargeMotor("outA")
        self.motor_left     = ev3.LargeMotor("outD")

        self.motor_left.reset()
        self.motor_right.reset()

        #maybe nice-to-have
        self.motor_left.stop_action = self.motor_right.stop_action = "brake"

        #Knopf
        self.button = ev3.Button()

        #Sensoren
        self.color_sensor = ev3.ColorSensor("in4")
        self.color_sensor.mode = "COL-REFLECT"

        self.sensor_ultra = ev3.UltrasonicSensor("in3")
        self.sensor_ultra.mode = "US-DIST-CM"

        self.gyro = ev3.GyroSensor("in2")
        self.gyro.mode = 'GYRO-ANG'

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

            self.detect_color()

    def detect_color(self):
        detected_color = self.color_sensor.value()
        print(detected_color)
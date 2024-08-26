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

        #Daten along the way
        self.calibrations = {}      #Farbkalibrierung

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

            #self.detect_color()

    def get_colors(self):

        colors = ["schwarz", "blau", "rot"]

        for color in colors:
            #input(f"Platziere Sensor über {color} und drücke Enter ...")
            color_measurements = []

            for _ in range(3):
                input("Drücke Enter um die Messung zu starten ...")

                # Sensor auf RGB-RAW-Modus umschalten
                self.color_sensor.mode = "RGB-RAW"
                time.sleep(0.1)

                # Messung durchführen
                measurement = self.color_sensor.raw
                color_measurements.append(measurement)

            # Durchschnitt der Messwerte berechnen
            averaged_measurement = tuple(
                sum(measurement[i] for measurement in color_measurements) // len(color_measurements)
                for i in range(3)
            )

            self.calibrations[color] = averaged_measurement

            print(f"Kalibrierung für die Farbe {color} abgeschlossen: {averaged_measurement}")
            print(self.calibrations)

        return self.calibrations



    def follow_line(self):

        kp = 0.25                    #wie Roboter auf Fehler reagiert
        ki = 0.001                  #Eleminiert kleine Fehler
        kd = 0.5                      #dämpft Schwingungen
        offset = 35                 #korrektur der Lichtintensität, quasi Sollwert
        tp = 30                     #Basisgeschwindigkeit
        integral = 0
        LastError = 0
        integral_limit = 50       #Damit Integral nicht explodiert
        MotorSpeedMax = 100
        print("Start in 5Sek")
        time.sleep(5)

        self.get_colors()
        input("Drücke Enter für Start")
        while True:

            if self.button.any():
                break
            LightValue = self.color_sensor.reflected_light_intensity                    #0-100
            error = LightValue - offset
            integral = integral + error

            #Limit, da Integral sonst zu hoch dreht
            integral = max(min(integral, integral_limit), -integral_limit)

            derivate = error - LastError

            Turn = (kp * error) + (ki * integral) + (kd * derivate)

            speedLeft = tp + Turn
            speedRight= tp - Turn

            MotorSpeedLeft = max(min(speedLeft, MotorSpeedMax), -MotorSpeedMax)
            MotorSpeedRight = max(min(speedRight, MotorSpeedMax), -MotorSpeedMax)

            self.motor_right.run_direct(duty_cycle_sp=MotorSpeedRight)
            self.motor_left.run_direct(duty_cycle_sp=MotorSpeedLeft)

            #print("Integral:   " + str(integral) + "Turn:   " + str(Turn) + "Speed:  " + "Rechts   " + str(speedRight) + "   Links   " + str(speedLeft))
            LastError = error
            self.check_for_Vertex()

    def check_for_Vertex(self):
        self.color_sensor.mode = "RGB-RAW"
        time.sleep(0.01)

        currentColor = self.color_sensor.raw
        tolerance = 20

        #Vergleich der aktuellen Farbwerte mit calibrierten Werten
        if all(abs(currentColor[i] - self.calibrations['schwarz'][i]) <= tolerance for i in range(3)):
            print("Schwarz")
        elif all(abs(currentColor[i] - self.calibrations['blau'][i]) <= tolerance for i in range(3)):
            print("Blau")
            self.stop_on_vertex()
        elif all(abs(currentColor[i] - self.calibrations['rot'][i]) <= tolerance for i in range(3)):
            print("Rot")
            self.stop_on_vertex()
        else:
            print("Farbe nicht erkannt")




    def stop_on_vertex(self):
        print("entered stop on vertex")

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
        time.sleep(3)

        self.motor_right.reset()
        self.motor_left.reset()

        print("vorwärts")
        self.motor_left.run_direct(duty_cycle_sp=15)
        self.motor_right.run_direct(duty_cycle_sp=15)
        time.sleep(1.5)

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
        time.sleep(3)

        self.search_for_paths()



    def search_for_paths(self):
        print("search for paths")
        paths_on_vertex = []

        #Gyro in Nullstellung
        self.gyro.mode = 'GYRO-RATE'
        self.gyro.mode = 'GYRO-ANG'
        start_angle = self.gyro.angle

        print("Starte 360° Drehung")

        #Drehung um 360°
        while abs(self.gyro.angle - start_angle) < 360:
            self.motor_left.run_direct(duty_cycle_sp=-20)
            self.motor_right.run_direct(duty_cycle_sp=20)

            #Abgehende Pfade Checken
            self.color_sensor.mode = "RGB-RAW"
            time.sleep(0.01)
            current_rgb_val = self.color_sensor.raw

            #Toleranz für Schwarz
            tolerance = 20
            if all(abs(current_rgb_val[i] - self.calibrations['schwarz'][i]) <= tolerance for i in range(3)):
                current_angle = self.gyro.angle - start_angle
                right_angle = self.round_to_nearest_angle(current_angle)

                if right_angle not in paths_on_vertex:
                    paths_on_vertex.append(right_angle)
                    print(f"Pfad erkannt bei Winkel: {right_angle}")

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")

        print(paths_on_vertex)


    def round_to_nearest_angle(self, angle):
        #rundet den Winkel auf die nächsten 0, 90, 180 oder 270 auf (360 ist 0)
        possible_ways = [0, 90, 180, 270]
        closest_angle = min(possible_ways, key=lambda x: abs(x - angle % 360))
        return closest_angle

    def turn_to_angle(self, target_angle):
       #target_angle kommt von Planet oder Com
        print(f"Drehe zu Winkel: {target_angle}°")

        #Setze den Gyrosensor zurück, damit Drehung ordentlich
        self.gyro.mode = 'GYRO-RATE' #Vorher in RATE-Modus -> war irgendwie effektiver, wahrscheinlich, da Winkel dann == 0°
        self.gyro.mode = 'GYRO-ANG'
        start_angle = self.gyro.angle

        #Drehen, bis target_angle erreicht ist
        while abs(self.gyro.angle - start_angle) < target_angle:
            self.motor_left.run_direct(duty_cycle_sp=-20)
            self.motor_right.run_direct(duty_cycle_sp=20)

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")

    def turn_when_obstacle(self):
        self.ultrasonic_sensor.mode = 'US-DIST-CM'

        #Max-Abstand zum Hinderniss
        distanceBeforObstacle = 5

        #tatsächliche Distanz
        distance = self.ultrasonic_sensor.distance_centimeters

        if distance < distanceBeforObstacle:

            self.motor_left.stop(stop_action="brake")
            self.motor_right.stop(stop_action="brake")
            print("Hindernis erkannt!")

            time.sleep(2)

            self.motor_left.run_direct(duty_cycle_sp=-50)
            self.motor_right.run_direct(duty_cycle_sp=-50)
            time.sleep(1)

            self.motor_left.stop(stop_action="brake")
            self.motor_right.stop(stop_action="brake")

            self.turn_to_angle(180)




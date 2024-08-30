import time
import ev3dev.ev3 as ev3

#Spannungsunabhängig speed_sp statt duty_cycle ausprobieren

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
        self.odo = None

    def color_calibriation(self):

        colors = ["schwarz", "blau", "rot"]

        for color in colors:
            #input(f"Platziere Sensor über {color} und drücke Enter ...")
            color_measurements = []

            for _ in range(3):
                input(f"Drücke Enter zum Messeung von {color} zu starten")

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
        #self.follow_line()

        #return self.calibrations
    
    #def get_color(self):
        #return self.calibrations


        """
         def Move_To_NexNode(self):

        kp = 0.35                   #wie Roboter auf Fehler reagiert        
        ki = 0.006                  #Eleminiert kleine Fehler                    
        kd = 0.4                    #dämpft Schwingungen
        offset = 24                 #korrektur der Lichtintensität, quasi Sollwert
        tp = 30                     #Basisgeschwindigkeit
        integral = 0
        LastError = 0
        integral_limit = 50       #Damit Integral nicht explodiert
        MotorSpeedMax = 100

        #damit Zeit zwischen Kalibrierung und line-following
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
            LastError = error

            self.check_for_Vertex()
            self.turn_when_obstacle()
        
        """

    def follow_line(self):

        kp = 0.35                   #wie Roboter auf Fehler reagiert        
        ki = 0.006                  #Eleminiert kleine Fehler                    
        kd = 0.4                    #dämpft Schwingungen
        offset = 24                 #korrektur der Lichtintensität, quasi Sollwert
        tp = 30                     #Basisgeschwindigkeit
        integral = 0
        LastError = 0
        integral_limit = 50       #Damit Integral nicht explodiert
        MotorSpeedMax = 100

        #damit Zeit zwischen Kalibrierung und line-following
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
            LastError = error

            self.check_for_Vertex()
            self.turn_when_obstacle()

    def send_ticks_for_odo(self):
        new_ticks_right = self.motor_right.position
        new_ticks_left = self.motor_left.position

        self.odo.calculations(new_ticks_right,new_ticks_left)
        
        self.motor_right.position = 0
        self.motor_left.position = 0


    def follow_line_to_1st(self):

        kp = 0.35                   #wie Roboter auf Fehler reagiert        
        ki = 0.006                  #Eleminiert kleine Fehler                    
        kd = 0.4                    #dämpft Schwingungen
        offset = 24                 #korrektur der Lichtintensität, quasi Sollwert
        tp = 30                     #Basisgeschwindigkeit
        integral = 0
        LastError = 0
        integral_limit = 50       #Damit Integral nicht explodiert
        MotorSpeedMax = 100

        #damit Zeit zwischen Kalibrierung und line-following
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
            LastError = error

            self.color_sensor.mode = "RGB-RAW"
            time.sleep(0.01)

            currentColor = self.color_sensor.raw
            tolerance = 20

            #Vergleich der aktuellen Farbwerte mit calibrierten Werten
            if all(abs(currentColor[i] - self.calibrations['schwarz'][i]) <= tolerance for i in range(3)):
            #print("Schwarz")
                pass
            elif all(abs(currentColor[i] - self.calibrations['blau'][i]) <= tolerance for i in range(3)):
                print("ersten Knoten erkannt")
                self.motor_left.stop(stop_action="brake")
                self.motor_right.stop(stop_action="brake")
                self.send_ticks_for_odo()
                self.motor_right.reset()
                self.motor_left.reset()
                break
            

            elif all(abs(currentColor[i] - self.calibrations['rot'][i]) <= tolerance for i in range(3)):
                print("ersten Knoten erkannt")
                self.motor_left.stop(stop_action="brake")
                self.motor_right.stop(stop_action="brake")
                self.send_ticks_for_odo()
                self.motor_right.reset()
                self.motor_left.reset()
                break

            self.turn_when_obstacle()

    def check_for_Vertex(self):
        self.color_sensor.mode = "RGB-RAW"
        time.sleep(0.01)

        currentColor = self.color_sensor.raw
        tolerance = 20

        #Vergleich der aktuellen Farbwerte mit calibrierten Werten
        if all(abs(currentColor[i] - self.calibrations['schwarz'][i]) <= tolerance for i in range(3)):
            #print("Schwarz")
            pass
        elif all(abs(currentColor[i] - self.calibrations['blau'][i]) <= tolerance for i in range(3)):
            print("Blau erkannt")
            self.stop_on_vertex()

        elif all(abs(currentColor[i] - self.calibrations['rot'][i]) <= tolerance for i in range(3)):
            print("Rot erkannt")
            self.stop_on_vertex()
    

    def stop_on_vertex(self):
        print("entered stop on vertex")

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
        time.sleep(2)
        self.send_ticks_for_odo()

        self.motor_right.reset()
        self.motor_left.reset()

        self.motor_right.reset()
        self.motor_left.reset()

        self.motor_left.reset()
        self.motor_left.reset()

        self.motor_left.run_direct(duty_cycle_sp=20)
        self.motor_right.run_direct(duty_cycle_sp=20)
        time.sleep(1.5)

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
        time.sleep(2)
        self.send_ticks_for_odo()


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
            self.motor_left.run_direct(duty_cycle_sp=20)
            self.motor_right.run_direct(duty_cycle_sp=-20)

            #Abgehende Pfade Checken
            self.color_sensor.mode = "RGB-RAW"
            time.sleep(0.01)
            current_rgb_val = self.color_sensor.raw

            #Toleranz für Schwarz
            tolerance = 20
            if all(abs(current_rgb_val[i] - self.calibrations['schwarz'][i]) <= tolerance for i in range(3)):
                current_angle = start_angle - self.gyro.angle
                right_angle = self.round_to_nearest_angle(current_angle)

                if right_angle not in paths_on_vertex:
                    paths_on_vertex.append(right_angle)
                    print(f"Pfad erkannt bei Winkel: {right_angle}")

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
        self.send_ticks_for_odo()
        #target_angle = int(input("Testwinkel eingeben:"))
        # self.turn_to_angle(target_angle)

        return paths_on_vertex          #gibt erkannte Pfade zurueck
    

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
        while abs(start_angle - self.gyro.angle) < target_angle:
            self.motor_left.run_direct(duty_cycle_sp=20)
            self.motor_right.run_direct(duty_cycle_sp=-20)
        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
        self.send_ticks_for_odo()

    def turn_when_obstacle(self):
        self.sensor_ultra.mode = 'US-DIST-CM'

        #Max-Abstand zum Hinderniss
        distanceBeforObstacle = 7

        #tatsächliche Distanz
        distance = self.sensor_ultra.distance_centimeters

        if distance < distanceBeforObstacle:

            self.motor_left.stop(stop_action="brake")
            self.motor_right.stop(stop_action="brake")
            self.send_ticks_for_odo()
            i = 0
            while i <= 2:
                ev3.Sound.beep()
                time.sleep(0.25)
                i+=1

            time.sleep(2)

            self.motor_left.run_direct(duty_cycle_sp=-50)
            self.motor_right.run_direct(duty_cycle_sp=-50)
            time.sleep(1)

            self.motor_left.stop(stop_action="brake")
            self.motor_right.stop(stop_action="brake")
            self.send_ticks_for_odo()
            self.turn_to_angle(180)
            time.sleep(2)

    def alignt_on_vertex(self):

        currentColor = self.color_sensor.raw
        tolerance = 20
        schwarz_value = self.calibrations['schwarz']

        #schwarz suchen (Linie)
        while not (schwarz_value - tolerance <= currentColor <= schwarz_value + tolerance):
            self.motor_left.run_direct(duty_cycle_sp=50)
            self.motor_right.run_direct(duty_cycle_sp=-50)
            currentColor = self.color_sensor.raw

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
        self.send_ticks_for_odo()
        #Winkel rücksetzten
        self.gyro.mode = 'GYRO-RATE'
        self.gyro.mode = 'GYRO-ANG'

        #Ursprungswinkel speichern
        start_angle = self.gyro.angle

        #zurück-drehen
        self.turn_to_angle(start_angle + 90)



    def Test(self):
        self.get_colors()




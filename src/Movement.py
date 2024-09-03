import time
import ev3dev.ev3 as ev3


#Spannungsunabhängig speed_sp statt duty_cycle ausprobieren!!!

class Movement:

    def __init__(self):

        #Motoren Initialisieren

        self.motor_right    = ev3.LargeMotor("outA")
        self.motor_left     = ev3.LargeMotor("outD")

        self.motor_left.reset()
        self.motor_right.reset()
        self.offset = 0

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
        self.com = None

    def color_calibriation(self):

        colors = ["schwarz", "blau", "rot"]

        color_measurements_white = []
        color_measurements_black = []
        for _ in range (3):
            input(f"Drücke Enter zur Messung von weiß")
            time.sleep(0.1)
            measurement = self.color_sensor.reflected_light_intensity
            color_measurements_white.append(measurement)

        averaged_measurements_white = sum(color_measurements_white) // 3

        for _ in range(3):
            input(f"Drücke Enter zur Messung von schwarz")
            time.sleep(0.1)
            measurement = self.color_sensor.reflected_light_intensity
            color_measurements_black.append(measurement)

        averaged_measurements_black = sum(color_measurements_black) // 3

        averaged_measurements = (averaged_measurements_white+averaged_measurements_black)//2
        self.offset = averaged_measurements
        print("Offset: ", self.offset)
            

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

            #weiß
            #value = self.color_sensor.reflected_light_intensity
        

                
    
        #self.follow_line()

        #return self.calibrations
    
    #def get_color(self):
        #return self.calibrations
    def drive_forward(self):
        self.motor_left.run_forever(speed_sp=28)
        self.motor_right.run_forever(speed_sp=28)
        time.sleep(1)
        



    def follow_line(self):

        kp = 0.45                   #wie Roboter auf Fehler reagiert        
        ki = 0.1                 #Eleminiert kleine Fehler                    
        kd = 0.3                    #dämpft Schwingungen
                                    #korrektur der Lichtintensität, quasi Sollwert
        tp = 35                     #Basisgeschwindigkeit #30 bei spannung
        integral = 0
        LastError = 0
        integral_limit = 50       #Damit Integral nicht explodiert
        MotorSpeedMax = 150

        #damit Zeit zwischen Kalibrierung und line-following
        print("Starting exploration...")
        time.sleep(3)

        while True:

            if self.button.any():
                break
            LightValue = self.color_sensor.reflected_light_intensity                  #0-100
            error = LightValue - self.offset
            integral = integral + error

            #Limit, da Integral sonst zu hoch dreht
            integral = max(min(integral, integral_limit), -integral_limit)

            derivate = error - LastError

            Turn = (kp * error) + (ki * integral) + (kd * derivate)

            speedLeft = tp + Turn
            speedRight= tp - Turn

            MotorSpeedLeft = max(min(speedLeft, MotorSpeedMax), -MotorSpeedMax)
            MotorSpeedRight = max(min(speedRight, MotorSpeedMax), -MotorSpeedMax)

            self.motor_right.run_direct(duty_cycle_sp=MotorSpeedRight)      #self.motor_right.run_direct(duty_cycle_sp=MotorSpeedRight)
            self.motor_left.run_direct(duty_cycle_sp=MotorSpeedLeft)
            self.send_ticks_for_odo()
            LastError = error


            self.color_sensor.mode = "RGB-RAW"
            currentColor = self.color_sensor.raw
            time.sleep(0.01)

            tolerance = 30

    
            if all(abs(currentColor[i] - self.calibrations['blau'][i]) <= tolerance for i in range(3)):
                print("Knoten Blau erkannt")
                self.stop_on_vertex()
                break  
            elif all(abs(currentColor[i] - self.calibrations['rot'][i]) <= tolerance for i in range(3)):
                print("Knoten Rot erkannt")
                self.stop_on_vertex()
                break  

            #self.check_for_Vertex()
            
            self.turn_when_obstacle()

    def send_ticks_for_odo(self):
        new_ticks_right = self.motor_right.position
        new_ticks_left = self.motor_left.position
        #print("ticks right:" + str(new_ticks_right) + "ticks left:" + str(new_ticks_left))
        self.odo.calculations(new_ticks_right, new_ticks_left)
        
        self.motor_right.position = 0
        self.motor_left.position = 0
        #print("after reset ticks right:" + str(self.motor_right.position) + "after reset ticks left:" + str(self.motor_left.position))
        
        
    def follow_line_to_1st(self):

        kp = 0.45                   #wie Roboter auf Fehler reagiert        
        ki = 0.1                 #Eleminiert kleine Fehler                    
        kd = 0.3                    #dämpft Schwingungen oder 0.4
        #offset = 24                 korrektur der Lichtintensität, quasi Sollwert
        tp = 35                     #Basisgeschwindigkeit #30 bei spannung
        integral = 0
        LastError = 0
        integral_limit = 50       #Damit Integral nicht explodiert
        MotorSpeedMax = 150

        #damit Zeit zwischen Kalkibrierung und line-following
        input("Drücke Enter für Start")

        while True:

            if self.button.any():
                break
            LightValue = self.color_sensor.reflected_light_intensity                    #0-100
            error = LightValue - self.offset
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
            tolerance = 30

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
        self.odo.send_mothership_coordinates()
        ev3.Sound.beep()
        self.com.wait_for_messages()
        """
        if self.odo.send_mothership_coordinates() == True: 
            if self.move.stop_on_vertex() == True:
                self.com.current_path(self.com.current_x, self.com.current_y, self.com.orientation, self.com.current_x, self.com.current_y, self.com.orientation, "free")
    

        elif self.move.turn_when_obstacle() == True:
            self.com.current_path(self.com.current_x, self.com.current_y, self.com.selected_startDirection, self.com.current_x, self.com.current_y, (self.com.selected_startDirection + 180) % 360, 'blocked')
        """
        #self.search_for_paths()



    def search_for_paths(self):
        print("search for paths")
        paths_on_vertex = []

        #Gyro in Nullstellung
        self.gyro.mode = 'GYRO-RATE'
        self.gyro.mode = 'GYRO-ANG'
        start_angle = self.gyro.angle

        self.motor_left.run_forever(speed_sp=105)
        self.motor_right.run_forever(speed_sp=105)
        time.sleep(1)

        print("Starte 360° Drehung")

        #Drehung um 360°
        while abs(self.gyro.angle - start_angle) < 360:
            self.motor_left.run_forever(speed_sp=70)
            self.motor_right.run_forever(speed_sp=-70)

            #Abgehende Pfade Checken
            self.color_sensor.mode = "RGB-RAW"
            current_rgb_val = self.color_sensor.raw

            #Toleranz für Schwarz
            tolerance = 30
            if all(abs(current_rgb_val[i] - self.calibrations['schwarz'][i]) <= tolerance for i in range(3)):
                current_angle = start_angle - self.gyro.angle
                right_angle = self.odo.cardinal_points(current_angle)

                if right_angle not in paths_on_vertex:
                    paths_on_vertex.append(right_angle)
                    print(f"Pfad erkannt bei Winkel: {right_angle}")

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
    
        self.motor_right.reset()
        self.motor_left.reset()

        self.motor_right.reset()
        self.motor_left.reset()
        #self.send_ticks_for_odo()

        #target_angle = int(input("Testwinkel eingeben:"))
        #self.turn_to_angle(target_angle)

        return paths_on_vertex          #gibt erkannte Pfade zurueck
    

    def round_to_nearest_angle(self, angle):
        #rundet den Winkel auf die nächsten 0, 90, 180 oder 270 auf (360 ist 0)
        possible_ways = [0, 90, 180, 270]
        closest_angle = min(possible_ways, key=lambda x: abs(x - angle % 360))
        return closest_angle

    def turn_to_angle(self, target_angle):
       #target_angle kommt von Planet oder Com
        print(f"Drehe um Winkel: {target_angle}°")
        #self.odo.update_viewingangle(target_angle)
        #Setze den Gyrosensor zurück, damit Drehung ordentlich
        self.gyro.mode = 'GYRO-RATE' #Vorher in RATE-Modus -> war irgendwie effektiver, wahrscheinlich, da Winkel dann == 0°
        self.gyro.mode = 'GYRO-ANG'
        start_angle = self.gyro.angle

        #Drehen, bis target_angle erreicht ist
        while abs(start_angle - self.gyro.angle) < target_angle:
            self.motor_left.run_forever(speed_sp=70)
            self.motor_right.run_forever(speed_sp=-70)

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
      
    def turn_when_obstacle(self):
        self.sensor_ultra.mode = 'US-DIST-CM'

        #Max-Abstand zum Hinderniss
        distanceBeforObstacle = 7

        #tatsächliche Distanz
        distance = self.sensor_ultra.distance_centimeters

        if distance < distanceBeforObstacle:

            self.motor_left.stop(stop_action="brake")
            self.motor_right.stop(stop_action="brake")
            
            i = 0
            while i <= 2:
                ev3.Sound.beep()
                time.sleep(0.25)
                i+=1

            time.sleep(2)

            self.motor_left.run_forever(speed_sp=-150)
            self.motor_right.run_forever(speed_sp=-150)
            time.sleep(1.5)

            self.motor_left.stop(stop_action="brake")
            self.motor_right.stop(stop_action="brake")
            

            self.turn_to_angle(180)
            time.sleep(2)

    def alignt_on_vertex(self):

        currentColor = self.color_sensor.raw
        tolerance = 20
        schwarz_value = self.calibrations['schwarz']

        #schwarz suchen (Linie)
        while not (schwarz_value - tolerance <= currentColor <= schwarz_value + tolerance):
            self.motor_left.run_forever(speed_sp=100)
            self.motor_right.run_forever(speed_sp=-100)
            currentColor = self.color_sensor.raw

        self.motor_left.stop(stop_action="brake")
        self.motor_right.stop(stop_action="brake")
        

        #Winkel rücksetzten
        self.gyro.mode = 'GYRO-RATE'
        self.gyro.mode = 'GYRO-ANG'

        #Ursprungswinkel speichern
        start_angle = self.gyro.angle

        #zurück-drehen
        self.turn_to_angle(start_angle + 90)



    def Test(self):
        self.get_colors()




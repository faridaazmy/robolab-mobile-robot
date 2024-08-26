from Movement import Movement
import time

class Test:

    def __init__(self):
        self.mov = Movement
        'Ablauf:' \
        '1) Line-Following' \
        '1.1 Knoten erkennen und stoppen' \
        '1.2 Drehen und Pfade auslesen -> Planeten ' \
        '2) Message an Com <- Aktuelle Position & forced Direction' \
        '2.1 Forced direction -> in richtung Drehen und zurück auf 1)' \
        '2.1 keine Richtung -> Richtung aus Planeten -> drehen und zurück auf 1)'
        '1.3 nebenläufig Hindernisse checken'
        '1.3.2 Wenn erkannt -> umdrehen und zum letzten Knoten fahren -> zurück auf 1)'

    def Test(self):
        print("__________Test-Start__________")
        time.sleep(3)

        while True:
            self.mov.follow_line()












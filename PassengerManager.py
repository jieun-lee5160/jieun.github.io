import random
from system import Passenger
from simulation_manager import stations
import numpy as np
import csv

class PassengerManager:
    def __init__(self, stations, lambda_rate_per_hour):
        self.stations = [station for station in stations if station != "n0"]
        self.lambda_rates = {station: lambda_rate_per_hour / 60 for station in self.stations}  # Umrechnung in Minutenrate
        self.random_passengers = {}
        self.max_steps = 1440  # Simuliere für 24 Stunden

    def generate_random_new_passenger(self, current_time):
        next_time = current_time + 1
        new_passengers = []

        for station in self.stations:
            # Generiere Poisson-Wert und überprüfe, ob ein Passagier erscheint
            poisson_value = np.random.poisson(self.lambda_rates[station])
            #print(f"Station {station} Poisson-Wert: {poisson_value}")  # Debugging-Ausgabe

            if poisson_value > 0:
                possible_destinations = [s for s in self.stations if s != station]
                destination_station = random.choice(possible_destinations)
                new_passenger_id = f'passenger_{len(self.random_passengers) + 1}'
                new_passenger = Passenger(new_passenger_id, station, destination_station, next_time)
                self.random_passengers[new_passenger_id] = new_passenger
                new_passengers.append(new_passenger)

        return new_passengers

    def generate_passenger_data(self):
        random_passenger_data = []
        for step in range(self.max_steps):
            new_passengers = self.generate_random_new_passenger(step)
            for passenger in new_passengers:  # Iteriere über alle neuen Passagiere
                random_passenger_data.append((passenger.passenger_id, passenger.start_station,
                                              passenger.destination_station, passenger.arrival_time))

        print("Zufällige Passagierdaten:")
        for passenger_id, start_station, destination_station, arrival_time in random_passenger_data:
            print(
                f"Passagier ID: {passenger_id}, Startstation: {start_station}, Zielstation: {destination_station}, Ankunftszeit: {arrival_time}")

        return random_passenger_data

    def save_passenger_data_to_file(self, filename):
        random_passenger_data = self.generate_passenger_data()
        with open(filename, 'w', newline='') as csvfile:
            csv_writer = csv.writer(csvfile)
            csv_writer.writerows(random_passenger_data)

    def load_passenger_data_from_file(self, filename):
        with open(filename, 'r', newline='') as csvfile:
            csv_reader = csv.reader(csvfile)
            loaded_passenger_data = [row for row in csv_reader]
        return loaded_passenger_data


passenger_manager = PassengerManager(stations,5)
passenger_manager.save_passenger_data_to_file('passenger_data1.csv')

# Lade die Daten aus der CSV-Datei
loaded_passenger_data = passenger_manager.load_passenger_data_from_file('passenger_data1.csv')


# Generiere einen neuen zufälligen Passagier
current_time = 0  # Aktuelle Zeit
#new_passenger = passenger_manager.generate_random_new_passenger(current_time)

#random_passenger_data = passenger_manager.generate_passenger_data()
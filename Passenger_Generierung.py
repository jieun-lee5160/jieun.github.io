import random
from system import Passenger
from simulation_manager import stations
import numpy as np
import csv


class PassengerManager:
    def __init__(self, stations, lambda_rate_per_hour):
        self.stations = [station for station in stations if station != "n0"]
        self.lambda_rate = lambda_rate_per_hour / 60  # Umrechnung in Minutenrate
       # self.lambda_rate_early_morning = lambda_rate_per_hour_early_morning / 60  # Umrechnung für frühen Morgen
        self.random_passengers = {}
        self.max_steps = 120  # Simuliere für 120min

    def generate_random_new_passenger(self, current_time):
        next_time = current_time + 1
        new_passengers = []

        for station in self.stations:
            poisson_value = np.random.poisson(self.lambda_rate)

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
            for passenger in new_passengers:
                random_passenger_data.append((passenger.passenger_id, passenger.start_station,
                                              passenger.destination_station, passenger.arrival_time))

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


passenger_manager = PassengerManager(stations, 5)  # 5 für normale Zeiten
passenger_manager.save_passenger_data_to_file('passenger_data1.csv')

# Lade die Daten aus der CSV-Datei
loaded_passenger_data = passenger_manager.load_passenger_data_from_file('passenger_data1.csv')

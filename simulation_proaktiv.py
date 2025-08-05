from datetime import datetime
from copy import deepcopy
from pulp import LpProblem, LpVariable, lpSum, LpBinary, LpMinimize, LpStatusOptimal, LpStatus
from math import exp
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import random
import csv

class Depot:
    def __init__(self, depot_id, vehicles):
        self.depot_id = depot_id
        self.vehicles = vehicles
        self.passengers = 0


class Station:
    def __init__(self, station_id, passengers, vehicles):
        self.station_id = station_id
        self.passengers = passengers
        self.vehicles = vehicles


class Vehicle:
    def __init__(self, vehicle_id, destination_station, arrival_time= 0, travel_time=0):
        self.vehicle_id = vehicle_id
        self.destination_station = destination_station
        self.arrival_time = arrival_time
        self.travel_time = travel_time
        self.passenger_ids = []

    def add_passenger(self, passenger_id):
        self.passenger_ids.append(passenger_id)

    def __str__(self):
        return (f"Vehicle(ID={self.vehicle_id}, "
                f"DestinationStation={self.destination_station}, "
                f"ArrivalTime={self.arrival_time}, "
                f"TravelTime={self.travel_time}, "
                f"Passengers={self.passenger_ids})")

    def __repr__(self):
        return self.__str__()

class Passenger:
    def __init__(self, passenger_id, start_station, destination_station, arrival_time):
        self.passenger_id = passenger_id
        self.start_station = start_station
        self.arrival_time = int(arrival_time)
        self.wait_time = 0
        self.destination_station = destination_station
        self.assignment_time = None

    def calculate_wait_time(self, current_time):
        # print(f"Passenger {self.passenger_id} - Arrival Time: {self.arrival_time}, current_time: {current_time}")
        self.wait_time = max(0, current_time - self.arrival_time)

    def get_wait_time(self):
        return self.wait_time


class DecisionState:
    def __init__(self, current_time, vehicle_position, passenger_counts, vehicle_counts):
        self.current_time = current_time
        self.vehicle_position = vehicle_position
        self.passenger_counts = passenger_counts
        self.vehicle_counts = vehicle_counts
        self.reposition_times = {}
        self.reposition_actions = {}


    def add_new_passenger(self, station_id, passenger_id):
        if station_id in self.passenger_counts:
            self.passenger_counts[station_id].append(passenger_id)
        else:
            self.passenger_counts[station_id] = [passenger_id]

class DRAPRT_MDP:
    def __init__(self, stations, vehicles_data, passengers, max_time, travel_time_matrix, capacity, alpha):
        self.stations = stations
        self.passengers = passengers
        self.vehicles_data = vehicles_data
        self.max_time = max_time
        self.travel_time_matrix = travel_time_matrix
        self.current_simulation_time = 360
        # Separate das Depot aus vehicles_data
        self.vehicles_data = {vehicle_id: vehicle for vehicle_id, vehicle in vehicles_data.items() if
                              isinstance(vehicle, Vehicle)}
        self.capacity = capacity
       # self.draprt_solver = DRAPRT_LP(self.stations, self.travel_time_matrix, self.capacity,  alpha)
        self.alpha = alpha

    def get_initial_state(self):

        initial_time = self.current_simulation_time
        initial_vehicle_position = {vehicle_id: self.vehicles_data[vehicle_id].destination_station for vehicle_id in
                                    self.vehicles_data}

        initial_passenger_counts = {station_id: [] for station_id in self.stations.keys()}

        initial_vehicle_counts = {station_id: sum(
            1 for vehicle in self.vehicles_data.values() if vehicle.destination_station == station_id)
            for station_id in self.stations.keys()}

        return DecisionState(initial_time, initial_vehicle_position, initial_passenger_counts, initial_vehicle_counts)

    def create_decision_state(self, current_time, vehicle_position=None, updated_state=None):
        passenger_counts = {}
        vehicle_counts = {}
        vehicle_positions = {}

        if vehicle_position is None:
            vehicle_position = {f'v{vehicle_id}': vehicle.destination_station for vehicle_id, vehicle in
                                self.vehicles_data.items()}

        for station_id in self.stations.keys():
            passenger_counts[station_id] = []  # Hier wird die Liste der Passagiere initialisiert

        # Erstelle die Fahrzeugpositionen
        vehicle_positions = {f'v{vehicle_id}': dest_station for vehicle_id, dest_station in vehicle_position.items()}

        vehicle_counts = self.get_available_vehicle_counts(updated_state, current_time)

        return DecisionState(current_time, vehicle_positions, passenger_counts, vehicle_counts)

    def find_available_vehicle_at_station(self, new_passenger_station , state):
        available_vehicles = []

        for vehicle_id, dest_station in state.vehicle_position.items():
            #print("Checking vehicle_id:", vehicle_id)
            #print("Current destination:", dest_station)
            if dest_station == new_passenger_station :
                #print("dest_station == new_passenger_station:",dest_station,new_passenger_station )
                vehicle_data = self.vehicles_data[vehicle_id]
                # Überprüfe, ob das Fahrzeug bereits am Zielort ist oder rechtzeitig ankommen kann
                if vehicle_data.arrival_time is None or vehicle_data.arrival_time <= state.current_time:
                   # print("vehicle_data.arrival_time(find):", vehicle_data.arrival_time)
                    #print("state.current_time(find):", state.current_time)
                    available_vehicles.append(vehicle_id)
       # print("available_vehicles:", available_vehicles)
        return available_vehicles

    def get_available_vehicle_counts(self, state, current_time):
        available_vehicle_counts = {}

        for station_id in self.stations.keys():
            available_vehicles = self.find_available_vehicle_at_station(station_id, state)
            available_vehicle_counts[station_id] = len(available_vehicles)

        return available_vehicle_counts


    def calculate_travel_time(self, from_station, to_station):
        return self.travel_time_matrix[from_station][to_station]


class ProactiveRepositionStrategy:
    def __init__(self, stations, travel_time_matrix, capacity,vehicles_data):
        self.stations = {station: data for station, data in stations.items() if data is not None}
        self.travel_time_matrix = travel_time_matrix
        self.capacity = capacity
        self.vehicles_data = vehicles_data


    def proactive_actions(self,state, new_passenger_station, passenger_stations, new_passenger_id):
        # Implementiere hier deine reaktive Repositionierungsstrategie
        reposition_actions = {}
        current_state = state
        #original_new_passenger_station = new_passenger_station
        repositioned_vehicle_arrival_times = {}
        next_time = state.current_time + 1
        repositioned_vehicles = {}
        #print("original_new_passenger_station:", original_new_passenger_station)


        # Keine verfügbaren Fahrzeuge an der Station für den neuen Passagier
        # Führe die reaktive Repositionierungsstrategie aus, um Verlegungsaktionen zu generieren
        # reposition_actions = self.generate_reactive_actions(state, original_new_passenger_station)
        reposition_actions = self.generate_proaktive_actions(state)

        # Füge die repositionierten Fahrzeuge zur Liste hinzu
        # repositioned_vehicles = list(reposition_actions.keys())#

        #repositioned_vehicles = reposition_actions


        # print("reactive_actions", reposition_actions )
        return reposition_actions

    def generate_proaktive_actions(self, state):

        #print("original_new_passenger_station before List Comprehension:", new_passenger_station)
        repositioned_vehicle_arrival_times = {}
        empty_vehicles = []

        # Überprüfen, welche Fahrzeuge gerade leer sind
        for vehicle_id, vehicle_station in state.vehicle_position.items():
            vehicle_data = self.vehicles_data[vehicle_id]
            # Überprüfe, ob das Fahrzeug bereits am Zielort ist oder rechtzeitig ankommen kann
            if vehicle_data.arrival_time is None or vehicle_data.arrival_time <= state.current_time :
                #print("state.current_time(emp)", state.current_time)
                #print("vehicle_data.arrival_time(emp):", vehicle_data.arrival_time)
                empty_vehicles.append(vehicle_id)
            #print(f"empty(pro)0", empty_vehicles)


        #print("empty_vehicles", empty_vehicles)
        if not empty_vehicles:
            return {}

        # Berechne die Reisezeit für jedes leere Fahrzeug zur neuen Passagierstation
        repositioning_decisions = {}
        travel_times = {}

        # Proaktive Repositionierung

        #print("Zeitpunkt:", state.current_time +1)
        #print("empty_vehicles2", empty_vehicles)
        empty_station = []

        # Finde leere Stationen
        for station_id, vehicle_count in state.vehicle_counts.items():
            if vehicle_count <= 0:
                empty_station.append(station_id)
        #print(f"empty_station :", empty_station)

        if empty_vehicles and empty_station:
            #print("empty_vehicles2", empty_vehicles)

            selected_vehicles2 = []
            selected_stations = []

            travel_times_proactive = {}
            for vehicle_id in empty_vehicles:
                for station_id in empty_station:
                    # Berechne die Reisezeit zwischen dem leeren Fahrzeug und der leeren Station
                    travel_time = self.travel_time_matrix[state.vehicle_position[vehicle_id]][station_id]
                    # Speichere die Reisezeit im Dictionary unter Verwendung einer Kombination von Fahrzeug-ID und Stations-ID
                    travel_times_proactive[(vehicle_id, station_id)] = travel_time
                    #print(f"travel_time(proaktive) {vehicle_id} -> {station_id}: {travel_time}")

                # Sortiere die Reisezeiten nach der Reisezeit und der Stationsnummer
            sorted_travel_times = sorted(travel_times_proactive.items(), key=lambda x: x[1])

            #print("sorted_travel_times:", sorted_travel_times)

            for (vehicle_id, selected_station), travel_time in sorted_travel_times:
                # Überprüfe, ob das Fahrzeug und die Station bereits ausgewählt wurden
                if vehicle_id not in selected_vehicles2 and selected_station not in selected_stations:
                    # Platziere das ausgewählte Fahrzeug an der ausgewählten Station
                    repositioning_decisions[vehicle_id] = selected_station
                    selected_vehicles2.append(vehicle_id)
                    selected_stations.append(selected_station)

                # Entferne die ausgewählten Fahrzeuge und Stationen aus den Listen der leeren Fahrzeuge und Stationen
            empty_vehicles = [vehicle_id for vehicle_id in empty_vehicles if vehicle_id not in selected_vehicles2]
            empty_station = [station_id for station_id in empty_station if station_id not in selected_stations]


        #print("repositioning_decisions:", repositioning_decisions)
        return repositioning_decisions





class SimulationManager:
    def __init__(self, mdp, reposition_strategy, vehicles_data, travel_time_matrix):
        self.mdp = mdp
        self.reposition_strategy = reposition_strategy
        self.passengers = passengers  # Hier sollten die Passagierdaten übergeben werden
        self.station_queues = {}
        self.stations = stations
        self.max_steps = None
        self.state = None
        self.history = []
        self.reposition_actions = {}
        self.new_passenger = None
        self.new_passenger_station = None
        self.passenger_destinations = {}
        self.vehicles_data = vehicles_data
        self.travel_time_matrix = travel_time_matrix
        self.vehicle_travel_times = {}
        self.updated_vehicle_positions = {}
        self.passenger_wait_time = []


    def create_new_passenger(self, passenger_id, station_id, destination_station,arrival_time):
        passenger = Passenger(passenger_id, station_id,destination_station,arrival_time)
        self.passengers[passenger_id] = passenger

        if station_id not in self.station_queues:
            self.station_queues[station_id] = []
        self.station_queues[station_id].append(passenger_id)

        return passenger

    def calculate_total_waiting_time(self, state):
        total_waiting_time = 0
        for station_id, passengers in state.passenger_counts.items():
            for passenger_id in passengers:
                passenger = self.passengers[passenger_id]
                if passenger_id.startswith('passenger'):
                    total_waiting_time += passenger.wait_time
                else:
                    vehicle_id = self.mdp.find_available_vehicle_at_station(station_id, state)
                    if vehicle_id:
                        waiting_time = self.mdp.calculate_waiting_time(passenger_id, vehicle_id)
                        total_waiting_time += waiting_time
        return total_waiting_time

    def calculate_average_waiting_time_per_station(self, state):
        average_waiting_times = {}
        for station_id, passengers in state.passenger_counts.items():
            total_waiting_time = 0
            total_passengers = 0

            for passenger_id in passengers:
                passenger = self.passengers[passenger_id]
                total_waiting_time += passenger.wait_time
                total_passengers += 1

            if total_passengers > 0:
                average_waiting_times[station_id] = total_waiting_time / total_passengers
            else:
                average_waiting_times[
                    station_id] = 0  # Setzen Sie die Wartezeit auf 0, wenn keine Passagiere an dieser Station warten

            # print("total_passengers at Station", station_id, ":", total_passengers)

        return average_waiting_times

    def calculate_passenger_waiting_times(self, state):
        waiting_passenger = {}
        for station_id, passengers in state.passenger_counts.items():
            for passenger_id in passengers:
                passenger = self.passengers.get(passenger_id)  # Zugriff auf Passagierdaten
                if passenger is not None:
                    passenger.calculate_wait_time(state.current_time)
                    individual_waiting_time = passenger.get_wait_time()
                    waiting_passenger[passenger_id] = individual_waiting_time
                    # print(f"Wartezeit von Passagier {passenger_id} : {individual_waiting_time} Minuten")

        return waiting_passenger

    def calculate_total_reposition_time(self, vehicle_id):
        total_reposition_time = 0
        for time in self.reposition_times_history:
            if vehicle_id in time:
                total_reposition_time += time[vehicle_id]
        return total_reposition_time

    def match_passengers_to_vehicles(self, state):
        #print("------------------------------------------------------------------------------------------------")
        #print("matching_time", state.current_time)
        #for vehicle_id, vehicle_obj in self.vehicles_data.items():
            #print(f"matching{vehicle_id}: {vehicle_obj}")

        updated_state = deepcopy(state)
        unassigned_passengers = []
        repositioned_vehicle_arrival_times = {}
        assigned_passenger_count = 0

        for station_id, passengers in updated_state.passenger_counts.items():
            # print("Passagieranzahlen(match):", updated_state.passenger_counts)
            # Überprüfe, ob die Station im Dictionary self.stations vorhanden ist
            if station_id in self.stations:
                for passenger_id in passengers:
                    passenger_objects = [self.passengers[passenger_id] for passenger_id in passengers]
                    sorted_passengers = sorted(passenger_objects, key=lambda passenger: passenger.get_wait_time(),
                                               reverse=True)
                    # print("sorted_passengers ", sorted_passengers )
                    for passenger_obj in sorted_passengers:
                        passenger_id = passenger_obj.passenger_id
                        passenger = self.passengers[passenger_id]
                        passenger_destination = passenger.destination_station
                        available_vehicles = self.mdp.find_available_vehicle_at_station(station_id, updated_state)
                        # print("available_vehicles(match)", available_vehicles)
                        if available_vehicles:
                            vehicle_id = available_vehicles[0]

                            #passenger_destination = self.passenger_destinations.get(passenger_id)


                            if passenger_destination:
                                travel_time = self.travel_time_matrix[station_id][passenger_destination]
                                vehicle_data = self.vehicles_data[vehicle_id]
                                vehicle_data.destination_station = passenger_destination
                                vehicle_data.travel_time = travel_time
                                vehicle_data.arrival_time = updated_state.current_time + travel_time
                                #updated_state.vehicle_position[vehicle_id] = passenger_destination
                                #print("state.current_time ,travel_time", updated_state.current_time, travel_time)
                                #print("vehicle_data.arrival_time", vehicle_data.arrival_time)
                                assigned_passenger_count += 1

                                self.assign_passenger_to_vehicle(passenger, vehicle_id, updated_state,
                                                                 state.current_time)

                                # Speichern  die aktualisierte Ankunftszeit für das umpositionierte Fahrzeug
                                repositioned_vehicle_arrival_times[vehicle_id] = vehicle_data.arrival_time

                                updated_state.vehicle_position[vehicle_id] = passenger_destination



                            # print("random_destination", random_destination)
                            # print(f"vehicle_data.arrival_time{vehicle_id}:", vehicle_data.arrival_time)
                            # print("Match:", state.current_time)
                            print( f"Passagier {passenger_id} wurde dem repositionierten Fahrzeug {vehicle_id} zugewiesen.{updated_state.current_time}")

                            #available_vehicles.remove(vehicle_id)

                        else:
                            unassigned_passengers.append(passenger_id)
                            # print("unassigned_passengers ", unassigned_passengers)

                    # Entferne zugewiesene Passagiere von der Station

                    updated_state.passenger_counts[station_id] = [
                        passenger_id for passenger_id in updated_state.passenger_counts[station_id]
                        if passenger_id in unassigned_passengers
                    ]

        return updated_state, assigned_passenger_count

    def assign_passenger_to_vehicle(self, passenger, vehicle_id, state, assignment_time):
        vehicle_data = self.mdp.vehicles_data[vehicle_id]
        passenger.wait_time = max(0, state.current_time - passenger.arrival_time)
        passenger.vehicle_assigned = True
        passenger.assignment_time = assignment_time
        vehicle_data.passenger_ids.append(passenger.passenger_id)
        # state.passenger_counts[vehicle_data.destination_station].append(passenger.passenger_id)


    def calculate_reward(self, total_waiting_time, total_travel_time, alpha):
        reward = total_waiting_time + alpha * total_travel_time
        return reward

    def read_and_add_new_passengers(self, state, next_time):
        self.state.current_time = next_time
        new_passengers = []

        initial_state = deepcopy(state)

        with open("passenger_data0.csv", 'r', newline='') as csvfile:
            csv_reader = csv.reader(csvfile)
            for passenger_id, start_station, destination_station, arrival_time in csv_reader:
                if int(arrival_time) == next_time:
                    new_passengers.append((passenger_id, start_station, destination_station, arrival_time))

        for passenger_id, start_station, destination_station, arrival_time in new_passengers:
            new_passenger = self.create_new_passenger(passenger_id, start_station, destination_station,int(arrival_time))
            new_passenger.calculate_wait_time(next_time)
            initial_state.passenger_counts[start_station].append(passenger_id)

        return initial_state, new_passengers

    def action_state(self, matched_state, next_time, new_passengers):

        state = deepcopy(matched_state)

        #print("------------------------------------------------------------------------------------------------")
        #print("action_time", state.current_time)
        #for vehicle_id, vehicle_obj in self.vehicles_data.items():
            #print(f"action_time{vehicle_id}: {vehicle_obj}")

        passenger_stations = []
        new_passenger_id = None
        new_passenger_station = None

        for passenger_id, start_station, destination_station , arrival_time in new_passengers:
            passenger_stations.append(start_station)
            new_passenger_station = start_station
            new_passenger_id = passenger_id

        if new_passenger_station and destination_station :
            # state.passenger_counts[new_passenger_station].append(new_passenger_id)
            self.passenger_destinations[passenger_id] = destination_station
            # print(f"{new_passenger_id}", passenger_destination)
            # print("state.passenger_counts", state.passenger_counts)



        vehicle_stations = {}  # Ein Dictionary, um die Werte für jedes Fahrzeug zu speichern

        for vehicle_id, station in state.vehicle_position.items():
            vehicle_stations[vehicle_id] = station
            # print(f"{vehicle_id}: {station}")

        # Schritt 2: Bestimmen der Repositionierungsaktionen basierend auf dem aktuellen Zustand

        reposition_actions = {}

        if new_passenger_station is not None:
            reposition_actions = self.reposition_strategy.proactive_actions(state, passenger_stations,
                                                                             new_passenger_station,
                                                                             new_passenger_id)

        if reposition_actions is None:
            reposition_actions = {}

        # Schritt 3: Aktualisieren der Fahrzeugpositionen basierend auf den Repositionsaktionen
        updated_vehicle_positions = dict(state.vehicle_position)
        updated_vehicle_travel_times = {}  # Ein neues Dictionary für die aktualisierten Reisezeiten
        total_travel_time = 0
        reposition_times = {}

        for vehicle_id, new_station_id in reposition_actions.items():
            updated_vehicle_positions[vehicle_id] = new_station_id

            # Berechne die aktualisierte Reisezeit und aktualisiere sie
            travel_time = self.travel_time_matrix[vehicle_stations[vehicle_id]][new_station_id]
            reposition_times[vehicle_id] = travel_time

            # Aktualisiere auch die Fahrzeugdaten, wenn nötig
            vehicle_data = self.vehicles_data[vehicle_id]
            vehicle_data.destination_station = new_station_id
            vehicle_data.arrival_time = next_time + travel_time
            vehicle_data.travel_time = travel_time
            total_travel_time += travel_time


        # Schritt 4: Erstellen eines aktualisierten Zustands (Kopie des aktuellen Zustands)
        updated_state = deepcopy(state)

        # Schritt 6: Aktualisieren der Anzahl der verfügbaren Fahrzeuge an den Stationen

        updated_vehicle_counts = {
            station_id: len([
                vehicle_id
                for vehicle_id, dest_station in updated_vehicle_positions.items()
                if dest_station == station_id
            ])
            for station_id in matched_state.passenger_counts.keys()
        }

        # Schritt 8: Erstellen des neuen Zustands

        new_state = DecisionState(next_time, updated_vehicle_positions, updated_state.passenger_counts,
                                  updated_vehicle_counts)

        new_state.reposition_times = reposition_times

        new_state.reposition_actions = reposition_actions

        new_state.passenger_list = state.passenger_counts

        return new_state

    def run_simulation(self):
        total_assigned_passengers = 0
        self.average_waiting_history = []
        self.reposition_times_history = []
        self.passenger_waiting_history = []
        self.initial_data = []
        passenger_total_waiting_time = {}
        passenger_max_waiting_time = {}
        self.passenger_waiting_times = {}
        total_waiting_times = []
        rewards = []
        time_points = []
        passenger_data = []

        self.state = self.mdp.get_initial_state()

        for step in range(self.max_steps):
            next_time = self.state.current_time + 1

            initial_state, new_passengers = self.read_and_add_new_passengers(self.state, next_time)
            if new_passengers:
                self.initial_data.append(initial_state)

            print("---------------------------initial_state-------------------------------------")
            print(f"Zeitpunkt {initial_state.current_time}:")
            print("Passagieranzahlen:", initial_state.passenger_counts)


            for station_id, passengers in initial_state.passenger_counts.items():
                for passenger_id in passengers:
                    passenger = self.passengers[passenger_id]
                    # print(f"Überprüfung des Passagiers {passenger_id}: Ankunftszeit = {passenger.arrival_time}, Aktuelle Zeit = {state.current_time}")
                    passenger.calculate_wait_time(initial_state.current_time)
                    individual_waiting_time = passenger.get_wait_time()
                    self.passenger_wait_time.append((passenger_id, individual_waiting_time))
                    # print(f"Wartezeit von Passagier {passenger_id} : {individual_waiting_time} Minuten")

                    if passenger_id not in self.passenger_waiting_times:
                        self.passenger_waiting_times[passenger_id] = []
                    self.passenger_waiting_times[passenger_id].append(individual_waiting_time)

            matched_state, assigned_passenger_count = self.match_passengers_to_vehicles(initial_state)

            total_assigned_passengers += assigned_passenger_count

            print("---------------------------matched_state-------------------------------------")
            print(f"Zeitpunkt {matched_state.current_time}:")
            print("Fahrzeugpositionen:", matched_state.vehicle_position)
            print("Passagieranzahlen:", matched_state.passenger_counts)
            print(f"Anzahl der Fahrzeuge an den Stationen:", matched_state.vehicle_counts)
            print(f"machting:",assigned_passenger_count)


            if new_passengers:
                new_state = self.action_state(matched_state, next_time, new_passengers)

                print("---------------------------action_state-------------------------------------")
                print(f"Zeitpunkt {new_state.current_time}:")
                print("reposition_actions:", new_state.reposition_actions)
                print("Fahrzeugpositionen:", new_state.vehicle_position)
                print("Passagieranzahlen:", new_state.passenger_counts)
                print(f"Anzahl der Fahrzeuge an den Stationen:", new_state.vehicle_counts)


                self.history.append(deepcopy(new_state))

                self.state = new_state

            else:

                self.state = matched_state
            # self.state = new_state

            # Nachdem alle Zeitschritte durchlaufen wurden, gebe die maximale Wartezeit für jeden Passagier aus
        passenger_max_waiting_time = {}
        for passenger_id, waiting_times in self.passenger_waiting_times.items():
            passenger_max_waiting_time[passenger_id] = max(waiting_times)
        print(
            "----------------------Ergebnisse---------------------------------------------------------------")
        for passenger_id, max_waiting_time in passenger_max_waiting_time.items():
            total_waiting_times.append((passenger_id, max_waiting_time))
            print(f"Maximale Wartezeit von Passagier {passenger_id}: {max_waiting_time} Minuten")

        print(f"Gesamtzahl der gematchten Passagiere über alle Schritte: {total_assigned_passengers}")

        return self.history, self.average_waiting_history, self.passenger_waiting_times, total_waiting_times, rewards, time_points, self.passenger_wait_time, self.initial_data


    def simulation_results(self):

        self.total_travel_times_per_timepoint = []
        self.decision_point = []
        self.reward_history = []
        total_travel_time_sum = 0
        total_reposition_actions_count = 0

        for initial_state, state in zip(self.initial_data, self.history):
            if initial_state.current_time == state.current_time:
                #print("----------------------Ergebnis---------------------------------------------------------------")
                #print("Zeitpunkt:", state.current_time)
                #print("Passenger(matching)", initial_state.passenger_counts)
                #print("Passagieranzahlen:", state.passenger_counts)
                #print("reposition_actions:", state.reposition_actions)
                #print("Fahrzeugposition", state.vehicle_position)
                #print(f"Anzahl der Fahrzeuge an den Stationen:", state.vehicle_counts)

                total_travel_time = 0
                for vehicle_id, reposition_time in state.reposition_times.items():
                    print(f"Fahrzeug {vehicle_id}: Repositionierungszeit = {reposition_time} Minuten")
                    total_travel_time += reposition_time
                self.total_travel_times_per_timepoint.append(total_travel_time)
                # print("Gesamtreisezeit für diesen Zustand:", total_travel_time)
                total_travel_time_sum += total_travel_time

                total_reposition_actions_count = len(self.total_travel_times_per_timepoint)

                # Berechnen der Durchschnittswerte außerhalb der Schleife
            average_travel_time = total_travel_time_sum / total_reposition_actions_count if total_reposition_actions_count > 0 else 0
            print(
                "----------------------Ergebnisse---------------------------------------------------------------")
            print("Gesamtreisezeit aller Zustände:", total_travel_time_sum)
            print("Gesamtzahl der Repositionsaktionen:", total_reposition_actions_count)
            print("Durchschnittliche Reisezeit:", average_travel_time)

            print(
                "----------------------Ergebnisse---------------------------------------------------------------")

            # print("Durchschnittliche Wartezeit der Passagiere:", average_waiting_time)
            print("Durchschnittliche Gesamtreisezeit:", average_travel_time)



    def run_simulation_2(self):
        # self.history = []  # Speichern  die Durchschnittswartezeiten pro Station für jeden Zeitschritt
        self.average_waiting_history = []
        self.reposition_times_history = []
        self.passenger_waiting_history = []
        self.initial_data = []
        passenger_total_waiting_time = {}
        passenger_max_waiting_time = {}
        self.passenger_waiting_times = {}
        total_waiting_times = []
        rewards = []
        time_points = []
        passenger_data = []

        self.state = self.mdp.get_initial_state()

        for step in range(self.max_steps):
            next_time = self.state.current_time + 1

            initial_state, new_passengers = self.read_and_add_new_passengers(self.state, next_time)
            if new_passengers:
                self.initial_data.append(initial_state)

            for station_id, passengers in initial_state.passenger_counts.items():
                for passenger_id in passengers:
                    passenger = self.passengers[passenger_id]
                    # print(f"Überprüfung des Passagiers {passenger_id}: Ankunftszeit = {passenger.arrival_time}, Aktuelle Zeit = {state.current_time}")
                    passenger.calculate_wait_time(initial_state.current_time)
                    individual_waiting_time = passenger.get_wait_time()
                    self.passenger_wait_time.append((passenger_id, individual_waiting_time))
                    #print(f"Wartezeit von Passagier {passenger_id} : {individual_waiting_time} Minuten")

                    if passenger_id not in self.passenger_waiting_times:
                        self.passenger_waiting_times[passenger_id] = []
                    self.passenger_waiting_times[passenger_id].append(individual_waiting_time)


            matched_state = self.match_passengers_to_vehicles(initial_state)


            if new_passengers:
                new_state = self.action_state(matched_state, next_time, new_passengers)

                #print("---------------------------action_state-------------------------------------")
                #print(f"Zeitpunkt {new_state.current_time}:")
                #print("reposition_actions:", new_state.reposition_actions)
                #print("Fahrzeugpositionen:", new_state.vehicle_position)
                #print("Passagieranzahlen:", new_state.passenger_counts)
                #print(f"Anzahl der Fahrzeuge an den Stationen:", new_state.vehicle_counts)
                self.history.append(deepcopy(new_state))

                self.state = new_state


                total_travel_time = 0  # Gesamtreisezeit
                reposition_times = {}
                for vehicle_id, reposition_time in new_state.reposition_times.items():
                    # print(f"Fahrzeug {vehicle_id}: Repositionierungszeit = {reposition_time} Minuten")
                    total_travel_time += reposition_time
                    reposition_times[vehicle_id] = reposition_time

                average_waiting_times = self.calculate_average_waiting_time_per_station(self.state)
                self.average_waiting_history.append(average_waiting_times)
                # print("average_waiting_times:", average_waiting_times)

                # Berechne die gesamte Wartezeit der Kunden für diesen Zeitpunkt
                total_waiting_time = self.calculate_total_waiting_time(self.state)
                # print("Gesamte Wartezeit der Kunden:", total_waiting_time)

                if new_state.reposition_actions:
                    time_points.append(new_state.current_time)
                    alpha = 0.5  # Stellen Sie sicher, dass Sie den richtigen Wert für alpha haben
                    reward = self.calculate_reward(total_waiting_time, total_travel_time, alpha)
                    # print(f"Zeitpunkt {self.state.current_time}:")
                    # print("Gesamte Wartezeit der Kunden:", total_waiting_time)
                    # print("total_travel_time:", total_travel_time)
                    # print(f"Belohnung zur Zeit {self.state.current_time}: {reward}")
                    rewards.append(reward)

            else:

                self.state = matched_state
            #self.state = new_state

            # Nachdem alle Zeitschritte durchlaufen wurden, gebe die maximale Wartezeit für jeden Passagier aus
        passenger_max_waiting_time = {}
        for passenger_id, waiting_times in self.passenger_waiting_times.items():
            passenger_max_waiting_time[passenger_id] = max(waiting_times)

        for passenger_id, max_waiting_time in passenger_max_waiting_time.items():
            total_waiting_times.append((passenger_id, max_waiting_time))
            #print(f"Maximale Wartezeit von Passagier {passenger_id}: {max_waiting_time} Minuten")


        return self.history, self.average_waiting_history, self.passenger_waiting_times, total_waiting_times, rewards, time_points, self.passenger_wait_time, self.initial_data






max_steps =15# Anzahl der Simulationsschritte
max_time = 15

stations = {
    "n0": Depot("n0", ["v1", "v2", "v3", "v4", "v5"]),
    "n1": Station("n1", [], []),
    "n2": Station("n2", [], []),
    "n3": Station("n3", [], []),
    "n4": Station("n4", [], []),
    "n5": Station("n5", [], []),
    "n6": Station("n5", [], [])

}

vehicles_data = {
    "v1": Vehicle("v1", "n0"),
    "v2": Vehicle("v2", "n0"),
    "v3": Vehicle("v3", "n0"),
    "v4": Vehicle("v4", "n0"),
    "v5": Vehicle("v5", "n0")

}

passengers = {

}

capacity = {
    "n0": 5,
    "n1": 3,
    "n2": 3,
    "n3": 3,
    "n4": 3,
    "n5": 3,
    "n6": 3
}

# Beispiel für eine Reisezeit-Matrix
travel_time_matrix = {
    'n0': {'n0': 0, 'n1': 3, 'n2': 6, 'n3': 9, 'n4': 12, 'n5': 15,'n6': 18},
    'n1': {'n0': 3, 'n1': 0, 'n2': 3, 'n3': 6, 'n4': 9, 'n5': 12,'n6': 15},
    'n2': {'n0': 6, 'n1': 3, 'n2': 0, 'n3': 3, 'n4': 6, 'n5': 9,'n6': 12},
    'n3': {'n0': 9, 'n1': 6, 'n2': 3, 'n3': 0, 'n4': 3, 'n5': 6,'n6': 9},
    'n4': {'n0': 12, 'n1': 9, 'n2': 6, 'n3':3 , 'n4': 0, 'n5': 3,'n6': 6},
    'n5': {'n0': 15, 'n1': 12, 'n2': 9, 'n3': 6, 'n4': 3, 'n5': 0,'n6': 3},
    'n6': {'n0': 18, 'n1': 15, 'n2': 12, 'n3': 9, 'n4': 6, 'n5': 3,'n6': 0}
}




alpha = 0.6

# Erstellen Sie eine Instanz der DRAPRT_MDP-Klasse
mdp = DRAPRT_MDP(stations, vehicles_data, passengers, max_time, travel_time_matrix, capacity,alpha)
reposition_strategy = ProactiveRepositionStrategy(stations, travel_time_matrix, capacity,vehicles_data)

# Initialisierung des SimulationManagers
simulation_manager = SimulationManager(mdp, reposition_strategy, vehicles_data, travel_time_matrix)
simulation_manager.max_steps = max_steps  # Setzen Sie die max_steps-Eigenschaft
state = mdp.get_initial_state()
matched_state = mdp.get_initial_state()
#print("Initialer Zustand:")
#print("Fahrzeugpositionen:", state.vehicle_position)
#print("Passagieranzahlen:", state.passenger_counts)
#print('------------------------------------------------------------------------------------------------')

# Fdie Simulation durch
simulation_manager.run_simulation()
#simulation_manager.simulation_results()
#simulation_manager.simulation_results2()

#simulation_manager.visualize_waiting_passenger()

#simulation_manager.visualize_average_waiting_times()
#simulation_manager.visualize_average_waiting_times2()

#simulation_manager.visualize_rewards()
#simulation_manager.visualize_rewards2()

#simulation_manager.visualize_reposition_times()


from system import DecisionState
from system import Passenger
from copy import deepcopy
from instance import stations,vehicles_data, passengers, capacity,travel_time_matrix
import csv

class SimulationManager:
    def __init__(self, mdp, reposition_strategy, vehicles_data, travel_time_matrix):
        self.mdp = mdp
        self.reposition_strategy = reposition_strategy
        self.passengers = passengers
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

    def create_new_passenger(self, passenger_id, station_id, destination_station,arrival_time):
        passenger = Passenger(passenger_id, station_id,destination_station,arrival_time,)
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
                    station_id] = 0  # Setzen die Wartezeit auf 0, wenn keine Passagiere an dieser Station warten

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
        updated_state = deepcopy(state)
        unassigned_passengers = []
        repositioned_vehicle_arrival_times = {}
        passenger_travel_times = {}
        assigned_passenger_count = 0
        updated_state.passenger_travel_times = passenger_travel_times

        for station_id, passengers in updated_state.passenger_counts.items():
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


                            if passenger_destination:
                                travel_time = self.travel_time_matrix[station_id][passenger_destination]
                                vehicle_data = self.vehicles_data[vehicle_id]
                                vehicle_data.destination_station = passenger_destination
                                vehicle_data.travel_time = travel_time
                                vehicle_data.arrival_time = updated_state.current_time + travel_time
                                passenger_travel_times[vehicle_id] = travel_time
                                assigned_passenger_count += 1
                                #updated_state.vehicle_position[vehicle_id] = passenger_destination
                                #print("state.current_time ,travel_time", updated_state.current_time, travel_time)
                                #print("vehicle_data.arrival_time", vehicle_data.arrival_time)


                                self.assign_passenger_to_vehicle(passenger, vehicle_id, updated_state,
                                                                 state.current_time)

                                # Speichern die aktualisierte Ankunftszeit für das repositionierte Fahrzeug
                                repositioned_vehicle_arrival_times[vehicle_id] = vehicle_data.arrival_time

                                updated_state.vehicle_position[vehicle_id] = passenger_destination

                            """
                            #Aktualisieren die Ankunftszeit des Fahrzeugs
                            vehicle_data = self.vehicles_data[vehicle_id]
                            vehicle_data.arrival_time = state.current_time + travel_time

                            self.assign_passenger_to_vehicle(passenger, vehicle_id, updated_state, state.current_time)

                            # Speichern die aktualisierte Ankunftszeit für das umpositionierte Fahrzeug
                            repositioned_vehicle_arrival_times[vehicle_id] = vehicle_data.arrival_time

                            updated_state.vehicle_position[vehicle_id] = passenger_destination
                             """
                            # print("random_destination", random_destination)
                            # print(f"vehicle_data.arrival_time{vehicle_id}:", vehicle_data.arrival_time)
                            # print("Match:", state.current_time)
                            #print( f"Passagier {passenger_id} wurde dem repositionierten Fahrzeug {vehicle_id} zugewiesen.{updated_state.current_time}")

                            #available_vehicles.remove(vehicle_id)

                        else:
                            unassigned_passengers.append(passenger_id)
                            # print("unassigned_passengers ", unassigned_passengers)

                    # Entferne zugewiesene Passagiere von der Station

                    updated_state.passenger_counts[station_id] = [
                        passenger_id for passenger_id in updated_state.passenger_counts[station_id]
                        if passenger_id in unassigned_passengers
                    ]

        return updated_state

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

        with open("passenger_data1.csv", 'r', newline='') as csvfile:
            csv_reader = csv.reader(csvfile)
            for passenger_id, start_station, destination_station, arrival_time in csv_reader:
                if int(arrival_time) == next_time:
                    new_passengers.append((passenger_id, start_station, destination_station, arrival_time))

        for passenger_id, start_station, destination_station, arrival_time in new_passengers:
            new_passenger = self.create_new_passenger(passenger_id, start_station, destination_station,
                                                      int(arrival_time))
            new_passenger.calculate_wait_time(next_time)
            initial_state.passenger_counts[start_station].append(passenger_id)

        return initial_state, new_passengers

    def action_state(self, matched_state, next_time, new_passengers):

        state = deepcopy(matched_state)

        passenger_stations = []
        new_passenger_id = None
        new_passenger_station = None
        passenger_info = []

        existing_passenger_ids = [pid for passengers in state.passenger_counts.values() for pid in passengers]

        for passenger_id, start_station, destination_station, arrival_time in new_passengers:
            passenger_stations.append(start_station)
            new_passenger_station = start_station
            new_passenger_id = passenger_id

            if passenger_id in existing_passenger_ids:
                passenger_info.append((start_station, arrival_time, passenger_id))

        passenger_info.sort(key=lambda x: x[1])
        # print("passenger_info", passenger_info)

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
            reposition_actions = self.reposition_strategy.reposition_actions(state, passenger_info,passenger_stations,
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

            # Aktualisiere  die Fahrzeugdaten
            vehicle_data = self.vehicles_data[vehicle_id]
            vehicle_data.destination_station = new_station_id
            vehicle_data.arrival_time = next_time + travel_time
            vehicle_data.travel_time = travel_time
            total_travel_time += travel_time

        #for vehicle_id, vehicle_obj in self.vehicles_data.items():
            #print("-----------------------------------Reposition------------------------------------------------------")
            #print(f"{vehicle_id}: {vehicle_obj}")

            # Addiere die Reisezeit zum Gesamtwert
            # print(f"Repositionierungs_zeit{vehicle_id}:", travel_time)
            # Debugging-Statement: Überprüfe die Aktualisierung von reposition_times
            # print(f"Fahrzeug {vehicle_id}: Repositionierungszeit = {travel_time} Minuten")

        # print("Gesamte Traveltime der Fahrzeuge:", total_travel_time)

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
        self.average_waiting_history = []
        self.reposition_times_history = []
        self.passenger_waiting_history = []
        self.initial_data = []
        self.peak_passenger_wait_time = []
        self.passenger_wait_time = []
        self.passenger_waiting_times = {}
        self.peak_passenger_waiting_times = {}
        self.total_waiting_times = []
        self.peak_total_waiting_times = []
        self.match_history = []
        rewards = []
        time_points = []
        passenger_data = []

        self.state = self.mdp.get_initial_state()

        for step in range(self.max_steps):
            next_time = self.state.current_time + 1
            if next_time > max_steps:
                break

            next_time = self.state.current_time + 1

            initial_state, new_passengers = self.read_and_add_new_passengers(self.state, next_time)
            if new_passengers:
                self.initial_data.append(initial_state)

            for station_id, passengers in initial_state.passenger_counts.items():
                for passenger_id in passengers:
                    passenger = self.passengers[passenger_id]
                    arrival_time = passenger.arrival_time
                    passenger.calculate_wait_time(initial_state.current_time)
                    individual_waiting_time = passenger.get_wait_time()
                    self.passenger_wait_time.append((passenger_id, individual_waiting_time))

                    if 7 * 60 <= arrival_time < 9 * 60 or 17 * 60 <= arrival_time < 19 * 60:
                        self.peak_passenger_wait_time.append((passenger_id, individual_waiting_time))
                        if passenger_id not in self.peak_passenger_waiting_times:
                            self.peak_passenger_waiting_times[passenger_id] = []
                        self.peak_passenger_waiting_times[passenger_id].append(individual_waiting_time)

                    if passenger_id not in self.passenger_waiting_times:
                        self.passenger_waiting_times[passenger_id] = []
                    self.passenger_waiting_times[passenger_id].append(individual_waiting_time)
                    #print(f"Maximale Wartezeit von Passagier {passenger_id}: {individual_waiting_time} Minuten")


            matched_state = self.match_passengers_to_vehicles(initial_state)
            #print("passenger_travel_times", matched_state.passenger_travel_times)
            self.match_history.append(matched_state)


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
                    alpha = 0.3
                    reward = self.calculate_reward(total_waiting_time, total_travel_time, alpha)
                    rewards.append(reward)

            else:

                self.state = matched_state
            #self.state = new_state

            # Nachdem alle Zeitschritte durchlaufen wurden, die maximale Wartezeit für jeden Passagier
        passenger_max_waiting_time = {}
        for passenger_id, waiting_times in self.passenger_waiting_times.items():
            passenger_max_waiting_time[passenger_id] = max(waiting_times)

        for passenger_id,max_waiting_time in passenger_max_waiting_time.items():
            self.total_waiting_times.append((passenger_id, max_waiting_time))
            #print(f"Maximale Wartezeit von Passagier {passenger_id}: {max_waiting_time} Minuten")

        peak_passenger_max_waiting_time = {}
        for passenger_id, waiting_times_2 in self.peak_passenger_waiting_times.items():
            peak_passenger_max_waiting_time[passenger_id] = max(waiting_times_2 )

        for passenger_id, max_waiting_time_2 in peak_passenger_max_waiting_time.items():
            self.peak_total_waiting_times.append((passenger_id, max_waiting_time_2))




        return self.history, self.average_waiting_history, self.passenger_waiting_times, self.total_waiting_times, rewards, time_points, \
               self.passenger_wait_time, self.initial_data, self.peak_total_waiting_times, self.match_history

max_steps = 120  # Anzahl der Simulationsschritte
alpha = 0.3



from system import Depot
from system import Station
from system import Vehicle
from system import DecisionState
from system import Passenger
from system  import DRAPRT_MDP
from copy import deepcopy
import random

class ReactiveRepositionStrategy:
    def __init__(self, stations, travel_time_matrix, capacity,vehicles_data):
        self.stations = {station: data for station, data in stations.items() if data is not None}
        self.travel_time_matrix = travel_time_matrix
        self.capacity = capacity
        self.vehicles_data = vehicles_data


    def reactive_actions(self, state, new_passenger_station):
        # Implementiere hier deine reaktive Repositionierungsstrategie
        reposition_actions = {}
        current_state = state
        #original_new_passenger_station = new_passenger_station
        repositioned_vehicle_arrival_times = {}
        next_time = state.current_time + 1
        repositioned_vehicles = {}
        #print("original_new_passenger_station:", original_new_passenger_station)

        # Schritt 2: Überprüfen der Verfügbarkeit von Fahrzeugen an der Station für neue Passagiere
        available_vehicles = mdp.find_available_vehicle_at_station(new_passenger_station, state)
        #print("new_passenger_station100:", new_passenger_station)
        #print("available_vehicles(Reposition):", available_vehicles)

        if not available_vehicles:

            # Keine verfügbaren Fahrzeuge an der Station für den neuen Passagier
            # Führe die reaktive Repositionierungsstrategie aus, um Verlegungsaktionen zu generieren
            # reposition_actions = self.generate_reactive_actions(state, original_new_passenger_station)
            reposition_actions = self.generate_reactive_actions(state, new_passenger_station)

            # Füge die repositionierten Fahrzeuge zur Liste hinzu
            # repositioned_vehicles = list(reposition_actions.keys())#

            #repositioned_vehicles = reposition_actions

            # Führe die Verlegungsaktionen aus
            for vehicle_id in reposition_actions:
                # print("repositioned_vehicles:", reposition_actions)
                travel_time = self.travel_time_matrix[state.vehicle_position[vehicle_id]][
                    new_passenger_station]
                arrival_time = next_time + travel_time  # Update arrival time based on travel time
                repositioned_vehicle_arrival_times[vehicle_id] = arrival_time
                #print("repositioned_vehicle_arrival_times[vehicle_id]", arrival_time)

                # Directly update the vehicle's arrival time
                vehicle_data = self.vehicles_data[vehicle_id]
                vehicle_data.arrival_time = arrival_time
                vehicle_data.travel_time = travel_time
                #print(f" travel_time(update){vehicle_id}: ", travel_time)
                #print(" arrival_time(update): ",  arrival_time)

            for vehicle_id, new_destination in reposition_actions.items():
                current_state.vehicle_position[vehicle_id] = new_destination


       # print("reactive_actions", reposition_actions )
        return reposition_actions

    def generate_reactive_actions(self, state, new_passenger_station):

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


        #print("empty_vehicles", empty_vehicles)
        if not empty_vehicles:
            return {}

        # Berechne die Reisezeit für jedes leere Fahrzeug zur neuen Passagierstation
        repositioning_decisions = {}
        travel_times = {}
        if new_passenger_station:
            for vehicle_id in empty_vehicles:
                travel_time = self.travel_time_matrix[state.vehicle_position[vehicle_id]][new_passenger_station]
                travel_times[vehicle_id] = travel_time
                #print(f" travel_time(update): ",travel_times)

            # Wähle das Fahrzeug mit der kürzesten Reisezeit aus
            shortest_travel_time = min(travel_times.values())
            shortest_travel_time_vehicles = [vehicle_id for vehicle_id, time in travel_times.items() if
                                             time == shortest_travel_time]
            #print("shortest_travel_time_vehicle:", shortest_travel_time_vehicles)

            # Wähle das Fahrzeug mit der niedrigsten Fahrzeug-ID aus den kürzesten aus
            selected_vehicle = max(shortest_travel_time_vehicles)

            # Entferne das ausgewählte Fahrzeug aus der Liste der leeren Fahrzeuge
            empty_vehicles.remove(selected_vehicle)

            # Platziere das ausgewählte Fahrzeug an der ursprünglichen neuen Passagierstation
            repositioning_decisions[selected_vehicle] = new_passenger_station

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

        #print("repositioning_decisions:", repositioning_decisions)
        return repositioning_decisions



class SimulationManager:
    def __init__(self, mdp, passengers, reposition_strategy, vehicles_data, travel_time_matrix):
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

    def generate_random_new_passenger(self, next_time):
        new_stations = [station for station in self.stations if
                        station != "n0"]
        # Stochastisch neuen Passagier erstellen
        if random.random() < 0.3:  # Zum Beispiel 30% Wahrscheinlichkeit, dass ein neuer Passagier erscheint
            new_passenger_station = random.choice(new_stations)  # Zufällige Auswahl einer Station
            new_passenger_id = f'passenger_{len(self.passengers) + 1}'  # Neuer Passagier-ID
            # self.create_new_passenger(new_passenger_id, new_passenger_station, next_time)
            return new_passenger_id, new_passenger_station
        else:
            return None, None  # Kein neuer Passagier in diesem Zeitschritt

    def create_new_passenger(self, passenger_id, station_id, arrival_time):
        passenger = Passenger(passenger_id, station_id, arrival_time)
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
        updated_state = deepcopy(state)
        unassigned_passengers = []
        repositioned_vehicle_arrival_times = {}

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
                        # print(f"station {station_id}: {passenger_id}")
                        available_vehicles = self.mdp.find_available_vehicle_at_station(station_id, updated_state)
                        # print("available_vehicles(match)", available_vehicles)
                        if available_vehicles:
                            vehicle_id = available_vehicles[0]

                            # Aktualisiere die Zielstation für die Repositionierung auf passenger_destination
                            # passenger_destination = self.passenger_destinations.get(passenger_id)
                            # travel_time = self.travel_time_matrix[station_id][passenger_destination]

                            eligible_stations = [station for station in self.stations if
                                                 station != "n0" and station != station_id]
                            # print("Match:", state.current_time)
                            # print("station:", station_id)
                            # print("eligible_stations:", eligible_stations)

                            if len(self.stations) > 0:
                                random_destination = random.choice(eligible_stations)
                            else:
                                random_destination = None

                            if random_destination:
                                travel_time = self.travel_time_matrix[station_id][random_destination]
                                # Aktualisieren die Ankunftszeit des Fahrzeugs
                                vehicle_data = self.vehicles_data[vehicle_id]
                                vehicle_data.arrival_time = state.current_time + travel_time

                                self.assign_passenger_to_vehicle(passenger, vehicle_id, updated_state,
                                                                 state.current_time)

                                # Speichern  die aktualisierte Ankunftszeit für das umpositionierte Fahrzeug
                                repositioned_vehicle_arrival_times[vehicle_id] = vehicle_data.arrival_time

                                updated_state.vehicle_position[vehicle_id] = random_destination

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
                            #print(f"Passagier {passenger_id} wurde dem repositionierten Fahrzeug {vehicle_id} zugewiesen.")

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

    """
    def check_matching_status(self, passenger_id):
        for station_id, passengers in self.state.passenger_counts.items():
            if passenger_id in passengers:
                for vehicle_id, vehicle_data in self.mdp.vehicles_data.items():
                    if passenger_id in vehicle_data.passenger_ids:
                        return True, station_id, vehicle_id
        return False, None, None

    """

    def generate_reposition_actions(self):
        self.reposition_actions = self.reposition_strategy.reposition_actions(self.state,
                                                                              self.new_passenger_station,
                                                                              self.passenger_stations)

    def calculate_reward(self, total_waiting_time, total_travel_time, alpha):
        reward = total_waiting_time + alpha * total_travel_time
        return reward

    def transition_probabilities(self, state):
        # Die Wahrscheinlichkeit beträgt immer 100%, da ein neuer Passagier immer in bestimmten Zeitschritten ankommt
        return 1.0

    def simulate_next_state(self, state, next_time):
        # Zuerst den Zeitpunkt erhöhen

        # next_time = self.state.current_time +1

        # next_time =  state.current_time +1

        # print("Zeitpunkt:", state.current_time)
        # print("next_time", next_time)

        # Schritt 1: Bestimmen der neuen Passagierstation basierend auf der Zeit

        passenger_destination = None
        new_passenger = None
        passenger_stations = []

        new_passenger_id, new_passenger_station = self.generate_random_new_passenger(next_time)

        if new_passenger_station:
            # Annahme: self.create_new_passenger erstellt den neuen Passagier
            self.create_new_passenger(new_passenger_id, new_passenger_station,
                                      next_time)  # Erst beim nächsten Zeitpunkt erstellen
            new_passenger = self.passengers[new_passenger_id]
            new_passenger.calculate_wait_time(next_time)
            state.passenger_counts[new_passenger_station].append(new_passenger_id)
            passenger_stations.append(new_passenger_station)
            # passenger_stations[new_passenger_id] = (new_passenger_station)
            # print("Stationen, an denen sich die Passagiere befinden:", passenger_stations)

        if new_passenger_station and passenger_destination and new_passenger:
            # state.passenger_counts[new_passenger_station].append(new_passenger_id)
            self.passenger_destinations[new_passenger_id] = passenger_destination
            # print(f"{new_passenger_id}", passenger_destination)
            # print("state.passenger_counts", state.passenger_counts)

        for station_id, passengers in state.passenger_counts.items():
            passenger_wait_time = {}
            # print("new:Zeit:",new_state.current_time)
            # print("Passenger_list", new_state.passenger_counts)
            for passenger_id in passengers:
                passenger = self.passengers[passenger_id]
                passenger.calculate_wait_time(state.current_time)
                individual_waiting_time = passenger.get_wait_time()
                self.passenger_wait_time.append((passenger_id, individual_waiting_time))
                # print(f"Wartezeit von Passagier {passenger_id} : {individual_waiting_time} Minuten")

        matched_state = self.match_passengers_to_vehicles(state)

        vehicle_stations = {}  # Ein Dictionary, um die Werte für jedes Fahrzeug zu speichern

        for vehicle_id, station in matched_state.vehicle_position.items():
            vehicle_stations[vehicle_id] = station
            # print(f"{vehicle_id}: {station}")

        # Schritt 2: Bestimmen der Repositionierungsaktionen basierend auf dem aktuellen Zustand
        reposition_actions = {}
        if new_passenger_station is not None:
            reposition_actions = self.reposition_strategy.reactive_actions(matched_state, new_passenger_station)

            if reposition_actions is None:
                reposition_actions = {}

            # print("------------------------------------------------------------------------------------------------")
            # print("Zeitpunkt:", next_time)
            # print("reposition_actions:", reposition_actions)

        # Schritt 3: Aktualisieren der Fahrzeugpositionen basierend auf den Repositionsaktionen
        updated_vehicle_positions = dict(matched_state.vehicle_position)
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
            vehicle_data.arrival_time = next_time + travel_time
            vehicle_data.travel_time = travel_time
            total_travel_time += travel_time  # Addiere die Reisezeit zum Gesamtwert
            # print(f"Repositionierungs_zeit{vehicle_id}:", travel_time)
            # Debugging-Statement: Überprüfe die Aktualisierung von reposition_times
            # print(f"Fahrzeug {vehicle_id}: Repositionierungszeit = {travel_time} Minuten")

        # print("Gesamte Traveltime der Fahrzeuge:", total_travel_time)

        # Schritt 4: Erstellen eines aktualisierten Zustands (Kopie des aktuellen Zustands)
        updated_state = deepcopy(matched_state)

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

        # Entferne zugewiesene Passagiere von der Station

        new_state = DecisionState(next_time, updated_vehicle_positions, updated_state.passenger_counts,
                                  updated_vehicle_counts)

        new_state.reposition_times = reposition_times

        new_state.reposition_actions = reposition_actions

        return new_state

    def run_simulation(self):
        # self.history = []  # Speichern  die Durchschnittswartezeiten pro Station für jeden Zeitschritt
        self.average_waiting_history = []
        self.reposition_times_history = []
        self.passenger_waiting_history = []
        passenger_total_waiting_time = {}
        passenger_max_waiting_time = {}
        passenger_waiting_times = []
        total_waiting_times = []
        rewards = []
        time_points = []


        self.state = self.mdp.get_initial_state()

        initial_state = self.state
        # print("Zeitpunkt :", initial_state.current_time)
        # print("reposition_actions:", {})
        # print("Fahrzeugpositionen:", initial_state.vehicle_position)
        # print("Passagieranzahlen:", initial_state.passenger_counts)
        # print("Anzahl der Fahrzeuge an den Stationen:", initial_state.vehicle_counts)
        # print("Gesamte Traveltime der Fahrzeuge:", 0)
        # print("-----------------------------------------")

        for step in range(self.max_steps):
            # print("step:", step)
            next_time = self.state.current_time + 1


            new_state = self.simulate_next_state(self.state, next_time)

            # print("------------------------------------------------------------------------------------------------")

            for passenger_id, waiting_time in self.passenger_wait_time:
                # print(f"Wartezeit von Passagier2 {passenger_id} : {waiting_time } Minuten")

                # Aktualisiere die maximale Wartezeit für diesen Passagier
                if passenger_id not in passenger_max_waiting_time:
                    passenger_max_waiting_time[passenger_id] = 0
                else:
                    passenger_max_waiting_time[passenger_id] = max(passenger_max_waiting_time[passenger_id],
                                                                   waiting_time)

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

            self.history.append(deepcopy(new_state))

            self.state = new_state

            # Nachdem alle Zeitschritte durchlaufen wurden, gebe die maximale Wartezeit für jeden Passagier aus
        for passenger_id, max_waiting_time in passenger_max_waiting_time.items():
            total_waiting_times.append((passenger_id, max_waiting_time))
            # print(f"Maximale Wartezeit von Passagier {passenger_id}: {max_waiting_time} Minuten")

            # print("Gesamter Verlauf:")
            # for state in self.history:
            # print(state)

        return self.history, self.average_waiting_history, passenger_waiting_times, total_waiting_times, rewards, time_points, self.passenger_wait_time

    def simulation_results(self):
        value_functions = {}
        action = {}

        self.decision_point = []
        self.reward_history = []

        for i, state in enumerate(self.history):
            if state.reposition_actions:
                #print("------------------------------------------------------------------------------------------------")
                #print(f"Zeitpunkt {state.current_time}:")
                self.decision_point.append(state.current_time)
                #print("reposition_actions:", state.reposition_actions)
                #print("Fahrzeugpositionen:", state.vehicle_position)
                #print("Passagieranzahlen:", state.passenger_counts)
                #print(f"Anzahl der Fahrzeuge an den Stationen:", state.vehicle_counts)

                state_id = (state.current_time)

                value_functions[state_id] = 0

                action[state_id] = state.reposition_actions

                print("Initial Value Functions:")
                for state_id, value in value_functions.items():
                    print(f"State: {state_id}, Value: {value}")
                print("actions", action)
                print("action2", state.reposition_actions.values())

                for station_id, passengers in state.passenger_counts.items():
                    for passenger_id in passengers:
                        passenger = self.passengers[passenger_id]
                        passenger.calculate_wait_time(state.current_time)
                        individual_waiting_time = passenger.get_wait_time()
                print( f"Wartezeit von Passagier {passenger_id} an Station {station_id}: {individual_waiting_time} Minuten")

                # Berechne die gesamte Wartezeit der Kunden für diesen Zeitpunkt
                total_waiting_time = self.calculate_total_waiting_time(state)
                print("Gesamte Wartezeit der Kunden:", total_waiting_time)

                # Gib die Repositionierungszeiten der Fahrzeuge aus
                total_travel_time = 0  # Gesamtreisezeit
                for vehicle_id, reposition_time in state.reposition_times.items():
                    print(f"Fahrzeug {vehicle_id}: Repositionierungszeit = {reposition_time} Minuten")

                    total_travel_time += reposition_time
                # Hier können Sie auch die Gesamtreisezeit der Fahrzeuge ausgeben
                print("Gesamte Traveltime der Fahrzeuge:", total_travel_time)

                # Berechnen Sie die Belohnung nach der Repositionierung
                alpha = 1  # Stellen Sie sicher, dass Sie den richtigen Wert für alpha haben
                reward = self.calculate_reward(total_waiting_time, total_travel_time, alpha)
                self.reward_history.append(reward)
                print("Belohnung nach Repositionierung:", reward)

               # decision_point += 1
                print("reward_history:", reward)
                print("------------------------------------------------------------------------------------------------")

#max_steps = 24 * 60  # Anzahl der Simulationsschritte
max_steps = 10
alpha = 0.7


stations = {
    "n0": Depot("n0", ["v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8", "v9", "v10"]),
    "n1": Station("n1", [], []),
    "n2": Station("n2", [], []),
    "n3": Station("n3", [], []),
    "n4": Station("n4", [], []),
    "n5": Station("n5", [], [])

}

vehicles_data = {
    "v1": Vehicle("v1", "n0"),
    "v2": Vehicle("v2", "n0"),
    "v3": Vehicle("v3", "n0"),
    "v4": Vehicle("v4", "n0"),
    "v5": Vehicle("v5", "n0"),
    "v6": Vehicle("v6", "n0"),
    "v7": Vehicle("v7", "n0"),
    "v8": Vehicle("v8", "n0"),
    "v9": Vehicle("v9", "n0"),
    "v10": Vehicle("v10", "n0"),
}

passengers = {

}

capacity = {
    "n0": 5,
    "n1": 3,
    "n2": 3,
    "n3": 3,
    "n4": 3,
    "n5": 3
}

# Beispiel für eine Reisezeit-Matrix
travel_time_matrix = {
    'n0': {'n0': 0, 'n1': 2, 'n2': 2, 'n3': 1, 'n4': 1, 'n5': 3},
    'n1': {'n0': 2, 'n1': 0, 'n2': 1, 'n3': 5, 'n4': 3, 'n5': 6},
    'n2': {'n0': 2, 'n1': 1, 'n2': 0, 'n3': 3, 'n4': 4, 'n5': 5},
    'n3': {'n0': 1, 'n1': 5, 'n2': 3, 'n3': 0, 'n4': 3, 'n5': 2},
    'n4': {'n0': 1, 'n1': 3, 'n2': 4, 'n3': 3, 'n4': 0, 'n5': 2},
    'n5': {'n0': 3, 'n1': 6, 'n2': 5, 'n3': 2, 'n4': 2, 'n5': 0}
}

mdp = DRAPRT_MDP(stations, vehicles_data,  travel_time_matrix, capacity, alpha)
reposition_strategy = ReactiveRepositionStrategy(stations, travel_time_matrix, capacity,vehicles_data)

# Initialisierung des SimulationManagers
simulation_manager = SimulationManager(mdp, passengers, reposition_strategy, vehicles_data, travel_time_matrix )
simulation_manager.max_steps = max_steps
simulation_manager.run_simulation()
simulation_manager.simulation_results()
#simulation_manager.simulation_results()
#simulation_manager.iteration_results()

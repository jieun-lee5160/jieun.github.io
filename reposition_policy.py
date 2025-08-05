from abc import ABC, abstractmethod
from pulp import LpProblem, LpVariable, lpSum, LpBinary, LpMinimize, LpStatusOptimal, LpStatus, LpConstraint

class RepositionStrategy(ABC):
    def __init__(self, stations, travel_time_matrix, capacity,vehicles_data):
        self.stations = {station: data for station, data in stations.items() if data is not None}
        self.travel_time_matrix = travel_time_matrix
        self.capacity = capacity
        self.vehicles_data = vehicles_data
        self.station_list = []

    def find_available_vehicle_at_station(self, passenger_stations , matched_state):
        available_vehicles = []

        for vehicle_id, dest_station in matched_state.vehicle_position.items():
            #print("Checking vehicle_id:", vehicle_id)
            #print("Current destination:", dest_station)
            if dest_station == passenger_stations :
                #print("dest_station == new_passenger_station:",dest_station,new_passenger_station )
                vehicle_data = self.vehicles_data[vehicle_id]
                # Überprüfe, ob das Fahrzeug bereits am Zielort ist oder rechtzeitig ankommen kann
                if vehicle_data.arrival_time is None or vehicle_data.arrival_time <= matched_state.current_time:
                   # print("vehicle_data.arrival_time(find):", vehicle_data.arrival_time)
                    #print("state.current_time(find):", state.current_time)
                    available_vehicles.append(vehicle_id)
       # print("available_vehicles:", available_vehicles)
        return available_vehicles


    @abstractmethod
    def reposition_actions(self, state, passenger_info,  passenger_stations,new_passenger_station,new_passenger_id):
        pass


class ReactiveRepositionStrategyLp(RepositionStrategy):
    def reposition_actions(self, matched_state, passenger_info, passenger_stations, new_passenger_station,new_passenger_id):

        reposition_actions = {}

        for info in passenger_info:
            self.station_list.append(info)
        #print("station_list", self.station_list)

        empty_vehicles = []
        # Überprüfen, welche Fahrzeuge gerade leer sind
        for vehicle_id, vehicle_station in matched_state.vehicle_position.items():
            vehicle_data = self.vehicles_data[vehicle_id]
            # Überprüfe, ob das Fahrzeug bereits am Zielort ist oder rechtzeitig ankommen kann
            if vehicle_data.arrival_time is None or vehicle_data.arrival_time <= matched_state.current_time:
                # print("state.current_time(emp)", state.current_time)
                # print("vehicle_data.arrival_time(emp):", vehicle_data.arrival_time)
                empty_vehicles.append(vehicle_id)

        #print("empty_vehicles", empty_vehicles)
        if not empty_vehicles:
            return {}

        # Berechne Reisezeiten für alle Kombinationen von Fahrzeugen und Stationen
        travel_times = {
            (vehicle_id, info[0]): self.travel_time_matrix[matched_state.vehicle_position[vehicle_id]][info[0]]
            for vehicle_id in empty_vehicles for info in self.station_list
        }

        # Sortiere nach kürzester Reisezeit
        sorted_travel_times = sorted(travel_times.items(), key=lambda x: x[1])

        assigned_stations = set()
        for vehicle_station_pair, time in sorted_travel_times:
            vehicle_id, station = vehicle_station_pair
            if station not in assigned_stations and vehicle_id not in reposition_actions:
                reposition_actions[vehicle_id] = station
                assigned_stations.add(station)

        # Entferne bediente Stationen aus der passenger_info
        for info in list(self.station_list):
            station, arrival_time, passenger_id = info
            if station in reposition_actions.values():
                self.station_list.remove(info)

        #print("reactive_actions", reposition_actions)
        return reposition_actions

class Basic_Policy(RepositionStrategy):
    def reposition_actions(self, matched_state, passenger_info, passenger_stations, new_passenger_station,new_passenger_id):
        reposition_actions = {}
        current_state = matched_state
        repositioned_vehicle_arrival_times = {}
        next_time = matched_state.current_time
        passenger_count2 = {}

        max_stations = []

        min_stations = []

        matched_state.passenger_counts
        #print("matched_state.passenger_counts", matched_state.passenger_counts)
        for station_id, passenger_list in matched_state.passenger_counts.items():

            passenger_count2[station_id] = len(passenger_list)
        #print("passenger_count", passenger_count2)

        # Finde leere Stationen (außer "n0")
        for station_id, vehicle_count in matched_state.vehicle_counts.items():
            passenger_list = matched_state.passenger_counts.get(station_id, [])  # Erhalte die Liste der Passagiere an dieser Station
            passenger_count = len(passenger_list)
            #balanced = (vehicle_count / passenger_count)
            #print(f"Passagieranzahl an Station {station_id}: {passenger_count}")
            #print(f"Fahrzeuganzahl an Station {station_id}: {vehicle_count}")

            balanced = (vehicle_count - passenger_count)
            if balanced < 0 :
                min_stations.append(station_id)
            if balanced > 1 :
                max_stations.append(station_id)
        #print("min_station", min_stations)
        #print("max_station", max_stations)

        max_vehicles = []
        for vehicle_id, max_stations in matched_state.vehicle_position.items():
            vehicle_data  = self.vehicles_data[vehicle_id]
            if vehicle_data.arrival_time is None or vehicle_data.arrival_time <= matched_state.current_time:
                max_vehicles.append(vehicle_id)
        #print("max_vehicles", max_vehicles)


        # print("empty_vehicles", empty_vehicles)
        if not max_vehicles and max_stations:
            return {}

        # Berechne die Reisezeit für jedes leere Fahrzeug zur neuen Passagierstation

        if max_vehicles and min_stations:

            selected_vehicles2 = []
            selected_stations = []

            travel_times_proactive = {}
            for vehicle_id in max_vehicles:
                for station_id in min_stations:
                    # Berechne die Reisezeit zwischen dem leeren Fahrzeug und der leeren Station
                    travel_time = self.travel_time_matrix[matched_state.vehicle_position[vehicle_id]][station_id]
                    # Speichere die Reisezeit im Dictionary unter Verwendung einer Kombination von Fahrzeug-ID und Stations-ID
                    travel_times_proactive[(vehicle_id, station_id)] = travel_time
                    # print(f"travel_time(proaktive) {vehicle_id} -> {station_id}: {travel_time}")

                # Sortiere die Reisezeiten nach der Reisezeit und der Stationsnummer
            sorted_travel_times = sorted(travel_times_proactive.items(), key=lambda x: x[1])

            # print("sorted_travel_times:", sorted_travel_times)

            for (vehicle_id, selected_station), travel_time in sorted_travel_times:
                # Überprüfe, ob das Fahrzeug und die Station bereits ausgewählt wurden
                if vehicle_id not in selected_vehicles2 and selected_station not in selected_stations:
                    # Platziere das ausgewählte Fahrzeug an der ausgewählten Station
                    reposition_actions[vehicle_id] = selected_station
                    selected_vehicles2.append(vehicle_id)
                    selected_stations.append(selected_station)

                # Entferne die ausgewählten Fahrzeuge und Stationen aus den Listen der leeren Fahrzeuge und Stationen
            #empty_vehicles = [vehicle_id for vehicle_id in empty_vehicles if vehicle_id not in selected_vehicles2]
            #empty_station = [station_id for station_id in empty_stations if station_id not in selected_stations]


        # print("------------------------------------------------------------------------------------------------")
        # print("Zeitpunkt:", next_time)
        # print("proactive_actions", reposition_actions )
        return reposition_actions




class ProactiveRepositionStrategy(RepositionStrategy):
    def reposition_actions(self, matched_state, passenger_info, passenger_stations, new_passenger_station,new_passenger_id):
        reposition_actions = {}


        min_stations = []
        max_stations = []

        # Finde leere Stationen (außer "n0")
        for station_id, vehicle_count in matched_state.vehicle_counts.items():
            capacity_at_station = self.capacity.get(station_id, 0)  # Erhalte die Kapazität der Station
            available_rate = vehicle_count / capacity_at_station
            #print(f"available_rate {station_id}: {available_rate}")
            if available_rate <= 0.25 and station_id != "n0":
                min_stations.append(station_id)
            if available_rate > 0.75:
                max_stations.append(station_id)

        empty_vehicles = []
        for vehicle_id, max_stations in matched_state.vehicle_position.items():
            vehicle_data = self.vehicles_data[vehicle_id]
            if vehicle_data.arrival_time is None or vehicle_data.arrival_time <= matched_state.current_time:
                empty_vehicles.append(vehicle_id)



        if empty_vehicles and min_stations:
            # print("empty_vehicles2", empty_vehicles)

            selected_vehicles2 = []
            selected_stations = []

            travel_times_proactive = {}
            for vehicle_id in empty_vehicles:
                for station_id in min_stations:
                    # Berechne die Reisezeit zwischen dem leeren Fahrzeug und der leeren Station
                    travel_time = self.travel_time_matrix[matched_state.vehicle_position[vehicle_id]][station_id]
                    # Speichere die Reisezeit im Dictionary unter Verwendung einer Kombination von Fahrzeug-ID und Stations-ID
                    travel_times_proactive[(vehicle_id, station_id)] = travel_time
                    # print(f"travel_time(proaktive) {vehicle_id} -> {station_id}: {travel_time}")

                # Sortiere die Reisezeiten nach der Reisezeit und der Stationsnummer
            sorted_travel_times = sorted(travel_times_proactive.items(), key=lambda x: x[1])

            # print("sorted_travel_times:", sorted_travel_times)

            for (vehicle_id, selected_station), travel_time in sorted_travel_times:
                # Überprüfe, ob das Fahrzeug und die Station bereits ausgewählt wurden
                if vehicle_id not in selected_vehicles2 and selected_station not in selected_stations:
                    # Platziere das ausgewählte Fahrzeug an der ausgewählten Station
                    reposition_actions[vehicle_id] = selected_station
                    selected_vehicles2.append(vehicle_id)
                    selected_stations.append(selected_station)

                # Entferne die ausgewählten Fahrzeuge und Stationen aus den Listen der leeren Fahrzeuge und Stationen
            empty_vehicles = [vehicle_id for vehicle_id in empty_vehicles if vehicle_id not in selected_vehicles2]
            empty_station = [station_id for station_id in min_stations if station_id not in selected_stations]


        # print("------------------------------------------------------------------------------------------------")
        #rint("Zeitpunkt:", next_time)
        #print("proactive_actions", reposition_actions )
        return reposition_actions


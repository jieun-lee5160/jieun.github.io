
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
    def __init__(self, vehicle_id, destination_station, arrival_time=0, travel_time=0):
        self.vehicle_id = vehicle_id
        self.destination_station = destination_station
        self.arrival_time = arrival_time
        self.travel_time = travel_time
        self.passenger_ids = []

    def add_passenger(self, passenger_id):
        self.passenger_ids.append(passenger_id)

    def update_arrival_time(self, current_time):
        print(f"Fahrzeuge  {self.vehicle_id}: Currtent_time:{current_time} + Travel_time {self.travel_time} ")
        self.arrival_time = current_time + self.travel_time


    def __str__(self):
        return (f"Vehicle(ID={self.vehicle_id}, "
                f"DestinationStation={self.destination_station}, "
                f"ArrivalTime={self.arrival_time}, "
                f"TravelTime={self.travel_time}, "
                f"Passengers={self.passenger_ids})")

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
        self.new_passengers = []
        self.passenger_travel_times = {}

    def add_new_passenger(self, station_id, passenger_id):
        self.new_passengers.append(passenger_id)

    def __str__(self):
        return f"DecisionState(current_time={self.current_time}, vehicle_position={self.vehicle_position}, " \
               f"passenger_counts={self.passenger_counts}, vehicle_counts={self.vehicle_counts})"


class DRAPRT_MDP:
    def __init__(self, stations, vehicles_data,  travel_time_matrix, capacity, alpha):
        self.stations = stations
        self.vehicles_data = vehicles_data
        self.travel_time_matrix = travel_time_matrix
        self.current_simulation_time = 0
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

    def find_available_vehicle_at_station(self, new_passenger_station, state):
        available_vehicles = []

        for vehicle_id, dest_station in state.vehicle_position.items():
            # print("Checking vehicle_id:", vehicle_id)
            # print("Current destination:", dest_station)
            if dest_station == new_passenger_station:
                # print("dest_station == new_passenger_station:",dest_station,new_passenger_station )
                vehicle_data = self.vehicles_data[vehicle_id]
                # Überprüfe, ob das Fahrzeug bereits am Zielort ist oder rechtzeitig ankommen kann
                if vehicle_data.arrival_time is None or vehicle_data.arrival_time <= state.current_time:
                    # print("vehicle_data.arrival_time(find):", vehicle_data.arrival_time)
                    # print("state.current_time(find):", state.current_time)
                    available_vehicles.append(vehicle_id)
        # print("available_vehicles:", available_vehicles)
        return available_vehicles

    """
    def get_available_vehicle_counts(self, state, current_time):
        available_vehicle_counts = {}

        for station_id in self.stations.keys():
            available_vehicles = self.find_available_vehicle_at_station(station_id, state)
            available_vehicle_counts[station_id] = len(available_vehicles)

        return available_vehicle_counts


    def calculate_travel_time(self, from_station, to_station):
        return self.travel_time_matrix[from_station][to_station]

    """

from simulation_manager import SimulationManager
from system  import DRAPRT_MDP
from reposition_policy import ReactiveRepositionStrategyLp
from reposition_policy import Basic_Policy
from reposition_policy import ProactiveRepositionStrategy
import csv
import multiprocessing
from simulation_manager import max_steps,stations,vehicles_data,passengers,capacity,travel_time_matrix,alpha


def run_simulation_for_strategy(strategy, mdp,  max_steps, travel_time_matrix, vehicles_data):
    simulation = SimulationManager(mdp, strategy, vehicles_data, travel_time_matrix)
    simulation.max_steps = max_steps
    return simulation.run_simulation()

class MainProgram:
    def __init__(self):

        # Ergebnisse auswerten
        self.passenger_waiting_times_per_strategy = []
        self.peak_waiting_times_per_strategy = []
        self.total_waiting_times_per_strategy = []
        self.rewards_per_strategy = []
        self.total_reposition_per_strategy = []
        self.strategy_names = []
        self.total_waiting_times_per_strategy2 = []
        self.time_points = []
        self.average_rewards_per_strategy = []
        self.reposition_times_per_strategy = []
        self.sum_total_reposition_per_strategy = []
        self.reposition_times_list = []
        self.decision_point = []
        self.saved_time_points = []
        self.waiting_pro_station = []
        self.avg_waiting_time_passenger = []
        self.avg_reposition_time_pro_time = []
        self.reposition_time_timepoint = []


    def visualize_results(self):


        # Erstellen eine Instanz der DRAPRT_MDP-Klasse
        mdp = DRAPRT_MDP(stations, vehicles_data,  travel_time_matrix, capacity, alpha)
        # Erstellen 3 Repositionierungsstrategien
        reactive_strategy_lp = ReactiveRepositionStrategyLp(stations, travel_time_matrix, capacity, vehicles_data)
        basic_strategy = Basic_Policy(stations, travel_time_matrix, capacity, vehicles_data)
        proactive_strategy = ProactiveRepositionStrategy(stations, travel_time_matrix, capacity, vehicles_data)


        # Eine Liste der Strategien erstellen
        self.strategies = [reactive_strategy_lp, basic_strategy, proactive_strategy]

        # Anzahl der Prozesse festlegen (entsprechend der Anzahl der Strategien)
        num_processes = len(self.strategies)

        # Ein Pool von Prozessen erstellen, um die Simulationen parallel auszuführen
        with multiprocessing.Pool(processes=num_processes) as pool:

            results1 = pool.starmap(run_simulation_for_strategy,
                                    [(strategy, mdp,   max_steps, travel_time_matrix, vehicles_data) for
                                     strategy
                                     in self.strategies])

        strategy_data = {strategy.__class__.__name__: {} for strategy in self.strategies}

        for strategy, result1 in zip(self.strategies, results1):
            self.history, self.average_waiting_history, self.passenger_waiting_times, self.total_waiting_times, rewards, time_points, self.passenger_wait_time,self.initial_data \
                ,self.peak_total_waiting_times, self.match_history = result1

            self.passenger_waiting_times_per_strategy.append(self.passenger_waiting_times)
            self.total_waiting_times_per_strategy.append(self.total_waiting_times)
            self.peak_waiting_times_per_strategy.append(self.peak_total_waiting_times)
            self.rewards_per_strategy.append(rewards)
            self.saved_time_points.append(time_points)
            total_travel_time_sum = 0
            total_reposition_actions_count = 0
            strategy_csv_data = []
            passenger_travel_data = []

            print( "------------------------------------------------------------------------------------------------")

            print(f"Results for {strategy.__class__.__name__}:")

            self.total_travel_times_per_timepoint = []

            for index, matched_state in enumerate(self.match_history):
                #print("----------------------Match---------------------------------------------------------------")
                #print("Zeitpunkt:", matched_state.current_time)
                #print("passenger_travel_times", matched_state.passenger_travel_times)
                #print("Gesamte Passagier-Reisezeit:", sum(matched_state.passenger_travel_times.values()))

                if matched_state.passenger_travel_times:
                    passenger_travel_time = {
                        "Zeitpunkt": matched_state.current_time,
                        "passenger_travel_times": sum(matched_state.passenger_travel_times.values())
                    }
                    passenger_travel_data.append(passenger_travel_time)

            for initial_state, state in zip(self.initial_data, self.history):
                if initial_state.current_time == state.current_time:
                    #print("----------------------Ergebnis---------------------------------------------------------------")
                    #print("Zeitpunkt:", state.current_time)
                    #print("Passenger(matching)", initial_state.passenger_counts)
                    #print("Passagieranzahlen:", state.passenger_counts)
                    #print("reposition_actions:", state.reposition_actions)
                    #print("Fahrzeugposition", state.vehicle_position)
                    #print(f"Anzahl der Fahrzeuge an den Stationen:", state.vehicle_counts)
                    #print("new_state.reposition_times", state.reposition_times)

                    #print(f"Repositionsezeit:", sum(state.reposition_times.values()))

                    data_record = {
                        "Zeitpunkt": state.current_time,
                        "Repositionsezeit": sum(state.reposition_times.values())
                    }
                    strategy_csv_data.append(data_record)

            self.strategy_names.append(strategy.__class__.__name__)

            """
            print(f"Total Waiting Times for {strategy.__class__.__name__}:")
            for passenger_id, max_waiting_time in self.total_waiting_times:
                print(f"Gesamte Wartezeit von {passenger_id} : {max_waiting_time} Minuten")
            """

            csv_file = f"reposition_results(1.1)_{strategy.__class__.__name__}.csv"
            with open(csv_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=strategy_csv_data[0].keys())
                writer.writeheader()
                for data in strategy_csv_data:
                    writer.writerow(data)

            print(f"Daten für {strategy.__class__.__name__} wurden erfolgreich in {csv_file} exportiert.")

            csv_file2 = f"passenger_travel_results(1.1)_{strategy.__class__.__name__}.csv"
            with open(csv_file2, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=passenger_travel_data[0].keys())
                writer.writeheader()
                for data in passenger_travel_data:
                    writer.writerow(data)

            print(f"Daten für {strategy.__class__.__name__} wurden erfolgreich in {csv_file2} exportiert.")

    def save_total_waiting_times_to_csv(self, base_file_path):
        for strategy_name, total_waiting_times in zip(self.strategy_names, self.total_waiting_times_per_strategy):
            file_path = f"{base_file_path}_{strategy_name}_total_waiting_times.csv"
            with open(file_path, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Passenger ID', 'Total Waiting Time (Minutes)'])

                for passenger_id, max_waiting_time in total_waiting_times:
                    writer.writerow([passenger_id, max_waiting_time])

            print(f"Gesamtwartezeiten für {strategy_name} in {file_path} gespeichert.")

    """
    def save_peak_passenger_waiting_times_to_csv(self, base_file_path):
        for strategy_name, peak_waiting_times in zip(self.strategy_names, self.peak_waiting_times_per_strategy):
            file_path = f"{base_file_path}_{strategy_name}_peak_passenger.csv"
            with open(file_path, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Passenger ID', 'Waiting Time (Minutes)'])

                for passenger_id, waiting_time in peak_waiting_times:
                    writer.writerow([passenger_id, waiting_time])

            print(f"Gesamtwartezeiten für {strategy_name} in {file_path} gespeichert.")

    """

if __name__ == "__main__":

    program = MainProgram()
    base_file_path = 'simulation_results(case1_1).csv'
    program.visualize_results()
    #program.save_peak_passenger_waiting_times_to_csv(base_file_path)
    program.save_total_waiting_times_to_csv(base_file_path)





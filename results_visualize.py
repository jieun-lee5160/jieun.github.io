
import seaborn as sns
import pandas as pd
import matplotlib.pyplot as plt

# CSV-Dateipfade für jeden Tag
csv_files1 = {
    'Reaktive Politik': 'simulation_results(1.1).csv_ReactiveRepositionStrategyLp_total_waiting_times.csv',
    'Proaktiv Politik': 'simulation_results(1.1).csv_ProactiveRepositionStrategy_total_waiting_times.csv',
    'Basis Politik': 'simulation_results(1.1).csv_Basic_Policy_total_waiting_times.csv'
}

csv_files2 = {
    'Reaktive Politik': 'ReactiveRepositionStrategyLp_travel_times(1.2).csv',
    'Proaktiv Politik': 'ProactiveRepositionStrategy_travel_times(1.2).csv',
    'Basis Politik': 'Basic_Policy_travel_times(1.2).csv'
}

csv_files3 = {
    'Reaktive Politik': 'simulation_results(1.3).csv_ReactiveRepositionStrategyLp_total_waiting_times.csv',
    'Proaktiv Politik': 'simulation_results(1.3).csv_ProactiveRepositionStrategy_total_waiting_times.csv',
    'Basis Politik': 'simulation_results(1.3).csv_Basic_Policy_total_waiting_times.csv'
}

# Berechne die durchschnittliche Wartezeit für jede Strategie und jeden Tag
avg_wait_times = {strategy: [] for strategy in csv_files1}
for day, csv_files in enumerate([csv_files1, csv_files2, csv_files3], start=1):
    for strategy_name, file_path in csv_files.items():
        # Lade die CSV-Datei in einen DataFrame
        df = pd.read_csv(file_path)
        # Berechne den Durchschnitt der Wartezeiten und füge ihn hinzu
        avg_wait_times[strategy_name].append(df['Total Waiting Time (Minutes)'].mean())

# Visualisiere die durchschnittlichen Wartezeiten in einem Balkendiagramm
colors = ['blue', 'orange', 'green']
strategies = list(avg_wait_times.keys())
bar_width = 0.25  # Breite der Balken

plt.figure(figsize=(10, 6))

# Erstelle Balken für jede Strategie und jeden Tag
for i, strategy in enumerate(strategies):
    plt.bar(
        x=[x + bar_width * i for x in range(len(avg_wait_times[strategy]))],
        height=avg_wait_times[strategy],
        width=bar_width,
        color=colors[i],
        label=strategy
    )

# Füge Beschriftungen hinzu
plt.title('Durchschnittliche Wartezeit pro Strategie und Tag')
plt.xlabel('Tag')
plt.ylabel('Durchschnittliche Wartezeit (Minuten)')
plt.xticks([r + bar_width for r in range(len(avg_wait_times[strategy]))], ['1. Tag', '2. Tag', '3. Tag'])

# Füge Legende hinzu
plt.legend()

# Füge die durchschnittlichen Wartezeiten als Text über die Balken
for i, (strategy, wait_times) in enumerate(avg_wait_times.items()):
    for j, wait_time in enumerate(wait_times):
        plt.text(j + bar_width * i, wait_time + 0.05, f'{wait_time:.2f}', ha='center')

plt.tight_layout()
plt.show()


#-----------------------------------------------------------------------------------------#


# Erstelle einen DataFrame, um alle Wartezeiten zu sammeln
all_wait_times = pd.DataFrame()

# Lese die Daten aus jeder CSV-Datei und füge sie zum DataFrame hinzu
for strategy_name, file_path in csv_files.items():
    df = pd.read_csv(file_path)
    df['Strategie'] = strategy_name  # Füge eine Spalte für den Namen der Strategie hinzu
    all_wait_times = pd.concat([all_wait_times, df])

# Erstelle ein Boxplot-Diagramm
plt.figure(figsize=(12, 8))
sns.boxplot(x='Strategie', y='Total Waiting Time (Minutes)', data=all_wait_times)

# Füge Titel und Achsenbeschriftungen hinzu
plt.title('Verteilung der Wartezeiten pro Strategie')
plt.xlabel('Strategie')
plt.ylabel('Wartezeit (Minuten)')

plt.tight_layout()
plt.show()
#-----------------------------------------------------------------------------------------#

csv_files = {
    'Reaktive Politik': 'ReactiveRepositionStrategyLp_travel_times(1.1).csv',
    'Proaktiv Politik': 'ProactiveRepositionStrategy_travel_times(1.1).csv',
    'Basis Politik': 'Basic_Policy_travel_times(1.1).csv'
}


avg_reise_time = []

# Berechne die durchschnittliche Wartezeit für jede Strategie
for strategie_name, file_path in csv_files.items():

    df = pd.read_csv(file_path)

    avg_reise_time.append(df['Durchschnittliche Reisezeit'].iloc[0])

print(avg_reise_time)


# Zweites Diagramm für Reisezeiten
plt.figure(figsize=(10, 6))
plt.bar(csv_files.keys(), avg_reise_time, color=['blue', 'orange', 'green'])
plt.title('Durchschnittliche Repositionzeit pro Strategie')
plt.xlabel('Strategie')
plt.ylabel('Durchschnittliche Repositionzeit (Minuten)')
for i, reise_time in enumerate(avg_reise_time):
    plt.text(i, reise_time + 0.05, f'{reise_time:.2f}', ha='center')
plt.tight_layout()
plt.show()

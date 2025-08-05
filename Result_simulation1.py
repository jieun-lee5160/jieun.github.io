
import numpy as np

import matplotlib.pyplot as plt


data = {
    'Reaktive Politik': {
        '1. Tag': {'Durchschnittliche Wartezeit': 1.07, 'Maximale Wartezeit': 15, 'Repositionszeit': 3.12},
        '2. Tag': {'Durchschnittliche Wartezeit': 0.97, 'Maximale Wartezeit': 17, 'Repositionszeit': 3.04},
        '3. Tag': {'Durchschnittliche Wartezeit': 0.90, 'Maximale Wartezeit': 19, 'Repositionszeit': 3.08}
    },
    'Proaktive Politik': {
        '1. Tag': {'Durchschnittliche Wartezeit': 0.66, 'Maximale Wartezeit': 12, 'Repositionszeit': 4.14},
        '2. Tag': {'Durchschnittliche Wartezeit': 0.54, 'Maximale Wartezeit': 17, 'Repositionszeit': 3.41},
        '3. Tag': {'Durchschnittliche Wartezeit': 0.53, 'Maximale Wartezeit': 15, 'Repositionszeit': 3.58}
    },
    'Basis Politik': {
        '1. Tag': {'Durchschnittliche Wartezeit': 1.98, 'Maximale Wartezeit': 17, 'Repositionszeit': 1.63},
        '2. Tag': {'Durchschnittliche Wartezeit': 1.93, 'Maximale Wartezeit': 17, 'Repositionszeit': 1.51},
        '3. Tag': {'Durchschnittliche Wartezeit': 1.79, 'Maximale Wartezeit': 17, 'Repositionszeit': 1.53}
    }
    # Rollout Politik hat keine Daten und wird hier nicht berücksichtigt.
}

# Umwandlung der simulierten Daten in eine Struktur, die für die Visualisierung geeignet ist
strategies = ['Reaktive Politik', 'Proaktive Politik', 'Basis Politik']
days = ['1. Tag', '2. Tag', '3. Tag']
avg_wait_times = {day: [data[strategy][day]['Durchschnittliche Wartezeit'] for strategy in strategies] for day in days}

# Visualisierung der durchschnittlichen Wartezeiten in einem Balkendiagramm für jeden Tag
colors = ['blue', 'orange', 'green']
fig, ax = plt.subplots(figsize=(10, 7))

# Erstellen der Balken für jede Strategie und jeden Tag
bar_width = 0.25  # Breite der Balken
index = np.arange(len(strategies))

for i, day in enumerate(days):
    ax.bar(index + bar_width*i, avg_wait_times[day], bar_width, color=colors[i], label=day)

# Hinzufügen von Achsenbeschriftungen und Titel
ax.set_xlabel('Strategien')
ax.set_ylabel('Durchschnittliche Wartezeit (Minuten)')
ax.set_title('Durchschnittliche Wartezeit pro Strategie und Tag')
ax.set_xticks(index + bar_width)
ax.set_xticklabels(strategies)

# Hinzufügen der Legende
ax.legend(title='Tag')

# Anzeigen des Diagramms
plt.tight_layout()
plt.show()




# Simulierte Daten basierend auf der hochgeladenen Tabelle
# Diese Werte sollten durch die tatsächlichen Werte aus den CSV-Dateien ersetzt werden
simulated_data = {
    'Reaktive Politik': {
        '1. Tag': 1.07,
        '2. Tag': 0.97,
        '3. Tag': 0.90
    },
    'Proaktive Politik': {
        '1. Tag': 0.66,
        '2. Tag': 0.54,
        '3. Tag': 0.53
    },
    'Basis Politik': {
        '1. Tag': 1.98,
        '2. Tag': 1.93,
        '3. Tag': 1.79
    }
}

# Datenstruktur für die Visualisierung
strategies = ['Reaktive Politik', 'Proaktive Politik', 'Basis Politik']
days = ['1. Tag', '2. Tag', '3. Tag']
avg_wait_times = {strategy: [simulated_data[strategy][day] for day in days] for strategy in strategies}

# Farben für die Balken
colors = ['blue', 'orange', 'green']

# Erstellen des Balkendiagramms
fig, ax = plt.subplots(figsize=(10, 7))

# Positionen der Balken
bar_positions = np.arange(len(days))

# Erstellen der Balken für jede Strategie
bar_width = 0.25
for i, strategy in enumerate(strategies):
    ax.bar(bar_positions + i * bar_width, avg_wait_times[strategy], bar_width, color=colors[i], label=strategy)

# Beschriftungen hinzufügen
ax.set_xlabel('Tag')
ax.set_ylabel('Durchschnittliche Wartezeit (Minuten)')
ax.set_title('Durchschnittliche Wartezeit nach Strategie und Tag')
ax.set_xticks(bar_positions + bar_width)
ax.set_xticklabels(days)

# Legende hinzufügen
ax.legend()

# Diagramm anzeigen
plt.tight_layout()
plt.show()

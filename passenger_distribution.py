import matplotlib.pyplot as plt
import csv
from collections import Counter





# Dateipfade für die drei Tage
filenames = ['passenger_data1.csv',
             'passenger_data2.csv',
             'passenger_data3.csv',
             'passenger_data4.csv',
             'passenger_data5.csv',
             'passenger_data6.csv',
             'passenger_data7.csv'
             ]
# Funktion, um Passagierdaten aus mehreren CSV-Dateien zu laden und eine kombinierte Häufigkeitsverteilung der Ankunftszeiten zu erstellen
def plot_combined_passenger_distribution(filenames):
    plt.figure(figsize=(10, 6))

    # Verarbeite jede Datei und füge die Daten zum Plot hinzu
    for i, filename in enumerate(filenames, start=1):
        with open(filename, 'r', newline='') as csvfile:
            csv_reader = csv.reader(csvfile)
            next(csv_reader, None)  # Überspringe den Header
            arrival_times = [int(row[3]) // 60 for row in csv_reader]  # Umwandeln in Stunden

        hourly_counts = Counter(arrival_times)
        hours = list(range(6, 21))   # 24 Stunden
        passenger_counts = [hourly_counts.get(hour, 0) for hour in hours]

        # Füge die Daten zum Plot hinzu
        plt.plot(hours, passenger_counts, label=f'Tag {i}')


    plt.title('Passagierverteilung über sieben Tage')
    plt.xlabel('Uhrzeit (Stunde des Tages)')
    plt.ylabel('Anzahl der Passagiere')
    plt.xticks(hours)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

# Führe die Funktion aus, um den kombinierten Plot zu erstellen
plot_combined_passenger_distribution(filenames)


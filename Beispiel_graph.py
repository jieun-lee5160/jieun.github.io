import matplotlib.pyplot as plt

# Angenommene Daten
strategien = ["Strategie1", "Strategie2", "Strategie3"]
durchschnitts_wartezeiten = {
    "Tag1": [10, 15, 8],
    "Tag2": [12, 14, 10],
    "Tag3": [11, 13, 9]
}

# Erstellen des Balkendiagramms
fig, ax = plt.subplots()
for i, tag in enumerate(durchschnitts_wartezeiten):
    werte = durchschnitts_wartezeiten[tag]
    ax.bar([strategie + f" ({tag})" for strategie in strategien], werte, label=tag)

ax.set_ylabel('Durchschnittliche Wartezeit')
ax.set_title('Durchschnittliche Wartezeiten nach Strategie und Tag')
ax.legend()

plt.show()

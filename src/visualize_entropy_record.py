import json
import numpy as np
import matplotlib.pyplot as plt
import os

# -------------------
# LOAD ALL GAMES
# -------------------
# target_dir = "BayesMin_vs_Random"
target_dir = "OmniMax_vs_BayesMin"  # adjust if needed

entropy_records = []

for filename in os.listdir(target_dir):
    if filename.endswith(".json"):
        with open(os.path.join(target_dir, filename), "r") as f:
            data = json.load(f)
            for key in data.keys():
                if key != "simulation results":
                    entropy_record = data[key]["results"]["entropy_record"]
                    entropy_records.append(entropy_record)

# -------------------
# ALIGN LENGTHS
# -------------------
# Games may have different number of turns. Pad with NaN for shorter games.
max_len = max(len(rec) for rec in entropy_records)
entropy_array = np.full((len(entropy_records), max_len), np.nan)

for i, rec in enumerate(entropy_records):
    entropy_array[i, : len(rec)] = rec

# -------------------
# MEAN ± STD PLOT
# -------------------
mean_entropy = np.nanmean(entropy_array, axis=0)
std_entropy = np.nanstd(entropy_array, axis=0)
turns = np.arange(max_len)

plt.figure(figsize=(8, 5))
plt.plot(turns, mean_entropy, label="Mean Entropy", color="blue")
plt.fill_between(
    turns,
    mean_entropy - std_entropy,
    mean_entropy + std_entropy,
    color="blue",
    alpha=0.2,
    label="±1 Std Dev",
)
plt.xlabel("Turn")
plt.ylabel("Entropy")
plt.title("Average Entropy Over 200 Games \n OmniMax Vs BayesMin")
plt.legend()
plt.savefig("Entropy Record BayesMin Vs OmniMax")
plt.show()

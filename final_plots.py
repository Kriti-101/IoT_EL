import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter

# -------------------------------
# Load data
# -------------------------------
timestamps = []
raw_error = []
filt_error = []
freq_corr_ppm = []

with open("error_log.csv", "r") as f:
    reader = csv.reader(f)
    for row in reader:
        if len(row) != 4:
            continue
        timestamps.append(float(row[0]))
        raw_error.append(float(row[1]))
        filt_error.append(float(row[2]))
        freq_corr_ppm.append(float(row[3]))

timestamps = np.array(timestamps)
t = timestamps - timestamps[0]  # relative time (s)

raw_error = np.array(raw_error)
filt_error = np.array(filt_error)
freq_corr_ppm = np.array(freq_corr_ppm)

# -------------------------------
# Optional smoothing (paper-style)
# -------------------------------
if len(freq_corr_ppm) > 51:
    freq_corr_ppm_smooth = savgol_filter(freq_corr_ppm, 51, 3)
else:
    freq_corr_ppm_smooth = freq_corr_ppm

# -------------------------------
# FIGURE 1: Time Offset Convergence
# -------------------------------
plt.figure(figsize=(8, 4))
plt.plot(t, filt_error, linewidth=1.5)
plt.xlabel("Time (s)")
plt.ylabel("Offset Error (s)")
plt.title("Time Offset Convergence")
plt.grid(True)
plt.tight_layout()
plt.show()

# -------------------------------
# FIGURE 2: Frequency Drift Estimation
# -------------------------------
plt.figure(figsize=(8, 4))
plt.plot(t, freq_corr_ppm_smooth, linewidth=1.5)
plt.xlabel("Time (s)")
plt.ylabel("Estimated Frequency Correction (ppm)")
plt.title("Frequency Drift Estimation Convergence")
plt.grid(True)
plt.tight_layout()
plt.show()

# -------------------------------
# FIGURE 3: Absolute Synchronization Error
# -------------------------------
abs_error = np.abs(filt_error)

plt.figure(figsize=(8, 4))
plt.plot(t, abs_error, linewidth=1.5)
plt.xlabel("Time (s)")
plt.ylabel("Absolute Time Error (s)")
plt.title("Absolute Synchronization Error Over Time")
plt.grid(True)
plt.tight_layout()
plt.show()

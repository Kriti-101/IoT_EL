import numpy as np
import csv

# -------------------------------
# Parameters
# -------------------------------
CSV_FILE = "error_log.csv"
TRANSIENT_SAMPLES = 50   # ignore startup transient

timestamps = []
raw_errors = []
filtered_errors = []
freq_corr = []

# -------------------------------
# Load data
# -------------------------------
with open(CSV_FILE, "r") as f:
    reader = csv.reader(f)
    for row in reader:
        if len(row) != 4:
            continue
        t, raw, filt, freq = map(float, row)
        timestamps.append(t)
        raw_errors.append(raw)
        filtered_errors.append(filt)
        freq_corr.append(freq)

filtered_errors = np.array(filtered_errors)

# -------------------------------
# Remove transient
# -------------------------------
steady_errors = filtered_errors[TRANSIENT_SAMPLES:]

abs_errors = np.abs(steady_errors)

# -------------------------------
# Metrics
# -------------------------------
mae = np.mean(abs_errors)
rmse = np.sqrt(np.mean(steady_errors ** 2))
max_error = np.max(abs_errors)
p95 = np.percentile(abs_errors, 95)

# -------------------------------
# Print results
# -------------------------------
print("=== Synchronization Performance Metrics ===")
print(f"Mean Absolute Error (MAE):     {mae*1000:.3f} ms")
print(f"Root Mean Square Error (RMSE): {rmse*1000:.3f} ms")
print(f"Maximum Absolute Error:       {max_error*1000:.3f} ms")
print(f"95th Percentile Error:        {p95*1000:.3f} ms")
print(f"Samples Used:                {len(steady_errors)}")

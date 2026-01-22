import matplotlib.pyplot as plt

# -------------------------------
# USER INPUT (from node startup)
# -------------------------------
TRUE_DRIFT_PPM = -25.68  # <<< replace with printed value

# -------------------------------
# Load log data
# -------------------------------
t, raw, filt, freq = [], [], [], []

with open("error_log.csv") as f:
    for line in f:
        ts, r, fe, fc = line.strip().split(",")
        t.append(float(ts))
        raw.append(float(r))
        filt.append(float(fe))
        freq.append(float(fc) * 1e6)  # convert to ppm

# Normalize time
t0 = t[0]
t = [x - t0 for x in t]

# -------------------------------
# Downsample for clarity
# -------------------------------
STEP = 5
t = t[::STEP]
raw = raw[::STEP]
filt = filt[::STEP]
freq = freq[::STEP]

# -------------------------------
# Frequency estimation error
# -------------------------------
freq_error = [f + TRUE_DRIFT_PPM for f in freq]

# -------------------------------
# Plot 1: Offset convergence
# -------------------------------
plt.figure(figsize=(7, 4))
plt.plot(t, filt)
plt.xlabel("Time (s)")
plt.ylabel("Offset Error (s)")
plt.title("Time Offset Convergence")
plt.grid(True)
plt.xlim(0, 300)

# -------------------------------
# Plot 2: Frequency convergence
# -------------------------------
plt.figure(figsize=(7, 4))
plt.plot(t, freq_error)
plt.xlabel("Time (s)")
plt.ylabel("Frequency Estimation Error (ppm)")
plt.title("Frequency Drift Estimation Convergence")
plt.grid(True)
plt.xlim(0, 300)

plt.show()

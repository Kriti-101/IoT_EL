import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "google_ntp_validation.csv",
    header=None,
    names=["time", "raw_error", "filt_error", "freq_corr", "delay"]
)

t = df["time"] - df["time"].iloc[0]

plt.figure()
plt.plot(t, df["raw_error"] * 1000, label="Raw Error")
plt.plot(t, df["filt_error"] * 1000, linewidth=2, label="Filtered Error")
plt.xlabel("Time (s)")
plt.ylabel("Offset Error (ms)")
plt.title("Clock Offset Convergence (Google NTP)")
plt.legend()
plt.grid(True)
plt.show()

plt.figure()
plt.plot(t, df["freq_corr"] * 1e6)
plt.xlabel("Time (s)")
plt.ylabel("Frequency Correction (ppm)")
plt.title("Software PLL Frequency Adjustment")
plt.grid(True)
plt.show()

plt.figure()
plt.plot(t, df["delay"] * 1000)
plt.xlabel("Time (s)")
plt.ylabel("Network Delay (ms)")
plt.title("Measured Network Delay to Google NTP Server")
plt.grid(True)
plt.show()

steady_state = df["filt_error"].iloc[-100:] * 1000

plt.figure()
plt.hist(steady_state, bins=20)
plt.xlabel("Offset Error (ms)")
plt.ylabel("Frequency")
plt.title("Steady-State Synchronization Error Distribution")
plt.grid(True)
plt.show()

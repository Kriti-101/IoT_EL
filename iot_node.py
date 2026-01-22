import time
import random
import paho.mqtt.client as mqtt
import sys
from collections import deque
import statistics

# -------------------------------
# Hardware clock model
# -------------------------------
true_drift = random.uniform(-50, 50) * 1e-6   # ±50 ppm hardware drift
offset = random.uniform(-1, 1)                # initial phase offset (s)

# Estimated frequency correction (software PLL)
freq_correction = 0.0

# Filtering
WINDOW = 12
error_window = deque(maxlen=WINDOW)

# Software clock
local_clock = time.time()
last_update = time.time()

# State thresholds
LOCK_THRESHOLD = 0.01    # 10 ms
last_rx_time = None

# MQTT
client = mqtt.Client()
client.connect("localhost", 1883, 60)

# -------------------------------
# Synchronization callback
# -------------------------------
def on_message(client, userdata, msg):
    global offset, freq_correction, local_clock, last_update, last_rx_time

    rx_time = time.time()
    server_time = float(msg.payload.decode())

    # -------- State-dependent network delay --------
    if abs(offset) < LOCK_THRESHOLD:
        net_delay = random.uniform(0, 0.02)   # stable link when locked
    else:
        net_delay = random.uniform(0, 0.2)    # acquisition phase
    time.sleep(net_delay)
    # ----------------------------------------------

    # Incremental software clock update
    now = time.time()
    dt = now - last_update
    last_update = now

    local_clock += dt * (1 + true_drift + freq_correction)
    local_time = local_clock + offset

    # Delay estimation (assume quasi-symmetric)
    if last_rx_time is None:
        delay_est = net_delay / 2
    else:
        delay_est = (rx_time - last_rx_time) / 2
    last_rx_time = rx_time

    # Phase error
    error = (server_time + delay_est) - local_time
    error_window.append(error)

    # Robust filtering
    filt_error = statistics.median(error_window)
    abs_error = abs(filt_error)

    # -------- State machine --------
    if abs_error < LOCK_THRESHOLD:
        state = "LOCKED"
        ALPHA = 0.02
        BETA  = 0.001
    elif abs_error < 0.5:
        state = "SYNCING"
        ALPHA = 0.15
        BETA  = 0.01
    else:
        state = "HOLDOVER"
        ALPHA = 0.0
        BETA  = 0.0
    # --------------------------------

    # -------- Clock discipline --------
    offset += ALPHA * filt_error
    freq_correction += BETA * filt_error

    # Anti-windup protection
    MAX_PPM = 100e-6
    freq_correction = max(-MAX_PPM, min(MAX_PPM, freq_correction))
    # ---------------------------------

    # Console output
    sys.stdout.write(
        f"\rState: {state:<8} | "
        f"Error: {abs_error:8.6f} s | "
        f"Freq Corr: {freq_correction*1e6:7.3f} ppm"
    )
    sys.stdout.flush()

    # Logging (IEEE-ready CSV)
    with open("error_log.csv", "a") as f:
        f.write(
            f"{time.time()},"
            f"{error},"
            f"{filt_error},"
            f"{freq_correction}\n"
        )

# -------------------------------
# MQTT setup
# -------------------------------
client.subscribe("ntp/stratum2")
client.on_message = on_message
client.loop_start()

print(f"IoT Node Started | True Drift = {true_drift*1e6:.2f} ppm")

while True:
    time.sleep(1)

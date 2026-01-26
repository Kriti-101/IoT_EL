import time
import random
import socket
import struct
import sys
from collections import deque
import statistics

# -------------------------------
# Google NTP client
# -------------------------------
NTP_SERVER = "time.google.com"
NTP_PORT = 123
NTP_EPOCH = 2208988800

def get_google_time():
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(5)

    msg = b'\x1b' + 47 * b'\0'

    t0 = time.time()
    client.sendto(msg, (NTP_SERVER, NTP_PORT))
    data, _ = client.recvfrom(1024)
    t3 = time.time()

    if len(data) < 48:
        raise Exception("Invalid NTP response")

    t2_sec, t2_frac = struct.unpack("!II", data[40:48])
    t2 = t2_sec - NTP_EPOCH + t2_frac / 2**32

    delay = t3 - t0
    offset = t2 - (t0 + t3) / 2

    return t2, offset, delay

# -------------------------------
# Hardware clock model
# -------------------------------
true_drift = random.uniform(-50, 50) * 1e-6   # ±50 ppm
offset = random.uniform(-1, 1)                # initial offset (s)

freq_correction = 0.0

WINDOW = 12
error_window = deque(maxlen=WINDOW)

local_clock = time.time()
last_update = time.time()

LOCK_THRESHOLD = 0.01  # 10 ms

print(f"IoT Node Started | True Drift = {true_drift*1e6:.2f} ppm")

# -------------------------------
# Main sync loop
# -------------------------------
while True:
    try:
        # ---- Get real Google reference time ----
        server_time, ntp_offset, net_delay = get_google_time()

        # ---- Update local software clock ----
        now = time.time()
        dt = now - last_update
        last_update = now

        local_clock += dt * (1 + true_drift + freq_correction)
        local_time = local_clock + offset

        # ---- Phase error ----
        error = server_time - local_time
        error_window.append(error)

        filt_error = statistics.median(error_window)
        abs_error = abs(filt_error)

        # ---- State machine ----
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

        # ---- Clock discipline ----
        offset += ALPHA * filt_error
        freq_correction += BETA * filt_error

        MAX_PPM = 100e-6
        freq_correction = max(-MAX_PPM, min(MAX_PPM, freq_correction))

        # ---- Console output ----
        sys.stdout.write(
            f"\rState: {state:<8} | "
            f"Error: {abs_error*1000:7.3f} ms | "
            f"Delay: {net_delay*1000:6.2f} ms | "
            f"Freq Corr: {freq_correction*1e6:7.3f} ppm"
        )
        sys.stdout.flush()

        # ---- Validation log (REAL DATA) ----
        with open("google_ntp_validation.csv", "a") as f:
            f.write(
                f"{time.time()},"
                f"{error},"
                f"{filt_error},"
                f"{freq_correction},"
                f"{net_delay}\n"
            )

        time.sleep(1)

    except Exception as e:
        print("\nNTP error:", e)
        time.sleep(2)

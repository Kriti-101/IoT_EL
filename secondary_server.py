import time
import paho.mqtt.client as mqtt

offset = 0.0
ALPHA = 0.2

client = mqtt.Client()
client.connect("localhost", 1883, 60)

def on_message(client, userdata, msg):
    global offset
    ref_time = float(msg.payload.decode())
    local_time = time.time() + offset
    error = ref_time - local_time
    offset += ALPHA * error

client.subscribe("ntp/stratum1")
client.on_message = on_message
client.loop_start()

print("Secondary Time Server Started (Stratum-2)")

while True:
    client.publish("ntp/stratum2", time.time() + offset)
    time.sleep(1)

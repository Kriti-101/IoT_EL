import time
import paho.mqtt.client as mqtt

client = mqtt.Client()
client.connect("localhost", 1883, 60)

print("Primary Time Server Started (Stratum-1)")

while True:
    client.publish("ntp/stratum1", time.time())
    time.sleep(1)

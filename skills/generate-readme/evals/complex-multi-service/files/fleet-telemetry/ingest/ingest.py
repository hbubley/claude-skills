"""Subscribe to device telemetry over MQTT and push raw readings onto a Redis stream."""
import json, os
import paho.mqtt.client as mqtt
import redis

r = redis.from_url(os.environ["REDIS_URL"])

def on_message(client, userdata, msg):
    # topic: fleet/<truck_id>/telemetry  payload: {"lat":..,"lon":..,"speed_kph":..,"fuel_pct":..,"engine_temp_c":..,"ts":..}
    truck_id = msg.topic.split("/")[1]
    r.xadd("telemetry:raw", {"truck_id": truck_id, "payload": msg.payload})

c = mqtt.Client()
c.on_message = on_message
c.connect(os.environ["MQTT_URL"].split("//")[1].split(":")[0], 1883)
c.subscribe("fleet/+/telemetry")
c.loop_forever()

"""Read raw telemetry from Redis, enrich with weather, detect alerts, store in Postgres."""
import json, os
import httpx, psycopg, redis

r = redis.from_url(os.environ["REDIS_URL"])
db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
OWM = os.environ.get("OPENWEATHER_API_KEY")

def weather(lat, lon):
    if not OWM:
        return None
    resp = httpx.get("https://api.openweathermap.org/data/2.5/weather", params={"lat": lat, "lon": lon, "appid": OWM, "units": "metric"})
    return resp.json().get("weather", [{}])[0].get("main")

def alerts(reading):
    out = []
    if reading["engine_temp_c"] > 110: out.append("engine_overheat")
    if reading["fuel_pct"] < 10: out.append("low_fuel")
    if reading["speed_kph"] > 120: out.append("speeding")
    return out

last_id = "0"
while True:
    for _, entries in r.xread({"telemetry:raw": last_id}, block=5000, count=100):
        for entry_id, fields in entries:
            last_id = entry_id
            reading = json.loads(fields[b"payload"])
            truck = fields[b"truck_id"].decode()
            db.execute("INSERT INTO readings (truck_id, ts, lat, lon, speed_kph, fuel_pct, engine_temp_c, weather) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                       (truck, reading["ts"], reading["lat"], reading["lon"], reading["speed_kph"], reading["fuel_pct"], reading["engine_temp_c"], weather(reading["lat"], reading["lon"])))
            for a in alerts(reading):
                db.execute("INSERT INTO alerts (truck_id, ts, kind) VALUES (%s,%s,%s)", (truck, reading["ts"], a))

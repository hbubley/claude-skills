"""Read-only REST API over stored telemetry and alerts."""
import os
import psycopg
from fastapi import FastAPI

app = FastAPI(title="fleet-telemetry")
db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)

@app.get("/trucks")
def trucks():
    return db.execute("SELECT DISTINCT ON (truck_id) truck_id, ts, lat, lon, speed_kph, fuel_pct FROM readings ORDER BY truck_id, ts DESC").fetchall()

@app.get("/trucks/{truck_id}/history")
def history(truck_id: str, limit: int = 500):
    return db.execute("SELECT ts, lat, lon, speed_kph, fuel_pct, engine_temp_c, weather FROM readings WHERE truck_id=%s ORDER BY ts DESC LIMIT %s", (truck_id, limit)).fetchall()

@app.get("/alerts")
def alerts(since: str | None = None):
    return db.execute("SELECT truck_id, ts, kind FROM alerts WHERE (%s IS NULL OR ts > %s) ORDER BY ts DESC", (since, since)).fetchall()

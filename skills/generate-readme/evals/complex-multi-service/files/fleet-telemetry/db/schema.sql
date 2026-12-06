CREATE TABLE readings (truck_id text, ts timestamptz, lat double precision, lon double precision, speed_kph real, fuel_pct real, engine_temp_c real, weather text);
CREATE TABLE alerts (truck_id text, ts timestamptz, kind text);

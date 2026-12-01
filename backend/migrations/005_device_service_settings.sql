ALTER TABLE devices ADD COLUMN weather_lat REAL;
ALTER TABLE devices ADD COLUMN weather_lon REAL;
ALTER TABLE devices ADD COLUMN weather_location TEXT;
ALTER TABLE devices ADD COLUMN transit_station TEXT;
ALTER TABLE devices ADD COLUMN transit_station_name TEXT;
ALTER TABLE devices ADD COLUMN transit_lines TEXT;
ALTER TABLE devices ADD COLUMN timezone TEXT NOT NULL DEFAULT 'Europe/Paris';
ALTER TABLE devices ADD COLUMN locale TEXT NOT NULL DEFAULT 'en-GB';

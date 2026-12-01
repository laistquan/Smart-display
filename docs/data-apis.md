# Live data APIs

The service zone (clock, weather, metro/RER) is designed for a French deployment and returns
English fields. Both providers degrade to demonstration data instead of breaking the screen.

## Endpoints

| Method | Path | Query | Response |
| --- | --- | --- | --- |
| GET | `/api/data/weather` | `lat`, `lon`, `location` (all optional) | `{ now, location, source, demo, updatedAt }` |
| GET | `/api/data/metro` | `station`, `lines` (optional) | `{ station, source, demo, updatedAt, lines[] }` |
| GET | `/api/data/metro/lines` | `station` (optional) | `{ station, source, demo, lines:[{ value, label, mode }] }` |

`source` is `open-meteo`, `qweather`, `prim`, `demo`, or `fallback`.
`demo: true` means the values are fixed demonstration values; the display shows a `DEMO` badge.
A fallback response also contains a human-readable `warning`.

### Weather

```json
{
  "now": { "text": "Overcast", "temp": 6, "humidity": 90 },
  "location": "Paris, France",
  "source": "open-meteo",
  "demo": false,
  "observedAt": "2026-11-30T15:00",
  "updatedAt": "2026-11-30T15:06:54.276Z"
}
```

- Default provider: Open-Meteo, no API key required.
- Default coordinates: Paris (`48.8566, 2.3522`).
- Per-request override: `/api/data/weather?lat=48.85&lon=2.35&location=Paris`.
- QWeather is still supported with `WEATHER_PROVIDER=qweather` and `QWEATHER_KEY`.
- Invalid coordinates return HTTP 400 with `{ "error": "..." }`.

### Metro / RER

```json
{
  "station": "Gare de Lyon",
  "source": "prim",
  "demo": false,
  "updatedAt": "2026-11-30T15:06:54.276Z",
  "lines": [
    {
      "line": "Line 1",
      "code": "1",
      "mode": "Metro",
      "minutes": 3,
      "next": "3m",
      "direction": "La Défense",
      "time": "15:09",
      "realtime": true
    }
  ]
}
```

The backend keeps the earliest departure per line, sorts by wait time and returns at most
`TRANSIT_MAX_LINES` lines (default 3). An empty `lines` array is a valid answer when there is no
service or PRIM has no real-time coverage; the UI shows “No upcoming departures”.

### Per-device settings

The admin **Displays → Service settings** panel stores overrides on each device instead of using
the global defaults:

| Device field | Effect |
| --- | --- |
| `weatherLocation`, `weatherLat`, `weatherLon` | Weather location and coordinates for that screen |
| `transitStation` | Station name or `stop_area:IDFM:<id>` resolved by PRIM |
| `transitStationName` | Label shown above the departures |
| `transitLines` | Selected line codes, for example `["1", "14"]`; empty means no filter |
| `timezone` | IANA zone used by the clock, default `Europe/Paris` |
| `locale` | Display language, default `en-GB` |

`GET /api/display/:deviceKey` returns these values in a `service` object:

```json
{
  "service": {
    "weather": { "lat": 48.8566, "lon": 2.3522, "location": "Paris, France" },
    "transit": { "station": "Gare de Lyon", "stationName": "Gare de Lyon", "lines": ["1", "14"] },
    "timezone": "Europe/Paris",
    "locale": "fr-FR"
  }
}
```

The player sends these values as `lat`, `lon`, `location`, `station` and `lines` query parameters.
`GET /api/data/metro/lines?station=...` returns the selectable lines for the admin picker.

## PRIM setup

1. Create an account on <https://prim.iledefrance-mobilites.fr>.
2. Open **My authentication tokens → API → Generate token**.
3. Put the token in `backend/.env`:

```dotenv
TRANSIT_PROVIDER=prim
PRIM_API_KEY=your-token
TRANSIT_STOP_AREA=Gare de Lyon
```

4. Restart the backend and call `/api/data/metro`.

The backend calls the Navitia v2 API at
`https://prim.iledefrance-mobilites.fr/marketplace/v2/navitia` and sends the token in the
`apikey` header (not `Authorization: Bearer`). A station name is resolved through
`/places?q=...&type[]=stop_area` once and then cached. You can also pass a raw id:

```dotenv
TRANSIT_STOP_AREA=stop_area:IDFM:71364
TRANSIT_STATION_NAME=Gare de Lyon
```

Useful references:

- PRIM API documentation:
  <https://prim.iledefrance-mobilites.fr/en/aide-et-contact/documentation>
- PRIM call parameters and stop area ids:
  <https://prim.iledefrance-mobilites.fr/en/aide-et-contact/documentation/prise-en-main-des-api/prise-en-main-des-api-calculateur-ile-de-france-mobilites/parametres-dappel>
- Navitia technical documentation: <https://doc.navitia.io/>

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `WEATHER_PROVIDER` | `open-meteo` | `open-meteo`, `qweather`, or `demo` |
| `WEATHER_LAT` / `WEATHER_LON` | `48.8566` / `2.3522` | Default coordinates |
| `WEATHER_LOCATION` | `Paris, France` | Display label |
| `WEATHER_CACHE_TTL_MS` | `600000` | Weather cache, 10 minutes |
| `QWEATHER_KEY` | empty | Only for `qweather` |
| `TRANSIT_PROVIDER` | `prim` | `prim` or `demo` |
| `PRIM_API_KEY` | empty | PRIM API token; `IDFM_API_KEY` is also accepted |
| `TRANSIT_STOP_AREA` | `Gare de Lyon` | Station name or stop area id |
| `TRANSIT_STATION_NAME` | empty | Label override for raw ids |
| `TRANSIT_LINES` | empty | Comma-separated labels, for example `1,14,A` |
| `TRANSIT_MAX_LINES` | `3` | Maximum unique lines |
| `TRANSIT_CACHE_TTL_MS` | `240000` | Departure cache, 4 minutes |

## Quota and caching

The default PRIM quota is about 5 requests/second and 1,000 requests/day per API. The backend
caches departures for 4 minutes and deduplicates concurrent requests, so a screen polling every
5 minutes stays well below the daily limit. Weather is cached for 10 minutes. Keep one backend
per customer and do not disable the cache in production.

## Failure behavior

| Situation | Result |
| --- | --- |
| No `PRIM_API_KEY` | Demo departures, `source: "demo"`, `demo: true` |
| PRIM timeout/HTTP error | Last cached value if present; otherwise demo fallback |
| Station not found | Demo fallback with `warning` |
| No departures | `source: "prim"`, empty `lines` |
| Open-Meteo unavailable | Demo weather, `source: "fallback"`, `warning` |

Upstream errors are logged server-side and never returned as stack traces.

## Tests

```powershell
cd backend
npm test
```

`test/providers.test.js` covers payload normalization, Paris wall-clock parsing, line filtering,
PRIM stop-area resolution with the `apikey` header, live mapping with an injected fetch, and the
no-key fallback. `test/api.test.js` additionally covers metro line discovery/filtering and the
per-device service-settings round trip. No network access or real token is required for the test
suite.

# Smart Enterprise Information Display

A full-stack digital-signage dashboard for corporate lobbies. It shows company culture media,
live employee services (clock, weather, metro) and advertisements on one screen, with a
password-protected admin panel for media, devices and playlist management.

**Current status: per-device services (`1.8.0`).** The display is driven by a
`device → layout → zones → playlist → media` model. The default `lobby-main` device uses the
`classic` layout, which reproduces the original three-zone screen, so existing installations keep
their visual after the migration. Custom layouts can be created and previewed in the admin UI.
Weather is live through Open-Meteo; metro/RER is live through PRIM when `PRIM_API_KEY` is set.
Each device can choose its own weather location, metro station, displayed lines, time zone and
language.

## What works today

| Area | Capability |
| --- | --- |
| Display `/display` | Loads the default device (`lobby-main`); `?device=KEY` selects another display |
| Layouts | Five read-only presets plus custom layouts created from a grid, with a live zone preview |
| Zones | CSS Grid zones with numeric coordinates; each `media` (playlist) or `service` (clock, weather, metro); overlap and bounds are validated |
| Playlists | Ordered mixed content/ad items, per-zone image duration (3–300 s); videos play to the end |
| Devices | Multiple device keys share one deployment; each key has its own layout, service settings and URL |
| Culture/media | Images rotate on their configured duration; video ends trigger the next item; title overlay |
| Services | Per-device clock/date, weather location, metro station and line selection, time zone and language; live providers with demo fallback |
| Ads | JPG/PNG/GIF images; assign ads to any media zone; 8 s default duration |
| Admin `/admin` | Basic Auth, media/ad libraries, layout editor, device creation, service settings and metro line picker, inline layout change, playlist editor |
| Freshness | Display polls its configuration every 60 s; no manual refresh needed |
| Offline | Last good config is cached in `localStorage`; a service worker caches uploaded media and app assets |
| Reliability | Health probe drives the status dot; API failures keep the last good config |
| Upload safety | Extension + declared MIME + magic-byte checks, UUID filenames, UTF-8 original names |
| Tests | 25 tests: 17 API tests (`backend/test/api.test.js`) + 8 provider tests (`backend/test/providers.test.js`) |

### Known limitations (planned, not bugs)

- Layouts are edited through numeric grid coordinates; there is no drag-and-drop designer yet.
- Built-in layouts are read-only. Duplicate one to change its name, dimensions or zones.
- No scheduling or day-parting: a playlist is the same all day.
- Service settings are per device, not per zone: every `service` zone on a device shares the same
  weather location, metro station and clock.
- Ads are images only. Content can be JPG/PNG/GIF/MP4.
- Weather is live by default through Open-Meteo. QWeather remains an optional provider.
- Metro/RER is live only when `PRIM_API_KEY` is set; otherwise the service zone shows demo
  departures. PRIM real-time coverage is partial, and an empty departure list is normal.
- Single admin account, no roles or audit log.
- No built-in TLS; terminate HTTPS at Nginx.

## Architecture

- **Frontend**: Vue 3 (Composition API), Vue Router 5, Vite 8, Axios.
- **Backend**: Node.js 22+, Express 5, Multer, `express-basic-auth`.
- **Database**: SQLite via `better-sqlite3`, with ordered SQL migrations.

```
Browser (display / admin)
        │  /api, /uploads
        ▼
   Nginx (optional reverse proxy, same origin)
        │
        ▼
   Express API ── SQLite (database.sqlite)
        │
        └── uploads/ (files on disk)
```

## Split-screen model

```
device (device_key) ──► layout (columns × rows)
                           └─► zones (grid coordinates, kind: media | service)
                                 ├─ media   ──► playlist ──► playlist_items ──► content | ad
                                 └─ service ──► shared weather / metro / clock
```

- The default device is `lobby-main` on layout `classic`.
- Every screen opens `http://host/display?device=KEY`; without the query it uses `lobby-main`.
- A media zone can mix content and ads, reorder them, and set each image's duration.
- Service zones render the shared `ServiceScreen` widget with the device's weather, transit,
  time-zone and language settings; they have no playlist.

## Requirements

- Node.js **22 or newer** (the local development machine uses Node 26).
- npm.
- Optional: a free PRIM API key for live Paris metro/RER departures. Weather works without a
  key through Open-Meteo; QWeather remains optional.

## Quick start

### 1. Backend

```powershell
cd backend
npm install
Copy-Item .env.example .env
# Edit .env and set a real ADMIN_PASSWORD. It must not be a placeholder or contain ":".
npm start
```

The API listens on `http://localhost:3000`. Optional demo media (only inserted when the
tables are empty):

```powershell
npm run seed
```

### 2. Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open:

- Default display: `http://localhost:5173/display`
- A named display: `http://localhost:5173/display?device=branch-paris`
- Admin: `http://localhost:5173/login`

The Vite dev server proxies `/api` and `/uploads` to `http://localhost:3000`. If you change
the backend `PORT`, update `frontend/vite.config.js` accordingly.

### 3. First split-screen setup

1. Log in at `/login`.
2. Open the **Layouts** tab to use a built-in preset, or **New layout** to create a custom grid.
   Add media/service zones with numeric grid coordinates; the preview validates bounds and overlaps.
   Built-in presets are read-only — use **Duplicate** to change one.
3. Open the **Displays** tab and add a display (key, name, location, layout).
4. Open the player URL shown in the table on that screen.
5. Select the display in **Service settings**: set the weather location/coordinates, metro station,
   time zone and language. Click **Load lines**, tick the metro/RER lines to show, and save. Leave
   all lines unticked to show the next departures for every line.
6. In the zone editor, add media to each media zone, reorder, set durations, and click **Save zone**.
7. The player picks up the change within 60 seconds.

Existing culture items and ads are copied into the `classic` playlists by migration 003, so an
upgraded installation keeps showing its previous content without extra work.

## Live weather and transit

The service zone is designed for a French deployment and uses English API fields.

**Weather** is live by default with [Open-Meteo](https://open-meteo.com/). It needs no key and
uses Paris coordinates (`48.8566, 2.3522`). Override them with `WEATHER_LAT`/`WEATHER_LON`, or
per request with `?lat=...&lon=...`. Set `WEATHER_PROVIDER=demo` for a fixed demonstration or
`WEATHER_PROVIDER=qweather` plus `QWEATHER_KEY` to use QWeather.

**Metro/RER** uses the official Île-de-France Mobilités PRIM Navitia API:

1. Create a free account at <https://prim.iledefrance-mobilites.fr>.
2. Generate an API token under **My authentication tokens → API**.
3. Put it in `backend/.env` as `PRIM_API_KEY=...`.
4. Set `TRANSIT_STOP_AREA` to a station name (`Gare de Lyon`) or a stop area id
   (`stop_area:IDFM:71364`). A name is resolved once and cached.
5. Restart the backend. Without a key the service zone keeps working with demo departures and a
   `DEMO` badge; upstream failures also fall back and include a `warning` field.

The backend sends `apikey: <token>` (the PRIM header, not a Bearer token), caches departures for
4 minutes and weather for 10 minutes, and caps upstream calls at 5 s. The default PRIM quota is
about 5 requests/second and 1,000 requests/day per API, so keep one backend per customer and
leave the cache enabled.

Per-device overrides are configured in **Admin → Displays → Service settings**. A device can use a
different weather location, metro station, selected lines, time zone and display language. The
`WEATHER_*`, `TRANSIT_*` variables remain global defaults for devices without overrides;
`TRANSIT_LINES=1,14,A` is the default line filter. The admin line picker calls
`GET /api/data/metro/lines` and stores the selected codes on the device. Full details and response
examples are in [docs/data-apis.md](docs/data-apis.md).

## Environment variables

Backend (`backend/.env`):

| Variable | Required | Description |
| --- | --- | --- |
| `ADMIN_USERNAME` | yes | Admin login name (default `admin`) |
| `ADMIN_PASSWORD` | yes | Real password; placeholders and `:` are rejected at startup |
| `PORT` | no | API port, default `3000` |
| `NODE_ENV` | no | `development` or `production` |
| `WEATHER_PROVIDER` | no | `open-meteo` (default), `qweather`, or `demo` |
| `WEATHER_LAT` / `WEATHER_LON` | no | Default weather coordinates; Paris by default |
| `WEATHER_LOCATION` | no | Label shown in the service zone; default `Paris, France` |
| `WEATHER_CACHE_TTL_MS` | no | Weather cache TTL; default 10 minutes |
| `QWEATHER_KEY` | no | Only needed when `WEATHER_PROVIDER=qweather` |
| `TRANSIT_PROVIDER` | no | `prim` (default) or `demo` |
| `PRIM_API_KEY` | no | PRIM API token; empty means demo metro |
| `TRANSIT_STOP_AREA` | no | Stop area name or `stop_area:IDFM:<id>`; default `Gare de Lyon` |
| `TRANSIT_STATION_NAME` | no | Optional display label when using a raw stop area id |
| `TRANSIT_LINES` | no | Comma-separated labels to show, for example `1,14,A` |
| `TRANSIT_MAX_LINES` | no | Maximum unique lines shown; default `3` |
| `TRANSIT_CACHE_TTL_MS` | no | Departure cache TTL; default 4 minutes |
| `CORS_ORIGIN` | no | Comma-separated origins or `*` (default) |
| `DB_PATH` | no | SQLite file path; useful for tests/volumes |
| `UPLOAD_DIR` | no | Upload directory; useful for tests/volumes |

Frontend build-time variables (`frontend/.env.production`):

| Variable | Default | Description |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `/api` | API base path |
| `VITE_UPLOADS_BASE_URL` | empty | Upload origin; empty = same origin |

Both are relative by default, so the Nginx same-origin deployment needs no rebuild when the
customer domain changes.

## API

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| GET | `/api/health` | no | Status, DB check, version, uptime, weather mode |
| GET | `/api/auth-check` | Basic | Validate admin credentials |
| GET | `/api/content` | no | All content rows (library) |
| GET | `/api/content/screen/:type` | no | Legacy `culture`/`service` rows |
| POST | `/api/content` | Basic | Multipart upload (`title`, `file`); content library |
| DELETE | `/api/content/:id` | Basic | Delete row, file and playlist references |
| GET | `/api/ad` | no | Ad rows |
| POST | `/api/ad` | Basic | Multipart upload (`title`, image `file`) |
| DELETE | `/api/ad/:id` | Basic | Delete row, file and playlist references |
| GET | `/api/data/weather` | no | Weather; optional `lat`, `lon`, `location`; `demo`/`fallback` flags |
| GET | `/api/data/metro` | no | Metro/RER departures; optional `station`, `lines`; `demo`/`fallback` flags |
| GET | `/api/data/metro/lines` | no | Lines serving a station, for the admin line picker |
| GET | `/api/display` | no | Config for the default device |
| GET | `/api/display/:deviceKey` | no | Config for one device (404 if unknown/inactive) |
| GET | `/api/devices` | Basic | List devices, including their service settings |
| POST | `/api/devices` | Basic | Create device (`key`, `name`, `location`, `layoutId`, optional service fields) |
| PUT | `/api/devices/:id` | Basic | Update name/location/layout/service settings; default key is protected |
| DELETE | `/api/devices/:id` | Basic | Delete a non-default device |
| GET | `/api/layouts` | Basic | Layouts with `isSystem`, zones and playlists |
| POST | `/api/layouts` | Basic | Create a custom layout (`name`, `columns`, `rows`) |
| PUT | `/api/layouts/:id` | Basic | Rename/describe a custom layout; resize if zones still fit |
| DELETE | `/api/layouts/:id` | Basic | Delete an unused custom layout (409 if assigned) |
| POST | `/api/layouts/:id/zones` | Basic | Add a zone to a custom layout |
| PUT | `/api/zones/:id` | Basic | Rename/move a custom zone (key and kind are immutable) |
| DELETE | `/api/zones/:id` | Basic | Delete a custom zone and its playlist |
| PUT | `/api/zones/:id/playlist` | Basic | Replace a media zone playlist (`items`) |

Upload limits: JPG/PNG/GIF/MP4 for content, JPG/PNG/GIF for ads, 10 MB each.
The server checks the file extension, the declared MIME type and the file signature; rejected
uploads are deleted from disk. A playlist item references exactly one content or ad row.

## Tests and build

```powershell
cd backend
npm test                 # API + provider tests; uses a temporary DB and upload directory

cd ../frontend
npm run build            # production bundle in frontend/dist
```

The API suite covers upload validation, auth, legacy CRUD, the classic display contract, mixed
playlists, device creation/updates/deletion, per-device service settings, metro line discovery and
filtering, custom layout/zone editing and built-in read-only protection. The provider suite covers
Open-Meteo/QWeather normalization, Paris-time departure parsing, line filtering, PRIM stop-area
resolution and fallback behavior without a key.

## Deployment

For a per-client, on-premises deployment (Nginx + systemd + SQLite) see
[docs/deployment.md](docs/deployment.md) and [deploy/nginx.conf.example](deploy/nginx.conf.example).
Short version:

1. Build the frontend with `npm run build`.
2. Serve `frontend/dist` from Nginx and proxy `/api` and `/uploads` to the Node process.
3. Run the backend under systemd with `backend/.env` outside version control.
4. Back up `backend/database.sqlite` and `backend/uploads/` together.

Every customer gets an independent deployment, database and upload directory; there is no
multi-tenant routing in this release.

## Project structure

```text
smart-screen/
├── backend/
│   ├── config.js             # env parsing and validation
│   ├── db.js                 # SQLite connection + migrations
│   ├── migrations/           # ordered SQL migrations
│   ├── lib/uploads.js        # Multer config, MIME/signature checks
│   ├── middleware/           # auth and JSON error handling
│   ├── lib/display.js        # device/layout/playlist queries
│   ├── lib/device-settings.js # per-device weather/transit/timezone/locale validation
│   ├── lib/layouts.js        # custom layout/zone validation
│   ├── lib/weather.js        # Open-Meteo/QWeather adapters + cache
│   ├── lib/transit.js        # PRIM Navitia adapter, stop-area and time parsing
│   ├── routes/               # content, ad, data, display, devices, layouts, zones
│   ├── scripts/seed.js       # optional demo data
│   ├── seed/                 # demo SVG source files
│   ├── test/api.test.js      # API tests
│   ├── test/providers.test.js # weather/transit provider tests
│   ├── app.js                # Express app + graceful start/stop
│   └── uploads/              # runtime files (ignored by Git)
├── frontend/
│   ├── src/components/       # MediaZone, LayoutPreview, LayoutEditor, ServiceScreen
│   ├── src/views/            # Display, Admin, Login
│   ├── src/composables/      # usePolling
│   ├── src/i18n.js           # English/French/Chinese/German/Spanish strings
│   ├── src/api.js            # Axios client
│   ├── public/sw.js          # offline media and asset cache
│   └── vite.config.js        # dev proxy
├── deploy/                   # Nginx and systemd examples
├── docs/                     # requirements, plans, deployment guide
└── readme.md
```

## Security notes

- Set a unique `ADMIN_PASSWORD` per customer; never commit `backend/.env`.
- Put the app behind HTTPS (Nginx + certificate) when it is reachable outside the LAN.
- The API trusts the first proxy hop for client IPs; keep it bound to localhost or a private
  network and let Nginx be the only public entry point.
- Uploaded files are served with long cache headers and UUID names; only admins can add or
  delete them.

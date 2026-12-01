# Smart Screen

**English** · [中文](README.zh.md) · [Français](README.fr.md)

Smart Screen is a self-hosted digital-signage platform for company lobbies and shared spaces. It combines company culture, live workplace services (clock, weather, Paris metro/RER), advertising and employee announcements on one bright, configurable screen.

The layout is driven by a simple model: **device → layout → zones → playlist → media**. A device can use one of five presets or a custom grid, and each media zone has its own ordered playlist. Every customer runs an independent instance with its own SQLite database and upload directory.

**Current release: `1.9.0`.**

## What is included

| Area | Capability |
| --- | --- |
| Display | Bright responsive player at `/display`; `?device=KEY` selects a registered screen |
| Layouts | Five built-in presets plus custom layouts; live zone preview; bounds and overlap validation |
| Zones | `media` zones with playlists, or `service` zones with clock, weather and metro |
| Media | Images rotate on their own duration (3–300 s); videos play to the end; blurred backdrop and glass caption |
| Advertising | JPG/PNG/GIF images assigned to any media zone; 8 s default duration |
| Announcements | Deployment-wide ticker for notices, birthdays, events and welcomes; priority and active window |
| Devices | Multiple devices per deployment, each with its own layout, service settings, time zone and language |
| Live services | Open-Meteo weather by default; PRIM/Navitia metro and RER when an API key is configured |
| Admin | Five tabs: Content Library, Ad Library, Announcements, Displays, Layouts |
| Freshness | Players poll their configuration every 60 seconds; no manual refresh |
| Resilience | Last good configuration in `localStorage`; service worker caches uploaded media and app assets |
| Languages | Display locales: English, French, Chinese, German, Spanish |
| Security | Basic Auth admin, upload extension/MIME/signature checks, UUID filenames |
| Quality | 26 automated tests: 18 API + 8 provider |

## Architecture

```text
Browser (player / admin)
        │  /api, /uploads
        ▼
   Nginx (same-origin reverse proxy, optional)
        │
        ▼
   Express 5 API ── SQLite (database.sqlite)
        │
        └── uploads/ (media files on disk)
```

- **Frontend:** Vue 3 Composition API, Vue Router 5, Vite 8, Axios.
- **Backend:** Node.js 22+, Express 5, Multer, `express-basic-auth`, `better-sqlite3`.
- **Deployment:** one Node process and one SQLite file per customer; Nginx serves the built frontend and proxies `/api` and `/uploads`.

## Requirements

- Node.js **22 or newer** and npm.
- Optional: a free PRIM API key for live Paris metro/RER. Weather works without a key through Open-Meteo.

## Quick start

### 1. Backend

```powershell
cd backend
npm install
Copy-Item .env.example .env
# Edit .env and set a real ADMIN_PASSWORD.
# Placeholder passwords and passwords containing ":" are rejected at startup.
npm start
```

The API listens on `http://localhost:3000`. Optional demo media (only inserted when the library is empty):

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

- Default player: `http://localhost:5173/display`
- Named player: `http://localhost:5173/display?device=branch-paris`
- Admin: `http://localhost:5173/login`

The Vite dev server proxies `/api` and `/uploads` to port 3000.

### 3. First setup

1. Sign in at `/login`.
2. Open **Layouts** and choose a preset, or create a custom layout and add its zones.
   Built-in presets are read-only; use **Duplicate** to edit one.
3. Open **Displays**, create a display (key, name, location, layout), then open its player URL on the screen.
4. Select the display and configure **Service settings**: weather location, metro station, time zone and language.
   Click **Load lines**, tick the metro/RER lines to show, and save. No selection means all lines.
5. Add media to each media zone, reorder items, set image durations, and click **Save zone**.
6. Players pick up the change within 60 seconds.

## Live data

### Weather

Open-Meteo is the default provider and needs no key. The default location is Paris (`48.8566, 2.3522`). Change the global default with `WEATHER_LAT` / `WEATHER_LON`, or set a location per device in **Displays → Service settings**.

Providers:

- `WEATHER_PROVIDER=open-meteo` — default, no key.
- `WEATHER_PROVIDER=qweather` with `QWEATHER_KEY` — optional.
- `WEATHER_PROVIDER=demo` — fixed demonstration values.

### Metro and RER

The service uses the official Île-de-France Mobilités PRIM Navitia API:

1. Create a free account at <https://prim.iledefrance-mobilites.fr>.
2. Create an application and subscribe it to the Navitia API.
3. Copy the API key into `backend/.env` as `PRIM_API_KEY=...`.
4. Set `TRANSIT_STOP_AREA` to a station name such as `Gare de Lyon`, or a stop area id such as `stop_area:IDFM:71364`.
5. Restart the backend.

The backend sends the PRIM header `apikey: <token>`, caches departures for 4 minutes, and caps requests at 5 seconds. The default quota is about 5 requests/second and 1,000 requests/day. Without a key, the service zone shows demo departures with a `DEMO` badge. Upstream failures also fall back and keep the last usable display.

Per-device settings override the global defaults. A device can use a different station, a subset of lines, a different time zone and a different display language.

## Configuration

Backend (`backend/.env`):

| Variable | Required | Description |
| --- | --- | --- |
| `ADMIN_USERNAME` | yes | Admin login name; default `admin` |
| `ADMIN_PASSWORD` | yes | Real password; placeholders and `:` are rejected |
| `PORT` | no | API port; default `3000` |
| `NODE_ENV` | no | `development` or `production` |
| `WEATHER_PROVIDER` | no | `open-meteo` (default), `qweather`, `demo` |
| `WEATHER_LAT` / `WEATHER_LON` | no | Default coordinates; Paris by default |
| `WEATHER_LOCATION` | no | Label shown on screen; default `Paris, France` |
| `WEATHER_CACHE_TTL_MS` | no | Weather cache TTL; default 10 minutes |
| `QWEATHER_KEY` | no | Required only for `qweather` |
| `TRANSIT_PROVIDER` | no | `prim` (default) or `demo` |
| `PRIM_API_KEY` | no | PRIM token; empty means demo metro |
| `TRANSIT_STOP_AREA` | no | Station name or `stop_area:IDFM:<id>`; default `Gare de Lyon` |
| `TRANSIT_STATION_NAME` | no | Optional label when using a raw stop area id |
| `TRANSIT_LINES` | no | Default line filter, e.g. `1,14,A` |
| `TRANSIT_MAX_LINES` | no | Maximum unique lines; default `3` |
| `TRANSIT_CACHE_TTL_MS` | no | Departure cache TTL; default 4 minutes |
| `CORS_ORIGIN` | no | Comma-separated origins or `*` |
| `DB_PATH` | no | SQLite path; useful for tests and volumes |
| `UPLOAD_DIR` | no | Upload directory; useful for tests and volumes |

Frontend build (`frontend/.env.production`):

| Variable | Default | Description |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `/api` | API base path |
| `VITE_UPLOADS_BASE_URL` | empty | Upload origin; empty means same origin |

Both are relative by default, so changing the customer domain does not require a rebuild.

## Tests and build

```powershell
cd backend
npm test                 # temporary database and upload directory

cd ../frontend
npm run build            # production bundle in frontend/dist
```

The API suite covers upload validation, auth, display contracts, playlists, devices, service settings, metro line discovery, custom layouts and announcements. The provider suite covers Open-Meteo/QWeather normalization, Paris-time parsing, stop-area resolution and PRIM fallback behavior.

## Deployment

For a per-client, on-premises deployment with Nginx, systemd and SQLite, see [docs/deployment.md](docs/deployment.md) and [deploy/nginx.conf.example](deploy/nginx.conf.example).

Short version:

1. Build the frontend with `npm run build`.
2. Serve `frontend/dist` from Nginx and proxy `/api` and `/uploads` to Node.
3. Run the backend under systemd with `backend/.env` outside version control.
4. Back up `backend/database.sqlite` and `backend/uploads/` together.

## Documentation

- [Operator manual, Chinese](docs/智慧企业信息展示系统_操作手册_V2.0.docx) / [PDF](docs/智慧企业信息展示系统_操作手册_V2.0.pdf)
- [Operator manual, English](docs/Smart-Screen_Operator-Manual_V2.0_en.docx) / [PDF](docs/Smart-Screen_Operator-Manual_V2.0_en.pdf)
- [Data APIs](docs/data-apis.md)
- [Deployment guide](docs/deployment.md)
- [Backlog](docs/BACKLOG.md) — future work, intentionally without dates
- [Documentation index](docs/README.md)

## Project layout

```text
smart-screen/
├── backend/
│   ├── config.js              # environment validation
│   ├── db.js                  # SQLite connection and migrations
│   ├── migrations/            # ordered SQL migrations
│   ├── lib/                   # uploads, display, layouts, weather, transit, announcements
│   ├── middleware/            # auth and error handling
│   ├── routes/                # content, ads, data, display, devices, layouts, zones, announcements
│   ├── scripts/seed.js        # optional demo data
│   ├── test/                  # API and provider tests
│   └── app.js                 # Express app and graceful shutdown
├── frontend/
│   ├── src/components/        # MediaZone, ServiceScreen, AnnouncementTicker, layout editor
│   ├── src/views/             # Display, Admin, Login
│   ├── src/styles/theme.css   # bright studio design tokens
│   ├── src/i18n.js            # five display locales
│   ├── public/sw.js           # offline media and asset cache
│   └── vite.config.js
├── deploy/                    # Nginx and systemd examples
├── docs/                      # manuals, API, deployment, backlog
└── README.md
```

## Security notes

- Set a unique `ADMIN_PASSWORD` per customer and never commit `backend/.env`.
- Terminate HTTPS at Nginx when the instance is reachable outside the LAN.
- Uploaded files use UUID names and are validated by extension, declared MIME and file signature.
- This release has one admin account and no role separation or audit log. See the [backlog](docs/BACKLOG.md).

## License

Internal project. Add a license before distributing outside the organisation.

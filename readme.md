# Smart Enterprise Information Display

A full-stack digital-signage dashboard for corporate lobbies. It shows company culture media,
live employee services (clock, weather, metro) and advertisements on one screen, with a
password-protected admin panel for uploading and deleting media.

**Current status: M0 engineering baseline (`1.5.0-m0`).** The display still uses the original
fixed three-zone layout. Configurable single-screen zones and multi-device layouts are the M1
work described in [docs/开发计划_V1.4-V1.5.md](docs/开发计划_V1.4-V1.5.md).

## What works today

| Area | Capability |
| --- | --- |
| Display `/display` | Fixed three-zone layout: culture media left, services top-right, ads bottom-right |
| Culture zone | Images change every 6 s; videos play to the end; optional title overlay and VTT captions |
| Services | Live clock/date, weather (QWeather or demo), metro (demo data), demo badge |
| Ads | JPG/PNG/GIF images, 8 s rotation |
| Admin `/admin` | Basic Auth login, upload/delete culture media and ads, server error messages |
| Freshness | Display polls content and ads every 60 s; no manual refresh needed |
| Reliability | Health probe drives the status dot; API failures show an offline/empty state |
| Upload safety | Extension + declared MIME + magic-byte checks, UUID filenames, UTF-8 original names |
| Tests | 9 API tests (`backend/test/api.test.js`) |

### Known limitations (planned, not bugs)

- No device, layout, zone, playlist or scheduling model yet; every display opens `/display`.
- `screen_type=service` is a legacy value. The admin panel no longer offers it and new
  uploads are rejected by the server; service-zone media arrives with M1.
- Ads are images only in M0 (the old admin panel accepted MP4 but could not render it).
- Metro data is demo data. Weather is demo data until `QWEATHER_KEY` is set.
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

## Requirements

- Node.js **22 or newer** (the local development machine uses Node 26).
- npm.
- Optional: QWeather API key for live weather.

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

- Display: `http://localhost:5173/display`
- Admin: `http://localhost:5173/login`

The Vite dev server proxies `/api` and `/uploads` to `http://localhost:3000`. If you change
the backend `PORT`, update `frontend/vite.config.js` accordingly.

## Environment variables

Backend (`backend/.env`):

| Variable | Required | Description |
| --- | --- | --- |
| `ADMIN_USERNAME` | yes | Admin login name (default `admin`) |
| `ADMIN_PASSWORD` | yes | Real password; placeholders and `:` are rejected at startup |
| `PORT` | no | API port, default `3000` |
| `NODE_ENV` | no | `development` or `production` |
| `QWEATHER_KEY` | no | QWeather key; empty means demo weather |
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
| GET | `/api/content` | no | All content rows |
| GET | `/api/content/screen/:type` | no | `culture` or `service` rows |
| POST | `/api/content` | Basic | Multipart upload (`title`, `file`); culture only in M0 |
| DELETE | `/api/content/:id` | Basic | Delete row and file |
| GET | `/api/ad` | no | Ad rows |
| POST | `/api/ad` | Basic | Multipart upload (`title`, image `file`) |
| DELETE | `/api/ad/:id` | Basic | Delete row and file |
| GET | `/api/data/weather` | no | Weather (`demo` / `fallback` flags) |
| GET | `/api/data/metro` | no | Metro demo data |

Upload limits: JPG/PNG/GIF/MP4 for culture content, JPG/PNG/GIF for ads, 10 MB each.
The server checks the file extension, the declared MIME type and the file signature; rejected
uploads are deleted from disk.

## Tests and build

```powershell
cd backend
npm test                 # node --test; uses a temporary DB and upload directory

cd ../frontend
npm run build            # production bundle in frontend/dist
```

The API test suite can also be run directly with `node test/api.test.js`.

## Deployment

For a per-client, on-premises deployment (Nginx + systemd + SQLite) see
[docs/deployment.md](docs/deployment.md) and [deploy/nginx.conf.example](deploy/nginx.conf.example).
Short version:

1. Build the frontend with `npm run build`.
2. Serve `frontend/dist` from Nginx and proxy `/api` and `/uploads` to the Node process.
3. Run the backend under systemd with `backend/.env` outside version control.
4. Back up `backend/database.sqlite` and `backend/uploads/` together.

Every customer gets an independent deployment, database and upload directory; there is no
multi-tenant routing in M0.

## Project structure

```text
smart-screen/
├── backend/
│   ├── config.js             # env parsing and validation
│   ├── db.js                 # SQLite connection + migrations
│   ├── migrations/           # ordered SQL migrations
│   ├── lib/uploads.js        # Multer config, MIME/signature checks
│   ├── middleware/           # auth and JSON error handling
│   ├── routes/               # content, ad, data
│   ├── scripts/seed.js       # optional demo data
│   ├── seed/                 # demo SVG source files
│   ├── test/api.test.js      # API tests
│   ├── app.js                # Express app + graceful start/stop
│   └── uploads/              # runtime files (ignored by Git)
├── frontend/
│   ├── src/components/       # CultureScreen, ServiceScreen, AdScreen
│   ├── src/views/            # Display, Admin, Login
│   ├── src/composables/      # usePolling
│   ├── src/api.js            # Axios client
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

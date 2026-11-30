# Smart Enterprise Information Display · Initial Project Report

> **Prepared for**:  
> **Report version**: v1.3.0 
> **Date**: 2026-11-09  
> **Prepared by**:

---

## 1. Project Overview

**Smart Enterprise Information Display** is a full-stack web application for corporate digital signage. It presents three unified areas on a single dashboard — **corporate culture media, live employee services (weather, metro), and advertisements** — and ships with a **secured admin panel** for uploading, rotating, and deleting content.

The system follows a decoupled front-end / back-end architecture: **Vue 3 + Vite** on the front end, **Node.js + Express 5 + SQLite** on the back end. It is designed for centralized deployment on an enterprise intranet server, while client display screens need only a web browser — no local Node.js environment required.

After four iterations, the current version is ready for **client pilot deployment**.

---

## 2. Target Users & Use Cases

| Role | Scenario |
|------|----------|
| Corporate Admin / Branding Team | Rotate culture images and videos on office-area screens |
| Employees | Check weather, metro arrivals, and corporate announcements during commute |
| Advertisers | Deliver commercial ads to the designated ad slot |
| System Administrator | Log into the Admin panel to upload / delete media without touching code |

---

## 3. Feature Scope (v1.3.0)

### 3.1 Display Screen (`/display`)

- **Top global status bar**: brand mark + system-online indicator
- **Left main area**: corporate culture media carousel
  - Images: auto-advance every 6 seconds
  - Videos: advance on `ended` event (no `loop` conflict)
  - WebVTT caption and audio-description tracks supported
- **Top right**: digital clock (en-GB 24-hour format), date, weather (temperature / description)
- **Bottom right**: advertisement carousel (8-second rotation, with "Advertisement" compliance label)
- **Metro card**: live arrival progress bar (width computed dynamically from remaining minutes, smooth transition)

### 3.2 Admin Panel (`/login` → `/admin`)

- **Login page**: username / password form; submits a real probe to `GET /api/auth-check`; on success stores session and redirects; on failure shows "Invalid username or password"
- **Route guard**: before entering `/admin`, asynchronously calls `api.checkAuth()`; on failure clears session and redirects back to login
- **Content management**: title, type (image / video), target screen (culture / service), file upload, list view, delete (with cascading physical file deletion)
- **Ad management**: title, file upload, list view, delete (also cascades physical file deletion)
- **Pre-upload validation**: MIME whitelist (JPG / PNG / GIF / MP4) and size ≤ 10 MB, enforced on both front end and back end
- **UX details**: independent loading state for content vs. ad upload, failure alert dialogs, confirmation dialog before deletion

### 3.3 Backend API

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/auth-check` | ✅ Basic Auth | Login credential probe |
| GET | `/api/content` | ❌ | All content |
| GET | `/api/content/screen/:type` | ❌ | Filter by screen type |
| POST | `/api/content` | ✅ | Upload content |
| DELETE | `/api/content/:id` | ✅ | Delete content + physical file |
| GET | `/api/ad` | ❌ | All ads |
| POST | `/api/ad` | ✅ | Upload ad |
| DELETE | `/api/ad/:id` | ✅ | Delete ad + physical file |
| GET | `/api/data/weather` | ❌ | Weather (QWeather; mock when no key) |
| GET | `/api/data/metro` | ❌ | Metro (currently mock) |

> **Public reads, authenticated writes**: the display screen rotates content without login, while all write operations on the admin side are protected by Basic Auth — consistent with the "public screen, private control" model of digital signage.

---

## 4. Technical Architecture

```text
Browser (Display / Login / Admin)
        │  HTTP (axios; interceptor injects Basic Auth)
        ▼
Vite Dev Server :5173 ──proxy──► Express :3000
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
              /api/content      /api/ad         /api/data
                    │               │               │
                    ▼               ▼               ▼
              better-sqlite3    uploads/       QWeather / mock
              (database.sqlite)
                    │
                    ▼
           middleware/auth.js (shared Basic Auth)
```

- **Data layer**: single-file SQLite DB with `content` and `ad` tables; `sort_order` reserved for future ordering
- **File layer**: Multer writes to `backend/uploads/`; DB stores relative paths; served statically under `/uploads`
- **Auth layer**: Basic Auth defined once in `backend/middleware/auth.js` and reused by `app.js`, `content.js`, `ad.js` — password rotation requires editing one file only
- **Config layer**: separate `.env.example` for front end and back end; back end covers `PORT`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `QWEATHER_KEY`; front end covers `VITE_API_BASE_URL`, `VITE_UPLOADS_BASE_URL`
- **Decoupled deployment**: the front end can be `npm run build`-ed into static files; the back end can be deployed independently on an enterprise server

---

## 5. Delivery Readiness

| Dimension | Rating | Notes |
|-----------|--------|-------|
| Core display | ★★★★★ | All three sections present; image/video rotation robust |
| Content management | ★★★★★ | Full CRUD (create / list / delete); validation, loading, error handling, cascaded file deletion |
| Data integration | ★★★★☆ | Weather parameterized with mock fallback; metro is mock (real feed requires separate integration) |
| Security | ★★★★★ | Authenticated writes, real login probe, route-guard re-check, single source of truth for credentials |
| Deployment readiness | ★★★★★ | Configurable API / asset base URLs; env templates provided; Node version aligned |
| Accessibility / compliance | ★★★★☆ | ARIA labels, ad compliance label, video caption tracks (VTT supplied) |
| Documentation | ★★★★☆ | Complete README: env vars, run steps, deployment notes, protocol caveats |

**Verdict: Pilot Ready.**

---

## 6. Run & Deploy

### 6.1 Requirements

- **Node.js ≥ 22** (required by `better-sqlite3@13`)
- npm (bundled with Node)

### 6.2 Local Run (two terminals)

**Terminal 1 — Backend**

```bash
cd backend
cp .env.example .env        # edit .env and set ADMIN_PASSWORD
npm install
npm start                   # http://localhost:3000
```

**Terminal 2 — Frontend**

```bash
cd frontend
cp .env.example .env        # defaults are fine for local dev
npm install
npm run dev                 # http://localhost:5173
```

### 6.3 Entry Points

- Display screen: `http://localhost:5173/display`
- Admin login: `http://localhost:5173/login` (credentials from `backend/.env`)

### 6.4 Production Deployment

- **Frontend**: `npm run build` produces static files, host on Nginx / Apache; client screens need only a browser — no local Node.js
- **Backend**: deploy on an enterprise intranet server, expose `3000` (or custom `PORT`)
- **Asset base URLs**: set `VITE_API_BASE_URL` (e.g. `https://api.example.com/api`) and `VITE_UPLOADS_BASE_URL` (e.g. `https://api.example.com`) in `frontend/.env`
- **Backup**: regularly back up `backend/database.sqlite` and `backend/uploads/`

### 6.5 Critical Configuration Notes

1. `ADMIN_PASSWORD` **must** be set; there is no built-in default. Password **must not contain a colon `:`** (HTTP Basic Auth limitation).
2. If you change the backend `PORT`, update the proxy target in `frontend/vite.config.js` accordingly.
3. Weather defaults to Paris (`2.35,48.85`); override via `?location=` with coordinates or a QWeather LocationID.
4. Caption files must live under `frontend/public/` and be valid WebVTT (UTF-8, first line `WEBVTT`).

---

## 7. Known Limitations & Roadmap

### 7.1 Known Limitations (recommend including in acceptance form)

| Item | Notes |
|------|-------|
| Metro data | Currently mock, not real-time; live integration requires a data source (e.g. Citymapper / RATP API) |
| Weather data | Returns fixed mock when `QWEATHER_KEY` is unset; uses QWeather live API once configured |
| Auth model | Basic Auth single account; suitable for intranet pilot; multi-account / RBAC / audit log deferred |
| Content editing | Only upload and delete today; no title editing / reorder. `sort_order` column is reserved |
| AQI | Removed to avoid misleading data; requires QWeather air-quality endpoint if needed |

### 7.2 Roadmap (prioritized)

**P1 (candidate for first official release)**

1. Content editing and drag-and-drop reordering (reuse `sort_order`)
2. Real metro data integration (subject to data-source agreement)
3. Display-side fallback UI for API failures / offline (currently only logs to console)

**P2 (mid/long term)**

4. Multi-account + role-based access (admin / editor / viewer)
5. Audit log (who uploaded or deleted what, when)
6. Ad scheduling and time-slot control
7. Multi-language UI (currently en-GB; extendable to fr-FR)
8. Remote monitoring and heartbeat from display screens (device online status, playback logs)

---
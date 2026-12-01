# Backlog

This file records future work for Smart Screen. **No dates, milestones or commitments are attached on purpose.** Items move into delivery only when a customer need and a clear acceptance criterion exist.

Status values: `idea` — not designed yet; `ready` — scope understood; `in progress` — being built.

## Workplace experience

| Item | Why it matters | Status |
| --- | --- | --- |
| Announcement scheduling and recurrence | Publish a message for a date range or repeat it weekly without editing it twice | idea |
| Announcement targeting | Send a message to selected devices or locations instead of the whole deployment | idea |
| Birthday and new-hire feed | Replace manual birthday announcements with an optional CSV/HR import | idea |
| Events and canteen menu | A weekly calendar for talks, sports, menus and internal events | idea |
| Photo wall with QR upload | Let employees contribute photos from their phones with moderation | idea |
| Transitions and video progress | Smoother media changes and a visible progress bar for long videos | idea |
| Welcome mode | A first-day screen for a new colleague with photo, role and team | idea |

## Content and operations

| Item | Why it matters | Status |
| --- | --- | --- |
| Video advertising | Today ads are images only; support MP4 with the same validation as content | idea |
| Asset library improvements | Thumbnails, search, replace-in-place and usage count per asset | idea |
| Publish and rollback | Stage a set of playlist/layout changes and publish them atomically | idea |
| Proof of play | Record that an asset actually played on a device for advertiser reporting | idea |
| Content expiry | Automatically retire seasonal or dated media | idea |
| Bulk playlist editing | Apply the same playlist to several zones or devices | idea |

## Real-time data

| Item | Why it matters | Status |
| --- | --- | --- |
| SIRI Lite stop monitoring | Add a second PRIM endpoint for stations where Navitia coverage is weak | idea |
| Multiple transit stations per screen | Split a zone into two stations or two modes (metro and bus) | idea |
| Weather forecast | Show today/tomorrow instead of only current conditions | idea |
| Air quality and pollen | Useful workplace information for French offices | idea |
| Data source health panel | Show last refresh, last error and quota usage in the admin UI | idea |

## Reliability and deployment

| Item | Why it matters | Status |
| --- | --- | --- |
| Offline media pre-cache | Cache the next few media files, not only assets already requested | idea |
| Device heartbeat | Show online/offline and last-seen time per device in the admin UI | idea |
| Device enrolment token | Replace a shared admin password on players with a per-device token | idea |
| Docker Compose package | One-command evaluation and small deployments | idea |
| Automated backup and restore | Scheduled SQLite plus uploads backup with a tested restore path | idea |
| Reverse-proxy TLS template | Ready-to-use HTTPS configuration with renewal notes | idea |
| Deployment drill checklist | Prove install, upgrade, rollback and restore on a clean machine | ready |
| Metrics and structured logs | Request latency, upstream failures and player refresh errors | idea |

## Administration and security

| Item | Why it matters | Status |
| --- | --- | --- |
| Multiple users and roles | Separate content editors from administrators | idea |
| Audit log | Record who changed a playlist, layout, device or announcement | idea |
| Rate limiting | Protect login and public data endpoints | idea |
| Security headers | Add Helmet or equivalent headers in production | idea |
| Password rotation | Change the admin password without editing `.env` by hand | idea |
| Session model | Replace browser Basic Auth with short-lived sessions if the deployment requires it | idea |
| Multi-tenant mode | Host several customers in one instance with strong isolation | idea |

## Authoring and UI

| Item | Why it matters | Status |
| --- | --- | --- |
| Drag-and-drop layout editor | Draw zones directly instead of entering grid coordinates | idea |
| Layout templates gallery | Start from more than the five built-in presets | idea |
| Live preview on the admin page | See a device's current playlist without opening the player | idea |
| Per-zone data source | Choose weather, transit, announcements or a custom feed per service zone | idea |
| Display theme variants | Alternative bright palettes and a compact mode for small screens | idea |
| Accessibility pass | Contrast, focus order, reduced motion and screen-reader labels | ready |
| Frontend component tests | Cover playlist rotation, polling and admin forms | idea |
| Split admin CSS | `frontend/src/views/Admin.vue` keeps old rules and a large override block; consolidate to reduce CSS size | ready |

## Platform and commercial

| Item | Why it matters | Status |
| --- | --- | --- |
| White-label branding | Customer logo, colours and product name | idea |
| Template marketplace | Reusable layouts and playlists between customers | idea |
| Camera or people-counting input | Audience-aware content, only where privacy rules allow | idea |
| External content feeds | RSS, ICS calendars, internal APIs | idea |
| License and packaging | A clear licence and distribution model | idea |

## How to use this list

1. Pick one item only when it supports a real deployment or sales conversation.
2. Write the acceptance criterion before implementation.
3. Keep the release notes and operator manual in sync with the code; this backlog intentionally stays undated.

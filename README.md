# Panchayat Fund & Infrastructure Audit Dashboard

[![CI](https://github.com/yashmishra5013/geo-audit-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/yashmishra5013/geo-audit-dashboard/actions)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue) ![Tests](https://img.shields.io/badge/tests-65%20passing-brightgreen) ![Coverage](https://img.shields.io/badge/coverage-95%25-brightgreen) ![License](https://img.shields.io/badge/license-MIT-green)

A civic transparency platform that checks whether public money turned into public works. It links **sanctioned budgets** with
**geo-tagged, time-stamped photos (field, drone, satellite)** and **citizen audits**, then looks for fraud: photos taken away from
the site, pictures reused from other projects, claimed progress that the pictures do not show, and citizens who disagree with the
reports. Every project gets an explainable risk score, every change goes into a tamper-evident ledger, and a QR code on the site
board opens the project so anyone can verify or complain on the spot.

| | |
|---|---|
| ![Dashboard](docs/screenshots/01_dashboard_mix.png) | ![Before and after](docs/screenshots/08_before_after.png) |
| Dashboard (Mix theme; Light and Dark too) | **Before / after** with automatic change detection |
| ![Contractors](docs/screenshots/09_contractor_scorecard.png) | ![Complaint tracking](docs/screenshots/10_complaint_tracking.png) |
| **Contractor scorecard** | **Complaint tracking** by reference number |
| ![PDF report](docs/screenshots/07_pdf_report.png) | ![Mobile](docs/screenshots/06_mobile.png) |
| One-page PDF audit report with QR code | Phone friendly, Hindi and English |

More: [Project detail](docs/screenshots/04_project_detail.png) · [Dark](docs/screenshots/02_dashboard_dark.png) · [Light](docs/screenshots/03_dashboard_light.png) · [Risk alerts](docs/screenshots/05_risk_alerts.png)

## What makes it different
- **Fraud checks, not just a dashboard.** Geofence on photo GPS, capture time read from the photo, **perceptual-hash detection of re-used pictures** (survives resizing and recompression) and **before/after change detection** that flags "progress +20 points but the site looks the same".
- **Explainable.** Every point of risk has a sentence a sarpanch can read. No black box ([rules](docs/ARCHITECTURE.md#risk-rules-explainable)).
- **Tamper-evident.** SHA-256 hash-chained ledger, verified in one click.
- **Citizens in the loop.** Audits with their own % estimate, complaints with a reference number, a status workflow and admin replies.
- **Deliverables people use.** PDF reports per project and for the whole panchayat, QR codes for site boards, CSV import and export.

## New in 1.7
- **Staff accounts.** Panchayat staff get their own password and can change only their own panchayat. Staff logins and actions are logged. Citizen and staff phone numbers are hidden from the public.
- **PostgreSQL** through `DATABASE_URL`, portable backup and restore, Docker Compose with daily backup and HTTPS.
- **Offline field camera** (`/capture.html`): installable, keeps photos on the phone and uploads them when the connection returns.

## New in 1.6
**Bills and milestones** (money is released against verified work and matched with paid bills), **notifications** (in-app, webhook, e-mail, citizen SMS), **several panchayats with a district rollup**, and **trends and delay tracking**. See the [changelog](CHANGELOG.md).

## Features
Fund transparency · geo-tagged proof with 200 m geofence · duplicate and re-used photo detection · before/after change detection ·
satellite map and per-site satellite view · photo source (field, drone, satellite) and capture-time check · citizen audits ·
complaint tracking and workflow · contractor scorecard · project timeline · risk alerts · PDF reports · QR codes · CSV import/export ·
bills with automatic matching · stages of work and fund release · notifications · multiple panchayats and district view · monthly trends · delay and projected finish · roles (Citizen, Engineer, Admin) · Hindi and English · Light, Mix and Dark themes.

## Quick start
**Windows:** double-click `run.bat` (keep the folder outside OneDrive, Python 3.12 recommended).
**Mac / Linux:** `./run.sh`  ·  **Docker:** `docker compose up --build`  ·  **Manual:**
```bash
pip install -r requirements.txt
python -m uvicorn backend.main:app --port 8000      # open http://localhost:8000, API docs at /docs
```
Demo accounts (OTP is always `123456` in demo mode): Admin `9000000001`, Engineer `9000000002`, any other number is a Citizen.
Demo photos for the geofence check are in `docs/demo_photos/`. The demo data includes one project with real visible progress
(Amer school) and one that claims progress the pictures do not show (Solar Street Lights), plus a complaint at `C-000002` to track.

## Configuration
Copy `.env.example` to `.env`. All settings are environment variables.

| Variable | Default | Meaning |
|---|---|---|
| `DEMO_MODE` | `1` | Fixed OTP and sample accounts. Set `0` for real use (then `APP_SECRET` is mandatory) |
| `APP_SECRET` | dev value | Signs login tokens. Use a long random value |
| `SEED_DEMO` | `1` | Load 12 sample projects into an empty database. `0` starts empty |
| `BASE_URL` | request | Public address written into QR codes |
| `ADMIN_PHONES`, `ENGINEER_PHONES` | empty | Comma separated numbers given those roles |
| `RATE_LIMIT_AUTH` | `15` | Login requests per IP per minute |
| `DB_PATH`, `UPLOAD_DIR` | `data/`, `uploads/` | Storage locations |
| `ADVANCE_PCT` | `15` | Share of the sanction that may be released before any stage is verified |
| `BILL_MATCH_PCT` | `80` | Bills must cover at least this share of recorded spending |
| `NOTIFY_MIN_SEVERITY` | `warn` | Lowest severity sent outside the app (`info`, `warn`, `critical`) |
| `NOTIFY_WEBHOOK_URL` | empty | Slack / Teams / n8n webhook; receives `{"text", "event"}` |
| `NOTIFY_EMAIL_TO`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | empty | E-mail alerts. A panchayat's own addresses (Panchayats tab) override `NOTIFY_EMAIL_TO` |
| `SMS_WEBHOOK_URL` | empty | Any SMS or WhatsApp gateway taking a JSON POST `{"to", "text"}`; tells a citizen when their complaint changes |
| `NOTIFY_SCAN_MINUTES` | `60` | How often deadlines, late stages and silent sites are checked (0 = off) |

## Development
```bash
make install   # dev dependencies
make test      # pytest with coverage (fails under 80%)
make lint      # ruff check + format check
make run       # auto-reload server
```
CI runs lint and tests on Python 3.11 and 3.12. Design notes: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
Problem statement coverage: [docs/REQUIREMENTS_MATRIX.md](docs/REQUIREMENTS_MATRIX.md). For a CV, interviews and a LinkedIn post: [docs/RESUME_AND_PORTFOLIO.md](docs/RESUME_AND_PORTFOLIO.md).

## API overview
50 operations, interactive docs at `/docs`. Main ones: `GET /api/projects`, `GET /api/projects/{id}`, `POST /api/projects/{id}/photos`,
`GET /api/projects/{id}/change` (+ `change.png`), `POST /api/projects/{id}/audits`, `POST /api/projects/{id}/complaints`,
`GET /api/complaints/track/{ref}`, `POST /api/complaints/{id}/status`, `GET /api/contractors`, `GET /api/alerts`,
`GET /api/ledger/verify`, `POST /api/projects/import`, `GET /api/projects/{id}/report.pdf`, `GET /api/report.pdf`, `GET /api/projects/{id}/qr.png`.

## Honest limits
- District accounts come from environment variables; panchayat staff are limited to their own panchayat. Reads stay public by design.
- The "spending without bills" rule starts for a project when its first bill is uploaded, so projects loaded before bill tracking are not all flagged at once.
- Bill checks compare numbers, dates and names. They do not read the bill image (no OCR), so an admin still verifies the paper.
- Delay projection assumes the recent speed continues. It is an early warning, not a forecast.
- Change detection and the photo hash are **indicators, not proof**. A different camera angle or season also changes a picture. The
  project says so in the interface. A production version would add machine-learning models and satellite time series.
- EXIF GPS and time can be edited by a determined person. The checks work together (geofence, capture time, duplicate and reuse
  detection, change detection, independent citizen audits) to make cheating costly, not impossible.
- Demo OTP is fixed. Use a real SMS gateway and HTTPS for a live pilot. PDF reports are English only.

## Roadmap
PostGIS · React front end · bill OCR · real SMS OTP · automatic satellite change detection (Sentinel-2) · Hindi PDF reports.

## License
MIT. See [LICENSE](LICENSE).

## Staff accounts, backup and deployment
- Staff: phones in `ADMIN_PHONES` are district admins and manage panchayat staff at `/staff.html`, with an action log.
- Going online: set `STAFF_CODE` (8+ characters, never commit it) and a long random `APP_SECRET`.
- Backup: `python backup.py` writes a zip of the database and uploads to `backups/`. Schedule it daily and copy it off the server.
- Deploy: see [docs/DEPLOY.md](docs/DEPLOY.md).

## Known limitations
Citizen OTP outside demo mode needs an SMS gateway. The offline camera trusts the phone's clock and location, which a determined user can fake.

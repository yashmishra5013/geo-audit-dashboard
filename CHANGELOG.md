# Changelog

## 1.7
- Staff: personal passwords (scrypt), lockout after wrong attempts, logins in the action log.
- Privacy fix: full phone numbers of complainants and staff are no longer visible to the public.
- PostgreSQL support, `backup.py` / `restore.py`, Compose stack with daily backup and optional HTTPS.
- Offline field camera (PWA) with an upload queue.
- `run.bat` repairs a broken `.venv`.

## 1.6
- **Bills.** Engineers and admins upload a bill (PDF, JPG or PNG) with vendor, number, amount and date. Each bill is checked for a repeated bill number, a future date, a date before the project start, a vendor that is not the project's contractor, an amount above its stage, and bills above the sanction. Admins verify or reject. New risk rules: spending without bills, bills above sanction, bill needs review.
- **Milestones.** Stages of work (4 standard stages or custom) each unlock a share of the sanction. An admin can verify a stage only when a geofenced, non-reused site photo shows the progress it needs. Releasing more than advance + verified stages + the stage in progress raises "release ahead of work". Late stages are flagged.
- **Notifications.** In-app feed with a bell for officials, plus optional webhook (Slack, Teams, n8n), e-mail (SMTP, per-panchayat recipients) and SMS/WhatsApp gateway for citizens whose complaint changes. Events: risk rising, off-site photo, re-used photo, new and updated complaints, flagged bills, verified stages, deadlines within 7 days, late stages, silent sites. The deadline scan runs at start and every hour.
- **Multi-panchayat.** Panchayats table, a panchayat picker, a district rollup tab, `?panchayat=` on every list, report, export and analytics endpoint. CSV import accepts `panchayat` and `start_date` columns.
- **Trends and delays.** Month-by-month released, spent, billed, progress, photos and complaints; planned vs actual progress, projected finish and delay per project; "projected delay" risk rule.
- Demo data: 3 panchayats, back-dated spending, stages and bills. The database upgrades itself.

## 1.5
- Photo re-use detection (perceptual hash) and before/after change detection, each with a risk rule. Before/after slider with a red change overlay.
- Contractor scorecard, project timeline, complaint tracking (reference number, status workflow, admin reply, public lookup).
- Demo data now includes real before/after pictures, a project with no visible change, and a complaint already in review.
- Database upgrades itself: new columns are added to older databases on start.

## 1.4
- Backend split into modules (`config`, `db`, `ledger`, `geo`, `risk`, `security`, `schemas`, `reports`, `routers/*`).
- PDF audit report for one project and for the whole panchayat. QR code per project that opens the project (`#project-<id>`).
- `SEED_DEMO=0` starts with an empty database. Production mode (`DEMO_MODE=0`) refuses to start without `APP_SECRET`.
- Frontend split into `index.html`, `css/app.css`, `js/app.js`. Version check banner when page and server differ.
- CI (ruff + pytest with coverage), Docker Compose, non-root Docker image with health check.

## 1.3
- Satellite imagery toggle and per-site satellite mini map. Photo source (field, drone, satellite) and EXIF capture-time check.
- Citizen audits with a mismatch rule. Light, Mix and Dark themes.

## 1.0 – 1.2
- Geo-tagged photo upload with geofence, explainable risk engine, hash-chained ledger, complaints, CSV import and export, Hindi and English.

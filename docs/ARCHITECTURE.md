# Architecture

```mermaid
flowchart LR
  subgraph Users
    C[Citizen]:::u
    E[Field engineer / drone operator]:::u
    A[Admin / auditor]:::u
  end
  subgraph Browser[Single-page UI]
    UI[Leaflet map + satellite, Chart.js, Light/Mix/Dark, Hindi/English]
  end
  subgraph API[FastAPI]
    R[routers: auth, projects, evidence, complaints, analytics, imports, public, reports]
    RISK[risk engine: explainable rules]
    GEO[geo: EXIF GPS + capture time, haversine geofence]
    VIS[vision: perceptual hash, before/after change detection]
    LED[ledger: SHA-256 hash chain]
    PDF[reports: PDF + QR]
  end
  DB[(SQLite or PostgreSQL)]
  FS[(uploads/photos)]
  C & E & A --> UI --> R
  R --> RISK & GEO & VIS & LED & PDF
  R --> DB & FS
  classDef u fill:#fff3e0,stroke:#f08a00
```

## Folder layout
```
backend/
  main.py          app factory: middleware, routers, static files
  config.py        all settings from environment variables
  db.py            SQLite or PostgreSQL connection, schema, q()/ins()
  security.py      OTP login, signed tokens, roles, rate limit, headers
  schemas.py       request validation (pydantic)
  risk.py          rule-based risk score with reasons
  geo.py           haversine distance, EXIF GPS and capture time
  vision.py        perceptual hash (dHash) and before/after change detection (Pillow only)
  ledger.py        hash-chained audit ledger and verification
  reports.py       PDF reports and QR codes
  seed.py          optional demo data
  finance.py       bill checks, stages, release rule
  schedule.py      planned vs actual progress, projected finish
  notify.py        notification feed and channels (webhook, e-mail, SMS)
  tenancy.py       panchayats and district scoping
  routers/         auth, projects, evidence (photos, audits), complaints (tracking), analytics (contractors, change), imports, public, reports
frontend/          index.html + css/app.css + js/app.js (+ vendored Leaflet and Chart.js)
tests/             pytest suite (API, permissions, geo, ledger, import, reports, config)
```

## Risk rules (explainable)
| Rule | Points |
|---|---|
| Released more than sanctioned | 40 |
| Spent more than released | 35 |
| Citizens disagree with reported progress (2+ audits) | 35 |
| Picture re-used from an earlier upload (perceptual hash) | 30 |
| Spending far ahead of physical progress | 30 |
| Photo taken away from the site | 25 |
| Progress jumped 20+ points but the pictures show under 4% change | 25 |
| Photo taken long before upload | 20 |
| Deadline passed | 20 |
| Bills above the sanctioned amount | 40 |
| Released more than verified work allows | 35 |
| Bill needs review (repeat number, wrong vendor, odd date) | 25 |
| Spending not covered by bills (under 80%, once the project has bills) | 20 |
| Projected to finish 30+ days after the deadline | 15 |
| Stage past its due date | 15 |
| No recent geo-tagged photo | 15 |
| 2+ open complaints | 10 |

Score 50 or more is high risk, 20 or more needs review. The score is capped at 100.

## Computer vision (no heavy ML)
- **Re-used photos.** A 64-bit difference hash (dHash) of every upload is stored. A new photo within 4 bits of any earlier one is flagged, so a picture that was resized or re-saved is still found.
- **Before / after.** The earliest and latest photo of a project are compared after resizing, blurring and normalising by mean and spread. Lighting, noise and JPEG artefacts then score 0% while real construction scores clearly higher. The changed area is shown in red.
- **Why a threshold of 25.** Tuned on synthetic scenes: noise, JPEG, grain, darker and brighter lighting all gave 0.0%, while an empty plot becoming a building gave about 17%. A first version used per-image auto-contrast and reported 63% "change" from a few bright dots, which is why normalisation by mean and spread is used instead.

## Design decisions
- **Rules, not a black box.** Every point of risk has a sentence the sarpanch can read.
- **Tamper evidence, not blockchain.** Each ledger row stores the hash of the previous row, so editing history is detected by `/api/ledger/verify`.
- **One process.** SQLite for a laptop, PostgreSQL for a server, chosen by `DATABASE_URL`. The ledger lock, OTPs and rate limits are in memory, so run a single process.

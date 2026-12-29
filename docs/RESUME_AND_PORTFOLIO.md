# Resume and portfolio kit

Everything below is true for this repository. Put your own link where it says `<live link>` and add numbers only if you measured them.

## One line
Geo-tagged public-works audit platform that detects fake progress using photo GPS, perceptual hashing and before/after change
detection, with explainable risk scoring, citizen audits and a tamper-evident ledger.

## Resume bullets (pick 3 or 4)
**Backend / software engineer**
- Built a REST API (FastAPI, SQLite/PostgreSQL, 48 endpoints) that links public-works budgets with geo-tagged photos and citizen audits; role-based access (citizen, engineer, admin), OTP login with signed expiring tokens, rate limiting.
- Designed an explainable, rule-based risk engine (11 rules) where every score point carries a plain-language reason; covered by 65 automated tests at 95% coverage, with lint and tests enforced in CI (GitHub Actions, Python 3.11 and 3.12).
- Implemented fraud checks in Pillow without heavy ML: perceptual-hash (dHash) detection of re-used photos and before/after change detection; tuned the algorithm against synthetic scenes and fixed a false-positive bug (63% phantom change from per-image auto-contrast).
- Added a SHA-256 hash-chained audit ledger with one-click verification, PDF audit reports (ReportLab) and per-site QR codes that deep-link to a project.

**Full-stack / product**
- Shipped a bilingual (Hindi and English), mobile-friendly dashboard with Leaflet map and satellite imagery, Chart.js charts, a before/after slider with change overlay, and Light, Mix and Dark themes with no front-end framework.
- Delivered the complete citizen loop: QR code on site, audit with own % estimate, complaint with reference number, admin status workflow and reply, public tracking page.
- Containerised the app (non-root Docker image, health check, Docker Compose) with environment-based configuration and a production guard that refuses to start without a secret.

## Skills line (for ATS)
Python · FastAPI · REST API design · SQLite/PostgreSQL · Docker · PWA (service worker, IndexedDB) · Pillow (image processing, perceptual hashing) · ReportLab · pytest · pytest-cov · Ruff ·
GitHub Actions CI · Docker and Docker Compose · JavaScript · Leaflet · Chart.js · HTML/CSS · authentication and authorization ·
hash chaining · GIS basics (geofencing, EXIF GPS) · i18n

## LinkedIn post (edit and post)
> I built a platform that asks one question: did the public money become a public work?
>
> Panchayats spend crores on roads, schools and water, and citizens cannot see the result. My dashboard links every sanctioned budget with geo-tagged photos and citizen audits, then looks for fraud: photos taken away from the site, pictures re-used from other projects, and "progress" that the pictures do not show.
>
> The part I enjoyed most: detecting fake progress without heavy ML. A perceptual hash finds re-used photos even after resizing, and a before/after comparison flags "progress +20 points but the site looks the same". My first version reported 63% change from a few bright dots in the picture, so I tested it on synthetic scenes and normalised lighting properly.
>
> Also: explainable risk scores, a tamper-evident ledger, QR codes for site boards, PDF reports and complaint tracking. FastAPI, Pillow, 65 tests, 95% coverage.
>
> Code and demo: <live link>
>
> #Python #FastAPI #GovTech #CivicTech #OpenSource

## GitHub repository checklist
- Name: `panchayat-audit-dashboard`. Description: "Geo-tagged audit of public works with fraud detection, citizen audits and a tamper-evident ledger".
- Topics: `fastapi`, `civic-tech`, `govtech`, `geospatial`, `computer-vision`, `audit`, `python`.
- Replace `OWNER/REPO` in the README badge. Pin the repository. Add the live link to the About box.
- Record a 2 minute video (script below) and add it near the top of the README.

## 2 minute demo script
1. Dashboard: "Red is high risk. Every flag has a reason." (15 s)
2. Open **Solar Street Lights**: re-used photo and "no visible change" flags. "Progress went up 20 points but the two pictures are the same plot." (30 s)
3. Open **Govt Senior Secondary School**: drag the before/after slider, switch on the red overlay. "This is what real progress looks like." (25 s)
4. Upload `docs/demo_photos/offsite.jpg` as Engineer: outside geofence. (15 s)
5. **Track complaint** `C-000002`; then **Download PDF report** and show the QR code. (20 s)
6. **Audit ledger**, "Verify": chain intact. **Contractors** tab. (15 s)

## Interview questions you should be ready for
**How does the risk score work?** Rules, not a model: each rule adds points and stores a reason, so a user can see why a project is red. Score of 50 or more is high risk, 20 or more needs review, capped at 100. I chose rules because an auditor must be able to defend every flag.

**How do you detect fake progress photos?** Several independent checks: the GPS in the photo against a 200 m geofence; the capture time inside the photo against the upload time; a perceptual hash against every earlier upload to find re-used pictures; and a before/after comparison against the claimed progress. Citizen audits add an independent view.

**Why not just use machine learning?** Without labelled data a model would be a black box I could not explain. Pillow-based hashing and normalised differencing are explainable and testable. I list ML (construction-stage classification, Sentinel-2 time series) as the next step.

**What was the hardest bug?** My first change-detection used per-image auto-contrast. Adding about 20 bright dots to an otherwise identical picture shifted the contrast stretch and the system reported 63% change. I measured candidate normalisations on synthetic scenes (noise, JPEG, grain, brighter, darker, real construction) and chose normalisation by mean and spread with a threshold of 25, which gives 0% for lighting and noise and about 17% for a building appearing.

**How do you stop people from faking GPS or time?** I cannot fully. EXIF can be edited. The design makes cheating costly by combining checks that fail in different ways, and it says so in the README. A stronger version captures photos only inside the app.

**What is the ledger and why not blockchain?** Each event stores the hash of the previous event, so editing history breaks the chain and `/api/ledger/verify` shows where. That gives tamper evidence without the cost and complexity of a blockchain. It could be anchored to a public chain later.

**How would you scale it?** It already runs on PostgreSQL. Next: move OTPs, rate limits and the ledger lock out of process memory, use PostGIS, put PDF and image work in background workers and uploads in object storage.

**How do you test it?** 65 tests through the real API with a temporary database: permissions, geofence, duplicates, re-use detection, change detection, ledger tampering, CSV import (including all-or-nothing errors), PDF and QR output, config guards. Coverage is 95% and CI blocks a merge below 80%.

**What would you do differently?** Add proper database migrations from the start and build the front end in React with TypeScript.

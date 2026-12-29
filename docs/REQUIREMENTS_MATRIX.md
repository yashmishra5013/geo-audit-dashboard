# EN2-54 · Problem statement vs. this project

> *Transparent civic monitoring portal linking sanctioned community development budgets with time-stamped satellite/drone progress photos and citizen audits.*

| Problem statement says | What the project does | Show it in the demo |
|---|---|---|
| **Transparent civic monitoring portal** | Public dashboard, no login needed to view. Hindi and English. Light, Mix and Dark themes. Works on phones. CSV export | Open the dashboard as a guest. Switch language and theme |
| **Geo-tagged public infrastructure** | Every project has a latitude and longitude, shown on a map and on satellite imagery. Photo GPS is checked against a 200 m geofence | Open any project, scroll to "Site on satellite imagery" |
| **Sanctioned community development budgets** | Sanctioned, released and spent per project and per scheme. Over-release, over-spend and "spent ahead of work" are flagged with reasons | Open "CC Road Phase-2" (97% spent, 40% done) |
| **Time-stamped progress photos** | Each photo stores upload time and the capture time read from the photo itself (EXIF). Old photos uploaded as new are flagged. Duplicate photos are blocked | Upload `docs/demo_photos/onsite.jpg`, then a photo with an old date |
| **Satellite / drone** | Photo source can be Field, Drone or Satellite. Dashboard map has a Satellite toggle. Satellite images need no GPS tag because they are of the site itself | Click **Satellite** above the map. Upload a photo with source **Drone** |
| **Citizen audits** | Any logged-in citizen audits a work: what they see, their own % estimate and a comment. Many citizens disagreeing with the reported progress raises risk +35. Citizen complaints too | Log in as Citizen (`9000000003`), audit a project. Open "CC Road Phase-2" to see two audits that disagree with the 40% claim |
| **Linking** budgets, photos and audits | One risk score per project that combines all three, with plain-language reasons | Risk alerts tab: worst first |
| **Time-stamped photos, checked for honesty** | Re-used pictures are found with a perceptual hash. Before/after change detection compares the pictures with the claimed progress | Open "Solar Street Lights": re-used photo and "no visible change" flags. Open "Govt Senior Secondary School": before/after slider |
| **Citizen audits and follow-up** | Complaints get a reference number, a status (open, in review, resolved) and admin replies. Citizens track them publicly | **Track complaint** tab, reference `C-000002` |
| **Reporting for officials** | One-page PDF audit report per project and for the whole panchayat, with a QR code that opens the project | Project popup: **Download PDF report**. Dashboard: **Panchayat report (PDF)** |
| **Site-level access** | QR code to print and fix on the site board. Scanning opens the project so a citizen can audit or complain on the spot | Open any project, show the QR, open the printable QR |
| **Trust** | Hash-chained ledger. Editing history is detected | Audit ledger tab, "Verify ledger integrity" |
| **Scale-up** | Admin CSV import of projects | Admin login, "Import CSV" |

## What is honest to say about limits
- Satellite and drone images are uploaded and checked, not auto-downloaded from a satellite API. Next step: pull new imagery on a schedule and compare before and after.
- EXIF time and GPS can be edited by a determined person. The project reduces this with the duplicate check, geofence, capture-time check, and independent citizen audits. A stronger version would take photos only inside the app.
- Demo OTP is fixed (123456). A real SMS gateway is needed for a live pilot.

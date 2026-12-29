# EN2-54 · Pitch and Demo Script

## 1. Problem (30 seconds)
Panchayats receive crores under schemes like MGNREGA, PMGSY, Jal Jeevan Mission and Samagra Shiksha. Citizens cannot see where
the money went, auditors rely on paper files, and a work shown "complete" on paper may not exist on the ground or may be built
at the wrong place. Delays, over-billing and fake progress reports are found late, if at all.

## 2. Solution
A public dashboard that links every work to its **sanctioned funds**, **released funds**, **actual spending**, **geo-tagged site photos**
and **citizen complaints**. The system itself marks each project green, yellow or red and says exactly why.

| Pillar | What happens |
|---|---|
| Money | Sanctioned, released and spent shown side by side. Spending more than released, or releasing more than sanctioned, is flagged |
| Proof of work | Engineer uploads a site photo. GPS is read from the photo (or phone) and checked against the project location (200 m geofence). Duplicate photos are rejected |
| Explainable risk | Rule-based score, no black box. Example: "92% of budget spent, work only 40% done" (+30) |
| Citizen voice | Anyone can report a problem on a project. Two or more open complaints raise the risk |
| Trust | Every event is chained with SHA-256 hashes. Editing history is detected by "Verify ledger integrity" |
| Access | Hindi and English, works on a phone, role based (Citizen, Engineer, Admin), CSV export for auditors |

## 3. Why it is different
- Works with a normal phone camera. No special hardware or drone is needed.
- Every red flag has a plain-language reason, so a sarpanch or auditor can act on it.
- Tamper-evident record. Even the admin cannot quietly change past entries.
- Runs from one folder or Docker container with SQLite. Easy to pilot in one panchayat.

## 4. Live demo (about 4 minutes)
1. **Dashboard.** Point to the 7 headline figures, the map markers and the status chart. "Red is high risk, yellow needs review."
2. **Open "Solar Street Lights, Dudu"** (high risk). Read the reasons: money spent far ahead of work, old photo, open complaints.
3. **Log in as Engineer** (`9000000002`, OTP `123456`). Open "Govt Senior Secondary School Building".
   Upload `docs/demo_photos/onsite.jpg`. Result: *inside geofence*. Upload `offsite.jpg`. Result: *outside geofence*, risk +25.
4. **Log in as Admin** (`9000000001`). Raise "spent" above "released" on any project. The over-spend flag appears at once.
5. **Risk alerts tab.** Every flag across all projects, worst first.
6. **Audit ledger tab.** Click "Verify ledger integrity": chain intact.
7. **Switch to Hindi**, then show the phone view. Finish with the CSV download.

## 5. Likely questions
- *Can GPS be faked?* The EXIF GPS can be edited. The pilot answer is: duplicate-photo block, geofence, timestamps and citizen complaints work together. Next step is capturing photos only inside the app.
- *Why not blockchain?* A hash-chained ledger gives tamper evidence without the cost. It can be anchored to a public chain later.
- *Is data private?* Citizen phone numbers are optional and never shown publicly.
- *Scale?* SQLite for a pilot. PostgreSQL when many panchayats join.

## 6. हिंदी सार
पंचायत के हर काम को स्वीकृत राशि, जारी राशि, खर्च, जियो-टैग्ड फ़ोटो और नागरिक शिकायतों से जोड़ा गया है। सिस्टम खुद हर काम को
हरा, पीला या लाल दिखाता है और कारण भी बताता है। फ़ोटो का GPS साइट से मिलाया जाता है, हर बदलाव हैश-चेन में दर्ज होता है, और कोई भी
छेड़छाड़ पकड़ी जाती है। नागरिक मोबाइल पर हिंदी या अंग्रेज़ी में सब देख सकते हैं और शिकायत कर सकते हैं।

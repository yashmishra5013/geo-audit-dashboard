"""Optional demo data (12 projects around Jaipur). Disable with SEED_DEMO=0."""

import hashlib
import io
import time
from datetime import date, datetime, timedelta

from PIL import Image, ImageDraw

from .config import DAY, DUP_HAMMING, SEED_DEMO, UPLOADS
from .db import ins, q
from .finance import TEMPLATE, proof_progress
from .ledger import log
from .vision import change_map, dhash, hamming

# ---------------------------------------------------------------- demo data (Jaipur district)
L = 100000
# name, village, scheme, category, lat, lon, sanctioned, released, spent, progress, deadline_offset_days, contractor, last_photo_days, geo_bad, open complaints
SEED = [
    ("Govt Senior Secondary School Building", "Amer", "Samagra Shiksha", "School", 26.980, 75.850, 180, 150, 120, 68, 90, "Shree Ram Constructions", 6, 0, 0),
    ("CC Road Phase-2", "Chomu", "MGNREGA", "Road", 27.170, 75.720, 95, 95, 92, 40, 45, "Marudhar Infra", 9, 1, 1),
    ("Primary Health Centre Building", "Bassi", "NHM", "Health", 26.830, 76.040, 220, 160, 150, 70, 60, "Jaipur Builders", 3, 0, 0),
    ("Village Pond Renovation", "Phagi", "MGNREGA", "Water", 26.550, 75.550, 60, 60, 64, 55, -20, "Aravali Works", 14, 0, 0),
    ("Anganwadi Centre", "Sambhar", "ICDS", "Anganwadi", 26.910, 75.190, 18, 18, 17, 100, -10, "Local Gram Samiti", 12, 0, 0),
    ("Drinking Water Pipeline", "Kotputli", "Jal Jeevan Mission", "Water", 27.700, 76.200, 340, 200, 185, 52, 75, "Neer Projects", 45, 0, 2),
    ("Panchayat Bhawan", "Shahpura", "15th Finance Commission", "Building", 27.380, 75.960, 75, 40, 38, 50, 120, "Rajputana Civil", 2, 0, 0),
    ("PMGSY Link Road", "Jamwa Ramgarh", "PMGSY", "Road", 27.170, 76.030, 410, 300, 290, 45, 100, "Highway Link Co.", 8, 0, 1),
    ("Solar Street Lights", "Dudu", "15th Finance Commission", "Energy", 26.650, 75.230, 28, 28, 28, 30, 30, "Sunrise Electricals", 60, 0, 3),
    ("Community Toilet Complex", "Viratnagar", "Swachh Bharat Mission", "Sanitation", 27.450, 76.180, 22, 22, 20, 90, 15, "Local Gram Samiti", 5, 0, 0),
    ("Check Dam", "Govindgarh", "MGNREGA", "Water", 27.050, 76.050, 48, 30, 25, 55, 80, "Aravali Works", 4, 0, 0),
    ("Playground & Boundary Wall", "Sanganer", "Samagra Shiksha", "School", 26.820, 75.800, 36, 36, 36, 80, -5, "Shree Ram Constructions", 9, 0, 0),
]
# three panchayats of Jaipur district: name, block. PAN gives the panchayat of each project (by index in SEED)
PANCHAYATS = [("Amer Gram Panchayat", "Amer"), ("Bassi Gram Panchayat", "Bassi"), ("Shahpura Gram Panchayat", "Shahpura")]
PAN = [0, 0, 1, 1, 2, 1, 2, 0, 2, 2, 0, 1]
START_AGO = [200, 150, 220, 140, 200, 200, 150, 180, 120, 100, 100, 160]  # days since the project started
COVER = {5: 0.55}  # share of the recorded spending that has bills; project 5 pays out far more than it has bills for
CTEXT = ["Work has stopped for weeks; materials not on site.", "Quality of cement looks poor, cracks already visible.", "Labour wages not paid to villagers."]


# citizen audits in the demo data: index -> [(verdict, progress seen by citizen)]
AUD = {0: [("partial", 65), ("partial", 70)], 1: [("partial", 15), ("not_started", 10)], 8: [("not_found", 0), ("not_started", 5)]}


# project index -> two site pictures (stage, noise), progress at each, and how many days ago they were taken.
# Project 0 shows real visible construction. Project 8 claims +20 points but the two pictures are the same plot.
DEMO_IMAGES = {
    0: {"a": (0, 0), "b": (2, 0), "pa": 20, "pb": 68, "da": 40, "db": 3},
    8: {"a": (0, 0), "b": (0, 40), "pa": 10, "pb": 30, "da": 75, "db": 62},
}


def _site(stage, noise=0):
    """A synthetic construction site: stage 0 empty plot, 1 walls, 2 walls and roof."""
    im = Image.new("RGB", (320, 240), (120, 170, 220))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 150, 320, 240], fill=(90, 120, 70))
    if stage >= 1:
        d.rectangle([90, 70, 230, 170], fill=(210, 195, 170))
        d.rectangle([140, 110, 180, 170], fill=(90, 60, 40))
    if stage >= 2:
        d.polygon([(75, 70), (160, 20), (245, 70)], fill=(150, 70, 55))
    if noise:
        d.point([(7 * i % 320, 11 * i % 240) for i in range(noise)], fill=(255, 255, 255))
    return im.resize((640, 480), Image.LANCZOS)


def _demo_images(pid, la, lo, now, a, b, pa, pb, da, db):
    ims, ids, first = [_site(*a), _site(*b)], [], None
    for k, (im, prog, days) in enumerate(zip(ims, (pa, pb), (da, db), strict=True)):
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85)
        raw, name, h, ts = buf.getvalue(), f"seed_{pid}_{k}.jpg", dhash(im), now - days * DAY
        (UPLOADS / "photos" / name).write_bytes(raw)
        first = h if k == 0 else first
        dup = ids[0] if k and hamming(h, first) <= DUP_HAMMING else None
        chg = change_map(ims[0], im)[0] if k else None
        ids.append(
            ins(
                "INSERT INTO photos(project_id,file,lat,lon,dist_m,geo_ok,source,sha,progress,ts,uploader,"
                "kind,taken_ts,phash,dup_of,chg_pct,chg_base) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    pid,
                    "/uploads/photos/" + name,
                    la,
                    lo,
                    12.0,
                    1,
                    "seed",
                    hashlib.sha256(raw).hexdigest(),
                    prog,
                    ts,
                    "9000000002",
                    "drone",
                    ts,
                    f"{h:016x}",
                    dup,
                    chg,
                    ids[0] if k else None,
                ),
            )
        )


def _finance(i, pid, start, deadline, spent, contractor, now, events):
    """Stages of work (verified where a good photo already shows the progress) and bills for the demo projects."""
    span = (deadline - start).days
    proof = proof_progress(pid)
    for k, (name, share, target, at) in enumerate(TEMPLATE, 1):
        ok = target <= proof
        ins(
            "INSERT INTO milestones(project_id,seq,name,share_pct,target_progress,due_date,verified,verified_ts,verified_by) VALUES(?,?,?,?,?,?,?,?,?)",
            (
                pid,
                k,
                name,
                share,
                target,
                (start + timedelta(days=round(span * at))).isoformat(),
                int(ok),
                now - (40 - 10 * k) * DAY if ok else None,
                "9000000001" if ok else None,
            ),
        )
    if not spent:
        return
    for k, (part, at) in enumerate(zip((0.4, 0.35, 0.25), (0.3, 0.55, 0.85), strict=True), 1):
        when = min(start + timedelta(days=round(span * at)), date.today() - timedelta(days=1))
        vendor = "Bright Spark Traders" if i == 8 else contractor
        bad = i == 8 and k == 1
        amount = round(spent * COVER.get(i, 1.0) * part / 1000) * 1000
        ts = datetime.combine(when, datetime.min.time()).timestamp() + 12 * 3600
        ins(
            "INSERT INTO bills(project_id,vendor,bill_no,amount,bill_date,file,sha,note,status,flags,uploader,ts) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                pid,
                vendor,
                f"INV/{pid}/{k:02d}",
                amount,
                when.isoformat(),
                None,
                hashlib.sha256(f"bill{pid}{k}".encode()).hexdigest(),
                "",
                "flagged" if bad else "verified" if k == 1 else "matched",
                "vendor_mismatch" if bad else "",
                "9000000002",
                ts,
            ),
        )
        events.append((ts, "bill", pid, {"vendor": vendor, "bill_no": f"INV/{pid}/{k:02d}", "amount": amount, "via": "demo data"}))


def seed():
    if not SEED_DEMO or q("SELECT COUNT(*) n FROM projects", one=True)["n"]:
        return
    now, today = time.time(), date.today()
    pans = [ins("INSERT INTO panchayats(name,block,district,state) VALUES(?,?,'Jaipur','Rajasthan')", (n, b)) for n, b in PANCHAYATS]
    events = []  # ledger entries with their (back-dated) times, written in time order at the end
    for i, r in enumerate(SEED):
        name, vil, sch, cat, la, lo, san, rel, sp, pr, dd, con, ph, bad, nc = r
        start = today - timedelta(days=START_AGO[i])
        pid = ins(
            "INSERT INTO projects(name,village,scheme,category,lat,lon,sanctioned,released,spent,progress,deadline,contractor,panchayat_id,start_date) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (name, vil, sch, cat, la, lo, san * L, rel * L, sp * L, pr, (today + timedelta(days=dd)).isoformat(), con, pans[PAN[i]], start.isoformat()),
        )
        t0, span = now - START_AGO[i] * DAY, START_AGO[i] * DAY
        events += [(t0, "sanction", pid, {"sanctioned": san * L})]
        events += [(t0 + f * span, "release", pid, {"released": round(rel * L * share)}) for f, share in ((0.12, 0.5), (0.5, 1.0))]
        events += [(t0 + f * span, "expenditure", pid, {"spent": round(sp * L * share)}) for f, share in ((0.4, 0.35), (0.7, 0.7), (0.93, 1.0))]
        for k in range(3):
            far = bool(bad) and k == 0
            pts = now - (ph + 12 * k) * DAY
            ins(
                "INSERT INTO photos(project_id,file,lat,lon,dist_m,geo_ok,source,sha,progress,ts,uploader,kind,taken_ts) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    pid,
                    None,
                    la,
                    lo,
                    850.0 if far else 35.0 + 10 * k,
                    0 if far else 1,
                    "seed",
                    hashlib.sha256(f"seed{i}{k}".encode()).hexdigest(),
                    max(0, pr - 15 * k),
                    pts,
                    "9000000002",
                    "drone" if k == 1 and i % 3 == 0 else "field",
                    pts,
                ),
            )
        for k in range(nc):
            ins("INSERT INTO complaints(project_id,text,phone,status,ts) VALUES(?,?,?, 'open',?)", (pid, CTEXT[k % 3], "", now - k * DAY))
        for k, (verdict, apr) in enumerate(AUD.get(i, [])):
            ins(
                "INSERT INTO audits(project_id,verdict,progress,note,phone,ts) VALUES(?,?,?,?,?,?)",
                (pid, verdict, apr, "", f"91111111{i:02d}{k}"[:10], now - (k + 1) * DAY),
            )
        if i in DEMO_IMAGES:
            _demo_images(pid, la, lo, now, **DEMO_IMAGES[i])
        _finance(i, pid, start, today + timedelta(days=dd), sp * L, con, now, events)
    for ts, kind, pid, payload in sorted(events, key=lambda e: e[0]):
        log(kind, pid, payload, ts)
    # one complaint already moved through the workflow, so the tracking page has something to show
    q(
        "UPDATE complaints SET status='in_review', reply=?, updated_ts=? WHERE id=(SELECT MIN(id) FROM complaints WHERE project_id=6)",
        ("Engineer visit is scheduled this week. We will post the result here.", now - DAY),
    )

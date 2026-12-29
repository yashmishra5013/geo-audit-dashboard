"""Admin CSV import of many projects at once (all-or-nothing, with row-level errors)."""

import csv
import io
import re
from datetime import datetime

from fastapi import APIRouter, File, Header, HTTPException, UploadFile
from fastapi.responses import Response

from ..db import ins, lock, q
from ..ledger import log
from ..security import need
from ..tenancy import find_or_create

router = APIRouter()


# ---------------------------------------------------------------- CSV import (admin)
REQUIRED = ["name", "village", "scheme", "lat", "lon", "sanctioned", "deadline"]
ALIASES = {
    "latitude": "lat",
    "longitude": "lon",
    "lng": "lon",
    "project": "name",
    "project_name": "name",
    "sanctioned_amount": "sanctioned",
    "released_amount": "released",
    "spent_amount": "spent",
    "progress_pct": "progress",
    "due_date": "deadline",
    "village_name": "village",
    "scheme_name": "scheme",
    "gram_panchayat": "panchayat",
    "start": "start_date",
    "start_on": "start_date",
}
TEMPLATE = (
    "name,village,scheme,category,lat,lon,sanctioned,released,spent,progress,deadline,contractor,panchayat,start_date\n"
    "Sample School Building,Amer,Samagra Shiksha,School,26.98,75.85,1800000,1500000,1200000,68,2027-03-31,"
    "Shree Ram Constructions,Amer Gram Panchayat,2026-04-01\n"
)


def _num(v):
    return float(re.sub(r"(?i)[\u20b9,\s%]|rs\.?", "", v))


def _date(v):
    for f in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(v, f).date().isoformat()
        except ValueError:
            pass
    raise ValueError(v)


@router.get("/api/import-template.csv")
def import_template():
    return Response(TEMPLATE, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=projects_template.csv"})


@router.post("/api/projects/import")
async def import_projects(file: UploadFile = File(...), authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    raw = await file.read()
    if len(raw) > 2 * 1024 * 1024:
        raise HTTPException(413, "too_large")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    head_line = text[:2048]
    delim = ";" if head_line.count(";") > head_line.count(",") else ("\t" if head_line.count("\t") > head_line.count(",") else ",")
    rows = [r for r in csv.reader(io.StringIO(text), delimiter=delim) if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise HTTPException(400, "bad_file")
    if len(rows) - 1 > 500:
        raise HTTPException(400, "too_many")

    def norm(h):
        return h.strip().lower().replace(" ", "_")

    head = [ALIASES.get(norm(h), norm(h)) for h in rows[0]]
    errors = [{"row": 1, "field": c, "code": "missing_column"} for c in REQUIRED if c not in head]
    if errors:
        return {"ok": False, "errors": errors, "total_errors": len(errors)}
    seen = {(r["name"].lower(), r["village"].lower()) for r in q("SELECT name, village FROM projects")}
    good, skipped = [], 0
    for i, r in enumerate(rows[1:], start=2):
        d = {h: (r[j].strip() if j < len(r) else "") for j, h in enumerate(head)}
        rec, bad = {}, []
        for f in ("name", "village", "scheme"):
            if d.get(f):
                rec[f] = d[f][:120]
            else:
                bad.append((f, "missing"))
        for f, lo, hi in (("lat", -90, 90), ("lon", -180, 180)):
            try:
                x = _num(d.get(f, "")) if d.get(f) else None
            except ValueError:
                bad.append((f, "number"))
                continue
            if x is None:
                bad.append((f, "missing"))
            elif not lo <= x <= hi:
                bad.append((f, "range"))
            else:
                rec[f] = x
        for f, req in (("sanctioned", True), ("released", False), ("spent", False)):
            if not d.get(f):
                bad.append((f, "missing")) if req else rec.__setitem__(f, 0.0)
                continue
            try:
                x = _num(d[f])
            except ValueError:
                bad.append((f, "number"))
                continue
            if x < 0 or (req and x == 0):
                bad.append((f, "range"))
            else:
                rec[f] = x
        rec["progress"] = 0
        if d.get("progress"):
            try:
                x = round(_num(d["progress"]))
                if 0 <= x <= 100:
                    rec["progress"] = x
                else:
                    bad.append(("progress", "progress"))
            except ValueError:
                bad.append(("progress", "number"))
        try:
            rec["deadline"] = _date(d.get("deadline", ""))
        except ValueError:
            bad.append(("deadline", "date"))
        rec["start_date"] = None
        if d.get("start_date"):
            try:
                rec["start_date"] = _date(d["start_date"])
            except ValueError:
                bad.append(("start_date", "date"))
        for f, c in bad:
            errors.append({"row": i, "field": f, "code": c})
        if bad:
            continue
        key = (rec["name"].lower(), rec["village"].lower())
        if key in seen:
            skipped += 1
            continue
        seen.add(key)
        rec["category"] = d.get("category") or "Other"
        rec["contractor"] = d.get("contractor", "")[:120]
        rec["panchayat"] = d.get("panchayat", "")
        good.append(rec)
    if errors:
        return {"ok": False, "errors": errors[:50], "total_errors": len(errors)}
    with lock:
        for x in good:
            pan = find_or_create(x["panchayat"])
            pid = ins(
                "INSERT INTO projects(name,village,scheme,category,lat,lon,sanctioned,released,spent,progress,deadline,contractor,panchayat_id,start_date)"
                " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    x["name"],
                    x["village"],
                    x["scheme"],
                    x["category"],
                    x["lat"],
                    x["lon"],
                    x["sanctioned"],
                    x["released"],
                    x["spent"],
                    x["progress"],
                    x["deadline"],
                    x["contractor"],
                    pan,
                    x["start_date"],
                ),
            )
            log("sanction", pid, {"sanctioned": x["sanctioned"], "by": u["p"], "via": "csv"})
            if x["released"]:
                log("release", pid, {"released": x["released"], "via": "csv"})
            if x["spent"]:
                log("expenditure", pid, {"spent": x["spent"], "via": "csv"})
    return {"ok": True, "imported": len(good), "skipped": skipped}

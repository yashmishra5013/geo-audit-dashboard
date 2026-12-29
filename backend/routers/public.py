"""Public, read-only endpoints (transparency): stats, alerts, ledger, CSV export, version."""

import csv
import io

from fastapi import APIRouter
from fastapi.responses import Response

from ..config import VERSION
from ..db import q
from ..ledger import verify_ledger
from ..risk import view
from ..security import public_ledger
from ..tenancy import check, projects_in

router = APIRouter()


@router.get("/api/version")
def version():
    return {"version": VERSION}


@router.get("/api/stats")
def stats(panchayat: int | None = None):
    ps = [view(p) for p in projects_in(panchayat)]
    by = {"green": 0, "yellow": 0, "red": 0}
    schemes = {}
    for p in ps:
        by[p["status"]] += 1
        s = schemes.setdefault(p["scheme"], {"scheme": p["scheme"], "count": 0, "sanctioned": 0, "spent": 0})
        s["count"] += 1
        s["sanctioned"] += p["sanctioned"]
        s["spent"] += p["spent"]
    n = len(ps) or 1
    ids = {p["id"] for p in ps}
    return {
        "projects": len(ps),
        "sanctioned": sum(p["sanctioned"] for p in ps),
        "released": sum(p["released"] for p in ps),
        "spent": sum(p["spent"] for p in ps),
        "avg_progress": round(sum(p["progress"] for p in ps) / n, 1),
        "by_status": by,
        "alerts": sum(len(p["flags"]) for p in ps),
        "open_complaints": sum(p["open_complaints"] for p in ps),
        "photos": sum(r["project_id"] in ids for r in q("SELECT project_id FROM photos")),
        "billed": sum(b["amount"] for b in q("SELECT amount, project_id FROM bills WHERE status!='rejected'") if b["project_id"] in ids),
        "delayed": sum(p["schedule"] in ("delayed", "overdue") for p in ps),
        "schemes": sorted(schemes.values(), key=lambda s: -s["sanctioned"]),
    }


@router.get("/api/alerts")
def alerts(panchayat: int | None = None):
    out = [
        {"project_id": p["id"], "name": p["name"], "village": p["village"], "status": p["status"], **f}
        for p in map(view, projects_in(panchayat))
        for f in p["flags"]
    ]
    return sorted(out, key=lambda a: -a["pts"])


@router.get("/api/ledger")
def ledger(limit: int = 100, panchayat: int | None = None):
    n = min(max(limit, 1), 500)
    if panchayat is None:
        return [public_ledger(r) for r in q("SELECT * FROM ledger ORDER BY id DESC LIMIT ?", (n,))]
    check(panchayat)
    return [
        public_ledger(r)
        for r in q("SELECT * FROM ledger WHERE project_id IN (SELECT id FROM projects WHERE panchayat_id=?) ORDER BY id DESC LIMIT ?", (panchayat, n))
    ]


@router.get("/api/ledger/verify")
def ledger_verify():
    return verify_ledger()


@router.get("/api/export.csv")
def export_csv(panchayat: int | None = None):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(
        [
            "id",
            "name",
            "village",
            "scheme",
            "panchayat",
            "sanctioned",
            "released",
            "spent",
            "billed",
            "progress",
            "deadline",
            "schedule",
            "risk",
            "status",
            "flags",
        ]
    )
    names = {r["id"]: r["name"] for r in q("SELECT id, name FROM panchayats")}
    billed = {}
    for b in q("SELECT project_id, amount FROM bills WHERE status!='rejected'"):
        billed[b["project_id"]] = billed.get(b["project_id"], 0) + b["amount"]
    for p in map(view, projects_in(panchayat)):
        w.writerow(
            [
                p["id"],
                p["name"],
                p["village"],
                p["scheme"],
                names.get(p["panchayat_id"], ""),
                p["sanctioned"],
                p["released"],
                p["spent"],
                billed.get(p["id"], 0),
                p["progress"],
                p["deadline"],
                p["schedule"],
                p["risk"],
                p["status"],
                ";".join(f["code"] for f in p["flags"]),
            ]
        )
    return Response(buf.getvalue(), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=audit_export.csv"})

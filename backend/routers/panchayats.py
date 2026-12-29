"""Panchayats (tenants) and the district rollup that compares them."""

from fastapi import APIRouter, Header, HTTPException

from ..db import IntegrityError, ins, q
from ..ledger import log
from ..risk import view
from ..schemas import PanchayatIn
from ..security import current_user, need

router = APIRouter()


def _row(pan, admin):
    ps = [view(p) for p in q("SELECT * FROM projects WHERE panchayat_id=?", (pan["id"],))]
    n = len(ps) or 1
    out = {
        "id": pan["id"],
        "name": pan["name"],
        "block": pan["block"] or "",
        "district": pan["district"] or "",
        "state": pan["state"] or "",
        "projects": len(ps),
        "sanctioned": sum(p["sanctioned"] for p in ps),
        "released": sum(p["released"] for p in ps),
        "spent": sum(p["spent"] for p in ps),
        "avg_progress": round(sum(p["progress"] for p in ps) / n, 1),
        "avg_risk": round(sum(p["risk"] for p in ps) / n),
        "red": sum(p["status"] == "red" for p in ps),
        "yellow": sum(p["status"] == "yellow" for p in ps),
        "green": sum(p["status"] == "green" for p in ps),
        "open_complaints": sum(p["open_complaints"] for p in ps),
        "delayed": sum(p["schedule"] in ("delayed", "overdue") for p in ps),
    }
    if admin:  # official e-mail addresses are not public
        out["notify_email"] = pan["notify_email"] or ""
    return out


@router.get("/api/panchayats")
def list_panchayats(authorization: str = Header(None)):
    u = current_user(authorization or "")
    admin = bool(u and u["r"] == "admin")
    return sorted((_row(p, admin and u["pan"] in (None, p["id"])) for p in q("SELECT * FROM panchayats")), key=lambda r: (-r["avg_risk"], r["name"]))


@router.post("/api/panchayats", status_code=201)
def add_panchayat(b: PanchayatIn, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    try:
        pid = ins(
            "INSERT INTO panchayats(name,block,district,state,notify_email) VALUES(?,?,?,?,?)", (b.name.strip(), b.block, b.district, b.state, b.notify_email)
        )
    except IntegrityError:
        raise HTTPException(409, "exists") from None
    log("panchayat_add", None, {"id": pid, "name": b.name.strip(), "by": u["p"]})
    return _row(q("SELECT * FROM panchayats WHERE id=?", (pid,), one=True), True)


@router.post("/api/panchayats/{pid}")
def update_panchayat(pid: int, b: PanchayatIn, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    if not q("SELECT 1 FROM panchayats WHERE id=?", (pid,), one=True):
        raise HTTPException(404, "not_found")
    try:
        q(
            "UPDATE panchayats SET name=?, block=?, district=?, state=?, notify_email=? WHERE id=?",
            (b.name.strip(), b.block, b.district, b.state, b.notify_email, pid),
        )
    except IntegrityError:
        raise HTTPException(409, "exists") from None
    log("panchayat_update", None, {"id": pid, "by": u["p"]})
    return _row(q("SELECT * FROM panchayats WHERE id=?", (pid,), one=True), True)

"""Bills (upload and matching against spending) and milestones (money released only against verified stages of work)."""

import hashlib
import io
import time
from datetime import date, timedelta

from fastapi import APIRouter, File, Form, Header, HTTPException, UploadFile
from PIL import Image

from ..config import BILL_MAX_MB, UPLOADS
from ..db import ins, lock, q
from ..finance import BILL_WHY, TEMPLATE, bill_summary, bills_of, check_bill, milestones_of, proof_progress, release_state
from ..ledger import log
from ..notify import after, emit, snap
from ..risk import get_project
from ..schedule import start_of
from ..schemas import BillReviewIn, MilestoneIn
from ..security import need

router = APIRouter()


def _bill(b):
    d = dict(b)
    d["flags"] = [f for f in (b["flags"] or "").split(",") if f]
    d["file"] = b["file"] or None
    d.pop("sha", None)
    return d


def _ms(m, proof):
    d = dict(m)
    d["state"] = "verified" if m["verified"] else "ready" if proof >= m["target_progress"] else "waiting"
    return d


# ---------------------------------------------------------------- bills
@router.get("/api/projects/{pid}/bills")
def list_bills(pid: int):
    p = get_project(pid)
    bills = bills_of(pid)
    return {"summary": bill_summary(p, bills), "bills": [_bill(b) for b in bills]}


@router.post("/api/projects/{pid}/bills", status_code=201)
async def add_bill(
    pid: int,
    file: UploadFile = File(...),
    vendor: str = Form(..., min_length=2, max_length=120),
    bill_no: str = Form(..., min_length=1, max_length=40),
    amount: float = Form(..., gt=0, le=1e11),
    bill_date: str = Form(...),
    milestone_id: int = Form(None),
    note: str = Form("", max_length=300),
    authorization: str = Header(None),
):
    u = need(authorization, ("engineer", "admin"))
    p = get_project(pid)
    try:
        date.fromisoformat(bill_date)
    except ValueError:
        raise HTTPException(422, "bad_date") from None
    ms = None
    if milestone_id is not None:
        ms = q("SELECT * FROM milestones WHERE id=? AND project_id=?", (milestone_id, pid), one=True)
        if not ms:
            raise HTTPException(404, "not_found")
    raw = await file.read()
    if len(raw) > BILL_MAX_MB * 1024 * 1024:
        raise HTTPException(413, "too_large")
    if raw[:5] == b"%PDF-":
        ext = "pdf"
    else:
        try:
            Image.open(io.BytesIO(raw)).verify()
            fmt = Image.open(io.BytesIO(raw)).format
        except Exception:
            raise HTTPException(400, "bad_bill_file") from None
        if fmt not in ("JPEG", "PNG"):
            raise HTTPException(400, "bad_bill_file")
        ext = "jpg" if fmt == "JPEG" else "png"
    sha = hashlib.sha256(raw).hexdigest()
    if q("SELECT 1 FROM bills WHERE sha=?", (sha,), one=True):
        raise HTTPException(409, "duplicate")
    before = snap(pid)
    with lock:
        flags = check_bill(p, vendor, bill_no.strip(), amount, bill_date, ms)
        name = f"{sha[:24]}.{ext}"
        (UPLOADS / "bills" / name).write_bytes(raw)
        bid = ins(
            "INSERT INTO bills(project_id,milestone_id,vendor,bill_no,amount,bill_date,file,sha,note,status,flags,uploader,ts)"
            " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                pid,
                milestone_id,
                vendor.strip(),
                bill_no.strip(),
                amount,
                bill_date,
                "/uploads/bills/" + name,
                sha,
                note,
                "flagged" if flags else "matched",
                ",".join(flags),
                u["p"],
                time.time(),
            ),
        )
    log("bill", pid, {"id": bid, "by": u["p"], "vendor": vendor.strip(), "bill_no": bill_no.strip(), "amount": amount, "sha": sha, "flags": flags})
    if flags:
        emit("bill_flagged", "warn", pid, bill_no=bill_no.strip(), amount=round(amount), why="; ".join(BILL_WHY[f] for f in flags))
    after(pid, before, skip=("bill_flagged",))
    return {"bill": _bill(q("SELECT * FROM bills WHERE id=?", (bid,), one=True)), "summary": bill_summary(get_project(pid))}


@router.post("/api/bills/{bid}/review")
def review_bill(bid: int, b: BillReviewIn, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    bill = q("SELECT * FROM bills WHERE id=?", (bid,), one=True)
    if not bill:
        raise HTTPException(404, "not_found")
    before = snap(bill["project_id"])
    q("UPDATE bills SET status=?, reviewed_by=?, review_note=? WHERE id=?", (b.status, u["p"], b.note, bid))
    log("bill_review", bill["project_id"], {"id": bid, "status": b.status, "by": u["p"]})
    after(bill["project_id"], before)
    return {"ok": True, "status": b.status, "summary": bill_summary(get_project(bill["project_id"]))}


# ---------------------------------------------------------------- milestones
@router.get("/api/projects/{pid}/milestones")
def list_milestones(pid: int):
    p = get_project(pid)
    proof = proof_progress(pid)
    return {"milestones": [_ms(m, proof) for m in milestones_of(pid)], "release": release_state(p)}


def _add(pid, name, share, target, due, by=None):
    seq = (q("SELECT MAX(seq) m FROM milestones WHERE project_id=?", (pid,), one=True)["m"] or 0) + 1
    return ins("INSERT INTO milestones(project_id,seq,name,share_pct,target_progress,due_date) VALUES(?,?,?,?,?,?)", (pid, seq, name, share, target, due))


@router.post("/api/projects/{pid}/milestones", status_code=201)
def add_milestone(pid: int, b: MilestoneIn, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    get_project(pid)
    with lock:
        used = q("SELECT COALESCE(SUM(share_pct),0) s FROM milestones WHERE project_id=?", (pid,), one=True)["s"]
        if used + b.share_pct > 100.0001:
            raise HTTPException(422, "share_over_100")
        mid = _add(pid, b.name, b.share_pct, b.target_progress, b.due_date)
    log("milestone_add", pid, {"id": mid, "name": b.name, "share_pct": b.share_pct, "by": u["p"]})
    return list_milestones(pid)


@router.post("/api/projects/{pid}/milestones/template", status_code=201)
def milestone_template(pid: int, authorization: str = Header(None)):
    """Four standard stages (25 / 35 / 30 / 10 % of the sanction) with due dates spread over the project's time window."""
    u = need(authorization, ("admin",))
    p = get_project(pid)
    with lock:
        if milestones_of(pid):
            raise HTTPException(409, "has_milestones")
        start = start_of(p)
        span = max((date.fromisoformat(p["deadline"]) - start).days, 4)
        for name, share, target, at in TEMPLATE:
            _add(pid, name, share, target, (start + timedelta(days=round(span * at))).isoformat())
    log("milestone_add", pid, {"template": True, "by": u["p"]})
    return list_milestones(pid)


@router.delete("/api/milestones/{mid}")
def delete_milestone(mid: int, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    m = q("SELECT * FROM milestones WHERE id=?", (mid,), one=True)
    if not m:
        raise HTTPException(404, "not_found")
    if m["verified"]:
        raise HTTPException(409, "already_verified")
    before = snap(m["project_id"])
    q("DELETE FROM milestones WHERE id=?", (mid,))
    q("UPDATE bills SET milestone_id=NULL WHERE milestone_id=?", (mid,))
    log("milestone_delete", m["project_id"], {"id": mid, "by": u["p"]})
    after(m["project_id"], before)
    return list_milestones(m["project_id"])


@router.post("/api/milestones/{mid}/verify")
def verify_milestone(mid: int, authorization: str = Header(None)):
    """Admin sign-off. Refused unless a site photo (inside the geofence, not re-used) already shows the progress this stage needs."""
    u = need(authorization, ("admin",))
    m = q("SELECT * FROM milestones WHERE id=?", (mid,), one=True)
    if not m:
        raise HTTPException(404, "not_found")
    if not m["verified"]:
        if proof_progress(m["project_id"]) < m["target_progress"]:
            raise HTTPException(422, "no_proof")
        before = snap(m["project_id"])
        q("UPDATE milestones SET verified=1, verified_ts=?, verified_by=? WHERE id=?", (time.time(), u["p"], mid))
        log("milestone_verified", m["project_id"], {"id": mid, "name": m["name"], "by": u["p"]})
        p = get_project(m["project_id"])
        emit("milestone_verified", "info", m["project_id"], name=m["name"], allowed=release_state(p)["allowed"])
        after(m["project_id"], before)
    return list_milestones(m["project_id"])

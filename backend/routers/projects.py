"""Projects: list, detail, create (admin) and fund updates (admin)."""

from fastapi import APIRouter, Header

from ..db import ins, q
from ..finance import bill_summary, bills_of, milestones_of, proof_progress, release_state
from ..ledger import log
from ..notify import after, snap
from ..risk import get_project, view
from ..schedule import assess_schedule
from ..schemas import FundsIn, ProjectIn
from ..security import current_user, mask, need, official_of, public_ledger
from ..tenancy import check, default_id, projects_in

router = APIRouter()


@router.get("/api/projects")
def projects(panchayat: int | None = None):
    return [view(p) for p in projects_in(panchayat)]


@router.get("/api/projects/{pid}")
def project(pid: int, authorization: str = Header(None)):
    d = view(get_project(pid))
    private = official_of(current_user(authorization or ""), d["panchayat_id"])
    d["photos"] = [dict(x) for x in q("SELECT * FROM photos WHERE project_id=? ORDER BY ts DESC", (pid,))]
    for x in d["photos"]:
        x["uploader"] = x["uploader"] if private else mask(x["uploader"])
    d["complaints"] = [dict(x) for x in q("SELECT * FROM complaints WHERE project_id=? ORDER BY ts DESC", (pid,))]
    for x in d["complaints"]:
        x["phone"] = x["phone"] if private else mask(x["phone"])
    d["ledger"] = [public_ledger(x) for x in q("SELECT * FROM ledger WHERE project_id=? ORDER BY id DESC LIMIT 20", (pid,))]
    d["audits"] = [
        {**{k: a[k] for k in ("verdict", "progress", "note", "ts")}, "phone": "******" + a["phone"][-4:]}
        for a in q("SELECT * FROM audits WHERE project_id=? ORDER BY ts DESC", (pid,))
    ]
    bills = bills_of(pid)
    d["bills"] = [
        {
            **{k: b[k] for k in ("id", "vendor", "bill_no", "amount", "bill_date", "file", "status", "milestone_id", "ts", "review_note")},
            "flags": [f for f in (b["flags"] or "").split(",") if f],
        }
        for b in bills
    ]
    d["bill_summary"] = bill_summary(get_project(pid), bills)
    proof = proof_progress(pid)
    d["milestones"] = [
        {
            **dict(m),
            "verified_by": m["verified_by"] if private else mask(m["verified_by"]),
            "state": "verified" if m["verified"] else "ready" if proof >= m["target_progress"] else "waiting",
        }
        for m in milestones_of(pid)
    ]
    d["release"] = release_state(get_project(pid))
    d["plan"] = assess_schedule(get_project(pid))
    pan = q("SELECT name FROM panchayats WHERE id=?", (d["panchayat_id"],), one=True)
    d["panchayat"] = pan["name"] if pan else ""
    return d


@router.post("/api/projects", status_code=201)
def add_project(b: ProjectIn, authorization: str = Header(None)):
    need(authorization, ("admin",))
    pan = check(b.panchayat_id) if b.panchayat_id is not None else default_id()
    pid = ins(
        "INSERT INTO projects(name,village,scheme,category,lat,lon,sanctioned,released,spent,progress,deadline,contractor,panchayat_id,start_date)"
        " VALUES(?,?,?,?,?,?,?,0,0,0,?,?,?,?)",
        (b.name, b.village, b.scheme, b.category, b.lat, b.lon, b.sanctioned, b.deadline, b.contractor, pan, b.start_date or None),
    )
    log("sanction", pid, {"sanctioned": b.sanctioned})
    return view(get_project(pid))


@router.post("/api/projects/{pid}/funds")
def set_funds(pid: int, b: FundsIn, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    p = get_project(pid)
    before = snap(pid)
    q("UPDATE projects SET released=?, spent=? WHERE id=?", (b.released, b.spent, pid))
    log("funds", pid, {"by": u["p"], "released": [p["released"], b.released], "spent": [p["spent"], b.spent]})
    after(pid, before)
    return view(get_project(pid))

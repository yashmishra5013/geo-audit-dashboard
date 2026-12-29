"""Complaint tracking: citizens follow a complaint by its reference, admins move it through a workflow and reply."""

import re
import time

from fastapi import APIRouter, Header, HTTPException

from ..db import q
from ..ledger import log
from ..notify import emit, tell_citizen
from ..schemas import ComplaintStatusIn
from ..security import need

router = APIRouter()


@router.get("/api/complaints/track/{ref}")
def track(ref: str):
    m = re.fullmatch(r"(?i)\s*c?-?0*(\d{1,9})\s*", ref)
    c = q("SELECT * FROM complaints WHERE id=?", (int(m.group(1)),), one=True) if m else None
    if not c:
        raise HTTPException(404, "not_found")
    p = q("SELECT name, village FROM projects WHERE id=?", (c["project_id"],), one=True)
    return {
        "ref": f"C-{c['id']:06d}",
        "project_id": c["project_id"],
        "project": p["name"],
        "village": p["village"],
        "text": c["text"],
        "status": c["status"],
        "reply": c["reply"] or "",
        "ts": c["ts"],
        "updated_ts": c["updated_ts"],
    }


@router.post("/api/complaints/{cid}/status")
def set_status(cid: int, b: ComplaintStatusIn, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    c = q("SELECT * FROM complaints WHERE id=?", (cid,), one=True)
    if not c:
        raise HTTPException(404, "not_found")
    q("UPDATE complaints SET status=?, reply=?, updated_ts=? WHERE id=?", (b.status, b.reply, time.time(), cid))
    log("complaint_status", c["project_id"], {"id": cid, "status": b.status, "by": u["p"]})
    ref = f"C-{cid:06d}"
    emit("complaint_update", "info", c["project_id"], ref=ref, status=b.status)
    tell_citizen(c["phone"], "complaint_update", ref=ref, status=b.status.replace("_", " "), reply=b.reply)
    return {"ok": True, "status": b.status}

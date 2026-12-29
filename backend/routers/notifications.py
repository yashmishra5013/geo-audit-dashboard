"""The in-app notification feed for officials, plus channel status, a test message and a manual deadline scan."""

import json

from fastapi import APIRouter, Header

from .. import config
from ..db import q
from ..notify import channels, emit, scan
from ..security import need
from ..tenancy import check

router = APIRouter()


@router.get("/api/notifications")
def feed(limit: int = 50, after_id: int = 0, panchayat: int | None = None, authorization: str = Header(None)):
    u = need(authorization, ("engineer", "admin"))
    if u["pan"] is not None:
        panchayat = u["pan"]  # panchayat staff see only their own notices
    check(panchayat)
    sql, args = "SELECT * FROM notifications WHERE id>?", [after_id]
    if panchayat is not None:
        sql, args = sql + " AND (panchayat_id=? OR panchayat_id IS NULL)", args + [panchayat]
    rows = q(sql + " ORDER BY id DESC LIMIT ?", (*args, min(max(limit, 1), 200)))
    latest = q("SELECT COALESCE(MAX(id),0) m FROM notifications", one=True)["m"]
    return {
        "latest_id": latest,
        "items": [
            {
                "id": r["id"],
                "ts": r["ts"],
                "kind": r["kind"],
                "severity": r["severity"],
                "project_id": r["project_id"],
                "data": json.loads(r["data"] or "{}"),
                "delivery": json.loads(r["delivery"] or "{}"),
            }
            for r in rows
        ],
    }


@router.get("/api/notifications/config")
def notification_config(authorization: str = Header(None)):
    need(authorization, ("admin",))
    return {"channels": channels(), "min_severity": config.NOTIFY_MIN_SEVERITY, "scan_minutes": config.NOTIFY_SCAN_MINUTES}


@router.post("/api/notifications/test")
def notification_test(authorization: str = Header(None)):
    need(authorization, ("admin",))
    return {"id": emit("test", "warn")}


@router.post("/api/notifications/scan")
def notification_scan(authorization: str = Header(None)):
    need(authorization, ("admin",))
    return {"emitted": scan()}

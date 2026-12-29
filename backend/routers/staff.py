"""Staff accounts per panchayat and the log of staff actions."""

import time

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from .. import tenancy
from ..config import ROLES, STAFF_CODE
from ..db import q
from ..security import hash_secret, need

router = APIRouter()


class StaffIn(BaseModel):
    phone: str = Field(pattern=r"^\d{10}$")
    name: str = Field(min_length=2, max_length=80)
    role: str = Field(pattern="^(admin|engineer)$")
    panchayat_id: int
    active: bool = True
    password: str = Field(default="", max_length=64, pattern=r"^(|.{8,64})$")  # empty: keep the current one


def district_admin(authorization):
    u = need(authorization, ("admin",))
    if u["pan"] is not None:
        raise HTTPException(403, "forbidden")
    return u


@router.get("/api/staff")
def list_staff(authorization: str = Header(None)):
    district_admin(authorization)
    rows = q(
        "SELECT s.phone, s.name, s.role, s.panchayat_id, s.active, s.ts, s.secret, p.name panchayat"
        " FROM staff s LEFT JOIN panchayats p ON p.id=s.panchayat_id ORDER BY s.name"
    )
    return [{**{k: r[k] for k in ("phone", "name", "role", "panchayat_id", "active", "panchayat")}, "has_password": bool(r["secret"])} for r in rows]


@router.post("/api/staff", status_code=201)
def save_staff(b: StaffIn, authorization: str = Header(None)):
    """Add, change or deactivate (active=false) a staff account."""
    district_admin(authorization)
    if b.phone in ROLES:
        raise HTTPException(409, "district_account")
    tenancy.check(b.panchayat_id)
    old = q("SELECT secret FROM staff WHERE phone=?", (b.phone,), one=True)
    secret = hash_secret(b.password) if b.password else (old["secret"] if old else None)
    if STAFF_CODE and not secret:
        raise HTTPException(422, "password_required")
    q(
        "INSERT INTO staff(phone,name,role,panchayat_id,active,ts,secret) VALUES(?,?,?,?,?,?,?) ON CONFLICT(phone) DO UPDATE SET "
        "name=excluded.name, role=excluded.role, panchayat_id=excluded.panchayat_id, active=excluded.active, ts=excluded.ts, secret=excluded.secret",
        (b.phone, b.name, b.role, b.panchayat_id, int(b.active), time.time(), secret),
    )
    return {"ok": True}


@router.get("/api/admin-log")
def admin_log(limit: int = 100, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    where, args = ("", ()) if u["pan"] is None else ("WHERE a.panchayat_id=?", (u["pan"],))
    sql = f"SELECT a.*, s.name name FROM admin_log a LEFT JOIN staff s ON s.phone=a.actor {where} ORDER BY a.id DESC LIMIT ?"
    return [dict(r) for r in q(sql, (*args, max(1, min(limit, 500))))]

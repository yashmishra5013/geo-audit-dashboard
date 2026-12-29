"""Login: phone OTP for citizens, a personal password for panchayat staff, STAFF_CODE for district accounts."""

import hmac
import secrets
import threading
import time
from collections import defaultdict

from fastapi import APIRouter, Header, HTTPException

from ..config import DEMO, ROLES, SMS_WEBHOOK_URL, STAFF_CODE
from ..db import ins, q
from ..notify import send_sms
from ..schemas import PhoneIn, VerifyIn
from ..security import check_secret, current_user, mint, otps, role_of

router = APIRouter()
MAX_FAILS, WINDOW = 8, 900  # wrong attempts per phone number in 15 minutes
fails = defaultdict(list)


def _password_of(phone):
    if phone in ROLES:
        return None
    r = q("SELECT secret FROM staff WHERE phone=? AND active=1", (phone,), one=True)
    return r["secret"] if r else None


@router.post("/api/auth/otp")
def send_otp(b: PhoneIn):
    stored = _password_of(b.phone)
    role = role_of(b.phone)[0]
    if stored:
        kind, value = "password", stored
    elif STAFF_CODE and role != "citizen":
        # the shared code is only for district accounts; panchayat staff need their own password
        kind, value = "code", STAFF_CODE if b.phone in ROLES else secrets.token_urlsafe(32)
    else:
        kind, value = "otp", "123456" if DEMO else f"{secrets.randbelow(10**6):06d}"
        if not DEMO:
            if not SMS_WEBHOOK_URL:
                raise HTTPException(503, "otp_unavailable")
            threading.Thread(target=send_sms, args=(b.phone, f"Audit dashboard OTP: {value}"), daemon=True).start()
    otps[b.phone] = (kind, value, time.time() + 300)
    return {"sent": True, "demo_otp": value if DEMO and kind == "otp" else None}


@router.post("/api/auth/verify")
def verify_otp(b: VerifyIn):
    now = time.time()
    fails[b.phone] = [t for t in fails[b.phone] if now - t < WINDOW]
    if len(fails[b.phone]) >= MAX_FAILS:
        raise HTTPException(429, "rate_limited")
    role, pan = role_of(b.phone)
    rec = otps.get(b.phone)
    ok = bool(rec) and rec[2] >= now
    if ok:
        ok = check_secret(b.otp, rec[1]) if rec[0] == "password" else hmac.compare_digest(rec[1].encode(), b.otp.encode())
    if role != "citizen":  # staff logins, good or bad, appear in the action log
        ins(
            "INSERT INTO admin_log(ts,actor,role,panchayat_id,method,path,status) VALUES(?,?,?,?,?,?,?)",
            (now, b.phone, role, pan, "LOGIN", "/api/auth/verify", 200 if ok else 401),
        )
    if not ok:
        fails[b.phone].append(now)
        raise HTTPException(401, "bad_otp")
    otps.pop(b.phone, None)
    fails.pop(b.phone, None)
    return {"token": mint(b.phone, role), "role": role, "phone": b.phone}


@router.get("/api/me")
def me(authorization: str = Header(None)):
    u = current_user(authorization or "")
    if not u:
        return {"role": "guest", "phone": None, "panchayat_id": None}
    return {"role": u["r"], "phone": u["p"], "panchayat_id": u["pan"]}

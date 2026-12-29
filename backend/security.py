"""Authentication (phone OTP, signed tokens), role checks and a small per-IP rate limiter."""

import base64
import hashlib
import hmac
import json
import secrets
import time
from collections import defaultdict

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from .config import AUTH_LIMIT, ROLES, SECRET
from .db import ins, q

# ---------------------------------------------------------------- auth (phone OTP, signed tokens)
otps = {}


def mint(phone, role):
    b = base64.urlsafe_b64encode(json.dumps({"p": phone, "r": role, "e": int(time.time()) + 86400}).encode()).decode()
    return f"{b}.{hmac.new(SECRET, b.encode(), hashlib.sha256).hexdigest()}"


def hash_secret(password):
    salt = secrets.token_bytes(16)
    return salt.hex() + "$" + hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()


def check_secret(password, stored):
    salt, digest = stored.split("$")
    return hmac.compare_digest(hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1).hex(), digest)


def role_of(phone):
    """(role, panchayat id). Phones set in the environment are district-wide; staff rows belong to one panchayat."""
    if phone in ROLES:
        return ROLES[phone], None
    r = q("SELECT role, panchayat_id FROM staff WHERE phone=? AND active=1", (phone,), one=True)
    return (r["role"], r["panchayat_id"]) if r else ("citizen", None)


OWNER_SQL = {  # which panchayat does the thing in the URL belong to
    "projects": "SELECT panchayat_id p FROM projects WHERE id=?",
    "complaints": "SELECT p.panchayat_id p FROM complaints x JOIN projects p ON p.id=x.project_id WHERE x.id=?",
    "bills": "SELECT p.panchayat_id p FROM bills x JOIN projects p ON p.id=x.project_id WHERE x.id=?",
    "milestones": "SELECT p.panchayat_id p FROM milestones x JOIN projects p ON p.id=x.project_id WHERE x.id=?",
    "panchayats": "SELECT id p FROM panchayats WHERE id=?",
}


def outside_scope(path, pan):
    """True when staff of one panchayat try to change something that is not theirs."""
    parts = path.strip("/").split("/")[1:]
    if parts and parts[-1] in ("audits",) or (parts[:1] == ["projects"] and parts[-1] == "complaints"):
        return False  # open to every citizen
    if len(parts) > 1 and parts[0] in OWNER_SQL and parts[1].isdigit():
        r = q(OWNER_SQL[parts[0]], (int(parts[1]),), one=True)
        return bool(r) and r["p"] != pan
    return True  # new projects, imports, panchayats, staff, tests: district admin only


def mask(phone):
    return "******" + phone[-4:] if phone else phone


def official_of(user, panchayat_id):
    """Admin or engineer who is allowed to see private contact details of this panchayat."""
    return bool(user) and user["r"] in ("admin", "engineer") and user["pan"] in (None, panchayat_id)


def public_ledger(row):
    """Ledger entry without phone numbers. The stored entry (and its hash) is unchanged."""
    d = dict(row)
    body = json.loads(d["payload"] or "{}")
    if body.get("by"):
        body["by"] = mask(body["by"])
        d["payload"] = json.dumps(body, sort_keys=True)
    return d


def current_user(authorization):
    try:
        b, sig = authorization.split()[1].split(".")
        if not hmac.compare_digest(sig, hmac.new(SECRET, b.encode(), hashlib.sha256).hexdigest()):
            return None
        d = json.loads(base64.urlsafe_b64decode(b))
        if d["e"] <= time.time():
            return None
        d["r"], d["pan"] = role_of(d["p"])  # looked up on every request, so removing staff works at once
        return d
    except Exception:
        return None


def need(authorization, roles):
    u = current_user(authorization or "")
    if not u:
        raise HTTPException(401, "login_required")
    if u["r"] not in roles:
        raise HTTPException(403, "forbidden")
    return u


hits = defaultdict(list)


async def guard(request: Request, call_next):
    """Middleware: rate-limit /api/auth, add safe headers, and make sure the web page is never served stale."""
    if request.url.path.startswith("/api/auth"):
        ip, now = (request.client.host if request.client else "x"), time.time()
        hits[ip] = [x for x in hits[ip] if now - x < 60]
        if len(hits[ip]) >= AUTH_LIMIT:
            return JSONResponse({"detail": "rate_limited"}, status_code=429)
        hits[ip].append(now)
    path, user = request.url.path, None
    if request.method not in ("GET", "HEAD", "OPTIONS") and path.startswith("/api/") and not path.startswith("/api/auth"):
        u = current_user(request.headers.get("authorization") or "")
        user = u if u and u["r"] in ("admin", "engineer") else None
    if user and user["pan"] is not None and outside_scope(path, user["pan"]):
        resp = JSONResponse({"detail": "forbidden"}, status_code=403)
    else:
        resp = await call_next(request)
    if user:  # every staff action, including refused ones
        ins(
            "INSERT INTO admin_log(ts,actor,role,panchayat_id,method,path,status) VALUES(?,?,?,?,?,?,?)",
            (time.time(), user["p"], user["r"], user["pan"], request.method, path, resp.status_code),
        )
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.path in ("/", "/index.html", "/capture.html", "/sw.js", "/manifest.webmanifest") or request.url.path.startswith(("/css/", "/js/")):
        resp.headers["Cache-Control"] = "no-cache"  # always revalidate our own page files
    return resp

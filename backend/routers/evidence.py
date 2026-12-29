"""Evidence from the field and from citizens: photos, citizen audits and complaints."""

import hashlib
import io
import time

from fastapi import APIRouter, File, Form, Header, HTTPException, UploadFile
from PIL import Image

from ..config import DAY, DUP_HAMMING, GEOFENCE_M, UPLOADS
from ..db import ins, q
from ..geo import exif_gps, exif_time, haversine_m
from ..ledger import log
from ..notify import after, emit, snap, tell_citizen
from ..risk import get_project, view
from ..schemas import AuditIn, ComplaintIn
from ..security import need
from ..vision import change_map, dhash, hamming

router = APIRouter()


@router.post("/api/projects/{pid}/photos", status_code=201)
async def add_photo(
    pid: int,
    file: UploadFile = File(...),
    progress: int = Form(..., ge=0, le=100),
    lat: float = Form(None),
    lon: float = Form(None),
    kind: str = Form("field"),
    captured_at: float = Form(None),  # set by the field camera, which may upload hours after taking the picture
    authorization: str = Header(None),
):
    u = need(authorization, ("engineer", "admin"))
    if kind not in ("field", "drone", "satellite"):
        raise HTTPException(400, "bad_kind")
    p = get_project(pid)
    before = snap(pid)
    raw = await file.read()
    if len(raw) > 8 * 1024 * 1024:
        raise HTTPException(413, "too_large")
    try:
        Image.open(io.BytesIO(raw)).verify()
        img = Image.open(io.BytesIO(raw))
        fmt = img.format
    except Exception:
        raise HTTPException(400, "bad_image") from None
    if fmt not in ("JPEG", "PNG"):
        raise HTTPException(400, "bad_image")
    gps, source = exif_gps(img), "exif"
    if not gps and lat is not None and lon is not None:
        gps, source = (lat, lon), "device"
    if not gps and kind == "satellite":  # satellite imagery is requested for the site itself
        gps, source = (p["lat"], p["lon"]), "site"
    if not gps:
        raise HTTPException(422, "no_gps")
    taken = exif_time(img)
    now = time.time()
    if captured_at is not None and not now - 30 * DAY <= captured_at <= now + 300:
        captured_at = None
    taken = taken or captured_at
    sha = hashlib.sha256(raw).hexdigest()
    if q("SELECT id FROM photos WHERE sha=?", (sha,), one=True):
        raise HTTPException(409, "duplicate")
    dist = round(haversine_m(gps[0], gps[1], p["lat"], p["lon"]), 1)
    h = dhash(img)
    dup = None
    for r in q("SELECT id, phash FROM photos WHERE phash IS NOT NULL"):
        if hamming(int(r["phash"], 16), h) <= DUP_HAMMING:
            dup = r["id"]
            break
    prev = q("SELECT id, file FROM photos WHERE project_id=? AND file IS NOT NULL ORDER BY ts LIMIT 1", (pid,), one=True)
    chg = chg_base = None
    if prev:
        try:
            chg, _ = change_map(Image.open(UPLOADS / prev["file"].removeprefix("/uploads/")), img)
            chg_base = prev["id"]
        except OSError:
            pass
    name = f"{sha[:24]}.{'jpg' if fmt == 'JPEG' else 'png'}"
    (UPLOADS / "photos" / name).write_bytes(raw)
    ins(
        "INSERT INTO photos(project_id,file,lat,lon,dist_m,geo_ok,source,sha,progress,ts,uploader,"
        "kind,taken_ts,phash,dup_of,chg_pct,chg_base) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            pid,
            "/uploads/photos/" + name,
            gps[0],
            gps[1],
            dist,
            int(dist <= GEOFENCE_M),
            source,
            sha,
            progress,
            time.time(),
            u["p"],
            kind,
            taken,
            f"{h:016x}",
            dup,
            chg,
            chg_base,
        ),
    )
    newest = q("SELECT MAX(taken_ts) t FROM photos WHERE project_id=?", (pid,), one=True)["t"]
    if captured_at is None or newest is None or captured_at >= newest:  # a late offline upload must not undo newer progress
        q("UPDATE projects SET progress=? WHERE id=?", (progress, pid))
    log("photo", pid, {"by": u["p"], "sha": sha, "dist_m": dist, "geo_ok": dist <= GEOFENCE_M, "progress": progress, "kind": kind, "taken_ts": taken})
    if dup is not None:
        emit("reused_photo", "critical", pid)
    if dist > GEOFENCE_M:
        emit("geo_fail", "warn", pid, dist_m=round(dist))
    after(pid, before, skip=("geo_mismatch", "reused_photo"))
    return {
        "dist_m": dist,
        "geo_ok": dist <= GEOFENCE_M,
        "source": source,
        "kind": kind,
        "taken_ts": taken,
        "reused": dup is not None,
        "change_pct": chg,
        "project": view(get_project(pid)),
    }


@router.post("/api/projects/{pid}/complaints", status_code=201)
def add_complaint(pid: int, b: ComplaintIn):
    get_project(pid)
    before = snap(pid)
    cid = ins("INSERT INTO complaints(project_id,text,phone,status,ts) VALUES(?,?,?,'open',?)", (pid, b.text, b.phone, time.time()))
    log("complaint", pid, {"id": cid})
    emit("complaint_new", "warn", pid, ref=f"C-{cid:06d}")
    after(pid, before, skip=("complaints",))
    return {"id": cid, "ref": f"C-{cid:06d}"}


@router.post("/api/projects/{pid}/audits", status_code=201)
def add_audit(pid: int, b: AuditIn, authorization: str = Header(None)):
    u = need(authorization, ("citizen", "engineer", "admin"))
    get_project(pid)
    before = snap(pid)
    if q("SELECT id FROM audits WHERE project_id=? AND phone=?", (pid, u["p"]), one=True):
        raise HTTPException(409, "already_audited")
    aid = ins("INSERT INTO audits(project_id,verdict,progress,note,phone,ts) VALUES(?,?,?,?,?,?)", (pid, b.verdict, b.progress, b.note, u["p"], time.time()))
    log("audit", pid, {"id": aid, "verdict": b.verdict, "progress": b.progress})
    after(pid, before)
    return view(get_project(pid))


@router.post("/api/complaints/{cid}/resolve")
def resolve(cid: int, authorization: str = Header(None)):
    u = need(authorization, ("admin",))
    c = q("SELECT * FROM complaints WHERE id=?", (cid,), one=True)
    if not c:
        raise HTTPException(404, "not_found")
    q("UPDATE complaints SET status='resolved', updated_ts=? WHERE id=?", (time.time(), cid))
    log("resolve", c["project_id"], {"id": cid, "by": u["p"]})
    emit("complaint_update", "info", c["project_id"], ref=f"C-{cid:06d}", status="resolved")
    tell_citizen(c["phone"], "complaint_update", ref=f"C-{cid:06d}", status="resolved", reply="")
    return {"ok": True}

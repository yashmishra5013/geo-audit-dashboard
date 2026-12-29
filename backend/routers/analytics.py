"""Analytics: contractor scorecard and before/after visual change detection."""

import json
import time
from collections import Counter
from datetime import date, datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from PIL import Image

from ..config import CHANGE_MIN_JUMP, CHANGE_MIN_PCT, UPLOADS
from ..db import q
from ..risk import get_project, view
from ..schedule import assess_schedule
from ..tenancy import projects_in
from ..vision import change_map

router = APIRouter()


@router.get("/api/contractors")
def contractors(panchayat: int | None = None):
    groups = {}
    for p in map(view, projects_in(panchayat)):
        name = p["contractor"] or "Unassigned"
        g = groups.setdefault(
            name, {"name": name, "projects": 0, "sanctioned": 0.0, "spent": 0.0, "risk_sum": 0, "red": 0, "yellow": 0, "green": 0, "flags": Counter()}
        )
        g["projects"] += 1
        g["sanctioned"] += p["sanctioned"]
        g["spent"] += p["spent"]
        g["risk_sum"] += p["risk"]
        g[p["status"]] += 1
        g["flags"].update(f["code"] for f in p["flags"])
    out = [
        {
            **{k: v for k, v in g.items() if k not in ("flags", "risk_sum")},
            "avg_risk": round(g["risk_sum"] / g["projects"]),
            "top_flags": [c for c, _ in g["flags"].most_common(3)],
        }
        for g in groups.values()
    ]
    return sorted(out, key=lambda g: (-g["avg_risk"], -g["projects"]))


def _pair(pid):
    rows = q("SELECT * FROM photos WHERE project_id=? AND file IS NOT NULL ORDER BY ts", (pid,))
    return (rows[0], rows[-1]) if len(rows) >= 2 else None


def _images(pair):
    try:
        return [Image.open(UPLOADS / r["file"].removeprefix("/uploads/")) for r in pair]
    except OSError:
        return None


@router.get("/api/projects/{pid}/change")
def change(pid: int):
    """Earliest vs latest photo of the project: how much of the picture changed, and does that fit the claimed progress?"""
    get_project(pid)
    pair = _pair(pid)
    imgs = _images(pair) if pair else None
    if not imgs:
        return {"available": False}
    pct, _ = change_map(*imgs)
    a, b = pair
    jump = b["progress"] - a["progress"]
    pick = lambda r: {k: r[k] for k in ("id", "file", "ts", "progress", "kind")}  # noqa: E731
    return {
        "available": True,
        "before": pick(a),
        "after": pick(b),
        "changed_pct": pct,
        "progress_delta": jump,
        "verdict": "no_visible_change" if jump >= CHANGE_MIN_JUMP and pct < CHANGE_MIN_PCT else "visible_change",
    }


@router.get("/api/projects/{pid}/change.png")
def change_png(pid: int):
    get_project(pid)
    pair = _pair(pid)
    imgs = _images(pair) if pair else None
    if not imgs:
        raise HTTPException(404, "not_found")
    return Response(change_map(*imgs)[1], media_type="image/png")


# ---------------------------------------------------------------- schedule and trends
@router.get("/api/analytics/delays")
def delays(panchayat: int | None = None):
    """Every unfinished project against its plan: expected vs actual progress, projected finish and delay."""
    out = []
    for p in projects_in(panchayat):
        s = assess_schedule(p)
        out.append({"project_id": p["id"], "name": p["name"], "village": p["village"], "contractor": p["contractor"], **s})
    order = {"overdue": 0, "delayed": 1, "at_risk": 2, "on_time": 3, "done": 4}
    out.sort(key=lambda r: (order[r["state"]], -(r["delay_days"] or 0), r["variance"]))
    return {"summary": dict(Counter(r["state"] for r in out)), "projects": out}


def _last(v):
    return v[-1] if isinstance(v, list) else v


def _month_ends(n):
    """(label, start, end) of each of the last n months; the current month ends now."""
    today, ends = date.today(), []
    y, m = today.year, today.month
    for i in range(n - 1, -1, -1):
        yy, mm = y, m - i
        while mm < 1:
            yy, mm = yy - 1, mm + 12
        ny, nm = (yy + 1, 1) if mm == 12 else (yy, mm + 1)
        ends.append((f"{yy}-{mm:02d}", datetime(yy, mm, 1).timestamp(), min(datetime(ny, nm, 1).timestamp(), time.time())))
    return ends


@router.get("/api/analytics/trends")
def trends(panchayat: int | None = None, months: int = 12):
    """Month by month: sanctioned, released, spent and billed (cumulative), average reported progress, new complaints and photos."""
    months = min(max(months, 2), 36)
    ps = projects_in(panchayat)
    ids = {p["id"] for p in ps}
    ends = _month_ends(months)
    sanction_ts, events = {}, []
    for r in q("SELECT ts, kind, project_id, payload FROM ledger WHERE kind IN ('sanction','release','expenditure','funds') ORDER BY ts, id"):
        if r["project_id"] not in ids:
            continue
        if r["kind"] == "sanction":
            sanction_ts.setdefault(r["project_id"], r["ts"])
        else:
            events.append(r)
    photos = sorted((x for x in q("SELECT project_id, ts, progress FROM photos ORDER BY ts") if x["project_id"] in ids), key=lambda x: x["ts"])
    bills = [b for b in q("SELECT project_id, ts, amount FROM bills WHERE status!='rejected'") if b["project_id"] in ids]
    comp = [c["ts"] for c in q("SELECT project_id, ts FROM complaints") if c["project_id"] in ids]
    rel, spent, prog, ei, pi = {}, {}, {}, 0, 0
    out = {k: [] for k in ("sanctioned", "released", "spent", "billed", "progress", "complaints", "photos")}
    for _, lo, end in ends:
        while ei < len(events) and events[ei]["ts"] <= end:
            e, d = events[ei], json.loads(events[ei]["payload"] or "{}")
            if e["kind"] in ("release", "funds") and "released" in d:
                rel[e["project_id"]] = _last(d["released"])
            if e["kind"] in ("expenditure", "funds") and "spent" in d:
                spent[e["project_id"]] = _last(d["spent"])
            ei += 1
        while pi < len(photos) and photos[pi]["ts"] <= end:
            prog[photos[pi]["project_id"]] = photos[pi]["progress"]
            pi += 1
        active = [p for p in ps if sanction_ts.get(p["id"], 0) <= end]
        out["sanctioned"].append(sum(p["sanctioned"] for p in active))
        out["released"].append(sum(rel.get(p["id"], 0) for p in active))
        out["spent"].append(sum(spent.get(p["id"], 0) for p in active))
        out["billed"].append(sum(b["amount"] for b in bills if b["ts"] <= end))
        out["progress"].append(round(sum(prog.get(p["id"], 0) for p in active) / len(active), 1) if active else None)
        out["complaints"].append(sum(lo < t <= end for t in comp))
        out["photos"].append(sum(lo < x["ts"] <= end for x in photos))
    return {"months": [m for m, _, _ in ends], **out}

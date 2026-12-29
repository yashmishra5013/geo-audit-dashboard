"""Explainable, rule-based risk engine. Every point of risk has a named reason."""

import time
from datetime import date

from fastapi import HTTPException

from .config import BILL_MATCH_PCT, CHANGE_MIN_JUMP, CHANGE_MIN_PCT, DAY
from .db import q
from .finance import bill_summary, bills_of, milestones_of, release_state
from .schedule import DELAYED_DAYS, assess_schedule


# ---------------------------------------------------------------- explainable risk engine
def assess(p):
    flags, score = [], 0

    def add(code, pts, **v):
        nonlocal score
        flags.append({"code": code, "pts": pts, "v": v})
        score += pts

    photos = q("SELECT * FROM photos WHERE project_id=? ORDER BY ts DESC", (p["id"],))
    open_c = q("SELECT COUNT(*) n FROM complaints WHERE project_id=? AND status!='resolved'", (p["id"],), one=True)["n"]
    san, rel, sp, pr = p["sanctioned"], p["released"], p["spent"], p["progress"]
    if rel > san:
        add("over_release", 40, released=rel, sanctioned=san)
    if sp > rel:
        add("over_spend", 35, spent=sp, released=rel)
    spct = round(sp / san * 100) if san else 0
    if spct - pr > 25:
        add("spend_gap", 30, spent_pct=spct, progress=pr)
    age = round((time.time() - photos[0]["ts"]) / DAY) if photos else None
    if pr < 100 and (age is None or age > 30):
        add("stale_photo", 15, days=age)
    reused = [x for x in photos if x["dup_of"]]
    if reused:
        add("reused_photo", 30, count=len(reused))
    last = next((x for x in photos if x["chg_pct"] is not None), None)
    base = q("SELECT progress FROM photos WHERE id=?", (last["chg_base"],), one=True) if last else None
    if base and last["progress"] - base["progress"] >= CHANGE_MIN_JUMP and last["chg_pct"] < CHANGE_MIN_PCT:
        add("no_visible_change", 25, pct=last["chg_pct"], jump=last["progress"] - base["progress"])
    bad = [x for x in photos if not x["geo_ok"]]
    if bad:
        add("geo_mismatch", 25, count=len(bad), max_m=round(max(x["dist_m"] for x in bad)))
    old = [x for x in photos if x["taken_ts"] and x["ts"] - x["taken_ts"] > 2 * DAY]
    if old:
        add("old_photo", 20, count=len(old), days=round(max(x["ts"] - x["taken_ts"] for x in old) / DAY))
    au = q("SELECT verdict, progress FROM audits WHERE project_id=?", (p["id"],))
    avg = int(sum(a["progress"] for a in au) / len(au) + 0.5) if au else None
    if len(au) >= 2 and (pr - avg > 25 or sum(a["verdict"] == "not_found" for a in au) >= 2):
        add("citizen_mismatch", 35, n=len(au), avg=avg, reported=pr)
    late = (date.today() - date.fromisoformat(p["deadline"])).days
    if pr < 100 and late > 0:
        add("overdue", 20, days=late)
    if open_c >= 2:
        add("complaints", 10, n=open_c)
    bills = bills_of(p["id"])
    bs = bill_summary(p, bills)
    if bs["count"] and sp > 0 and bs["billed"] < sp * BILL_MATCH_PCT / 100:  # only once bills are tracked for this project
        add("unbilled_spend", 20, billed=bs["billed"], spent=sp)
    if bs["billed"] > san:
        add("bills_over_sanction", 40, billed=bs["billed"], sanctioned=san)
    if bs["flagged"]:
        add("bill_flagged", 25, count=bs["flagged"])
    ms = milestones_of(p["id"])
    rs = release_state(p, ms)
    if rs and rel > rs["allowed"] + 1:
        add("release_ahead", 35, released=rel, allowed=rs["allowed"])
    today = date.today().isoformat()
    behind = [m for m in ms if not m["verified"] and m["due_date"] and m["due_date"] < today]
    if behind and not (pr < 100 and late > 0):  # an overdue project already carries the overdue flag
        add("milestone_late", 15, count=len(behind), name=behind[0]["name"])
    sch = assess_schedule(p, photos)
    if sch["state"] != "overdue" and sch["delay_days"] is not None and sch["delay_days"] > DELAYED_DAYS:
        add("projected_delay", 15, days=sch["delay_days"])
    score = min(100, score)
    return {
        "risk": score,
        "status": "red" if score >= 50 else "yellow" if score >= 20 else "green",
        "flags": flags,
        "last_photo_days": age,
        "photo_count": len(photos),
        "open_complaints": open_c,
        "audit_count": len(au),
        "audit_avg": avg,
        "schedule": sch["state"],
        "delay_days": sch["delay_days"],
    }


def view(p):
    d = dict(p)
    d.update(assess(p))
    return d


def get_project(pid):
    p = q("SELECT * FROM projects WHERE id=?", (pid,), one=True)
    if not p:
        raise HTTPException(404, "not_found")
    return p

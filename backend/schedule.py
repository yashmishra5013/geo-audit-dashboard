"""Schedule tracking: planned vs actual progress, projected finish date and delay. Plain arithmetic, so every number can be explained."""

from datetime import date, datetime, timedelta

from .db import q

MIN_SPAN_DAYS = 7  # photos closer together than this give a noisy speed
DELAYED_DAYS = 30  # projected to finish this many days after the deadline counts as delayed


def start_of(p):
    """Planned start: the stored date, else the day the budget was sanctioned, else the first photo, else 180 days before the deadline."""
    dl = date.fromisoformat(p["deadline"])
    if p["start_date"]:
        s = date.fromisoformat(p["start_date"])
    else:
        r = (
            q("SELECT MIN(ts) t FROM ledger WHERE project_id=? AND kind='sanction'", (p["id"],), one=True)["t"]
            or q("SELECT MIN(ts) t FROM photos WHERE project_id=?", (p["id"],), one=True)["t"]
        )
        s = datetime.fromtimestamp(r).date() if r else dl - timedelta(days=180)
    return s if s < dl else dl - timedelta(days=1)


def assess_schedule(p, photos=None, today=None):
    today = today or date.today()
    dl, start, pr = date.fromisoformat(p["deadline"]), start_of(p), p["progress"]
    total = max((dl - start).days, 1)
    expected = max(0, min(100, round((today - start).days / total * 100)))
    pts = sorted((x["ts"], x["progress"]) for x in (photos if photos is not None else q("SELECT ts, progress FROM photos WHERE project_id=?", (p["id"],))))
    speed = None  # progress points per day
    if len(pts) >= 2 and (pts[-1][0] - pts[0][0]) / 86400 >= MIN_SPAN_DAYS and pts[-1][1] > pts[0][1]:
        speed = (pts[-1][1] - pts[0][1]) / ((pts[-1][0] - pts[0][0]) / 86400)
    elif (today - start).days > 0 and pr > 0:
        speed = pr / (today - start).days
    projected = delay = None
    if pr < 100 and speed:
        projected = today + timedelta(days=round((100 - pr) / speed))
        delay = (projected - dl).days
    variance = pr - expected
    if pr >= 100:
        state = "done"
    elif today > dl:
        state = "overdue"
    elif (delay is not None and delay > DELAYED_DAYS) or variance < -30:
        state = "delayed"
    elif (delay is not None and delay > 0) or variance < -10:
        state = "at_risk"
    else:
        state = "on_time"
    return {
        "start": start.isoformat(),
        "deadline": dl.isoformat(),
        "days_left": (dl - today).days,
        "expected_progress": expected,
        "progress": pr,
        "variance": variance,
        "speed_per_week": round(speed * 7, 1) if speed else None,
        "projected_finish": projected.isoformat() if projected else None,
        "delay_days": delay,
        "state": state,
    }

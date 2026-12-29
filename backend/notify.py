"""Notifications. Every event is stored in an in-app feed; severe ones are also pushed to optional channels:
webhook (Slack, Teams, n8n ...), e-mail (SMTP) and, for citizens, an SMS/WhatsApp gateway. Nothing here is needed to run the app."""

import json
import smtplib
import threading
import time
import urllib.request
from collections import defaultdict
from datetime import date
from email.message import EmailMessage

from . import config
from .db import ins, q
from .risk import assess

SEV = {"info": 0, "warn": 1, "critical": 2}
ASYNC = True  # tests switch this off so deliveries finish before the next line runs
RANK = {"green": 0, "yellow": 1, "red": 2}
STATUS_NAME = {"red": ("high risk", "उच्च जोखिम"), "yellow": ("needs review", "समीक्षा ज़रूरी"), "green": ("on track", "ठीक")}
FLAG_NAME = {
    "over_release": ("over-released", "ज़्यादा जारी"),
    "over_spend": ("over-spent", "ज़्यादा खर्च"),
    "spend_gap": ("spend ahead of work", "काम से आगे खर्च"),
    "stale_photo": ("no recent photo", "ताज़ा फ़ोटो नहीं"),
    "geo_mismatch": ("off-site photo", "साइट से दूर फ़ोटो"),
    "old_photo": ("old photo", "पुरानी फ़ोटो"),
    "overdue": ("overdue", "समय-सीमा पार"),
    "complaints": ("complaints", "शिकायतें"),
    "citizen_mismatch": ("citizens disagree", "नागरिक असहमत"),
    "reused_photo": ("re-used photo", "दोहराई फ़ोटो"),
    "no_visible_change": ("no visible change", "बदलाव नहीं दिखा"),
    "unbilled_spend": ("spending without bills", "बिल के बिना खर्च"),
    "bills_over_sanction": ("bills above sanction", "स्वीकृति से ज़्यादा बिल"),
    "bill_flagged": ("bill needs review", "बिल की जाँच ज़रूरी"),
    "release_ahead": ("release ahead of verified work", "सत्यापित काम से आगे राशि जारी"),
    "milestone_late": ("milestone late", "चरण देर से"),
    "projected_delay": ("projected delay", "देरी का अनुमान"),
}
TEXT = {  # kind: (English, Hindi). Official channels get both lines.
    "risk_up": (
        "{project}, {village}: risk is now {status_en} ({risk}/100). New: {new_en}.",
        "{project}, {village}: जोखिम अब {status_hi} ({risk}/100)। नया: {new_hi}।",
    ),
    "new_flag": ("{project}, {village}: new risk flag: {new_en}.", "{project}, {village}: नया जोखिम संकेत: {new_hi}।"),
    "geo_fail": ("{project}, {village}: a photo was taken {dist_m} m from the site.", "{project}, {village}: फ़ोटो साइट से {dist_m} मी. दूर ली गई।"),
    "reused_photo": ("{project}, {village}: an uploaded photo looks like one used before.", "{project}, {village}: अपलोड की गई फ़ोटो पहले इस्तेमाल हुई फ़ोटो जैसी है।"),
    "complaint_new": ("New complaint {ref} for {project}, {village}.", "{project}, {village} के लिए नई शिकायत {ref}।"),
    "complaint_update": ("Complaint {ref} is now {status}.", "शिकायत {ref} की स्थिति: {status}।"),
    "bill_flagged": ("{project}: bill {bill_no} of Rs {amount} needs review ({why}).", "{project}: बिल {bill_no} (Rs {amount}) की जाँच ज़रूरी ({why})।"),
    "milestone_verified": (
        "{project}: stage '{name}' verified. Up to Rs {allowed} can now be released.",
        "{project}: चरण '{name}' सत्यापित। अब Rs {allowed} तक जारी हो सकते हैं।",
    ),
    "deadline_soon": (
        "{project}, {village}: deadline in {days} days, work is {progress}% done.",
        "{project}, {village}: समय-सीमा में {days} दिन बचे, काम {progress}% हुआ है।",
    ),
    "milestone_late": ("{project}: stage '{name}' is past its due date.", "{project}: चरण '{name}' की तारीख निकल चुकी है।"),
    "stale_photo": ("{project}, {village}: no site photo for {days} days.", "{project}, {village}: {days} दिन से साइट की फ़ोटो नहीं आई।"),
    "test": ("Test message from the Panchayat Audit Dashboard.", "पंचायत ऑडिट डैशबोर्ड से परीक्षण संदेश।"),
}
CITIZEN_TEXT = {"complaint_update": ("Complaint {ref} is now {status}. {reply}", "आपकी शिकायत {ref} की स्थिति: {status}। {reply}")}


class _Safe(defaultdict):
    def __missing__(self, k):
        return ""


def render(kind, data, which=(0, 1), table=TEXT):
    d = _Safe(str, {k: v for k, v in data.items() if not isinstance(v, (list, dict))})
    d["new_en"] = ", ".join(FLAG_NAME.get(c, (c, c))[0] for c in data.get("new", []))
    d["new_hi"] = ", ".join(FLAG_NAME.get(c, (c, c))[1] for c in data.get("new", []))
    if data.get("status") in STATUS_NAME:
        d["status_en"], d["status_hi"] = STATUS_NAME[data["status"]]
    t = table.get(kind) or table.get("test") or next(iter(table.values()))
    return "\n".join(t[i].format_map(d) for i in which)


def channels():
    return {
        "inapp": True,
        "webhook": bool(config.NOTIFY_WEBHOOK_URL),
        "email": bool(config.SMTP_HOST and (config.NOTIFY_EMAIL_TO or q("SELECT 1 FROM panchayats WHERE notify_email!='' LIMIT 1", one=True))),
        "sms": bool(config.SMS_WEBHOOK_URL),
    }


# ---------------------------------------------------------------- delivery (each channel is best-effort and never breaks a request)
def _post(url, payload):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=6) as r:  # noqa: S310 - the URL comes from the operator's environment, not from users
        return r.status


def _mail(to, subject, body):
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, config.SMTP_FROM or config.SMTP_USER, ", ".join(to)
    msg.set_content(body)
    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=10) as s:
        if config.SMTP_PORT != 25:
            s.starttls()
        if config.SMTP_USER:
            s.login(config.SMTP_USER, config.SMTP_PASSWORD)
        s.send_message(msg)


def _deliver(nid, kind, severity, pan, text, data):
    out = {}
    if config.NOTIFY_WEBHOOK_URL:
        try:
            _post(config.NOTIFY_WEBHOOK_URL, {"text": text, "event": {"id": nid, "kind": kind, "severity": severity, **data}})
            out["webhook"] = "ok"
        except Exception as e:
            out["webhook"] = "error: " + str(e)[:120]
    if config.SMTP_HOST:
        to = config.NOTIFY_EMAIL_TO
        if pan:
            own = q("SELECT notify_email FROM panchayats WHERE id=?", (pan,), one=True)
            if own and own["notify_email"]:
                to = [x.strip() for x in own["notify_email"].split(",") if x.strip()]
        if to:
            try:
                _mail(to, f"[Audit {severity}] {text.splitlines()[0][:90]}", text)
                out["email"] = "ok"
            except Exception as e:
                out["email"] = "error: " + str(e)[:120]
    if out:
        q("UPDATE notifications SET delivery=? WHERE id=?", (json.dumps(out), nid))


def emit(kind, severity, pid=None, dedupe=None, **data):
    """Store one event in the feed and push it to the configured channels. Returns its id, or None when `dedupe` was already used."""
    if dedupe and q("SELECT 1 FROM notifications WHERE dedupe=?", (dedupe,), one=True):
        return None
    pan = None
    if pid:
        p = q("SELECT name, village, panchayat_id FROM projects WHERE id=?", (pid,), one=True)
        if p:
            pan = p["panchayat_id"]
            data = {"project": p["name"], "village": p["village"], **data}
    nid = ins(
        "INSERT INTO notifications(ts,kind,severity,project_id,panchayat_id,data,delivery,dedupe) VALUES(?,?,?,?,?,?,?,?)",
        (time.time(), kind, severity, pid, pan, json.dumps(data), "{}", dedupe),
    )
    if SEV[severity] >= SEV.get(config.NOTIFY_MIN_SEVERITY, 1) and (config.NOTIFY_WEBHOOK_URL or config.SMTP_HOST):
        args = (nid, kind, severity, pan, render(kind, data), data)
        threading.Thread(target=_deliver, args=args, daemon=True).start() if ASYNC else _deliver(*args)
    return nid


def send_sms(phone, text):
    """Best effort: a failing gateway never breaks the request."""
    try:
        _post(config.SMS_WEBHOOK_URL, {"to": phone, "text": text})
    except Exception:
        pass


def tell_citizen(phone, kind, **data):
    """SMS or WhatsApp to the citizen who filed a complaint. The number is used once and never stored in the feed."""
    if not (config.SMS_WEBHOOK_URL and phone and phone.isdigit() and len(phone) == 10):
        return False
    text = render(kind, data, (1, 0), CITIZEN_TEXT)

    threading.Thread(target=send_sms, args=(phone, text), daemon=True).start() if ASYNC else send_sms(phone, text)
    return True


# ---------------------------------------------------------------- change detection
def snap(pid):
    p = q("SELECT * FROM projects WHERE id=?", (pid,), one=True)
    a = assess(p)
    return {"status": a["status"], "risk": a["risk"], "codes": {f["code"] for f in a["flags"]}}


def after(pid, before, skip=()):
    """Call after a change with the result of snap() from before it: raises one event if the project got worse or gained flags."""
    now = snap(pid)
    new = sorted(now["codes"] - before["codes"] - set(skip))
    if RANK[now["status"]] > RANK[before["status"]]:
        emit("risk_up", "critical" if now["status"] == "red" else "warn", pid, status=now["status"], risk=now["risk"], new=new)
    elif new:
        emit("new_flag", "warn", pid, new=new)


# ---------------------------------------------------------------- scheduled checks
def scan(today=None):
    """Deadlines, late stages and silent sites. Each finding is raised once (dedupe key), so running this often is safe."""
    today, n = today or date.today(), 0
    for p in q("SELECT * FROM projects WHERE progress<100"):
        days = (date.fromisoformat(p["deadline"]) - today).days
        found = []
        if 0 <= days <= 7:
            found.append(("deadline_soon", "warn", f"deadline:{p['id']}:{p['deadline']}", {"days": days, "progress": p["progress"]}))
        last = q("SELECT MAX(ts) t FROM photos WHERE project_id=?", (p["id"],), one=True)["t"]
        age = round((time.time() - last) / 86400) if last else None
        if age is None or age > 30:
            found.append(("stale_photo", "info", f"stale:{p['id']}:{today.isocalendar()[:2]}", {"days": age if age is not None else "-"}))
        for m in q("SELECT * FROM milestones WHERE project_id=? AND verified=0 AND due_date<? ORDER BY seq", (p["id"], today.isoformat())):
            found.append(("milestone_late", "warn", f"mlate:{m['id']}", {"name": m["name"]}))
        for kind, sev, key, data in found:
            n += emit(kind, sev, p["id"], dedupe=key, **data) is not None
    return n


def start_scanner():
    """Background thread: run scan() every NOTIFY_SCAN_MINUTES. Returns the Event that stops it."""
    stop = threading.Event()
    if config.NOTIFY_SCAN_MINUTES > 0:

        def loop():
            while not stop.wait(config.NOTIFY_SCAN_MINUTES * 60):
                try:
                    scan()
                except Exception:
                    pass

        threading.Thread(target=loop, daemon=True).start()
    return stop

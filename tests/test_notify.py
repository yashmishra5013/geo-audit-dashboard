"""Notification feed, delivery channels and the scheduled checks."""

import json
import os
from datetime import date, timedelta

import pytest

import backend.notify as notify
from backend import config
from tests.test_api import c, jpeg, login, upload
from tests.test_finance import ADMIN, CIT, ENG, new_project

LAT, LON = 26.9, 75.8


@pytest.fixture(autouse=True)
def sync_delivery(monkeypatch):
    monkeypatch.setattr(notify, "ASYNC", False)


def feed(h=None, **qs):
    return c.get("/api/notifications", headers=h or login(ADMIN), params=qs).json()


def kinds(pid):
    return [(n["kind"], n["severity"]) for n in feed()["items"] if n["project_id"] == pid]


def test_feed_is_for_officials_only():
    assert c.get("/api/notifications").status_code == 401
    assert c.get("/api/notifications", headers=login(CIT)).status_code == 403
    assert c.get("/api/notifications", headers=login(ENG)).status_code == 200
    assert c.get("/api/notifications/config", headers=login(ENG)).status_code == 403
    assert c.post("/api/notifications/scan", headers=login(ENG)).status_code == 403
    assert c.post("/api/notifications/test", headers=login(CIT)).status_code == 403


def test_complaint_photo_and_bill_events_reach_the_feed():
    p = new_project()
    pid = p["id"]
    cid = c.post(f"/api/projects/{pid}/complaints", json={"text": "No work for weeks", "phone": "9876543210"}).json()["ref"]
    assert ("complaint_new", "warn") in kinds(pid)
    far = upload(login(ENG), pid, jpeg(), progress=10, lat=p["lat"] + 0.05, lon=p["lon"])
    assert far.status_code == 201
    assert ("geo_fail", "warn") in kinds(pid)
    img = jpeg()
    upload(login(ENG), pid, img, progress=10, lat=p["lat"], lon=p["lon"])
    pid2 = new_project()["id"]
    assert upload(login(ENG), pid2, img.replace(b"\xff\xd9", b"\xff\xd9\x00"), progress=10, lat=LAT, lon=LON).status_code in (201, 409)
    c.post(
        f"/api/projects/{pid}/bills",
        headers=login(ENG),
        files={"file": ("b.pdf", b"%PDF-1.4 " + os.urandom(6).hex().encode(), "application/pdf")},
        data={"vendor": "Other Vendor", "bill_no": "N1", "amount": 5000, "bill_date": date.today().isoformat()},
    )
    assert ("bill_flagged", "warn") in kinds(pid)
    # the feed never carries phone numbers
    assert "9876543210" not in json.dumps(feed())
    assert cid.startswith("C-")


def test_risk_going_up_raises_one_event():
    p = new_project()
    pid = p["id"]
    c.post(f"/api/projects/{pid}/funds", json={"released": 100, "spent": 9_000_000}, headers=login(ADMIN))
    got = [n for n in feed()["items"] if n["project_id"] == pid and n["kind"] == "risk_up"]
    assert len(got) == 1 and got[0]["severity"] == "critical" and got[0]["data"]["status"] == "red" and "over_spend" in got[0]["data"]["new"]


def test_feed_filters_and_paging():
    first = feed()
    assert first["latest_id"] >= len(first["items"])
    assert feed(after_id=first["latest_id"])["items"] == []
    assert len(feed(limit=2)["items"]) == 2
    assert c.get("/api/notifications", headers=login(ADMIN), params={"panchayat": 9999}).status_code == 404
    pan = c.post("/api/panchayats", json={"name": "Feed Test " + os.urandom(2).hex()}, headers=login(ADMIN)).json()["id"]
    pid = c.post(
        "/api/projects",
        json={
            "name": "Feed Project",
            "village": "Vill",
            "scheme": "Scheme",
            "lat": 1,
            "lon": 1,
            "sanctioned": 5000,
            "deadline": "2031-01-01",
            "panchayat_id": pan,
        },
        headers=login(ADMIN),
    ).json()["id"]
    c.post(f"/api/projects/{pid}/complaints", json={"text": "Water is dirty"})
    only = feed(panchayat=pan)["items"]
    assert only and all(n["project_id"] in (pid, None) for n in only)


def test_scan_is_idempotent_and_finds_deadlines_and_late_stages():
    p = new_project(start_date=(date.today() - timedelta(days=100)).isoformat(), deadline=(date.today() + timedelta(days=3)).isoformat())
    pid = p["id"]
    c.post(f"/api/projects/{pid}/milestones/template", headers=login(ADMIN))
    n = c.post("/api/notifications/scan", headers=login(ADMIN)).json()["emitted"]
    assert n >= 2
    ks = [k for k, _ in kinds(pid)]
    assert "deadline_soon" in ks and "milestone_late" in ks and "stale_photo" in ks
    assert c.post("/api/notifications/scan", headers=login(ADMIN)).json()["emitted"] == 0  # the same findings are not raised twice


def test_webhook_and_email_delivery(monkeypatch):
    sent = {}
    monkeypatch.setattr(config, "NOTIFY_WEBHOOK_URL", "http://hook.invalid/x")
    monkeypatch.setattr(config, "SMTP_HOST", "smtp.invalid")
    monkeypatch.setattr(config, "NOTIFY_EMAIL_TO", ["default@example.org"])
    monkeypatch.setattr(notify, "_post", lambda url, payload: sent.setdefault("hook", (url, payload)))
    monkeypatch.setattr(notify, "_mail", lambda to, subject, body: sent.setdefault("mail", (to, subject, body)))
    pan = c.post(
        "/api/panchayats", json={"name": "Mail Test " + os.urandom(2).hex(), "notify_email": "sarpanch@example.org, bdo@example.org"}, headers=login(ADMIN)
    ).json()["id"]
    pid = c.post(
        "/api/projects",
        json={
            "name": "Mail Project",
            "village": "Vill",
            "scheme": "Scheme",
            "lat": 1,
            "lon": 1,
            "sanctioned": 5000,
            "deadline": "2031-01-01",
            "panchayat_id": pan,
        },
        headers=login(ADMIN),
    ).json()["id"]
    c.post(f"/api/projects/{pid}/complaints", json={"text": "Pipe is broken"})
    assert sent["hook"][0] == "http://hook.invalid/x" and "Pipe" not in sent["hook"][1]["text"] and "Mail Project" in sent["hook"][1]["text"]
    assert sent["hook"][1]["event"]["kind"] == "complaint_new"
    assert "\n" in sent["hook"][1]["text"]  # English and Hindi in one message
    assert sent["mail"][0] == ["sarpanch@example.org", "bdo@example.org"]  # the panchayat's own addresses, not the default
    row = [n for n in feed()["items"] if n["project_id"] == pid][0]
    assert row["delivery"] == {"webhook": "ok", "email": "ok"}


def test_failing_channel_never_breaks_the_request(monkeypatch):
    def boom(*a, **k):
        raise OSError("down")

    monkeypatch.setattr(config, "NOTIFY_WEBHOOK_URL", "http://hook.invalid/x")
    monkeypatch.setattr(notify, "_post", boom)
    pid = new_project()["id"]
    assert c.post(f"/api/projects/{pid}/complaints", json={"text": "Still works"}).status_code == 201
    row = [n for n in feed()["items"] if n["project_id"] == pid][0]
    assert row["delivery"]["webhook"].startswith("error")


def test_info_events_stay_in_the_app(monkeypatch):
    sent = []
    monkeypatch.setattr(config, "NOTIFY_WEBHOOK_URL", "http://hook.invalid/x")
    monkeypatch.setattr(notify, "_post", lambda *a: sent.append(a))
    notify.emit("complaint_update", "info", None, ref="C-000001", status="resolved")
    assert sent == []
    monkeypatch.setattr(config, "NOTIFY_MIN_SEVERITY", "info")
    notify.emit("complaint_update", "info", None, ref="C-000001", status="resolved")
    assert len(sent) == 1


def test_citizen_gets_an_sms_when_a_complaint_changes(monkeypatch):
    sent = []
    monkeypatch.setattr(config, "SMS_WEBHOOK_URL", "http://sms.invalid/send")
    monkeypatch.setattr(notify, "_post", lambda url, payload: sent.append((url, payload)))
    pid = new_project()["id"]
    c.post(f"/api/projects/{pid}/complaints", json={"text": "Road is broken", "phone": "9876500000"})
    cid = c.get(f"/api/projects/{pid}").json()["complaints"][0]["id"]
    r = c.post(f"/api/complaints/{cid}/status", json={"status": "in_review", "reply": "Engineer visits Monday"}, headers=login(ADMIN))
    assert r.status_code == 200
    to_citizen = [p for u, p in sent if u.endswith("/send")]
    assert to_citizen and to_citizen[0]["to"] == "9876500000" and "Engineer visits Monday" in to_citizen[0]["text"] and f"C-{cid:06d}" in to_citizen[0]["text"]
    assert notify.tell_citizen("12", "complaint_update", ref="x", status="y", reply="") is False  # not a phone number
    assert notify.tell_citizen("", "complaint_update", ref="x", status="y", reply="") is False


def test_test_message_config_and_rendering():
    cfg = c.get("/api/notifications/config", headers=login(ADMIN)).json()
    assert cfg["channels"]["inapp"] is True and "webhook" in cfg["channels"] and "SMTP_PASSWORD" not in json.dumps(cfg)
    assert c.post("/api/notifications/test", headers=login(ADMIN)).json()["id"]
    text = notify.render("risk_up", {"project": "Road", "village": "Amer", "status": "red", "risk": 80, "new": ["over_spend", "reused_photo"]})
    assert "high risk" in text and "over-spent, re-used photo" in text and "उच्च जोखिम" in text
    assert notify.render("unknown_kind", {}) != ""  # unknown kinds fall back to the test text instead of crashing

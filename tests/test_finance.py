"""Bills (upload and matching) and milestones (fund release against verified stages)."""

import os
from datetime import date, timedelta

from tests.test_api import c, jpeg, login, upload

ADMIN, ENG, CIT = "9000000001", "9000000002", "9000000003"


def new_project(**over):
    body = {
        "name": "Test Hall " + os.urandom(3).hex(),
        "village": "Testpur",
        "scheme": "MGNREGA",
        "lat": 26.9,
        "lon": 75.8,
        "sanctioned": 1000000,
        "deadline": "2030-01-01",
        "contractor": "Test Builders Pvt Ltd",
        **over,
    }
    r = c.post("/api/projects", json=body, headers=login(ADMIN))
    assert r.status_code == 201, r.text
    return r.json()


def pdf():
    return b"%PDF-1.4\n" + os.urandom(12).hex().encode()


def bill(pid, h=None, **over):
    form = {
        "vendor": "Test Builders Pvt Ltd",
        "bill_no": "B-" + os.urandom(3).hex(),
        "amount": 100000,
        "bill_date": (date.today() - timedelta(days=5)).isoformat(),
        **over,
    }
    return c.post(
        f"/api/projects/{pid}/bills",
        headers=login(ENG) if h is None else h,
        files={"file": ("bill.pdf", over.pop("data", None) or pdf(), "application/pdf")},
        data=form,
    )


def codes(pid):
    return [f["code"] for f in c.get(f"/api/projects/{pid}").json()["flags"]]


def test_clean_bill_matches_and_unbilled_spend_is_flagged():
    p = new_project()
    r = bill(p["id"])
    assert r.status_code == 201 and r.json()["bill"]["status"] == "matched" and r.json()["bill"]["flags"] == []
    assert r.json()["summary"]["billed"] == 100000
    c.post(f"/api/projects/{p['id']}/funds", json={"released": 500000, "spent": 400000}, headers=login(ADMIN))
    assert "unbilled_spend" in codes(p["id"])  # 1 lakh of bills for 4 lakh of spending
    for _ in range(3):
        assert bill(p["id"]).status_code == 201
    assert "unbilled_spend" not in codes(p["id"])  # 4 lakh billed now covers the spending
    s = c.get(f"/api/projects/{p['id']}/bills").json()
    assert s["summary"]["billed"] == 400000 and s["summary"]["billed_pct_of_spent"] == 100 and len(s["bills"]) == 4
    assert "sha" not in s["bills"][0]


def test_projects_without_any_bills_are_not_flagged_for_unbilled_spend():
    pid = new_project()["id"]
    c.post(f"/api/projects/{pid}/funds", json={"released": 500000, "spent": 400000}, headers=login(ADMIN))
    assert "unbilled_spend" not in codes(pid)  # bill tracking has not started for this project
    assert bill(pid).status_code == 201
    assert "unbilled_spend" in codes(pid)
    only = c.get(f"/api/projects/{pid}/bills").json()["bills"][0]["id"]
    c.post(f"/api/bills/{only}/review", json={"status": "rejected"}, headers=login(ADMIN))
    assert "unbilled_spend" not in codes(pid)  # with its only bill rejected the project is back to "not tracked"


def test_bill_checks_find_the_usual_tricks():
    p = new_project()
    pid = p["id"]
    first = bill(pid, bill_no="X-1")
    assert first.status_code == 201
    dup = bill(pid, bill_no="X-1")
    assert dup.json()["bill"]["flags"] == ["duplicate_number"]
    assert bill(pid, bill_no="X-1", vendor="TEST BUILDERS pvt ltd").json()["bill"]["flags"] == ["duplicate_number"]  # spelling and case do not hide it
    assert bill(pid, vendor="Blue Moon Traders").json()["bill"]["flags"] == ["vendor_mismatch"]
    assert bill(pid, vendor="Test Builder").json()["bill"]["flags"] == []  # near-identical spelling of the contractor is fine
    assert bill(pid, bill_date=(date.today() + timedelta(days=3)).isoformat()).json()["bill"]["flags"] == ["future_date"]
    assert "bill_flagged" in codes(pid)
    big = bill(pid, amount=2_000_000).json()["bill"]
    assert "over_sanction" in big["flags"]
    assert "bills_over_sanction" in codes(pid)


def test_bill_upload_rules():
    pid = new_project()["id"]
    assert bill(pid, h={}).status_code == 401
    assert bill(pid, h=login(CIT)).status_code == 403
    assert bill(pid, bill_date="31-12-2026").status_code == 422
    assert bill(pid, amount=0).status_code == 422
    junk = c.post(
        f"/api/projects/{pid}/bills",
        headers=login(ENG),
        files={"file": ("x.txt", b"not a bill", "text/plain")},
        data={"vendor": "Vend", "bill_no": "1", "amount": 10, "bill_date": date.today().isoformat()},
    )
    assert junk.status_code == 400
    data = pdf()
    form = {"vendor": "Test Builders Pvt Ltd", "bill_no": "Z-9", "amount": 5, "bill_date": date.today().isoformat()}
    assert c.post(f"/api/projects/{pid}/bills", headers=login(ENG), files={"file": ("a.pdf", data, "application/pdf")}, data=form).status_code == 201
    assert (
        c.post(f"/api/projects/{pid}/bills", headers=login(ENG), files={"file": ("a.pdf", data, "application/pdf")}, data=form).status_code == 409
    )  # same file twice
    assert (
        c.post(f"/api/projects/{pid}/bills", headers=login(ENG), files={"file": ("a.jpg", jpeg(), "image/jpeg")}, data={**form, "bill_no": "Z-10"}).status_code
        == 201
    )
    assert bill(pid, milestone_id=999999).status_code == 404


def test_admin_review_removes_a_rejected_bill_from_the_totals():
    pid = new_project()["id"]
    b = bill(pid, vendor="Someone Else").json()["bill"]
    assert b["status"] == "flagged" and "bill_flagged" in codes(pid)
    assert c.post(f"/api/bills/{b['id']}/review", json={"status": "rejected", "note": "not ours"}, headers=login(ENG)).status_code == 403
    r = c.post(f"/api/bills/{b['id']}/review", json={"status": "rejected", "note": "not ours"}, headers=login(ADMIN))
    assert r.status_code == 200 and r.json()["summary"]["billed"] == 0
    assert "bill_flagged" not in codes(pid)
    assert c.post(f"/api/bills/{b['id']}/review", json={"status": "nope"}, headers=login(ADMIN)).status_code == 422
    assert c.post("/api/bills/999999/review", json={"status": "verified"}, headers=login(ADMIN)).status_code == 404
    assert c.post(f"/api/bills/{b['id']}/review", json={"status": "verified"}, headers=login(ADMIN)).json()["summary"]["billed"] == 100000


def test_milestone_template_and_release_rule():
    p = new_project()
    pid, a = p["id"], login(ADMIN)
    assert c.post(f"/api/projects/{pid}/milestones/template", headers=login(ENG)).status_code == 403
    r = c.post(f"/api/projects/{pid}/milestones/template", headers=a)
    assert r.status_code == 201
    ms = r.json()["milestones"]
    assert [m["share_pct"] for m in ms] == [25, 35, 30, 10] and sum(m["share_pct"] for m in ms) == 100
    assert all(m["state"] == "waiting" for m in ms)
    assert c.post(f"/api/projects/{pid}/milestones/template", headers=a).status_code == 409
    rel = r.json()["release"]
    assert rel["allowed"] == 400000 and rel["allowed_pct"] == 40.0  # 15% advance + the first stage (25%)
    c.post(f"/api/projects/{pid}/funds", json={"released": 600000, "spent": 0}, headers=a)
    assert "release_ahead" in codes(pid)
    # no proof yet: sign-off is refused
    assert c.post(f"/api/milestones/{ms[0]['id']}/verify", headers=a).status_code == 422
    # a photo taken at the site showing 30% progress is the proof
    assert upload(login(ENG), pid, jpeg(), progress=30, lat=p["lat"], lon=p["lon"]).status_code == 201
    state = c.get(f"/api/projects/{pid}/milestones").json()
    assert state["milestones"][0]["state"] == "ready" and state["milestones"][1]["state"] == "waiting"
    assert c.post(f"/api/milestones/{ms[0]['id']}/verify", headers=login(ENG)).status_code == 403
    v = c.post(f"/api/milestones/{ms[0]['id']}/verify", headers=a)
    assert v.status_code == 200 and v.json()["milestones"][0]["verified"] == 1
    assert v.json()["release"]["allowed"] == 750000  # 15% advance + 25% verified + 35% for the stage in progress
    assert "release_ahead" not in codes(pid)
    assert c.post(f"/api/milestones/{ms[0]['id']}/verify", headers=a).status_code == 200  # idempotent
    assert c.delete(f"/api/milestones/{ms[0]['id']}", headers=a).status_code == 409  # a verified stage cannot be removed
    assert c.delete(f"/api/milestones/{ms[3]['id']}", headers=a).status_code == 200


def test_proof_ignores_photos_taken_elsewhere():
    p = new_project()
    pid, a = p["id"], login(ADMIN)
    ms = c.post(f"/api/projects/{pid}/milestones/template", headers=a).json()["milestones"]
    assert upload(login(ENG), pid, jpeg(), progress=40, lat=p["lat"] + 0.05, lon=p["lon"]).status_code == 201  # 5 km away: outside the geofence
    assert c.post(f"/api/milestones/{ms[0]['id']}/verify", headers=a).status_code == 422


def test_custom_milestones_cannot_pass_100_percent():
    pid = new_project()["id"]
    a = login(ADMIN)
    ok = c.post(f"/api/projects/{pid}/milestones", json={"name": "Foundation", "share_pct": 60, "target_progress": 30, "due_date": "2029-01-01"}, headers=a)
    assert ok.status_code == 201 and len(ok.json()["milestones"]) == 1
    assert c.post(f"/api/projects/{pid}/milestones", json={"name": "Rest", "share_pct": 41, "target_progress": 100}, headers=a).status_code == 422
    assert (
        c.post(f"/api/projects/{pid}/milestones", json={"name": "Rest", "share_pct": 40, "target_progress": 100, "due_date": "nope"}, headers=a).status_code
        == 422
    )
    assert c.post(f"/api/projects/{pid}/milestones", json={"name": "Rest", "share_pct": 40, "target_progress": 100}, headers=a).status_code == 201


def test_late_stage_flag_and_ledger():
    p = new_project(start_date=(date.today() - timedelta(days=400)).isoformat(), deadline=(date.today() + timedelta(days=200)).isoformat())
    pid, a = p["id"], login(ADMIN)
    c.post(f"/api/projects/{pid}/milestones/template", headers=a)
    assert "milestone_late" in codes(pid)
    kinds = [e["kind"] for e in c.get(f"/api/projects/{pid}").json()["ledger"]]
    assert "milestone_add" in kinds
    assert c.get("/api/ledger/verify").json()["ok"] is True

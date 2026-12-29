"""Several panchayats, the district rollup, trends and schedule (delay) tracking."""

import os
from datetime import date, timedelta

from tests.test_api import c, jpeg, login, upload
from tests.test_finance import ADMIN, ENG, new_project


def pan(name=None, **kw):
    r = c.post("/api/panchayats", json={"name": name or "Test GP " + os.urandom(3).hex(), **kw}, headers=login(ADMIN))
    assert r.status_code == 201, r.text
    return r.json()


def project_in(pid, **kw):
    return new_project(panchayat_id=pid, **kw)


def test_seed_has_three_panchayats_and_every_project_belongs_to_one():
    ps = c.get("/api/panchayats").json()
    seeded = [p for p in ps if p["district"] == "Jaipur"]
    assert len(seeded) == 3 and sum(p["projects"] for p in seeded) >= 12
    assert all("notify_email" not in p for p in ps)  # official addresses are not public
    assert "notify_email" in c.get("/api/panchayats", headers=login(ADMIN)).json()[0]
    assert all(p["panchayat_id"] for p in c.get("/api/projects").json())


def test_create_update_and_duplicates():
    p = pan(block="B", district="D", state="S")
    assert p["projects"] == 0 and p["block"] == "B"
    assert c.post("/api/panchayats", json={"name": p["name"]}, headers=login(ADMIN)).status_code == 409
    assert c.post("/api/panchayats", json={"name": "Nope GP"}, headers=login(ENG)).status_code == 403
    assert c.post("/api/panchayats", json={"name": "x"}, headers=login(ADMIN)).status_code == 422
    u = c.post(f"/api/panchayats/{p['id']}", json={"name": p["name"], "notify_email": "a@b.org"}, headers=login(ADMIN))
    assert u.status_code == 200 and u.json()["notify_email"] == "a@b.org"
    assert c.post("/api/panchayats/99999", json={"name": "Whatever"}, headers=login(ADMIN)).status_code == 404
    other = pan()
    assert c.post(f"/api/panchayats/{other['id']}", json={"name": p["name"]}, headers=login(ADMIN)).status_code == 409


def test_everything_can_be_scoped_to_one_panchayat():
    a, b = pan(), pan()
    pa = project_in(a["id"], contractor="Acme Roads", sanctioned=2_000_000)
    project_in(b["id"], sanctioned=500_000)
    assert [p["id"] for p in c.get("/api/projects", params={"panchayat": a["id"]}).json()] == [pa["id"]]
    s = c.get("/api/stats", params={"panchayat": a["id"]}).json()
    assert s["projects"] == 1 and s["sanctioned"] == 2_000_000
    assert c.get("/api/stats").json()["projects"] >= 14  # no filter: the whole district
    assert [x["name"] for x in c.get("/api/contractors", params={"panchayat": a["id"]}).json()] == ["Acme Roads"]
    assert all(x["project_id"] == pa["id"] for x in c.get("/api/alerts", params={"panchayat": a["id"]}).json())
    assert pa["name"] not in c.get("/api/export.csv", params={"panchayat": b["id"]}).text
    assert pa["name"] in c.get("/api/export.csv", params={"panchayat": a["id"]}).text
    led = c.get("/api/ledger", params={"panchayat": a["id"]}).json()
    assert led and all(e["project_id"] == pa["id"] for e in led)
    for path in (
        "/api/projects",
        "/api/stats",
        "/api/alerts",
        "/api/contractors",
        "/api/export.csv",
        "/api/ledger",
        "/api/report.pdf",
        "/api/analytics/delays",
        "/api/analytics/trends",
    ):
        assert c.get(path, params={"panchayat": 99999}).status_code == 404, path
    rollup = {p["id"]: p for p in c.get("/api/panchayats").json()}
    assert rollup[a["id"]]["projects"] == 1 and rollup[a["id"]]["sanctioned"] == 2_000_000
    assert c.get(f"/api/projects/{pa['id']}").json()["panchayat"] == a["name"]


def test_pdf_reports_per_panchayat_and_district():
    a = pan()
    project_in(a["id"])
    one = c.get("/api/report.pdf", params={"panchayat": a["id"]})
    assert one.status_code == 200 and one.content[:4] == b"%PDF"
    assert c.get("/api/report.pdf").content[:4] == b"%PDF"
    assert c.get("/api/projects/1/report.pdf").content[:4] == b"%PDF"  # project report now has schedule, milestones and bills


def test_csv_import_creates_and_reuses_panchayats():
    name = "CSV GP " + os.urandom(2).hex()
    head = "name,village,scheme,lat,lon,sanctioned,deadline,panchayat,start_date"
    rows = [
        f"Csv Hall A {name},Vill,Scheme,26.9,75.8,100000,2030-01-01,{name},2026-01-01",
        f"Csv Hall B {name},Vill,Scheme,26.9,75.8,100000,2030-01-01,{name},01/02/2026",
        f"Csv Hall C {name},Vill,Scheme,26.9,75.8,100000,2030-01-01,,",
    ]
    csv = "\n".join([head, *rows]) + "\n"
    r = c.post("/api/projects/import", headers=login(ADMIN), files={"file": ("p.csv", csv.encode(), "text/csv")})
    assert r.json()["ok"] and r.json()["imported"] == 3
    ps = {p["name"]: p for p in c.get("/api/panchayats").json()}
    assert ps[name]["projects"] == 2
    bad = c.post(
        "/api/projects/import",
        headers=login(ADMIN),
        files={"file": ("p.csv", b"name,village,scheme,lat,lon,sanctioned,deadline,start_date\nX Hall,Vill,Scheme,1,1,10,2030-01-01,notadate\n", "text/csv")},
    ).json()
    assert bad["ok"] is False and bad["errors"][0]["field"] == "start_date"


def test_trends_follow_the_ledger_month_by_month():
    t = c.get("/api/analytics/trends", params={"months": 6}).json()
    n = len(t["months"])
    assert n == 6 and t["months"][-1] == date.today().strftime("%Y-%m")
    for k in ("sanctioned", "released", "spent", "billed", "progress", "complaints", "photos"):
        assert len(t[k]) == n, k
    assert t["spent"][-1] > 0 and len(set(t["spent"])) > 2 and t["billed"][-1] > 0  # the demo spending is spread over several months
    assert 0 < t["progress"][-1] <= 100
    assert len(c.get("/api/analytics/trends", params={"months": 1}).json()["months"]) == 2  # clamped
    assert len(c.get("/api/analytics/trends", params={"months": 999}).json()["months"]) == 36
    a = pan()
    empty = c.get("/api/analytics/trends", params={"panchayat": a["id"]}).json()
    assert empty["spent"][-1] == 0 and empty["progress"][-1] is None


def test_trends_pick_up_a_fund_change():
    a = pan()
    p = project_in(a["id"])
    c.post(f"/api/projects/{p['id']}/funds", json={"released": 700000, "spent": 300000}, headers=login(ADMIN))
    t = c.get("/api/analytics/trends", params={"panchayat": a["id"], "months": 3}).json()
    assert t["released"][-1] == 700000 and t["spent"][-1] == 300000 and t["sanctioned"][-1] == 1_000_000


def test_delay_tracking_states():
    d = c.get("/api/analytics/delays").json()
    assert sum(d["summary"].values()) == len(d["projects"])
    by = {r["state"] for r in d["projects"]}
    assert {"overdue", "on_time"} <= by
    order = ["overdue", "delayed", "at_risk", "on_time", "done"]
    assert [order.index(r["state"]) for r in d["projects"]] == sorted(order.index(r["state"]) for r in d["projects"])
    today = date.today()
    late = new_project(start_date=(today - timedelta(days=300)).isoformat(), deadline=(today + timedelta(days=30)).isoformat())
    row = next(r for r in c.get("/api/analytics/delays").json()["projects"] if r["project_id"] == late["id"])
    assert row["state"] == "delayed" and row["expected_progress"] > 85 and row["variance"] < -30
    fin = new_project()
    assert upload(login(ENG), fin["id"], jpeg(), progress=100, lat=fin["lat"], lon=fin["lon"]).status_code == 201
    done = next(r for r in c.get("/api/analytics/delays").json()["projects"] if r["project_id"] == fin["id"])
    assert done["state"] == "done" and done["delay_days"] is None and done["projected_finish"] is None


def test_projected_delay_becomes_a_risk_flag():
    import time

    from backend.db import ins, q
    from backend.risk import view
    from backend.schedule import assess_schedule

    today = date.today()
    p = new_project(start_date=(today - timedelta(days=200)).isoformat(), deadline=(today + timedelta(days=60)).isoformat())
    pid = p["id"]
    # two photos 20 days apart that show slow work: 10 points in 20 days -> 90 more points need 180 days
    for k, (days, prog) in enumerate(((40, 5), (20, 15))):
        ins(
            "INSERT INTO photos(project_id,file,lat,lon,dist_m,geo_ok,source,sha,progress,ts,uploader,kind) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (pid, None, 1, 1, 5, 1, "seed", f"slow{pid}{k}", prog, time.time() - days * 86400, "x", "field"),
        )
    q("UPDATE projects SET progress=15 WHERE id=?", (pid,))
    row = q("SELECT * FROM projects WHERE id=?", (pid,), one=True)
    s = assess_schedule(row)
    assert s["delay_days"] > 100 and s["state"] == "delayed" and s["speed_per_week"] == 3.5
    assert "projected_delay" in [f["code"] for f in view(row)["flags"]]

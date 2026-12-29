import io
import os
import random
import tempfile

_d = tempfile.mkdtemp()
os.environ.update(DB_PATH=_d + "/t.db", UPLOAD_DIR=_d + "/up", APP_SECRET="test", RATE_LIMIT_AUTH="1000", DEMO_MODE="1")

from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

import backend.main as m  # noqa: E402

c = TestClient(m.app)


def login(phone):
    otp = c.post("/api/auth/otp", json={"phone": phone}).json()["demo_otp"]
    return {"Authorization": "Bearer " + c.post("/api/auth/verify", json={"phone": phone, "otp": otp}).json()["token"]}


def jpeg(gps=None):
    im = Image.new("RGB", (32, 32))
    im.putdata([(random.randrange(256),) * 3 for _ in range(32 * 32)])
    buf = io.BytesIO()
    if gps:
        ex = Image.Exif()
        ex[0x8825] = {
            1: "N",
            2: (int(gps[0]), int((gps[0] % 1) * 60), ((gps[0] % 1) * 60 % 1) * 60),
            3: "E",
            4: (int(gps[1]), int((gps[1] % 1) * 60), ((gps[1] % 1) * 60 % 1) * 60),
        }
        im.save(buf, "JPEG", exif=ex)
    else:
        im.save(buf, "JPEG")
    return buf.getvalue()


def upload(h, pid, data, **form):
    return c.post(f"/api/projects/{pid}/photos", headers=h, files={"file": ("a.jpg", data, "image/jpeg")}, data={"progress": 60, **form})


def test_seed_and_stats():
    s = c.get("/api/stats").json()
    assert s["projects"] == 12 and sum(s["by_status"].values()) == 12
    assert s["by_status"]["red"] >= 1 and s["by_status"]["green"] >= 1


def test_auth_roles_and_errors():
    assert c.get("/api/me").json()["role"] == "guest"
    assert c.get("/api/me", headers=login("9000000001")).json()["role"] == "admin"
    assert c.get("/api/me", headers=login("9000000003")).json()["role"] == "citizen"
    assert c.post("/api/auth/verify", json={"phone": "9000000001", "otp": "000000"}).status_code == 401
    assert c.post("/api/auth/otp", json={"phone": "123"}).status_code == 422


def test_permissions():
    assert upload({}, 1, jpeg()).status_code == 401
    assert upload(login("9000000003"), 1, jpeg(), lat=26.98, lon=75.85).status_code == 403
    assert c.post("/api/projects/1/funds", json={"released": 1, "spent": 1}, headers=login("9000000002")).status_code == 403


def test_photo_geofence_and_duplicate():
    h = login("9000000002")
    p = c.get("/api/projects/1").json()
    r = upload(h, 1, jpeg(), lat=p["lat"], lon=p["lon"])
    assert r.status_code == 201 and r.json()["geo_ok"] is True and r.json()["source"] == "device"
    far = upload(h, 1, jpeg(), lat=p["lat"] + 0.05, lon=p["lon"])
    assert far.status_code == 201 and far.json()["geo_ok"] is False
    assert "geo_mismatch" in [f["code"] for f in c.get("/api/projects/1").json()["flags"]]
    data = jpeg()
    assert upload(h, 1, data, lat=p["lat"], lon=p["lon"]).status_code == 201
    assert upload(h, 1, data, lat=p["lat"], lon=p["lon"]).status_code == 409


def test_exif_gps_read():
    h = login("9000000002")
    p = c.get("/api/projects/3").json()
    r = upload(h, 3, jpeg((p["lat"], p["lon"])))
    assert r.status_code == 201 and r.json()["source"] == "exif" and r.json()["geo_ok"] is True


def test_photo_validation():
    h = login("9000000002")
    assert upload(h, 1, jpeg()).json()["detail"] == "no_gps"
    assert upload(h, 1, b"not an image", lat=1, lon=1).json()["detail"] == "bad_image"
    assert upload(h, 1, jpeg(), lat=1, lon=1, progress=150).status_code == 422
    assert upload(h, 999, jpeg(), lat=1, lon=1).status_code == 404


def test_funds_trigger_flag_and_complaints():
    a = login("9000000001")
    r = c.post("/api/projects/7/funds", json={"released": 10, "spent": 99999999}, headers=a)
    assert "over_spend" in [f["code"] for f in r.json()["flags"]]
    assert c.post("/api/projects/7/funds", json={"released": -1, "spent": 0}, headers=a).status_code == 422
    for i in range(2):
        assert c.post("/api/projects/7/complaints", json={"text": f"Road broken {i}"}).status_code == 201
    assert "complaints" in [f["code"] for f in c.get("/api/projects/7").json()["flags"]]
    cid = c.get("/api/projects/7").json()["complaints"][0]["id"]
    assert c.post(f"/api/complaints/{cid}/resolve", headers=a).status_code == 200
    assert c.post("/api/projects/7/complaints", json={"text": "x"}).status_code == 422


def test_create_project_admin_only():
    body = {
        "name": "New School Block",
        "village": "Test",
        "scheme": "Samagra Shiksha",
        "lat": 26.9,
        "lon": 75.8,
        "sanctioned": 500000,
        "deadline": "2030-01-01",
    }
    assert c.post("/api/projects", json=body, headers=login("9000000002")).status_code == 403
    r = c.post("/api/projects", json=body, headers=login("9000000001"))
    assert r.status_code == 201 and r.json()["progress"] == 0
    assert c.post("/api/projects", json={**body, "deadline": "bad"}, headers=login("9000000001")).status_code == 422


def test_ledger_chain_and_tamper_detection():
    assert c.get("/api/ledger/verify").json()["ok"] is True
    orig = m.q("SELECT payload FROM ledger WHERE id=2", one=True)["payload"]
    m.q("UPDATE ledger SET payload='{\"spent\": 1}' WHERE id=2")
    v = c.get("/api/ledger/verify").json()
    assert v["ok"] is False and 2 in v["broken"]
    m.q("UPDATE ledger SET payload=? WHERE id=2", (orig,))
    assert c.get("/api/ledger/verify").json()["ok"] is True


def test_alerts_export_and_ui():
    assert len(c.get("/api/alerts").json()) > 0
    assert c.get("/api/export.csv").text.startswith("id,name")
    assert c.get("/").status_code == 200 and c.get("/vendor/leaflet.js").status_code == 200


def _csv(h, text, name="p.csv"):
    return c.post("/api/projects/import", headers=h, files={"file": (name, text.encode("utf-8"), "text/csv")})


HEAD = "name,village,scheme,lat,lon,sanctioned,deadline,released,spent,progress\n"


def test_csv_import_success_dupes_and_ledger():
    a = login("9000000001")
    n0 = c.get("/api/stats").json()["projects"]
    r = _csv(a, HEAD + "Check Road,Testpur,MGNREGA,26.9,75.8,500000,31-03-2027,300000,100000,20\n")
    assert r.json() == {"ok": True, "imported": 1, "skipped": 0}
    r = _csv(a, HEAD + "Road One,Newgaon,MGNREGA,26.9,75.8,500000,31-03-2027,300000,100000,20\nroad one,newgaon,MGNREGA,26.9,75.8,500000,31-03-2027,0,0,0\n")
    assert r.json() == {"ok": True, "imported": 1, "skipped": 1}
    assert c.get("/api/stats").json()["projects"] > n0
    assert c.get("/api/ledger/verify").json()["ok"] is True


def test_csv_import_formats_bom_semicolon_rupee():
    a = login("9000000001")
    txt = "\ufeffName;Village;Scheme;Latitude;Longitude;Sanctioned;Due Date;Progress\nBridge;Semipur;PMGSY;27,0;75,0;\u20b9 12,00,000;31/12/2027;45%\n".replace(
        "27,0", "27.0"
    ).replace("75,0", "75.0")
    r = _csv(a, txt)
    assert r.json()["ok"] is True and r.json()["imported"] == 1
    p = [x for x in c.get("/api/projects").json() if x["name"] == "Bridge"][0]
    assert p["sanctioned"] == 1200000 and p["progress"] == 45 and p["deadline"] == "2027-12-31"


def test_csv_import_all_or_nothing_with_row_errors():
    a = login("9000000001")
    n0 = c.get("/api/stats").json()["projects"]
    r = _csv(
        a, HEAD + "Good One,V1,S,26.9,75.8,100,2027-01-01,0,0,0\nBad Lat,V2,S,95,75.8,100,2027-01-01,0,0,0\nBad Date,V3,S,26.9,75.8,100,soon,0,0,150\n"
    ).json()
    assert r["ok"] is False
    got = {(e["row"], e["field"], e["code"]) for e in r["errors"]}
    assert (3, "lat", "range") in got and (4, "deadline", "date") in got and (4, "progress", "progress") in got
    assert c.get("/api/stats").json()["projects"] == n0
    r = _csv(a, "name,village\nX,Y\n").json()
    assert r["ok"] is False and r["errors"][0]["code"] == "missing_column"


def test_csv_import_permissions_and_template():
    ok = HEAD + "Perm Test,V,S,26.9,75.8,100,2027-01-01,0,0,0\n"
    assert _csv({}, ok).status_code == 401
    assert _csv(login("9000000002"), ok).status_code == 403
    assert _csv(login("9000000001"), "only header\n").json()["detail"] == "bad_file"
    assert c.get("/api/import-template.csv").text.startswith("name,village")


def _exif_jpeg(taken=None):
    im = Image.new("RGB", (32, 32))
    im.putdata([(random.randrange(256),) * 3 for _ in range(32 * 32)])
    ex = Image.Exif()
    if taken:
        ex[0x8769] = {0x9003: taken}
    buf = io.BytesIO()
    im.save(buf, "JPEG", exif=ex)
    return buf.getvalue()


def test_photo_kind_capture_time_and_old_photo_flag():
    h = login("9000000002")
    p = c.get("/api/projects/5").json()
    assert upload(h, 5, jpeg(), lat=p["lat"], lon=p["lon"], kind="rocket").json()["detail"] == "bad_kind"
    r = upload(h, 5, _exif_jpeg("2020:01:01 10:00:00"), lat=p["lat"], lon=p["lon"], kind="drone").json()
    assert r["kind"] == "drone" and r["taken_ts"] is not None
    assert "old_photo" in [f["code"] for f in c.get("/api/projects/5").json()["flags"]]
    r = upload(h, 6, jpeg(), kind="satellite")  # no GPS needed: imagery is of the site itself
    assert r.status_code == 201 and r.json()["source"] == "site" and r.json()["geo_ok"] is True
    assert {x["kind"] for x in c.get("/api/projects/5").json()["photos"]} >= {"drone"}


def test_citizen_audits():
    g = c.post("/api/projects/10/audits", json={"verdict": "partial", "progress": 5})
    assert g.status_code == 401
    a, b = login("9000000003"), login("9000000004")
    assert c.post("/api/projects/10/audits", json={"verdict": "wow", "progress": 5}, headers=a).status_code == 422
    assert c.post("/api/projects/10/audits", json={"verdict": "partial", "progress": 101}, headers=a).status_code == 422
    assert c.post("/api/projects/10/audits", json={"verdict": "partial", "progress": 5}, headers=a).status_code == 201
    assert c.post("/api/projects/10/audits", json={"verdict": "partial", "progress": 5}, headers=a).json()["detail"] == "already_audited"
    assert "citizen_mismatch" not in [f["code"] for f in c.get("/api/projects/10").json()["flags"]]  # only 1 audit so far
    r = c.post("/api/projects/10/audits", json={"verdict": "not_started", "progress": 0, "note": "nothing here"}, headers=b)
    assert "citizen_mismatch" in [f["code"] for f in r.json()["flags"]]  # reported 90%, citizens say ~3%
    d = c.get("/api/projects/10").json()
    assert len(d["audits"]) == 2 and d["audits"][0]["phone"].startswith("******") and d["audit_avg"] == 3
    assert c.get("/api/ledger/verify").json()["ok"] is True


def test_version_and_page_cache_header():
    assert c.get("/api/version").json()["version"] == m.VERSION
    assert c.get("/").headers["cache-control"] == "no-cache"

import io

from PIL import Image, ImageDraw

from backend.vision import change_map, dhash, hamming
from tests.test_api import c, login


def site(stage=0, noise=0):
    """A synthetic construction site: stage 0 empty plot, 1 walls, 2 walls and roof."""
    im = Image.new("RGB", (320, 240), (120, 170, 220))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 150, 320, 240], fill=(90, 120, 70))
    if stage >= 1:
        d.rectangle([90, 70, 230, 170], fill=(210, 195, 170))
        d.rectangle([140, 110, 180, 170], fill=(90, 60, 40))
    if stage >= 2:
        d.polygon([(75, 70), (160, 20), (245, 70)], fill=(150, 70, 55))
    if noise:
        d.point([(7 * i % 320, 11 * i % 240) for i in range(noise)], fill=(255, 255, 255))
    return im


def jpg(im, quality=92, size=None):
    if size:
        im = im.resize(size)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality)
    return buf.getvalue()


def up(h, pid, data, progress, lat, lon):
    return c.post(f"/api/projects/{pid}/photos", headers=h, files={"file": ("a.jpg", data, "image/jpeg")}, data={"progress": progress, "lat": lat, "lon": lon})


def test_dhash_survives_resize_and_recompression_but_not_a_different_scene():
    a = dhash(site(2))
    assert hamming(a, dhash(Image.open(io.BytesIO(jpg(site(2), quality=40, size=(200, 150)))))) <= 4
    assert hamming(a, dhash(site(0))) > 4


def test_change_map_measures_construction():
    same, _ = change_map(site(0), site(0, noise=20))
    built, png = change_map(site(0), site(2))
    assert same < 4 < built and png[:8] == b"\x89PNG\r\n\x1a\n"


def test_reused_photo_is_found_across_projects():
    h = login("9000000002")
    p1, p2 = c.get("/api/projects/8").json(), c.get("/api/projects/11").json()
    scene = site(1)
    assert up(h, 8, jpg(scene), 50, p1["lat"], p1["lon"]).json()["reused"] is False
    r = up(h, 11, jpg(scene, quality=55, size=(260, 195)), 50, p2["lat"], p2["lon"]).json()  # same picture, re-saved smaller
    assert r["reused"] is True
    assert "reused_photo" in [f["code"] for f in c.get("/api/projects/11").json()["flags"]]


def test_no_visible_change_flag_and_change_endpoints():
    h = login("9000000002")
    p = c.get("/api/projects/12").json()
    assert c.get("/api/projects/12/change").json() == {"available": False}
    up(h, 12, jpg(site(0)), 10, p["lat"], p["lon"])
    up(h, 12, jpg(site(0, noise=30), quality=80), 60, p["lat"], p["lon"])  # progress +50 but the picture is the same
    assert "no_visible_change" in [f["code"] for f in c.get("/api/projects/12").json()["flags"]]
    ch = c.get("/api/projects/12/change").json()
    assert ch["available"] and ch["verdict"] == "no_visible_change" and ch["changed_pct"] < 4
    up(h, 12, jpg(site(2)), 90, p["lat"], p["lon"])  # now the building really appears
    assert "no_visible_change" not in [f["code"] for f in c.get("/api/projects/12").json()["flags"]]
    assert c.get("/api/projects/12/change").json()["verdict"] == "visible_change"
    png = c.get("/api/projects/12/change.png")
    assert png.status_code == 200 and png.content[:4] == b"\x89PNG"
    assert c.get("/api/projects/9999/change.png").status_code == 404


def test_contractor_scorecard():
    rows = c.get("/api/contractors").json()
    assert rows and rows == sorted(rows, key=lambda g: (-g["avg_risk"], -g["projects"]))
    assert sum(g["projects"] for g in rows) == c.get("/api/stats").json()["projects"]
    assert {"name", "avg_risk", "red", "yellow", "green", "top_flags"} <= set(rows[0])


def test_complaint_tracking_workflow():
    r = c.post("/api/projects/6/complaints", json={"text": "Pipe leaking near the school"}).json()
    assert r["ref"] == f"C-{r['id']:06d}"
    t = c.get(f"/api/complaints/track/{r['ref']}").json()
    assert t["status"] == "open" and t["reply"] == "" and t["project_id"] == 6
    assert c.get(f"/api/complaints/track/{r['id']}").json()["ref"] == r["ref"]  # a bare number works too
    assert c.get("/api/complaints/track/C-999999").status_code == 404
    assert c.get("/api/complaints/track/abc").status_code == 404
    body = {"status": "in_review", "reply": "Engineer visit on Monday"}
    assert c.post(f"/api/complaints/{r['id']}/status", json=body).status_code == 401
    assert c.post(f"/api/complaints/{r['id']}/status", json=body, headers=login("9000000003")).status_code == 403
    a = login("9000000001")
    assert c.post(f"/api/complaints/{r['id']}/status", json={"status": "bogus"}, headers=a).status_code == 422
    assert c.post(f"/api/complaints/{r['id']}/status", json=body, headers=a).status_code == 200
    t = c.get(f"/api/complaints/track/{r['ref']}").json()
    assert t["status"] == "in_review" and t["reply"] == "Engineer visit on Monday" and t["updated_ts"]
    n = c.get("/api/projects/6").json()["open_complaints"]  # 'in_review' still counts as open for risk
    c.post(f"/api/complaints/{r['id']}/status", json={"status": "resolved", "reply": "Fixed"}, headers=a)
    assert c.get("/api/projects/6").json()["open_complaints"] == n - 1
    assert c.get("/api/ledger/verify").json()["ok"] is True

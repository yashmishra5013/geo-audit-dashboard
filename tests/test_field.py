import time

from tests.test_api import c, jpeg, login, upload


def test_field_upload_keeps_capture_time_and_newer_progress():
    h = login("9000000002")
    now = time.time()
    new = upload(h, 3, jpeg(), lat=26.83, lon=76.04, progress=80, captured_at=now).json()
    assert abs(new["taken_ts"] - now) < 1 and new["project"]["progress"] == 80
    old = upload(h, 3, jpeg(), lat=26.83, lon=76.04, progress=30, captured_at=now - 86400).json()
    assert old["project"]["progress"] == 80  # synced late, so it does not undo newer progress
    silly = upload(h, 3, jpeg(), lat=26.83, lon=76.04, captured_at=now + 9999).json()
    assert silly["taken_ts"] is None


def test_app_files_are_served():
    for path in ("/capture.html", "/sw.js", "/manifest.webmanifest", "/js/capture.js", "/icons/icon-192.png"):
        assert c.get(path).status_code == 200, path
    assert c.get("/sw.js").headers["cache-control"] == "no-cache"

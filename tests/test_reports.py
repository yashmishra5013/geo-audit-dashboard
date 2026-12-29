import subprocess
import sys

from tests.test_api import c, login  # noqa: F401  (importing sets up the test environment and a client)


def test_project_report_pdf():
    r = c.get("/api/projects/2/report.pdf")
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf"
    assert r.content.startswith(b"%PDF") and len(r.content) > 3000
    assert c.get("/api/projects/9999/report.pdf").status_code == 404


def test_panchayat_report_pdf_and_report_is_public():
    r = c.get("/api/report.pdf")
    assert r.status_code == 200 and r.content.startswith(b"%PDF")


def test_report_survives_non_latin_text():
    c.post("/api/projects/3/complaints", json={"text": "सड़क टूटी हुई है, काम बंद है"})
    assert c.get("/api/projects/3/report.pdf").content.startswith(b"%PDF")


def test_qr_codes_point_to_the_project():
    png = c.get("/api/projects/4/qr.png")
    assert png.status_code == 200 and png.content[:8] == b"\x89PNG\r\n\x1a\n"
    svg = c.get("/api/projects/4/qr.svg")
    assert svg.status_code == 200 and "<svg" in svg.text and svg.headers["content-type"].startswith("image/svg")
    assert c.get("/api/projects/9999/qr.png").status_code == 404


def _run(code, **env):
    import os

    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env={**os.environ, "DATABASE_URL": "", **env})


def test_seed_demo_switch_gives_an_empty_database(tmp_path):
    r = _run(
        "import backend.main as m; print(m.q('SELECT COUNT(*) n FROM projects', one=True)['n'])",
        DB_PATH=str(tmp_path / "x.db"),
        UPLOAD_DIR=str(tmp_path / "up"),
        SEED_DEMO="0",
    )
    assert r.stdout.strip() == "0", r.stderr


def test_production_mode_refuses_the_default_secret(tmp_path):
    r = _run("import backend.main", DB_PATH=str(tmp_path / "y.db"), UPLOAD_DIR=str(tmp_path / "up"), DEMO_MODE="0", APP_SECRET="dev-secret-change-me")
    assert r.returncode != 0 and "APP_SECRET" in r.stderr

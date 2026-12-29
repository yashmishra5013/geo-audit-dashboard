import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run(code, tmp, name):
    env = {**os.environ, "DATABASE_URL": "", "DB_PATH": str(tmp / f"{name}.db"), "UPLOAD_DIR": str(tmp / name), "PYTHONPATH": ROOT}
    return subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True)


def test_backup_and_restore_keep_data_and_ledger(tmp_path):
    made = _run(f"import backend.main, backup; print(backup.make_backup({str(tmp_path / 'out')!r}))", tmp_path, "a")
    assert made.returncode == 0, made.stderr
    zip_path = made.stdout.strip()
    check = f"import restore; restore.restore({zip_path!r}); from backend.ledger import verify_ledger; from backend.db import q; "
    check += "assert verify_ledger()['ok']; print(q('SELECT COUNT(*) n FROM projects', one=True)['n'])"
    done = _run(check, tmp_path, "b")
    assert done.returncode == 0 and done.stdout.strip() == "12", done.stderr
    assert (tmp_path / "b" / "photos" / "seed_1_0.jpg").is_file()
    again = _run(f"import restore; restore.restore({zip_path!r})", tmp_path, "b")
    assert again.returncode != 0 and "not empty" in again.stderr

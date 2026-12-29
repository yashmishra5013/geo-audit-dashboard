"""Zip the database (as portable JSON) plus all uploads into backups/. Works with SQLite and PostgreSQL.

python backup.py                 # make a backup
python restore.py backups/x.zip  # load it into an EMPTY database (also moves SQLite data to PostgreSQL)
"""

import json
import pathlib
import time
import zipfile

from backend.config import UPLOADS
from backend.db import PG, TABLES, db, lock, q


def make_backup(folder="backups"):
    out = pathlib.Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    name = out / f"backup-{time.strftime('%Y%m%d-%H%M%S')}.zip"
    with lock:  # one read transaction, so the tables agree with each other
        db.execute("BEGIN ISOLATION LEVEL REPEATABLE READ" if PG else "BEGIN")
        try:
            data = {t: [dict(r) for r in q(f"SELECT * FROM {t}")] if PG else [dict(r) for r in db.execute(f"SELECT * FROM {t}")] for t in TABLES}
        finally:
            db.execute("COMMIT")
    with zipfile.ZipFile(name, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("data.json", json.dumps(data))
        for f in UPLOADS.rglob("*"):
            if f.is_file():
                z.write(f, pathlib.Path("uploads") / f.relative_to(UPLOADS))
    return name


if __name__ == "__main__":
    print(make_backup())

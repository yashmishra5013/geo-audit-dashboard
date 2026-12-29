"""Load a backup made by backup.py into an empty database (SQLite or PostgreSQL)."""

import json
import pathlib
import sys
import zipfile

from backend.config import UPLOADS
from backend.db import PG, TABLES, q


def restore(path):
    if any(q(f"SELECT 1 FROM {t} LIMIT 1", one=True) for t in TABLES):
        raise SystemExit("The database is not empty. Restore only into a new, empty database.")
    with zipfile.ZipFile(path) as z:
        data = json.loads(z.read("data.json"))
        for table in TABLES:
            known = set(q_columns(table))
            for row in data.get(table, []):
                cols = [c for c in row if c in known]  # column names come from our schema, never from the file
                q(f"INSERT INTO {table}({','.join(cols)}) VALUES({','.join('?' * len(cols))})", [row[c] for c in cols])
            if PG and table != "staff":  # ids were copied, so move the sequences past them
                q(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), COALESCE(MAX(id), 1)) FROM {table}")
        root = UPLOADS.resolve()
        for item in z.namelist():
            if item.startswith("uploads/") and not item.endswith("/"):
                target = (root / item[len("uploads/") :]).resolve()
                if root in target.parents:  # never write outside the upload folder
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(z.read(item))
    return {t: len(data.get(t, [])) for t in TABLES}


def q_columns(table):
    if PG:
        return [r["column_name"] for r in q("SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name=?", (table,))]
    return [r["name"] for r in q(f"PRAGMA table_info({table})")]


if __name__ == "__main__":
    if len(sys.argv) != 2 or not pathlib.Path(sys.argv[1]).is_file():
        raise SystemExit("usage: python restore.py backups/backup-....zip")
    print(restore(sys.argv[1]))

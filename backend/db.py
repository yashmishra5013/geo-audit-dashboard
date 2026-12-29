"""Database connection, schema and tiny query helpers.

SQLite by default. Set DATABASE_URL=postgresql://user:password@host:5432/dbname to use PostgreSQL.
Queries are written once with `?` placeholders. Run one app process: the ledger chain is locked in memory.
"""

import pathlib
import sqlite3
import threading

from .config import DATABASE_URL, DB_PATH, UPLOADS

PG = DATABASE_URL.startswith(("postgres://", "postgresql://"))
if PG:
    import psycopg
    from psycopg.rows import dict_row

    IntegrityError = psycopg.IntegrityError
else:
    IntegrityError = sqlite3.IntegrityError

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, village TEXT, scheme TEXT,
  category TEXT, lat REAL, lon REAL, sanctioned REAL, released REAL, spent REAL, progress INTEGER, deadline TEXT, contractor TEXT);
CREATE TABLE IF NOT EXISTS photos(id INTEGER PRIMARY KEY AUTOINCREMENT, project_id INTEGER, file TEXT, lat REAL, lon REAL,
  dist_m REAL, geo_ok INTEGER, source TEXT, sha TEXT, progress INTEGER, ts REAL, uploader TEXT);
CREATE TABLE IF NOT EXISTS complaints(id INTEGER PRIMARY KEY AUTOINCREMENT, project_id INTEGER, text TEXT, phone TEXT,
  status TEXT DEFAULT 'open', ts REAL);
CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, kind TEXT, project_id INTEGER,
  payload TEXT, prev TEXT, hash TEXT);
CREATE TABLE IF NOT EXISTS audits(id INTEGER PRIMARY KEY AUTOINCREMENT, project_id INTEGER, verdict TEXT, progress INTEGER,
  note TEXT, phone TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS panchayats(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, block TEXT, district TEXT, state TEXT,
  notify_email TEXT);
CREATE TABLE IF NOT EXISTS milestones(id INTEGER PRIMARY KEY AUTOINCREMENT, project_id INTEGER, seq INTEGER, name TEXT,
  share_pct REAL, target_progress INTEGER, due_date TEXT, verified INTEGER DEFAULT 0, verified_ts REAL, verified_by TEXT);
CREATE TABLE IF NOT EXISTS bills(id INTEGER PRIMARY KEY AUTOINCREMENT, project_id INTEGER, milestone_id INTEGER, vendor TEXT,
  bill_no TEXT, amount REAL, bill_date TEXT, file TEXT, sha TEXT, note TEXT, status TEXT, flags TEXT, uploader TEXT, ts REAL,
  reviewed_by TEXT, review_note TEXT);
CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, kind TEXT, severity TEXT, project_id INTEGER,
  panchayat_id INTEGER, data TEXT, delivery TEXT, dedupe TEXT);
CREATE TABLE IF NOT EXISTS staff(phone TEXT PRIMARY KEY, name TEXT, role TEXT, panchayat_id INTEGER, active INTEGER, ts REAL);
CREATE TABLE IF NOT EXISTS admin_log(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, actor TEXT, role TEXT, panchayat_id INTEGER,
  method TEXT, path TEXT, status INTEGER);
CREATE INDEX IF NOT EXISTS ix_bills_project ON bills(project_id);
CREATE INDEX IF NOT EXISTS ix_milestones_project ON milestones(project_id);
CREATE INDEX IF NOT EXISTS ix_notifications_dedupe ON notifications(dedupe);
"""
UPGRADES = (  # columns added after version 1.0: older databases are upgraded in place
    ("photos", "kind", "TEXT DEFAULT 'field'"),
    ("photos", "taken_ts", "REAL"),
    ("photos", "phash", "TEXT"),
    ("photos", "dup_of", "INTEGER"),
    ("photos", "chg_pct", "REAL"),
    ("photos", "chg_base", "INTEGER"),
    ("complaints", "reply", "TEXT"),
    ("complaints", "updated_ts", "REAL"),
    ("projects", "panchayat_id", "INTEGER"),
    ("projects", "start_date", "TEXT"),
    ("staff", "secret", "TEXT"),
)
TABLES = ("panchayats", "projects", "photos", "complaints", "ledger", "audits", "milestones", "bills", "notifications", "staff", "admin_log")

lock = threading.RLock()
(UPLOADS / "photos").mkdir(parents=True, exist_ok=True)
(UPLOADS / "bills").mkdir(parents=True, exist_ok=True)


def _pg_type(ddl):
    # PostgreSQL REAL is only 4 bytes: timestamps and coordinates need DOUBLE PRECISION
    return ddl.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "BIGSERIAL PRIMARY KEY").replace(" REAL", " DOUBLE PRECISION").replace("REAL", "DOUBLE PRECISION")


def _open():
    if PG:
        return psycopg.connect(DATABASE_URL, autocommit=True, row_factory=dict_row)
    pathlib.Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con


def _setup(con):
    if PG:
        for stmt in _pg_type(SCHEMA).split(";"):
            if stmt.strip():
                con.execute(stmt)
        for t, c, d in UPGRADES:
            con.execute(f"ALTER TABLE {t} ADD COLUMN IF NOT EXISTS {c} {_pg_type(d)}")
        return
    con.executescript(SCHEMA)
    for t, c, d in UPGRADES:  # older databases are upgraded in place
        if c not in {r[1] for r in con.execute(f"PRAGMA table_info({t})")}:
            con.execute(f"ALTER TABLE {t} ADD COLUMN {c} {d}")
    con.commit()


db = _open()
_setup(db)


def _execute(sql, args):
    """Run one statement. A dropped PostgreSQL connection is reopened for the next request."""
    global db
    if not PG:
        return db.execute(sql, args)
    if db.closed:
        db = _open()
    return db.execute(sql.replace("%", "%%").replace("?", "%s"), args)


def q(sql, args=(), one=False):
    with lock:
        cur = _execute(sql, args)
        rows = cur.fetchall() if cur.description else []
        if not PG:
            db.commit()
    return (rows[0] if rows else None) if one else rows


def ins(sql, args=()):
    """INSERT into a table with an `id` column and return the new id."""
    with lock:
        if PG:
            return _execute(sql + " RETURNING id", args).fetchone()["id"]
        cur = db.execute(sql, args)
        db.commit()
        return cur.lastrowid

"""Tamper-evident ledger: every event stores the SHA-256 of the previous one."""

import hashlib
import json
import time

from .db import ins, lock, q


# ---------------------------------------------------------------- tamper-evident ledger
def _digest(prev, ts, kind, pid, body):
    return hashlib.sha256(f"{prev}|{ts}|{kind}|{pid}|{body}".encode()).hexdigest()


def log(kind, pid, payload, ts=None):
    with lock:
        last = q("SELECT hash FROM ledger ORDER BY id DESC LIMIT 1", one=True)
        prev = last["hash"] if last else "0" * 64
        ts = round(ts if ts is not None else time.time(), 3)
        body = json.dumps(payload, sort_keys=True)
        ins("INSERT INTO ledger(ts,kind,project_id,payload,prev,hash) VALUES(?,?,?,?,?,?)", (ts, kind, pid, body, prev, _digest(prev, ts, kind, pid, body)))


def verify_ledger():
    prev, broken, n = "0" * 64, [], 0
    for r in q("SELECT * FROM ledger ORDER BY id"):
        n += 1
        if r["prev"] != prev or r["hash"] != _digest(r["prev"], r["ts"], r["kind"], r["project_id"], r["payload"]):
            broken.append(r["id"])
        prev = r["hash"]
    return {"ok": not broken, "checked": n, "broken": broken, "head": prev}

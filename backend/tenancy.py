"""Several panchayats in one installation, and a district view over all of them.

Every project belongs to one panchayat. List endpoints take an optional `?panchayat=<id>`; without it they show the whole district.
"""

from fastapi import HTTPException

from .db import ins, lock, q


def default_id():
    """The first panchayat; created on demand so a project always has somewhere to live."""
    with lock:
        r = q("SELECT id FROM panchayats ORDER BY id LIMIT 1", one=True)
        return r["id"] if r else ins("INSERT INTO panchayats(name,block,district,state) VALUES('Default Panchayat','','','')")


def find_or_create(name, block="", district="", state=""):
    name = (name or "").strip()
    if not name:
        return default_id()
    with lock:
        r = q("SELECT id FROM panchayats WHERE lower(name)=lower(?)", (name,), one=True)
        return r["id"] if r else ins("INSERT INTO panchayats(name,block,district,state) VALUES(?,?,?,?)", (name[:120], block, district, state))


def migrate():
    """Older databases: give every project without a panchayat to the default one."""
    with lock:
        if q("SELECT 1 FROM projects WHERE panchayat_id IS NULL LIMIT 1", one=True):
            q("UPDATE projects SET panchayat_id=? WHERE panchayat_id IS NULL", (default_id(),))


def check(panchayat):
    """404 for an unknown panchayat id; None means the whole district."""
    if panchayat is not None and not q("SELECT 1 FROM panchayats WHERE id=?", (panchayat,), one=True):
        raise HTTPException(404, "not_found")
    return panchayat


def projects_in(panchayat=None, order="id"):
    check(panchayat)
    if panchayat is None:
        return q(f"SELECT * FROM projects ORDER BY {order}")
    return q(f"SELECT * FROM projects WHERE panchayat_id=? ORDER BY {order}", (panchayat,))


def name_of(panchayat):
    r = q("SELECT name FROM panchayats WHERE id=?", (panchayat,), one=True) if panchayat is not None else None
    return r["name"] if r else "All panchayats"

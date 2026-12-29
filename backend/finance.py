"""Bills and milestones: matching paid bills against recorded spending, and releasing money only against verified stages of work."""

import difflib
import re
from datetime import date

from .config import ADVANCE_PCT
from .db import q

TEMPLATE = (  # name, share of the sanction, progress needed, share of the time window
    ("Foundation / site work", 25, 25, 0.30),
    ("Main structure", 35, 60, 0.60),
    ("Finishing", 30, 90, 0.85),
    ("Handover and final bill", 10, 100, 1.00),
)
BILL_WHY = {
    "duplicate_number": "same bill number already used by this vendor",
    "future_date": "bill is dated in the future",
    "before_start": "bill is dated before the project started",
    "vendor_mismatch": "vendor is not the project's contractor",
    "over_milestone": "amount is above the stage it is billed against",
    "over_sanction": "bills now exceed the sanctioned amount",
}
GENERIC = {
    "co",
    "company",
    "pvt",
    "ltd",
    "private",
    "limited",
    "and",
    "the",
    "ms",
    "construction",
    "constructions",
    "infra",
    "builders",
    "works",
    "projects",
    "enterprises",
    "traders",
    "civil",
}


def _tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in GENERIC and len(w) > 1}


def vendor_matches(vendor, contractor):
    """Loose match: the bill's vendor and the project's contractor share a distinctive word, or are spelled almost the same."""
    if not contractor:
        return True
    a, b = _tokens(vendor), _tokens(contractor)
    if a & b:
        return True
    return difflib.SequenceMatcher(None, " ".join(sorted(a)), " ".join(sorted(b))).ratio() >= 0.7


def norm_vendor(v):
    return " ".join(re.findall(r"[a-z0-9]+", (v or "").lower()))


def proof_progress(pid):
    """Highest progress backed by a photo taken at the site that is not a re-used picture."""
    r = q("SELECT MAX(progress) m FROM photos WHERE project_id=? AND geo_ok=1 AND dup_of IS NULL", (pid,), one=True)["m"]
    return r or 0


def milestones_of(pid):
    return q("SELECT * FROM milestones WHERE project_id=? ORDER BY seq, id", (pid,))


def release_state(p, ms=None):
    """How much may be released now: advance + verified stages + the stage being worked on."""
    ms = milestones_of(p["id"]) if ms is None else ms
    if not ms:
        return None
    done = sum(m["share_pct"] for m in ms if m["verified"])
    nxt = next((m["share_pct"] for m in ms if not m["verified"]), 0)
    pct = min(100.0, ADVANCE_PCT + done + nxt)
    allowed = p["sanctioned"] * pct / 100
    return {
        "allowed": round(allowed),
        "allowed_pct": round(pct, 1),
        "verified_pct": round(done, 1),
        "released": p["released"],
        "headroom": round(allowed - p["released"]),
        "proof_progress": proof_progress(p["id"]),
        "advance_pct": ADVANCE_PCT,
    }


def bills_of(pid):
    return q("SELECT * FROM bills WHERE project_id=? ORDER BY ts DESC", (pid,))


def bill_summary(p, bills=None):
    bills = bills_of(p["id"]) if bills is None else bills
    live = [b for b in bills if b["status"] != "rejected"]
    billed = sum(b["amount"] for b in live)
    return {
        "billed": billed,
        "spent": p["spent"],
        "gap": p["spent"] - billed,
        "billed_pct_of_spent": round(billed / p["spent"] * 100) if p["spent"] else None,
        "count": len(live),
        "flagged": sum(b["status"] == "flagged" for b in live),
    }


def check_bill(p, vendor, bill_no, amount, bill_date, milestone=None):
    """Return the list of problems found in a new bill. An empty list means it matches the project."""
    flags = []
    if any(norm_vendor(r["vendor"]) == norm_vendor(vendor) for r in q("SELECT vendor FROM bills WHERE status!='rejected' AND bill_no=?", (bill_no,))):
        flags.append("duplicate_number")
    d = date.fromisoformat(bill_date)
    if d > date.today():
        flags.append("future_date")
    elif p["start_date"] and d < date.fromisoformat(p["start_date"]):  # only an explicit start date counts; the day a project was entered is not its start
        flags.append("before_start")
    if not vendor_matches(vendor, p["contractor"]):
        flags.append("vendor_mismatch")
    if milestone and amount > p["sanctioned"] * milestone["share_pct"] / 100 * 1.05:
        flags.append("over_milestone")
    already = sum(b["amount"] for b in bills_of(p["id"]) if b["status"] != "rejected")
    if already + amount > p["sanctioned"]:
        flags.append("over_sanction")
    return flags

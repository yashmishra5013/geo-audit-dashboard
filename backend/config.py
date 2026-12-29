"""Central configuration. Everything is read once from environment variables (see .env.example)."""

import os
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
VERSION = "1.7"
DB_PATH = os.environ.get("DB_PATH", str(BASE / "data" / "audit.db"))
DATABASE_URL = os.environ.get("DATABASE_URL", "")  # postgresql://... ; empty = SQLite at DB_PATH
UPLOADS = pathlib.Path(os.environ.get("UPLOAD_DIR", str(BASE / "uploads")))
DEFAULT_SECRET = "dev-secret-change-me"
SECRET = os.environ.get("APP_SECRET", DEFAULT_SECRET).encode()
DEMO = os.environ.get("DEMO_MODE", "1") == "1"  # demo mode: fixed OTP 123456 and sample accounts
SEED_DEMO = os.environ.get("SEED_DEMO", "1") == "1"  # load the 12 sample projects into an empty database
AUTH_LIMIT = int(os.environ.get("RATE_LIMIT_AUTH", "15"))  # auth requests per IP per minute
BASE_URL = os.environ.get("BASE_URL", "").rstrip("/")  # public address, used inside QR codes (empty: use the request)
STAFF_CODE = os.environ.get("STAFF_CODE", "")  # secret login code for staff, used instead of an OTP
if STAFF_CODE and len(STAFF_CODE) < 8:
    raise RuntimeError("STAFF_CODE must be at least 8 characters.")
GEOFENCE_M = 200
DUP_HAMMING = 4  # photos whose perceptual hashes differ in at most this many bits are treated as the same picture
CHANGE_MIN_PCT = 4.0  # below this much visible change ...
CHANGE_MIN_JUMP = 20  # ... while progress jumped by this many points is suspicious  # a photo must be within this many metres of the site
DAY = 86400
# ---- bills and milestones
ADVANCE_PCT = float(os.environ.get("ADVANCE_PCT", "15"))  # share of the sanction that may be released before any milestone is verified (mobilisation advance)
BILL_MATCH_PCT = float(os.environ.get("BILL_MATCH_PCT", "80"))  # bills must cover at least this share of recorded spending
BILL_MAX_MB = 8
# ---- notifications (every channel is optional; the in-app feed is always on)
NOTIFY_MIN_SEVERITY = os.environ.get("NOTIFY_MIN_SEVERITY", "warn")  # lowest severity sent outside the app: info, warn or critical
NOTIFY_WEBHOOK_URL = os.environ.get("NOTIFY_WEBHOOK_URL", "")  # Slack, Teams, n8n, Zapier ... receives {"text": ..., "event": {...}}
NOTIFY_EMAIL_TO = [x.strip() for x in os.environ.get("NOTIFY_EMAIL_TO", "").split(",") if x.strip()]  # default recipients (a panchayat can have its own)
SMTP_HOST = os.environ.get("SMTP_HOST", "")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
SMTP_FROM = os.environ.get("SMTP_FROM", "") or SMTP_USER
SMS_WEBHOOK_URL = os.environ.get("SMS_WEBHOOK_URL", "")  # any SMS gateway or WhatsApp bridge that accepts a JSON POST {"to": ..., "text": ...}
NOTIFY_SCAN_MINUTES = int(os.environ.get("NOTIFY_SCAN_MINUTES", "60"))  # background check for deadlines and stale projects; 0 turns it off
ROLES = {p: "admin" for p in os.environ.get("ADMIN_PHONES", "").split(",") if p}
ROLES.update({p: "engineer" for p in os.environ.get("ENGINEER_PHONES", "").split(",") if p})
if DEMO:
    ROLES.update({"9000000001": "admin", "9000000002": "engineer"})

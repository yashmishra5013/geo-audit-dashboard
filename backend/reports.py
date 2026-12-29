"""PDF audit reports and QR codes. Reports are English only (the built-in PDF fonts have no Devanagari)."""

import io
from datetime import datetime
from xml.sax.saxutils import escape

import segno
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .config import VERSION
from .db import q
from .finance import bill_summary, bills_of, milestones_of, release_state
from .ledger import verify_ledger
from .risk import view
from .schedule import assess_schedule
from .tenancy import name_of, projects_in

INK, ACCENT, MUTED, LINE = colors.HexColor("#0d1a33"), colors.HexColor("#f08a00"), colors.HexColor("#52617c"), colors.HexColor("#dde3f0")
STATUS = {
    "green": ("ON TRACK", colors.HexColor("#0f8a5f")),
    "yellow": ("NEEDS REVIEW", colors.HexColor("#a8690a")),
    "red": ("HIGH RISK", colors.HexColor("#c42b1f")),
}
FLAG_TEXT = {
    "over_release": "Released {released} is more than sanctioned {sanctioned}",
    "over_spend": "Spent {spent} is more than released {released}",
    "spend_gap": "{spent_pct}% of the budget is spent but work is only {progress}% done",
    "stale_photo": "Last geo-tagged photo is {days} days old",
    "geo_mismatch": "{count} photo(s) were taken away from the site (up to {max_m} m)",
    "old_photo": "{count} photo(s) were taken up to {days} days before they were uploaded",
    "overdue": "Deadline passed {days} days ago",
    "complaints": "{n} open citizen complaints",
    "reused_photo": "{count} photo(s) look like pictures already uploaded earlier",
    "no_visible_change": "Progress rose by {jump} points but the site photos show only {pct}% visible change",
    "citizen_mismatch": "{n} citizens see about {avg}% done, but {reported}% is reported",
    "unbilled_spend": "Rs {spent} is recorded as spent but bills cover only Rs {billed}",
    "bills_over_sanction": "Bills of Rs {billed} are more than the sanctioned Rs {sanctioned}",
    "bill_flagged": "{count} bill(s) need review",
    "release_ahead": "Released Rs {released} is more than the Rs {allowed} that verified work allows",
    "milestone_late": "{count} stage(s) are past their due date, first: {name}",
    "projected_delay": "At the current speed the work finishes about {days} days after the deadline",
}
STAGE = {"verified": "Verified", "ready": "Proof ready", "waiting": "Waiting"}
VERDICT = {"complete": "Work complete", "partial": "Partly done", "not_started": "Not started", "not_found": "Nothing at this location"}


def inr(n):
    n = float(n or 0)
    return f"Rs {n / 1e7:.2f} Cr" if n >= 1e7 else f"Rs {n / 1e5:.2f} L" if n >= 1e5 else f"Rs {n:,.0f}"


def flag_text(f):
    if f["code"] == "stale_photo" and f["v"].get("days") is None:
        return "No geo-tagged photo uploaded yet"
    v = {k: inr(x) if k in ("released", "sanctioned", "spent", "billed", "allowed") else x for k, x in f["v"].items()}
    return FLAG_TEXT[f["code"]].format(**v)


def clean(text):
    """Escape for the PDF engine and replace characters the built-in font cannot draw."""
    return escape(str(text or "")).encode("latin-1", "replace").decode("latin-1")


def when(ts):
    return datetime.fromtimestamp(ts).strftime("%d %b %Y") if ts else "-"


def qr_png(url):
    buf = io.BytesIO()
    segno.make(url, error="m").save(buf, kind="png", scale=6, border=2)
    return buf.getvalue()


def qr_svg(url):
    buf = io.BytesIO()
    segno.make(url, error="m").save(buf, kind="svg", scale=8, border=2)
    return buf.getvalue().decode()


_ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=_ss["Title"], alignment=0, fontSize=20, leading=24, textColor=INK, spaceAfter=2)
H2 = ParagraphStyle("H2", parent=_ss["Heading2"], fontSize=12.5, textColor=INK, spaceBefore=12, spaceAfter=5)
BODY = ParagraphStyle("B", parent=_ss["BodyText"], fontSize=9.5, leading=13, textColor=INK)
SMALL = ParagraphStyle("S", parent=BODY, fontSize=8.5, textColor=MUTED)


def _grid(rows, widths, head=True):
    t = Table(rows, colWidths=widths, repeatRows=1 if head else 0, hAlign="LEFT")
    style = [
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if head:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3f5fb")), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    t.setStyle(TableStyle(style))
    return t


def _build(story, footer):
    buf = io.BytesIO()

    def page(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(ACCENT)
        canvas.rect(0, A4[1] - 6, A4[0], 6, stroke=0, fill=1)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 10 * mm, f"{footer}  |  Generated {datetime.now():%d %b %Y %H:%M}  |  v{VERSION}")
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title="Audit report",
        author="Panchayat Audit Dashboard",
    ).build(story, onFirstPage=page, onLaterPages=page)
    return buf.getvalue()


def _badge(status, risk):
    label, color = STATUS[status]
    t = Table([[f"{label}  |  risk {risk}/100"]], hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), color),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    return t


def project_pdf(pid, url):
    p = view(q("SELECT * FROM projects WHERE id=?", (pid,), one=True))
    photos = q("SELECT * FROM photos WHERE project_id=? ORDER BY ts DESC LIMIT 12", (pid,))
    audits = q("SELECT * FROM audits WHERE project_id=? ORDER BY ts DESC", (pid,))
    complaints = q("SELECT * FROM complaints WHERE project_id=? ORDER BY ts DESC LIMIT 5", (pid,))
    lv = verify_ledger()
    facts = [
        ["Sanctioned", inr(p["sanctioned"])],
        ["Released", inr(p["released"])],
        ["Spent", inr(p["spent"])],
        ["Physical progress", f"{p['progress']}%"],
        ["Deadline", p["deadline"]],
        ["Contractor", clean(p["contractor"]) or "-"],
        ["Location", f"{p['lat']:.5f}, {p['lon']:.5f}"],
    ]
    top = Table([[_grid(facts, [34 * mm, 62 * mm], head=False), Image(io.BytesIO(qr_png(url)), 34 * mm, 34 * mm)]], colWidths=[100 * mm, 40 * mm])
    top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story = [
        Paragraph("Project Audit Report", H1),
        Paragraph(f"{clean(p['name'])} &middot; {clean(p['village'])} &middot; {clean(p['scheme'])}", BODY),
        Spacer(1, 6),
        _badge(p["status"], p["risk"]),
        Spacer(1, 8),
        top,
        Paragraph("Why this status", H2),
    ]
    story += [Paragraph(f"<b>+{f['pts']}</b>&nbsp;&nbsp;{clean(flag_text(f))}", BODY) for f in p["flags"]] or [Paragraph("No risk flags.", BODY)]
    story.append(Paragraph("Geo-tagged photos", H2))
    if photos:
        rows = [["Date", "Source", "Distance", "Geofence", "Progress"]] + [
            [
                when(x["taken_ts"] or x["ts"]),
                (x["kind"] or "field").title(),
                f"{round(x['dist_m'])} m",
                "Inside" if x["geo_ok"] else "OUTSIDE",
                f"{x['progress']}%",
            ]
            for x in photos
        ]
        story.append(_grid(rows, [32 * mm, 30 * mm, 28 * mm, 30 * mm, 24 * mm]))
    else:
        story.append(Paragraph("No photos yet.", BODY))
    ms, bills = milestones_of(pid), bills_of(pid)
    rs, bs, sch = (
        release_state(q("SELECT * FROM projects WHERE id=?", (pid,), one=True), ms),
        bill_summary(q("SELECT * FROM projects WHERE id=?", (pid,), one=True), bills),
        assess_schedule(q("SELECT * FROM projects WHERE id=?", (pid,), one=True)),
    )
    story.append(Paragraph("Schedule", H2))
    delay = f"projected finish {sch['projected_finish']} ({sch['delay_days']:+d} days vs deadline)" if sch["projected_finish"] else "no projection yet"
    story.append(
        Paragraph(f"Planned progress today {sch['expected_progress']}%, actual {sch['progress']}%. Status: {sch['state'].replace('_', ' ')}; {delay}.", BODY)
    )
    story.append(Paragraph("Milestones and fund release", H2))
    if ms:
        story.append(
            _grid(
                [["Stage", "Share", "Needs", "Due", "State"]]
                + [
                    [clean(m["name"]), f"{m['share_pct']:g}%", f"{m['target_progress']}%", m["due_date"] or "-", "Verified" if m["verified"] else "Open"]
                    for m in ms
                ],
                [60 * mm, 20 * mm, 20 * mm, 28 * mm, 24 * mm],
            )
        )
        story.append(Paragraph(f"Verified work and the advance allow releasing up to {inr(rs['allowed'])}; released so far {inr(rs['released'])}.", BODY))
    else:
        story.append(Paragraph("No milestones defined for this project.", BODY))
    story.append(Paragraph("Bills", H2))
    pct = f" ({bs['billed_pct_of_spent']}% of recorded spending)" if bs["billed_pct_of_spent"] is not None else ""
    story.append(Paragraph(f"{bs['count']} bill(s) worth {inr(bs['billed'])}{pct}; recorded spending {inr(bs['spent'])}; {bs['flagged']} need review.", BODY))
    if bills:
        story.append(
            _grid(
                [["Date", "Vendor", "Bill no.", "Amount", "Status"]]
                + [[b["bill_date"], Paragraph(clean(b["vendor"]), BODY), clean(b["bill_no"]), inr(b["amount"]), b["status"].title()] for b in bills[:10]],
                [24 * mm, 56 * mm, 26 * mm, 28 * mm, 24 * mm],
            )
        )
    story.append(Paragraph("Citizen audits", H2))
    if audits:
        story.append(Paragraph(f"{len(audits)} citizen audit(s) report about {p['audit_avg']}% done, against {p['progress']}% reported.", BODY))
        story.append(
            _grid(
                [["Citizen saw", "Estimate", "Date"]] + [[VERDICT[a["verdict"]], f"{a['progress']}%", when(a["ts"])] for a in audits[:8]],
                [60 * mm, 30 * mm, 30 * mm],
            )
        )
    else:
        story.append(Paragraph("No citizen audits yet.", BODY))
    story.append(Paragraph(f"Open citizen complaints: {p['open_complaints']}", H2))
    story += [Paragraph(f"- {clean(c['text'])[:200]} ({c['status']}, {when(c['ts'])})", BODY) for c in complaints]
    state = "OK" if lv["ok"] else "BROKEN - history was modified"
    story += [
        Spacer(1, 10),
        Paragraph(f"<b>Ledger integrity:</b> {state} ({lv['checked']} entries checked). Head hash: {lv['head'][:24]}...", SMALL),
        Paragraph(f"Live page: {clean(url)}", SMALL),
    ]
    return _build(story, f"Project #{pid}")


def panchayat_pdf(url, panchayat=None):
    ps = sorted((view(p) for p in projects_in(panchayat)), key=lambda p: -p["risk"])
    by = {k: sum(p["status"] == k for p in ps) for k in STATUS}
    lv = verify_ledger()
    kpi = [
        ["Projects", "Sanctioned", "Spent", "Avg. progress", "High risk", "Needs review", "On track"],
        [
            len(ps),
            inr(sum(p["sanctioned"] for p in ps)),
            inr(sum(p["spent"] for p in ps)),
            f"{sum(p['progress'] for p in ps) / max(len(ps), 1):.0f}%",
            by["red"],
            by["yellow"],
            by["green"],
        ],
    ]
    rows = [["Project", "Village", "Sanctioned", "Spent", "Prog.", "Status", "Risk"]] + [
        [Paragraph(clean(p["name"]), BODY), clean(p["village"]), inr(p["sanctioned"]), inr(p["spent"]), f"{p['progress']}%", STATUS[p["status"]][0], p["risk"]]
        for p in ps
    ]
    table = _grid(rows, [52 * mm, 24 * mm, 25 * mm, 25 * mm, 13 * mm, 24 * mm, 11 * mm])
    for i, p in enumerate(ps, start=1):
        table.setStyle(TableStyle([("TEXTCOLOR", (5, i), (5, i), STATUS[p["status"]][1]), ("FONTNAME", (5, i), (5, i), "Helvetica-Bold")]))
    story = [
        Paragraph("Panchayat Audit Report" if panchayat is not None else "District Audit Report", H1),
        Paragraph(f"{clean(name_of(panchayat))}: projects, worst risk first. Generated from {clean(url)}", SMALL),
        Spacer(1, 8),
        _grid(kpi, [20 * mm] * 7),
        Paragraph("Projects", H2),
        table,
        Paragraph("Main risk reasons (high risk projects)", H2),
    ]
    for p in [x for x in ps if x["status"] == "red"] or []:
        story.append(Paragraph(f"<b>{clean(p['name'])}</b> ({clean(p['village'])})", BODY))
        story += [Paragraph(f"&nbsp;&nbsp;+{f['pts']} {clean(flag_text(f))}", BODY) for f in p["flags"]]
    if not by["red"]:
        story.append(Paragraph("No high risk projects.", BODY))
    story += [Spacer(1, 10), Paragraph(f"<b>Ledger integrity:</b> {'OK' if lv['ok'] else 'BROKEN'} ({lv['checked']} entries checked).", SMALL)]
    return _build(story, name_of(panchayat))

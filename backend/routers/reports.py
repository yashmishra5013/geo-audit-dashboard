"""PDF audit reports and QR codes for sites. Public, because the whole point is transparency."""

from fastapi import APIRouter, Request
from fastapi.responses import Response

from ..config import BASE_URL
from ..reports import panchayat_pdf, project_pdf, qr_png, qr_svg
from ..risk import get_project
from ..tenancy import check

router = APIRouter()


def _base(request: Request) -> str:
    return BASE_URL or str(request.base_url).rstrip("/")


def _pdf(data: bytes, name: str) -> Response:
    return Response(data, media_type="application/pdf", headers={"Content-Disposition": f'inline; filename="{name}"'})


@router.get("/api/projects/{pid}/report.pdf")
def project_report(pid: int, request: Request):
    get_project(pid)
    return _pdf(project_pdf(pid, f"{_base(request)}/#project-{pid}"), f"project-{pid}-audit-report.pdf")


@router.get("/api/report.pdf")
def panchayat_report(request: Request, panchayat: int | None = None):
    check(panchayat)
    return _pdf(panchayat_pdf(_base(request), panchayat), "panchayat-audit-report.pdf" if panchayat is not None else "district-audit-report.pdf")


@router.get("/api/projects/{pid}/qr.png")
def project_qr_png(pid: int, request: Request):
    get_project(pid)
    return Response(qr_png(f"{_base(request)}/#project-{pid}"), media_type="image/png")


@router.get("/api/projects/{pid}/qr.svg")
def project_qr_svg(pid: int, request: Request):
    get_project(pid)
    return Response(qr_svg(f"{_base(request)}/#project-{pid}"), media_type="image/svg+xml")

"""Request models (validation lives here, not in the routes)."""

import re
from datetime import date

from pydantic import BaseModel, Field, field_validator


class PhoneIn(BaseModel):
    phone: str

    @field_validator("phone")
    @classmethod
    def ok(cls, v):
        if not re.fullmatch(r"\d{10}", v):
            raise ValueError("phone must be 10 digits")
        return v


class VerifyIn(PhoneIn):
    otp: str


class ProjectIn(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    village: str = Field(min_length=2, max_length=80)
    scheme: str = Field(min_length=2, max_length=80)
    category: str = "Other"
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    sanctioned: float = Field(gt=0)
    deadline: str
    contractor: str = ""
    start_date: str = ""
    panchayat_id: int | None = None

    @field_validator("deadline")
    @classmethod
    def iso(cls, v):
        date.fromisoformat(v)
        return v

    @field_validator("start_date")
    @classmethod
    def iso_or_empty(cls, v):
        if v:
            date.fromisoformat(v)
        return v


class FundsIn(BaseModel):
    released: float = Field(ge=0)
    spent: float = Field(ge=0)


class AuditIn(BaseModel):
    verdict: str
    progress: int = Field(ge=0, le=100)
    note: str = Field("", max_length=500)

    @field_validator("verdict")
    @classmethod
    def known(cls, v):
        if v not in ("complete", "partial", "not_started", "not_found"):
            raise ValueError("bad verdict")
        return v


class ComplaintStatusIn(BaseModel):
    status: str
    reply: str = Field("", max_length=500)

    @field_validator("status")
    @classmethod
    def known(cls, v):
        if v not in ("open", "in_review", "resolved"):
            raise ValueError("bad status")
        return v


class ComplaintIn(BaseModel):
    text: str = Field(min_length=5, max_length=1000)
    phone: str = ""


class MilestoneIn(BaseModel):
    name: str = Field(min_length=3, max_length=80)
    share_pct: float = Field(gt=0, le=100)  # share of the sanctioned amount that this stage unlocks
    target_progress: int = Field(ge=1, le=100)  # physical progress that proves the stage is reached
    due_date: str = ""

    @field_validator("due_date")
    @classmethod
    def iso_or_empty(cls, v):
        if v:
            date.fromisoformat(v)
        return v


class BillReviewIn(BaseModel):
    status: str
    note: str = Field("", max_length=300)

    @field_validator("status")
    @classmethod
    def known(cls, v):
        if v not in ("verified", "rejected", "matched"):
            raise ValueError("bad status")
        return v


class PanchayatIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    block: str = Field("", max_length=80)
    district: str = Field("", max_length=80)
    state: str = Field("", max_length=80)
    notify_email: str = Field("", max_length=300)  # comma separated; alerts for this panchayat go here instead of the default recipients

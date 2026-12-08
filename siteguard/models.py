from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class Finding(BaseModel):
    id: str
    category: str
    title: str
    description: str
    severity: Literal["critical", "high", "medium", "low", "info"]
    status: Literal["pass", "fail", "warning", "needs_review", "not_tested"]
    confidence: Literal["high", "medium", "low"] = "medium"
    url: str | None = None
    evidence: list[str] = Field(default_factory=list)
    remediation: str
    references: list[str] = Field(default_factory=list)
    legal_notice: str | None = None


class PageResult(BaseModel):
    url: str
    status_code: int | None = None
    content_type: str | None = None
    title: str | None = None
    links_found: int = 0


class ScanRequest(BaseModel):
    url: HttpUrl
    countries: list[str] = Field(default_factory=lambda: ["IT", "EU"])
    business_type: Literal["personal", "business", "ecommerce", "platform", "nonprofit"] = "business"
    max_pages: int = Field(default=8, ge=1, le=20)


class ScanReport(BaseModel):
    scan_id: str
    target: str
    started_at: datetime
    completed_at: datetime
    countries: list[str]
    business_type: str
    scan_status: Literal["completed", "partial", "blocked", "failed"] = "completed"
    blocked_reason: str | None = None
    pages_scanned: list[PageResult]
    findings: list[Finding]
    summary: dict[str, int]
    disclaimer: str = (
        "Automated screening only; not legal advice, certification, penetration test or guarantee."
    )

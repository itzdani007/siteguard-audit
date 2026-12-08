from datetime import UTC, datetime
from uuid import uuid4

from .checks.content import inspect_content
from .checks.legal import inspect_legal_signals
from .checks.technical import inspect_page
from .crawler import crawl
from .models import Finding, ScanReport, ScanRequest
from .scoring import summarize


def _scanner_finding(
    *,
    finding_id: str,
    title: str,
    description: str,
    status: str,
    url: str,
    evidence: str,
) -> Finding:
    return Finding(
        id=finding_id,
        category="scanner",
        title=title,
        description=description,
        severity="medium" if status == "needs_review" else "info",
        status=status,
        confidence="high",
        url=url,
        evidence=[evidence],
        remediation=(
            "Provide an authorized, publicly reachable URL for the intended website, "
            "or configure an approved authenticated scanning workflow."
        ),
    )


async def run_scan(request: ScanRequest):
    started = datetime.now(UTC)
    target = str(request.url)
    crawl_result = await crawl(target, request.max_pages)
    findings = []
    results = []
    legal_documents = []

    for page, html, headers, links in crawl_result.pages:
        results.append(page)
        legal_documents.append((page.url, html))
        findings.extend(inspect_page(page.url, headers, html))
        cookies = headers.get("set-cookie", [])
        if isinstance(cookies, str):
            cookies = [cookies]
        findings.extend(inspect_content(page.url, html, cookies))

    if legal_documents:
        findings.extend(
            inspect_legal_signals(
                target,
                legal_documents,
                request.business_type,
                request.countries,
            )
        )

    scan_status = "completed"
    blocked_reason = crawl_result.blocked_reason

    if blocked_reason:
        scan_status = "partial" if results else "blocked"
        findings.append(
            _scanner_finding(
                finding_id="SCAN-BLOCKED-001",
                title="Scan blocked before the target could be fully inspected",
                description=blocked_reason,
                status="needs_review",
                url=target,
                evidence=blocked_reason,
            )
        )
    elif not results:
        scan_status = "failed"
        findings.append(
            _scanner_finding(
                finding_id="SCAN-FETCH-001",
                title="No pages inspected",
                description=(
                    "The scanner could not retrieve an HTML page from the target. "
                    "The result must not be interpreted as a clean scan."
                ),
                status="not_tested",
                url=target,
                evidence="No successful HTML page fetch.",
            )
        )

    return ScanReport(
        scan_id=str(uuid4()),
        target=target,
        started_at=started,
        completed_at=datetime.now(UTC),
        countries=request.countries,
        business_type=request.business_type,
        scan_status=scan_status,
        blocked_reason=blocked_reason,
        pages_scanned=results,
        findings=findings,
        summary=summarize(findings),
    )

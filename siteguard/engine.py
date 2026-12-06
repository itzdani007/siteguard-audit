from datetime import datetime, timezone
from uuid import uuid4
from .crawler import crawl
from .checks.technical import inspect_page
from .checks.content import inspect_content
from .models import ScanReport, ScanRequest, Finding
from .scoring import summarize

async def run_scan(request: ScanRequest):
    started=datetime.now(timezone.utc); target=str(request.url); pages=await crawl(target,request.max_pages); findings=[]; results=[]
    for page,html,headers,links in pages:
        results.append(page); findings.extend(inspect_page(page.url,headers,html))
        cookie=headers.get("set-cookie"); cookies=[cookie] if isinstance(cookie,str) else (cookie or [])
        findings.extend(inspect_content(page.url,html,cookies))
    if not pages: findings.append(Finding(id="SCAN-FETCH-001",category="scanner",title="No pages inspected",description="No HTML page could be retrieved.",severity="medium",status="needs_review",confidence="high",url=target,evidence=["No successful page fetch."],remediation="Check reachability and whether automated requests are permitted."))
    return ScanReport(scan_id=str(uuid4()),target=target,started_at=started,completed_at=datetime.now(timezone.utc),countries=request.countries,business_type=request.business_type,pages_scanned=results,findings=findings,summary=summarize(findings))

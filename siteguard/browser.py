from dataclasses import dataclass, field
from urllib.parse import urlsplit

from .models import Finding


@dataclass
class BrowserNetworkObserver:
    """Collect privacy-minimizing network metadata during a browser session."""

    target_host: str
    external_hosts: set[str] = field(default_factory=set)
    request_count: int = 0

    def on_request(self, request) -> None:
        self.request_count += 1
        host = (urlsplit(request.url).hostname or "").lower()
        if host and host != self.target_host:
            self.external_hosts.add(host)


@dataclass
class BrowserEvidence:
    url: str
    title: str
    html_bytes: int
    cookie_metadata: list[dict]
    local_storage_keys: list[str]
    session_storage_keys: list[str]
    external_request_hosts: list[str]
    request_count: int


def attach_network_observer(page, target_url: str) -> BrowserNetworkObserver:
    """Attach before navigation; records hostnames only, never URLs or payloads."""
    host = (urlsplit(target_url).hostname or "").lower()
    observer = BrowserNetworkObserver(target_host=host)
    page.on("request", observer.on_request)
    return observer


async def collect_browser_evidence(page, context, observer: BrowserNetworkObserver) -> BrowserEvidence:
    """Collect rendered-page metadata. Does not navigate, click, or submit forms."""
    html = await page.content()
    cookies = await context.cookies()
    storage = await page.evaluate(
        """() => ({
            local: Object.keys(window.localStorage),
            session: Object.keys(window.sessionStorage)
        })"""
    )

    cookie_metadata = [
        {
            "name": cookie.get("name", ""),
            "domain": cookie.get("domain", ""),
            "path": cookie.get("path", "/"),
            "secure": bool(cookie.get("secure")),
            "http_only": bool(cookie.get("httpOnly")),
            "same_site": cookie.get("sameSite"),
            "expires": cookie.get("expires"),
        }
        for cookie in cookies
    ]

    return BrowserEvidence(
        url=page.url,
        title=await page.title(),
        html_bytes=len(html.encode("utf-8")),
        cookie_metadata=cookie_metadata,
        local_storage_keys=sorted(storage.get("local", [])),
        session_storage_keys=sorted(storage.get("session", [])),
        external_request_hosts=sorted(observer.external_hosts),
        request_count=observer.request_count,
    )


def browser_evidence_to_findings(evidence: BrowserEvidence) -> list[Finding]:
    """Translate observations into review signals, never legal conclusions."""
    findings = []

    if evidence.cookie_metadata:
        findings.append(
            Finding(
                id="BROWSER-COOKIE-OBS-001",
                category="privacy",
                title="Cookies observed in browser context",
                description=(
                    f"{len(evidence.cookie_metadata)} cookie(s) were present when evidence was collected. "
                    "Purpose, consent requirements and legal basis were not determined."
                ),
                severity="info",
                status="needs_review",
                confidence="high",
                url=evidence.url,
                evidence=[
                    "cookie_names=" + ", ".join(
                        cookie["name"] for cookie in evidence.cookie_metadata[:20]
                    )
                ],
                remediation=(
                    "Classify each cookie by purpose, provider, duration and consent requirements; "
                    "verify behavior in a controlled consent test."
                ),
                legal_notice="Cookie presence alone does not establish a legal violation or compliance.",
            )
        )

    if evidence.external_request_hosts:
        findings.append(
            Finding(
                id="BROWSER-THIRD-PARTY-REQ-001",
                category="privacy",
                title="Requests to external domains observed",
                description=(
                    f"Requests were observed to {len(evidence.external_request_hosts)} external domain(s). "
                    "The scanner did not determine whether they are trackers or whether data was transmitted."
                ),
                severity="info",
                status="needs_review",
                confidence="high",
                url=evidence.url,
                evidence=["external_hosts=" + ", ".join(evidence.external_request_hosts[:30])],
                remediation=(
                    "Identify each provider, resource purpose and data flow; review consent and "
                    "disclosure requirements where applicable."
                ),
                legal_notice="An external request alone does not establish tracking or non-compliance.",
            )
        )

    if evidence.local_storage_keys or evidence.session_storage_keys:
        findings.append(
            Finding(
                id="BROWSER-STORAGE-OBS-001",
                category="privacy",
                title="Browser storage keys observed",
                description=(
                    "The page used localStorage and/or sessionStorage. Values were deliberately not collected."
                ),
                severity="info",
                status="needs_review",
                confidence="high",
                url=evidence.url,
                evidence=[
                    f"local_storage_keys={len(evidence.local_storage_keys)}",
                    f"session_storage_keys={len(evidence.session_storage_keys)}",
                ],
                remediation="Identify stored data, purpose, retention and whether prior consent is required.",
                legal_notice="Storage key presence alone does not establish a legal violation.",
            )
        )

    return findings

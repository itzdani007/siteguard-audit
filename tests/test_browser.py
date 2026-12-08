import pytest

from siteguard.browser import (
    attach_network_observer,
    browser_evidence_to_findings,
    collect_browser_evidence,
)


class FakeRequest:
    def __init__(self, url):
        self.url = url


class FakePage:
    url = "https://example.test/"

    def __init__(self):
        self.handlers = {}

    def on(self, event, callback):
        self.handlers[event] = callback

    async def content(self):
        return "<html><body>Rendered</body></html>"

    async def title(self):
        return "Example"

    async def evaluate(self, _script):
        return {"local": ["consent-state"], "session": ["session-id"]}


class FakeContext:
    async def cookies(self):
        return [
            {
                "name": "session",
                "domain": "example.test",
                "path": "/",
                "secure": True,
                "httpOnly": True,
                "sameSite": "Lax",
                "expires": -1,
            }
        ]


@pytest.mark.asyncio
async def test_collects_metadata_without_storage_values():
    page = FakePage()
    observer = attach_network_observer(page, page.url)
    page.handlers["request"](FakeRequest("https://cdn.example.net/script.js"))
    page.handlers["request"](FakeRequest("https://example.test/app.js"))

    evidence = asyncio.run(collect_browser_evidence(page, FakeContext(), observer))

    assert evidence.title == "Example"
    assert evidence.external_request_hosts == ["cdn.example.net"]
    assert evidence.request_count == 2
    assert evidence.local_storage_keys == ["consent-state"]
    assert evidence.session_storage_keys == ["session-id"]
    assert "value" not in str(evidence.local_storage_keys)


@pytest.mark.asyncio
async def test_no_sensitive_storage_values_are_requested():
    page = FakePage()
    observer = attach_network_observer(page, page.url)
    evidence = asyncio.run(collect_browser_evidence(page, FakeContext(), observer))
    assert evidence.local_storage_keys == ["consent-state"]


def test_observations_are_review_signals_not_legal_conclusions():
    from siteguard.browser import BrowserEvidence

    evidence = BrowserEvidence(
        url="https://example.test/",
        title="Example",
        html_bytes=100,
        cookie_metadata=[{"name": "session"}],
        local_storage_keys=["consent"],
        session_storage_keys=[],
        external_request_hosts=["analytics.example.net"],
        request_count=4,
    )

    findings = browser_evidence_to_findings(evidence)
    assert {finding.id for finding in findings} == {
        "BROWSER-COOKIE-OBS-001",
        "BROWSER-THIRD-PARTY-REQ-001",
        "BROWSER-STORAGE-OBS-001",
    }
    assert all(finding.status == "needs_review" for finding in findings)
    assert all("alone does not establish" in (finding.legal_notice or "") for finding in findings)

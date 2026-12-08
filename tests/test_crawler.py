import asyncio

from siteguard.crawler import CrawlResult, _looks_like_auth_page, crawl
from siteguard.engine import run_scan
from siteguard.models import ScanRequest


class FakeResponse:
    def __init__(self, *, status_code=200, headers=None, text=""):
        self.status_code = status_code
        self.headers = headers or {}
        self.text = text
        self.is_redirect = status_code in {301, 302, 303, 307, 308}


class FakeClient:
    def __init__(self, response):
        self.response = response

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return None

    async def get(self, url):
        return self.response


def test_external_redirect_is_blocked(monkeypatch):
    from siteguard import crawler

    monkeypatch.setattr(crawler, "normalize_and_validate_url", lambda value: value)
    monkeypatch.setattr(
        crawler.httpx,
        "AsyncClient",
        lambda **kwargs: FakeClient(
            FakeResponse(
                status_code=307,
                headers={"location": "https://vercel.com/login"},
            )
        ),
    )

    result = asyncio.run(crawl("https://preview.example.com", max_pages=3))

    assert result.pages == []
    assert result.blocked_reason
    assert "different host" in result.blocked_reason


def test_login_page_is_detected():
    html = """
    <html>
      <head><title>Login - Deployment Protection</title></head>
      <body><form><input type="password"></form></body>
    </html>
    """
    assert _looks_like_auth_page(html, "https://preview.example.com/")


def test_blocked_scan_is_not_reported_as_completed(monkeypatch):
    from siteguard import engine

    async def fake_crawl(url, max_pages):
        return CrawlResult(
            pages=[],
            blocked_reason="The target redirected to a different host.",
        )

    monkeypatch.setattr(engine, "crawl", fake_crawl)
    request = ScanRequest(url="https://preview.example.com")

    report = asyncio.run(run_scan(request))

    assert report.scan_status == "blocked"
    assert report.pages_scanned == []
    assert any(f.id == "SCAN-BLOCKED-001" for f in report.findings)
    assert report.summary["passed"] == 0

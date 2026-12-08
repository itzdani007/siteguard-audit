from siteguard.checks.content import inspect_content
from siteguard.checks.technical import inspect_page
from siteguard.scoring import summarize


def test_basic_accessibility_signals():
    findings = inspect_content(
        "https://example.com",
        '<html><body><img src="a"><form><input type="text"></form></body></html>',
    )
    ids = {finding.id for finding in findings}
    assert {
        "A11Y-IMG-ALT-001",
        "A11Y-FORM-LABEL-001",
        "A11Y-LANG-001",
    } <= ids


def test_security_headers_are_reported_with_correct_status():
    findings = inspect_page(
        "https://example.com",
        {
            "content-security-policy": "default-src 'self'",
            "strict-transport-security": "max-age=31536000",
        },
        "<html></html>",
    )
    by_id = {finding.id: finding for finding in findings}

    assert by_id["SEC-HTTPS-001"].status == "pass"
    assert by_id["SEC-HDR-CONTENT_SECURITY_POLICY"].status == "pass"
    assert "observed" in by_id["SEC-HDR-CONTENT_SECURITY_POLICY"].title
    assert by_id["SEC-HDR-STRICT_TRANSPORT_SECURITY"].status == "pass"
    assert by_id["SEC-HDR-X_CONTENT_TYPE_OPTIONS"].status == "warning"
    assert "missing" in by_id["SEC-HDR-X_CONTENT_TYPE_OPTIONS"].title


def test_summary_counts():
    findings = inspect_content("https://example.com", "<html></html>")
    assert summarize(findings)["total"] == len(findings)

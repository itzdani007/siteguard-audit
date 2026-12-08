from siteguard.checks.content import inspect_content
from siteguard.checks.technical import inspect_page
from siteguard.scoring import summarize


def finding_ids(html):
    return {finding.id for finding in inspect_content("https://example.com", html)}


def test_basic_accessibility_signals():
    ids = finding_ids(
        '<html><body><img src="a"><form><input type="text"></form></body></html>'
    )
    assert {
        "A11Y-IMG-ALT-001",
        "A11Y-FORM-LABEL-001",
        "A11Y-LANG-001",
    } <= ids


def test_decorative_image_with_empty_alt_is_not_flagged():
    assert "A11Y-IMG-ALT-001" not in finding_ids(
        '<html lang="en"><body><img src="decoration.svg" alt=""></body></html>'
    )


def test_named_controls_and_buttons_are_not_flagged():
    ids = finding_ids(
        '<html lang="en"><body><label for="email">Email</label>'
        '<input id="email"><button aria-label="Close"></button>'
        '<a href="/about">About</a></body></html>'
    )
    assert "A11Y-FORM-LABEL-001" not in ids
    assert "A11Y-INTERACTIVE-NAME-001" not in ids


def test_empty_button_and_link_are_flagged():
    assert "A11Y-INTERACTIVE-NAME-001" in finding_ids(
        '<html lang="en"><body><button></button><a href="/next"></a></body></html>'
    )


def test_heading_skips_and_duplicate_ids_are_detected():
    ids = finding_ids(
        '<html lang="en"><body><h1>Title</h1><h3>Section</h3>'
        '<div id="same"></div><span id="same"></span></body></html>'
    )
    assert "A11Y-HEADING-ORDER-001" in ids
    assert "A11Y-DUPLICATE-ID-001" in ids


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

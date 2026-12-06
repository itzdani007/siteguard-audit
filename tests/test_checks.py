from siteguard.checks.content import inspect_content
from siteguard.checks.technical import inspect_page
from siteguard.scoring import summarize

def test_basic_accessibility_signals():
    fs=inspect_content("https://example.com",'<html><body><img src="a"><form><input type="text"></form></body></html>')
    ids={f.id for f in fs}
    assert {"A11Y-IMG-ALT-001","A11Y-FORM-LABEL-001","A11Y-LANG-001"} <= ids

def test_security_headers_and_https():
    fs=inspect_page("https://example.com",{},"<html></html>")
    assert any(f.id=="SEC-HTTPS-001" and f.status=="pass" for f in fs)
    assert any("CONTENT_SECURITY_POLICY" in f.id for f in fs)

def test_summary_counts():
    fs=inspect_content("https://example.com","<html></html>")
    assert summarize(fs)["total"]==len(fs)

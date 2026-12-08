import json
from pathlib import Path

from siteguard.checks.legal import inspect_legal_signals


def test_it_eu_rules_have_provenance():
    data = json.loads((Path(__file__).parents[1] / "siteguard/rules/it_eu.json").read_text())
    assert data["status"] == "experimental"
    assert data["references"] and data["rules"]
    reference_ids = {reference["id"] for reference in data["references"]}
    assert all(rule.get("reference_ids") for rule in data["rules"])
    assert all(
        reference_id in reference_ids
        for rule in data["rules"]
        for reference_id in rule["reference_ids"]
    )


def test_business_site_gets_privacy_and_provider_discovery_signals():
    findings = inspect_legal_signals(
        "https://example.it",
        [("https://example.it", '<a href="/privacy">Informativa privacy</a><p>Partita IVA</p><a href="/contatti">Contatti</a>')],
        "business",
        ["IT", "EU"],
    )
    by_id = {finding.id: finding for finding in findings}
    assert by_id["IT-EU-PRIVACY-LINK-001"].status == "pass"
    assert by_id["IT-ECOM-IDENTITY-001"].status == "pass"


def test_ecommerce_rule_only_runs_for_ecommerce():
    html = '<a href="/terms">Terms</a><p>Prezzo €10 spedizione recesso</p>'
    business = inspect_legal_signals("https://example.it", [("/", html)], "business", ["IT"])
    ecommerce = inspect_legal_signals("https://example.it", [("/", html)], "ecommerce", ["IT"])
    assert not any(item.id == "IT-ECO-CONSUMER-INFO-001" for item in business)
    assert any(item.id == "IT-ECO-CONSUMER-INFO-001" for item in ecommerce)


def test_platform_scope_is_review_not_automatic_violation():
    findings = inspect_legal_signals("https://example.eu", [], "platform", ["EU"])
    dsa = next(item for item in findings if item.id == "EU-DSA-SCOPE-001")
    assert dsa.status == "needs_review"
    assert dsa.severity == "medium"


def test_cookie_detection_does_not_claim_compliance():
    findings = inspect_legal_signals(
        "https://example.it",
        [("/", '<a href="/cookie-policy">Cookie policy</a>')],
        "business",
        ["IT"],
    )
    cookie = next(item for item in findings if item.id == "IT-COOKIE-POLICY-001")
    assert cookie.status == "pass"
    assert "cannot inspect browser storage" in cookie.description

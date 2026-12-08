import json
from pathlib import Path

from bs4 import BeautifulSoup

from ..models import Finding

RULE_PACK_PATH = Path(__file__).parents[1] / "rules" / "it_eu.json"


def _pack():
    return json.loads(RULE_PACK_PATH.read_text(encoding="utf-8"))


def inspect_legal_signals(
    url: str,
    documents: list[tuple[str, str]],
    business_type: str = "business",
    countries: list[str] | None = None,
) -> list[Finding]:
    """Discover public legal-information signals; never decide legal compliance."""
    countries = {country.upper() for country in (countries or ["IT", "EU"])}
    pack = _pack()
    references = {item["id"]: item["url"] for item in pack["references"]}
    soups = [BeautifulSoup(html or "", "html.parser") for _, html in documents]
    page_text = " ".join(soup.get_text(" ", strip=True).lower() for soup in soups)
    links = [
        ((anchor.get_text(" ", strip=True) + " " + anchor["href"]).lower(), anchor["href"])
        for soup in soups
        for anchor in soup.find_all("a", href=True)
    ]

    def has_link(*terms: str) -> bool:
        return any(any(term in text for term in terms) for text, _ in links)

    def has_text(*terms: str) -> bool:
        return any(term in page_text for term in terms)

    findings: list[Finding] = []

    def add(
        finding_id: str,
        title: str,
        description: str,
        status: str,
        severity: str,
        evidence: list[str],
        remediation: str,
        reference_ids: list[str],
        confidence: str = "medium",
    ) -> None:
        findings.append(
            Finding(
                id=finding_id,
                category="legal-compliance",
                title=title,
                description=description,
                severity=severity,
                status=status,
                confidence=confidence,
                url=url,
                evidence=evidence,
                remediation=remediation,
                references=[references[item] for item in reference_ids],
                legal_notice=(
                    "Automated discovery only. Applicability, completeness and legal adequacy "
                    "require review of the actual business, processing and user journey."
                ),
            )
        )

    if "IT" in countries or "EU" in countries:
        privacy = has_link("privacy", "informativa privacy", "protezione dei dati")
        add(
            "IT-EU-PRIVACY-LINK-001",
            "Privacy information link detected" if privacy else "Privacy information link not detected",
            (
                "A likely privacy-information link was found. Its content, accuracy and delivery "
                "at the point of data collection were not assessed."
                if privacy
                else "No likely privacy-information link was found in the crawled pages. It may be elsewhere or labelled differently."
            ),
            "pass" if privacy else "needs_review",
            "info" if privacy else "medium",
            [f"matching_link={privacy}"],
            "Review GDPR Articles 12–14 against actual data collection, purposes, legal bases, recipients, retention and transfers. Check the notice where data are collected.",
            ["GDPR"],
        )

        contact = has_link("contact", "contatti", "contattaci", "contacts") or has_text("mailto:")
        company_identity = has_text(
            "partita iva", "p.iva", "vat number", "rea", "registro delle imprese"
        )
        add(
            "IT-ECOM-IDENTITY-001",
            "Provider identity/contact signals detected" if contact and company_identity else "Provider identity/contact details need review",
            "The public pages are screened for contact and business-identity signals. This does not verify the provider's legal identity, address or registration details.",
            "pass" if contact and company_identity else "needs_review",
            "info" if contact and company_identity else "medium",
            [f"contact_signal={contact}", f"business_identity_signal={company_identity}"],
            "For services in scope, verify the provider name, geographic address, effective contact details and applicable registration/VAT information are directly and permanently accessible.",
            ["E_COMMERCE"],
            "low",
        )

        cookie_policy = has_link("cookie", "preferenze cookie", "gestione cookie")
        cookie_observed = has_text("cookie", "tracciamento", "tracker")
        add(
            "IT-COOKIE-POLICY-001",
            "Cookie information link detected" if cookie_policy else "Cookie information link not detected",
            "A cookie-information link is a discovery signal only. This static scan cannot inspect browser storage, scripts before consent, consent logs or reject/accept symmetry.",
            "pass" if cookie_policy else "needs_review",
            "info" if cookie_policy else "medium",
            [f"cookie_policy_link={cookie_policy}", f"cookie_related_text={cookie_observed}"],
            "Use an isolated real-browser consent audit: classify trackers before and after each choice, verify prior blocking where required, equal prominence of reject/accept choices, granular preferences, withdrawal and proof of consent. Do not infer consent validity from a banner's presence.",
            ["IT-COOKIE-GUIDANCE", "GDPR"],
        )

    if "IT" in countries and business_type == "ecommerce":
        terms = has_link("termini", "condizioni di vendita", "terms", "condizioni generali")
        price = has_text("prezzo", "€", "eur")
        shipping = has_text("spedizione", "consegna", "shipping")
        withdrawal = has_text("recesso", "diritto di recesso", "withdrawal")
        add(
            "IT-ECO-CONSUMER-INFO-001",
            "E-commerce consumer information signals",
            "The crawler looks for terms, price, shipping and withdrawal wording. It cannot verify that disclosures appear before the order, are complete, understandable or legally correct.",
            "needs_review",
            "medium",
            [
                f"terms_link={terms}",
                f"price_signal={price}",
                f"shipping_signal={shipping}",
                f"withdrawal_signal={withdrawal}",
            ],
            "Manually verify the pre-contract information required for distance sales, total price and additional costs, payment/delivery arrangements, withdrawal rights and any applicable exceptions; test the complete checkout.",
            ["CONSUMER-CODE", "CONSUMER-RIGHTS"],
            "low",
        )

    if "EU" in countries and business_type == "platform":
        add(
            "EU-DSA-SCOPE-001",
            "Digital Services Act applicability requires business-model review",
            "The platform business type was selected, but the scanner cannot classify intermediary-service status, size-based exemptions or tier-specific duties from HTML alone.",
            "needs_review",
            "medium",
            ["business_type=platform"],
            "Classify the service under the DSA definitions and assess the obligations for its specific intermediary category, size and role. Do not apply every DSA duty to every website.",
            ["DSA"],
            "low",
        )

    if "EU" in countries:
        add(
            "EU-EAA-SCOPE-001",
            "European Accessibility Act scope requires review",
            "The EAA applies to specified products and services, not every website indiscriminately. Scope, service type, provider size and exemptions must be assessed.",
            "needs_review",
            "medium",
            [f"business_type={business_type}"],
            "Assess whether the business supplies an in-scope product or service under Directive (EU) 2019/882 and its national implementation, including the microenterprise exemption for service providers where applicable.",
            ["EAA", "EAA-ITALY"],
            "low",
        )

    return findings

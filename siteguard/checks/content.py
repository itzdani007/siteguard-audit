from collections import Counter
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from ..models import Finding


DOCS = {
    "privacy": ["privacy", "privacy policy", "privacy-policy", "informativa privacy"],
    "cookies": ["cookie", "cookie policy", "cookie-policy"],
    "contact": ["contact", "contatti"],
    "terms": [
        "terms",
        "terms and conditions",
        "termini e condizioni",
        "condizioni di vendita",
    ],
}


def _finding(
    *,
    finding_id: str,
    category: str,
    title: str,
    description: str,
    severity: str,
    status: str,
    confidence: str,
    url: str,
    evidence: list[str],
    remediation: str,
    legal_notice: str | None = None,
) -> Finding:
    return Finding(
        id=finding_id,
        category=category,
        title=title,
        description=description,
        severity=severity,
        status=status,
        confidence=confidence,
        url=url,
        evidence=evidence,
        remediation=remediation,
        legal_notice=legal_notice,
    )


def _has_accessible_name(element, soup: BeautifulSoup) -> bool:
    if element.get("aria-label", "").strip():
        return True

    labelledby = element.get("aria-labelledby", "").split()
    if labelledby and all(soup.find(id=identifier) for identifier in labelledby):
        if any(soup.find(id=identifier).get_text(" ", strip=True) for identifier in labelledby):
            return True

    element_id = element.get("id")
    if element_id and soup.find("label", attrs={"for": element_id}):
        return True
    if element.find_parent("label"):
        return True

    if element.name == "input" and element.get("type", "").lower() in {
        "submit",
        "button",
        "reset",
    }:
        return bool(element.get("value", "").strip())

    if element.name == "input" and element.get("type", "").lower() in {"image"}:
        return bool(element.get("alt", "").strip())

    return bool(element.get_text(" ", strip=True))


def inspect_content(url: str, html: str, set_cookie=None):
    soup = BeautifulSoup(html or "", "html.parser")
    findings = []

    anchor_text = " ".join(
        (anchor.get_text(" ", strip=True) + " " + anchor.get("href", "")).lower()
        for anchor in soup.find_all("a", href=True)
    )
    for key, terms in DOCS.items():
        found = any(term in anchor_text for term in terms)
        findings.append(
            _finding(
                finding_id=f"DOC-{key.upper()}-001",
                category="legal-documentation",
                title=f"{key.title()} link detected" if found else f"{key.title()} link not detected",
                description=(
                    "A matching link was found, but its content and adequacy were not assessed."
                    if found
                    else "No obvious matching link was found on this page; it may exist elsewhere or use another label."
                ),
                severity="info" if found else ("medium" if key in {"privacy", "cookies"} else "low"),
                status="pass" if found else "needs_review",
                confidence="medium",
                url=url,
                evidence=[f"matching_anchor={found}"],
                remediation="Review whether the document is required, accurate, complete and accessible.",
                legal_notice="Link presence or absence alone does not establish compliance or breach.",
            )
        )

    images = soup.find_all("img")
    missing_alt = [image for image in images if image.get("alt") is None]
    if missing_alt:
        findings.append(
            _finding(
                finding_id="A11Y-IMG-ALT-001",
                category="accessibility",
                title="Images without alt attribute",
                description=f"{len(missing_alt)} of {len(images)} images have no alt attribute.",
                severity="medium",
                status="warning",
                confidence="high",
                url=url,
                evidence=[f"missing_alt={len(missing_alt)}"],
                remediation="Add meaningful alternative text to informative images. Use alt=\"\" for decorative images.",
            )
        )

    unlabeled_controls = []
    for control in soup.find_all(["input", "select", "textarea"]):
        input_type = control.get("type", "").lower()
        if input_type in {"hidden", "submit", "button", "reset", "image"}:
            if _has_accessible_name(control, soup):
                continue
        if input_type == "hidden":
            continue
        if not _has_accessible_name(control, soup):
            unlabeled_controls.append(control.name)

    if unlabeled_controls:
        findings.append(
            _finding(
                finding_id="A11Y-FORM-LABEL-001",
                category="accessibility",
                title="Form controls without detectable accessible names",
                description=f"{len(unlabeled_controls)} control(s) lack a detectable accessible name.",
                severity="medium",
                status="warning",
                confidence="medium",
                url=url,
                evidence=[", ".join(unlabeled_controls[:10])],
                remediation="Give each form control a programmatic label or accessible name and verify it with assistive technology.",
            )
        )

    unnamed_interactive = [
        element
        for element in soup.find_all(["a", "button"])
        if (element.name == "button" or element.get("href") is not None)
        and not _has_accessible_name(element, soup)
    ]
    if unnamed_interactive:
        findings.append(
            _finding(
                finding_id="A11Y-INTERACTIVE-NAME-001",
                category="accessibility",
                title="Interactive elements without detectable names",
                description=f"{len(unnamed_interactive)} link or button element(s) have no detectable accessible name.",
                severity="medium",
                status="warning",
                confidence="medium",
                url=url,
                evidence=[f"unnamed_elements={len(unnamed_interactive)}"],
                remediation="Provide a clear accessible name for each link and button; verify the rendered accessibility tree.",
            )
        )

    if soup.html and not soup.html.get("lang", "").strip():
        findings.append(
            _finding(
                finding_id="A11Y-LANG-001",
                category="accessibility",
                title="HTML language attribute missing",
                description="The root html element has no language attribute.",
                severity="low",
                status="warning",
                confidence="high",
                url=url,
                evidence=["html lang missing"],
                remediation="Set the document language, for example lang=\"it\" for an Italian page.",
            )
        )

    heading_levels = [
        int(heading.name[1])
        for heading in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])
    ]
    skipped = [
        (previous, current)
        for previous, current in zip(heading_levels, heading_levels[1:])
        if current > previous + 1
    ]
    if skipped:
        findings.append(
            _finding(
                finding_id="A11Y-HEADING-ORDER-001",
                category="accessibility",
                title="Potential heading level skips",
                description=f"{len(skipped)} heading transition(s) skip one or more levels.",
                severity="low",
                status="warning",
                confidence="medium",
                url=url,
                evidence=[f"h{previous} to h{current}" for previous, current in skipped[:10]],
                remediation="Use heading levels to reflect the page structure, without skipping levels solely for visual styling.",
            )
        )

    ids = [element["id"] for element in soup.find_all(id=True)]
    duplicates = sorted(identifier for identifier, count in Counter(ids).items() if count > 1)
    if duplicates:
        findings.append(
            _finding(
                finding_id="A11Y-DUPLICATE-ID-001",
                category="accessibility",
                title="Duplicate HTML id attributes",
                description=f"{len(duplicates)} id value(s) are used more than once.",
                severity="low",
                status="warning",
                confidence="high",
                url=url,
                evidence=[", ".join(duplicates[:10])],
                remediation="Ensure each id is unique so labels, references and scripts target the intended element.",
            )
        )

    if set_cookie:
        cookie_names = [cookie.split("=", 1)[0].strip() for cookie in set_cookie]
        findings.append(
            _finding(
                finding_id="PRIV-COOKIE-OBS-001",
                category="privacy",
                title="Cookies set in initial response",
                description="One or more cookies were set; the scanner cannot classify purpose or consent exemption.",
                severity="info",
                status="needs_review",
                confidence="high",
                url=url,
                evidence=["Cookie names: " + ", ".join(cookie_names[:20])],
                remediation="Classify purpose, provider, duration and legal basis; test consent behavior in a real browser.",
                legal_notice="Cookie presence alone does not establish whether consent is required or whether the site complies.",
            )
        )

    return findings

from urllib.parse import urlsplit

from ..models import Finding


HEADERS = {
    "content-security-policy": (
        "Content-Security-Policy",
        "medium",
        "Deploy a restrictive CSP tailored to the application.",
    ),
    "strict-transport-security": (
        "Strict-Transport-Security (HSTS)",
        "medium",
        "Enable HSTS after confirming HTTPS works across relevant hosts.",
    ),
    "x-content-type-options": (
        "X-Content-Type-Options",
        "low",
        "Set X-Content-Type-Options: nosniff.",
    ),
    "referrer-policy": (
        "Referrer-Policy",
        "low",
        "Set a deliberate Referrer-Policy.",
    ),
    "permissions-policy": (
        "Permissions-Policy",
        "info",
        "Restrict browser features not used by the site.",
    ),
}


def inspect_page(url: str, headers: dict, html: str):
    out = []
    scheme = urlsplit(url).scheme
    https = scheme == "https"
    out.append(
        Finding(
            id="SEC-HTTPS-001",
            category="security",
            title="HTTPS observed" if https else "HTTPS not used",
            description=(
                "Page reached over HTTPS; TLS configuration not fully assessed."
                if https
                else "Page reached over plain HTTP."
            ),
            severity="info" if https else "high",
            status="pass" if https else "fail",
            confidence="high",
            url=url,
            evidence=[f"scheme={scheme}"],
            remediation=(
                "Maintain HTTPS and monitor TLS."
                if https
                else "Serve the site over HTTPS and redirect HTTP."
            ),
        )
    )

    normalized_headers = {key.lower(): value for key, value in headers.items()}
    for key, (label, missing_severity, remediation) in HEADERS.items():
        present = key in normalized_headers
        out.append(
            Finding(
                id="SEC-HDR-" + key.upper().replace("-", "_"),
                category="security",
                title=f"{label} {'observed' if present else 'missing'}",
                description=(
                    f"The {label} response header was observed."
                    if present
                    else f"The {label} response header was not observed."
                ),
                severity="info" if present else missing_severity,
                status="pass" if present else "warning",
                confidence="high",
                url=url,
                evidence=[
                    f"{key}: {normalized_headers[key]}"
                    if present
                    else f"{key} absent"
                ],
                remediation=remediation,
            )
        )

    if "http://" in html.lower():
        out.append(
            Finding(
                id="SEC-MIXED-001",
                category="security",
                title="HTTP resource reference found",
                description=(
                    "HTML contains a literal HTTP URL; this is not proof of mixed content."
                ),
                severity="low",
                status="warning",
                confidence="low",
                url=url,
                evidence=["Literal http:// reference found."],
                remediation="Inspect the resource and use HTTPS where appropriate.",
            )
        )
    return out

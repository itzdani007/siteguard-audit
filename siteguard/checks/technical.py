from urllib.parse import urlsplit
from ..models import Finding

HEADERS = {
 "content-security-policy":("Content Security Policy missing","medium","Deploy a restrictive CSP tailored to the application."),
 "strict-transport-security":("HSTS header missing","medium","Enable HSTS after confirming HTTPS works across relevant hosts."),
 "x-content-type-options":("X-Content-Type-Options missing","low","Set X-Content-Type-Options: nosniff."),
 "referrer-policy":("Referrer-Policy missing","low","Set a deliberate Referrer-Policy."),
 "permissions-policy":("Permissions-Policy missing","info","Restrict browser features not used by the site."),
}

def inspect_page(url: str, headers: dict, html: str):
    out=[]; https=urlsplit(url).scheme == "https"
    out.append(Finding(id="SEC-HTTPS-001",category="security",title="HTTPS observed" if https else "HTTPS not used",description="Page reached over HTTPS; TLS configuration not fully assessed." if https else "Page reached over plain HTTP.",severity="info" if https else "high",status="pass" if https else "fail",confidence="high",url=url,evidence=[f"scheme={urlsplit(url).scheme}"],remediation="Maintain HTTPS and monitor TLS." if https else "Serve the site over HTTPS and redirect HTTP."))
    h={k.lower():v for k,v in headers.items()}
    for key,(title,sev,fix) in HEADERS.items():
        ok=key in h
        out.append(Finding(id="SEC-HDR-"+key.upper().replace("-","_"),category="security",title=title,description=f"{key} {'observed' if ok else 'not observed'}.",severity="info" if ok else sev,status="pass" if ok else "warning",confidence="high",url=url,evidence=[f"{key}: {h[key]}" if ok else f"{key} absent"],remediation=fix))
    if "http://" in html.lower():
        out.append(Finding(id="SEC-MIXED-001",category="security",title="HTTP resource reference found",description="HTML contains a literal HTTP URL; this is not proof of mixed content.",severity="low",status="warning",confidence="low",url=url,evidence=["Literal http:// reference found."],remediation="Inspect the resource and use HTTPS where appropriate."))
    return out

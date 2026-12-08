from bs4 import BeautifulSoup

from ..models import Finding

DOCS={"privacy":["privacy","privacy policy","privacy-policy","informativa privacy"],"cookies":["cookie","cookie policy","cookie-policy"],"contact":["contact","contatti"],"terms":["terms","terms and conditions","termini e condizioni","condizioni di vendita"]}

def inspect_content(url: str, html: str, set_cookie=None):
    soup=BeautifulSoup(html or "","html.parser"); out=[]
    text=" ".join((a.get_text(" ",strip=True)+" "+a.get("href"," ")).lower() for a in soup.find_all("a",href=True))
    for key,terms in DOCS.items():
        found=any(t in text for t in terms)
        out.append(Finding(id=f"DOC-{key.upper()}-001",category="legal-documentation",title=f"{key.title()} link detected" if found else f"{key.title()} link not detected",description="A matching link was found, but its content and adequacy were not assessed." if found else "No obvious matching link was found on this page; it may exist elsewhere or use another label.",severity="info" if found else ("medium" if key in {"privacy","cookies"} else "low"),status="pass" if found else "needs_review",confidence="medium",url=url,evidence=[f"matching_anchor={found}"],remediation="Review whether the document is required, accurate, complete and accessible.",legal_notice="Link presence or absence alone does not establish compliance or breach."))
    imgs=soup.find_all("img"); missing=[i for i in imgs if i.get("alt") is None]
    if missing: out.append(Finding(id="A11Y-IMG-ALT-001",category="accessibility",title="Images without alt attribute",description=f"{len(missing)} of {len(imgs)} images have no alt attribute.",severity="medium",status="warning",confidence="high",url=url,evidence=[f"missing_alt={len(missing)}"],remediation="Add meaningful alt text to informative images and empty alt text to decorative images."))
    unlabeled=[]
    for form in soup.find_all("form"):
        for c in form.find_all(["input","select","textarea"]):
            if c.get("type")=="hidden": continue
            labelled=bool(c.get("id") and soup.find("label",attrs={"for":c.get("id")})) or bool(c.get("aria-label") or c.get("aria-labelledby"))
            if not labelled: unlabeled.append(c.name)
    if unlabeled: out.append(Finding(id="A11Y-FORM-LABEL-001",category="accessibility",title="Form controls without detectable labels",description=f"{len(unlabeled)} control(s) lack an explicit label association.",severity="medium",status="warning",confidence="medium",url=url,evidence=[", ".join(unlabeled[:10])],remediation="Associate each form control with a visible label or accessible name."))
    if soup.html and not soup.html.get("lang"): out.append(Finding(id="A11Y-LANG-001",category="accessibility",title="HTML language attribute missing",description="Root html element has no lang attribute.",severity="low",status="warning",confidence="high",url=url,evidence=["html lang missing"],remediation="Set the document language, e.g. lang=it."))
    if set_cookie:
        names=[c.split("=",1)[0].strip() for c in set_cookie]
        out.append(Finding(id="PRIV-COOKIE-OBS-001",category="privacy",title="Cookies set in initial response",description="One or more cookies were set; the scanner cannot classify purpose or consent exemption.",severity="info",status="needs_review",confidence="high",url=url,evidence=["Cookie names: "+", ".join(names[:20])],remediation="Classify purpose, provider, duration and legal basis; test consent behavior in a real browser.",legal_notice="Cookie presence alone does not establish whether consent is required or whether the site complies."))
    return out

from collections import Counter

from .models import Finding

def summarize(findings: list[Finding]):
    c=Counter(f.status for f in findings); s=Counter(f.severity for f in findings if f.status in {"fail","warning","needs_review"})
    return {"total":len(findings),"passed":c["pass"],"failed":c["fail"],"warnings":c["warning"],"needs_review":c["needs_review"],"not_tested":c["not_tested"],"high_risk_signals":s["critical"]+s["high"],"medium_risk_signals":s["medium"]}

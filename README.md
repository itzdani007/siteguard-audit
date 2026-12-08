# SiteGuard Audit

Privacy-first, evidence-based website audit toolkit. Early MVP for passive technical, documentation, accessibility and legal-signal screening.

> **Not legal advice, a security certification, penetration test or guarantee of compliance.** Automated checks cannot determine every fact needed to assess legal obligations. Findings are signals for human review.

## Quick start

Python 3.11+:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
uvicorn siteguard.api:app --reload
```

Open http://127.0.0.1:8000/docs.

CLI:

```bash
siteguard scan https://example.com --country IT --country EU --max-pages 8 --out report.json
```

API: `POST /api/v1/scans` with `{"url":"https://example.com","countries":["IT","EU"],"business_type":"business","max_pages":8}`. Set `business_type` to `ecommerce` or `platform` only when that accurately describes the service.

## What this MVP checks

- HTTP vs HTTPS and presence of common security headers.
- Same-origin links and a bounded number of HTML pages.
- Discoverability of privacy, cookie, contact and terms links.
- Basic HTML accessibility signals: image alt attributes, form names, headings and document language.
- Cookies set in the initial response (presence only; no legal classification).
- Experimental Italy/EU legal signals: privacy/cookie information links, provider identity/contact wording, e-commerce disclosure wording, and DSA/EAA scope-review prompts.
- Evidence-based JSON report with severity, confidence, primary-source references and remediation.

## Legal signal limitations

A detected policy link is not proof that the policy is accurate, complete or correctly presented. A missing link is not proof of a violation. Cookie legality requires browser-level inspection of trackers, consent choices and behavior. E-commerce disclosures must be reviewed in the actual checkout and before the consumer is bound. DSA and EAA applicability depends on the precise service, provider and exemptions. Read [the Italy/EU legal-signal methodology](docs/legal-rules-it-eu.md).

## Safety

Only scan sites you own or are authorized to assess. This MVP uses ordinary GET requests; it does not exploit vulnerabilities, submit forms, authenticate, brute-force or crawl off-origin links. It blocks localhost and non-public IP destinations, revalidates redirects, and applies page/size/time limits. DNS rebinding and network routing risks require production egress isolation; do not expose this MVP as a public scanning service without isolated workers and network-level egress controls.

## Architecture

- `safety.py`: URL validation and public-IP checks.
- `crawler.py`: bounded same-origin fetch.
- `checks/`: independent passive technical, content and legal-signal checks.
- `rules/`: versioned jurisdiction rule packs with source provenance.
- `engine.py`: orchestration and report generation.
- `api.py`, `cli.py`: web API and local CLI.

## Development

```bash
pytest
ruff check .
```

See `docs/ROADMAP.md`, `CONTRIBUTING.md` and `SECURITY.md`. MIT license.

# SiteGuard Audit

Privacy-first, evidence-based website audit toolkit. Early MVP for passive technical, documentation and basic accessibility screening.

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

API: `POST /api/v1/scans` with `{"url":"https://example.com","countries":["IT","EU"],"business_type":"business","max_pages":8}`.

## What this MVP checks

- HTTP vs HTTPS and presence of common security headers.
- Same-origin links and a bounded number of HTML pages.
- Discoverability of privacy, cookie, contact and terms links.
- Basic HTML signals: image alt attributes, form labels and document language.
- Cookies set in the initial response (presence only; no legal classification).
- Evidence-based JSON report with severity, confidence and remediation.

## Safety

Only scan sites you own or are authorized to assess. This MVP uses ordinary GET requests; it does not exploit vulnerabilities, submit forms, authenticate, brute-force or crawl off-origin links. It blocks localhost and non-public IP destinations, revalidates redirects, and applies page/size/time limits. DNS rebinding and network routing risks require production egress isolation; do not expose this MVP as a public scanning service without isolated workers and network-level egress controls.

A missing policy link is not proof of a violation. A present policy is not proof of compliance. Cookie presence alone does not establish whether consent is required.

## Architecture

- `safety.py`: URL validation and public-IP checks.
- `crawler.py`: bounded same-origin fetch.
- `checks/`: independent passive checks.
- `rules/`: versioned jurisdiction rule pack scaffold.
- `engine.py`: orchestration and report generation.
- `api.py`, `cli.py`: web API and local CLI.

## Legal source starting points

- GDPR: https://eur-lex.europa.eu/eli/reg/2016/679/oj
- Italian Privacy Code: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-06-30;196
- Italian Garante cookie guidance: https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9677876
- Digital Services Act: https://eur-lex.europa.eu/eli/reg/2022/2065/oj
- European Accessibility Act: https://eur-lex.europa.eu/eli/dir/2019/882/oj
- UK GDPR guidance: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/
- California privacy resources: https://cppa.ca.gov/regulations/

Rules are experimental until reviewed against primary sources, applicability conditions and effective dates by qualified reviewers.

## Development

```bash
pytest
ruff check .
```

See `docs/ROADMAP.md`, `CONTRIBUTING.md` and `SECURITY.md`. MIT license.

# Roadmap

## Phase 0 — safe MVP (current)
- [x] URL validation and public-IP filtering
- [x] Bounded same-origin crawler
- [x] Passive HTTP/TLS/header checks
- [x] Policy-link discovery and basic HTML accessibility signals
- [x] Cookie observation without legal classification
- [x] JSON report, API and CLI
- [x] Tests and CI

## Phase 1 — scanner depth
- [ ] Browser rendering in isolated worker
- [ ] Consent behavior testing
- [ ] axe-core and manual WCAG review checklist
- [ ] TLS certificate/protocol analysis
- [ ] DNS, security.txt, CSP/HSTS and sitemap checks
- [ ] HTML/PDF reports

## Phase 2 — legal rules engine
- [x] Experimental Italy/EU signal pack with source provenance and scope limitations
- [x] Passive discovery for privacy, cookies, provider identity and e-commerce disclosures
- [x] DSA and EAA applicability routed to human review, not automatic conclusions
- [ ] Applicability questionnaire with service, business-size and processing context
- [ ] Browser-based consent and checkout review
- [ ] Qualified legal review of each rule, national implementation and effective date
- [ ] US federal/state and UK packs
- [ ] Rule provenance, effective dates and change log
- [ ] Human review and false-positive feedback

## Phase 3 — distribution
- [ ] Desktop/local packaging
- [ ] Public web app with isolated workers and network egress policy
- [ ] Authentication, quotas, audit logs and retention controls
- [ ] Scheduled monitoring and scan comparison
- [ ] Jurisdiction-pack plugin system

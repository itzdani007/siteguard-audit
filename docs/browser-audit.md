# Browser evidence layer (experimental)

This module is a first step toward rendered-browser auditing. It collects evidence from an already-created Playwright page and browser context; it does not launch a browser or navigate to a target itself.

## Captured evidence

- Rendered document title and HTML byte size.
- Cookie metadata: name, domain, path, Secure, HttpOnly, SameSite and expiry.
- Names of localStorage and sessionStorage keys. **Storage values are never read or stored.**
- Count of observed requests and hostnames outside the target hostname. Full URLs, query strings, headers and request bodies are not retained.

The resulting findings are informational review signals. An external request is not automatically a tracker; a cookie is not automatically subject to consent; and storage use alone does not establish a legal violation.

## Safe integration requirements

Before connecting this module to the scan engine or API:

1. Run browser workers in disposable, isolated containers with strict network egress controls.
2. Use a fresh browser context for every scan; never reuse user profiles, cookies, credentials or sessions.
3. Enforce destination IP policy at the network layer for every connection, including redirects, subresources, WebSockets and DNS changes. URL validation alone is insufficient.
4. Set navigation, total-run, CPU, memory, download and page-count limits.
5. Restrict navigation to the authorized target and same-origin pages; do not bypass authentication or deployment protection.
6. Observe the initial state before any consent interaction.
7. Do not automatically click ambiguous consent controls, submit forms, upload files, check out, or purchase.
8. Keep consent-state experiments opt-in and use an explicit test plan: initial, reject, accept, granular choices, persistence and withdrawal/reopen.
9. Store only the minimum evidence needed; redact personal data and avoid collecting storage values or request payloads.
10. Label incomplete or blocked runs clearly. Do not infer legal compliance from technical observations.

## Current limitations

This is an evidence collector, not yet a complete browser scanner. It does not navigate, classify trackers, interact with consent banners, inspect accessibility trees, or make legal determinations. The caller must attach the observer before navigation and supply an isolated Playwright page/context. Do not expose it through the public API until the isolation and egress controls above are implemented and tested.

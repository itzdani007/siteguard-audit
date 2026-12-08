# Italy / EU legal-signal pack

## Purpose and status

The `it-eu-baseline` pack is an experimental discovery checklist, not legal advice, a legal opinion, a conformity assessment or a complete statement of obligations. Applicability depends on the controller/provider, service, users, processing, business model, contract and exemptions. The scanner must not infer applicability from a domain name or from a policy link.

## Implemented signal groups

- **Privacy information:** discover likely privacy-notice links. GDPR Articles 12–14 require contextual review of information supplied to data subjects; the scanner cannot inspect actual processing or determine whether the notice is complete or delivered at the right time.
- **Cookies and trackers:** discover cookie-policy links and cookie-related text. A static HTTP/HTML scan cannot inspect browser storage, JavaScript trackers, prior blocking, consent logs, granular choices or withdrawal. A browser-based audit is required. The Italian Garante's 10 June 2021 guidance and FAQ are primary references.
- **Provider information (Italy):** detect contact and business-identity wording as weak signals. Legislative Decree 70/2003, Article 7 requires specified provider information to be easily, directly and permanently accessible where applicable. Text matching does not verify identity, correctness or applicability.
- **Distance sales / e-commerce:** only enabled for the user-selected `ecommerce` business type. Detects terms, price, shipping and withdrawal wording. It cannot assess the checkout, pre-contract timing, price accuracy, consumer status, exceptions or adequacy under Consumer Code Article 49 and Directive 2011/83/EU.
- **DSA:** for a user-selected platform, creates a scope-review finding only. It does not presume every DSA duty applies; intermediary category, provider role, size and exemptions matter.
- **European Accessibility Act:** creates a scope-review finding only. Directive (EU) 2019/882 covers specified products/services, not every website indiscriminately. The service-provider microenterprise exemption and Italian implementation must be reviewed.

## Evidence and statuses

- `pass` means a text/link signal was observed, not that the legal requirement is satisfied.
- `needs_review` means the signal is missing or the matter cannot be decided automatically.
- The current implementation does not emit a legal `fail` based solely on missing links or keyword matches.
- Every finding includes primary-source URLs and an explicit legal limitation.

## Primary sources

- GDPR (EU) 2016/679: https://eur-lex.europa.eu/eli/reg/2016/679/oj
- Italian Privacy Code, Legislative Decree 196/2003: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-06-30;196
- Italian Garante cookie guidance (10 June 2021): https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9677876
- Legislative Decree 70/2003, Article 7: https://www.normattiva.it/uri-res/N2Ls?urn%3Anir%3Astato:decreto.legislativo:2003-04-09%3B70~art7-com1-letb=
- Italian Consumer Code, Legislative Decree 206/2005: https://www.normattiva.it/atto/caricaDettaglioAtto?art.versione=1&atto.articolo.numero=49&atto.articolo.sottoArticolo=1&atto.codiceRedazionale=005G0232&atto.dataPubblicazioneGazzetta=2005-10-08&qId=&tabID=
- Consumer Rights Directive 2011/83/EU: https://eur-lex.europa.eu/eli/dir/2011/83/oj
- Digital Services Act (EU) 2022/2065: https://eur-lex.europa.eu/eli/reg/2022/2065/oj
- European Accessibility Act (EU) 2019/882: https://eur-lex.europa.eu/eli/dir/2019/882/oj
- Italian implementation, Legislative Decree 82/2022: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2022-05-27;82

The pack review date records when the source list and draft rules were last checked, not a legal certification. Recheck consolidated legislation, amendments, guidance and effective dates before every release.

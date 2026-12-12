# Perplexity source scan (11 December 2026)

Thread: https://www.perplexity.ai/session/a4fbfce5-aeb0-4888-ab3f-2ac12e4ccc87

Perplexity said only three items came from its searches in that thread (SEC, OAIC, RansomLook). The rest is from its background knowledge and is **unverified**: check each source's terms and API before building on it.

## Searched (cited)

- **SEC 8-K Item 1.05**: a company says a material incident occurred. US-listed only; about 87 filings from 60 companies, December 2023 to 8 December 2026. Due 4 business days after the materiality decision, not after discovery. EDGAR full-text search is free; github.com/TreRB/sec-item-1-05-tracker wraps it (JSON, RSS, CSV); theuptimereport.com has a CC BY 4.0 CSV.
- **OAIC NDB**: totals only, no victim names; twice a year, months late (Jan to Jun 2026 figures published 26 October 2026). Not usable for matching rows.
- **RansomLook**: another leak-site tracker with an API (667 groups, 38,437 posts). For removing duplicate claims, not confirming them.

## Background knowledge (unverified)

- HHS OCR breach portal: healthcare, 500+ people, CSV download, weeks to months late.
- State AG notices: Maine, California, Texas, Washington list organisations and counts.
- CISA KEV: confirms a CVE was exploited, not a victim; JSON and CSV feeds.
- ACSC and CISA advisories: groups, CVEs and techniques; rarely victims.
- HIBP: breach data in circulation; paid API key.
- Court filings (CourtListener): records exposed and vector.
- ecrime.ch, Ransomfeed, DeXpose: leak-site mirrors for de-duplication.

## Monthly scoring

No published monthly index. Suggested parts: weight by confirmation tier (claim 1, vendor 2, regulator or SEC 3); claim-to-confirmation rate within 90 days, with recent months provisional; concentration (HHI or top-3 share) for groups and sectors; severity from log10(records exposed) and a critical-sector flag; re-score older months on every refresh.

---
title: Add SEC 8-K Item 1.05 filings
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: []
---

## Question

Which named companies filed an SEC 8-K Item 1.05 (material cyber incident) from October to December 2026, with filing date and URL?
## Answer

Nine named companies disclosed an incident in an 8-K from 1 October to 11 December 2026: three under Item 1.05 (Park Dental Partners, AGCO, International Bancshares) and six under Item 8.01 (Revolve, Myriad Genetics, iQSTEL, NRG Energy, Columbus McKinnon, LCNB). They are in tmp/breach-dataset/confirmations.csv, built by build_confirmations.py from what fetch/sec.py saves in raw/sec/.

Findings that later decision points need:

- Item 1.05 alone finds only 3. Most companies now disclose under Item 8.01 as "not material", so both items count.
- Most search hits are boilerplate: merger agreements ("has not experienced any security incident") and press-release risk text. A filing counts only when the incident sentence sits under an Item 1.05 or 8.01 heading with no denial nearby.
- EDGAR search returns nothing if `forms` lists two forms, so 8-K and 8-K/A are fetched in separate passes. It sometimes answers 500; the fetch retries.
- Myriad Genetics is a leak-site claim in December (`claim_only` = yes, two rows) and its 8-K of 5 November says it found unauthorised access on 2 November. NRG and AGCO also appear in December as confirmed rows.
- A first-word name match is too loose ("International" hits three unrelated companies). That belongs to [Decide how a notice matches a claim](10-match-notice-to-claim.md).

## Input so far

- [Perplexity source scan](../inputs/perplexity-source-scan.md), brought by Claude at the user's request; only the SEC, OAIC and RansomLook items were searched, the rest is unverified

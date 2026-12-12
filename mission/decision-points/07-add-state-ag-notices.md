---
title: Add state attorney-general breach notices
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: []
---

## Question

Which organisations appear in the Maine, California and Washington attorney-general breach notices from October to December 2026, with notice date, people affected and URL?

## Answer

California and Washington are in; Maine is a gap. confirmations.csv now holds 201 notices from 1 October to 11 December 2026: 154 California, 38 Washington and 9 SEC. fetch/ag.py downloads the lists into raw/ag/ and build_confirmations.py reads them.

| Source | What it gives | Oct | Nov | Dec (to 10th) |
| --- | --- | --- | --- | --- |
| California AG export | Organisation, breach dates, reported date; no counts | 65 | 66 | 23 |
| Washington AG (data.wa.gov) | Dates, cause, industry, residents affected | 20 | 17 | 1 |

Findings later decision points need:

- Maine's public database has been offline since late 2026; the AG cites abuse of the reporting system. Recorded as a gap, per the Strategy.
- Washington publishes weeks late (one December notice so far), so recent months will gain confirmations later.
- A rough exact-name check (after dropping legal suffixes) found 13 of 3,018 October to December claims with a notice under the same name, for example DexCom (Redact), Southwire (Helix), Hygiena (Play) and Avant (N0n). The script is in [inputs/name-overlap-check.py](../inputs/name-overlap-check.py).
- Notices come before claims as well as after: Harman Fitness notified California on 6 October and was claimed on 1 December; El Camino Health notified on 30 October and was claimed on 10 November. A matching window has to look both ways.
- These three sources cover US companies, and California and Washington residents only, so a low match rate is expected for the many non-US claims.

## Input so far

- [Perplexity source scan](../inputs/perplexity-source-scan.md), brought by Claude at the user's request; only the SEC, OAIC and RansomLook items were searched, the rest is unverified

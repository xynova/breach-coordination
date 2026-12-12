---
title: Add the HHS breach portal
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: []
---

## Question

Which healthcare organisations reported breaches of 500 or more people to HHS from October to December 2026?

## Answer

51 HHS reports of hacking or unauthorised access, all submitted in October 2026, are in confirmations.csv (now 252 rows). fetch/hhs.py saves the portal's open-case export to raw/hhs/ and build_confirmations.py reads it.

Findings later decision points need:

- The portal has no API. The fetch opens "View HIPAA Breach Reports" and presses "Export as CSV", posting the page's form state each time; control ids are generated, so it finds them by label.
- The newest report is dated 30 October 2026, so HHS has nothing for November or December yet. Whether that is its usual lag or a pause is not known from the data.
- Two of the export's column headers come out as Java object names; columns are read by position (name first, business associate eighth).
- Theft and improper disposal reports are left out as not cyber.
- Two more claims now share a name with a notice: TLC Perinatal (genesis, claimed 1 October, HHS 20 October) and NorthShore Health Centers (SoulGroup, claimed 19 November, HHS 13 October). BASS Medical Group and El Camino Health now have both California and HHS notices. That makes 15 of 3,018 claims.

## Input so far

- [Perplexity source scan](../inputs/perplexity-source-scan.md), brought by Claude at the user's request; only the SEC, OAIC and RansomLook items were searched, the rest is unverified

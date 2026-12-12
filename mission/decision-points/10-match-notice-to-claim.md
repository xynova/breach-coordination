---
title: Decide how a notice matches a claim
type: discuss
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: [06-add-sec-8k, 07-add-state-ag-notices]
---

## Question

How do we match a regulator notice or filing to a leak-site claim: which name normalisation, and what date window?

## Blocked by

- [Add SEC 8-K Item 1.05 filings](decision-points/06-add-sec-8k.md)
- [Add state attorney-general breach notices](decision-points/07-add-state-ag-notices.md)

## Answer

A notice or filing matches a leak-site claim when the names match and the notice date is within 90 days of the claim date, before or after. A matched claim counts as confirmed, as the Strategy says, and the match runs again on every rebuild so late notices are picked up.

Name rule, after lower-casing, removing brackets and punctuation, dropping a domain ending (.com and the like) and dropping legal suffixes (Inc, LLC, LLP and so on, including dotted forms such as "L.L.P."):

- **Exact:** the two names are the same, and at least 5 characters long.
- **Containment:** one name's words all appear in the other, with at least two words shared.
- **Not a match:** a first-word match alone, which hit three unrelated companies for "International".

Each match keeps the gap in days (notice date minus claim date) so the dashboard can show it.

Findings behind the rule (11 December 2026, 3,018 unique October to December claims, 252 notices):

- Exact names give 15 matches; containment adds 2, both genuine: University of Illinois Chicago (HHS lists it inside a longer University of Illinois System name, 21 days after the claim) and Shook, Hardy & Bacon (California, 7 days before; the dotted "L.L.P." slipped past the suffix list).
- Gaps run from 56 days before the claim (Harman Fitness) to 38 days after (Hygiena). Washington publishes weeks late and HHS has nothing after 30 October yet, so 90 days leaves room for late notices.

Check script: [loose name check](../inputs/loose-name-check.py).

## Input so far

- [Name overlap check](../inputs/name-overlap-check.py), from Claude: exact match after dropping legal suffixes found 13 of 3,018 claims; notices both precede and follow claims (see [Add state attorney-general breach notices](07-add-state-ag-notices.md))

---
title: Decide how to treat months without hand tags
type: discuss
milestone: We have October to December scored the same way
status: closed
claimed_by: hector
blocked_by: [11-get-hackmageddon-oct-nov]
---

## Question

December has hand-checked supplier tags and claim overrides keyed by Hackmageddon ID; how do we keep October and November comparable without them?

## Blocked by

- [Get Hackmageddon's October and November sheets](decision-points/11-get-hackmageddon-oct-nov.md)

## Input so far

- [Hackmageddon's leak-site coverage by month](../inputs/hackmageddon-coverage.md), from Claude: Hackmageddon lists 43 leak-site claims in October but 744 in November, against 1,057 and 1,237 ransomware.live postings, so its row counts don't compare across months

## Answer

Decided by the user on 12 December 2026: the monthly score uses the automatic text rule alone for every month, December included. December's hand corrections (`CLAIM_OVERRIDE` and `SUPPLIER` in `build.py`) stay in the dataset and on the dashboard as a separate, marked layer, and the score does not count them.

Why: hand reading the same way as December would mean 1,114 October and November rows (431 and 683 that the rule calls confirmed), against December's 132, and again every month. Of December's 15 claim corrections, only 3 change what the rule already says: rows the rule calls confirmed that are really claims (an Alduin leak-site batch and the two Nestle claims). The other 12 agree with the rule. So the rule got 3 of its 132 confirmed rows wrong, about 2%, which gives a known error rate to state beside the score. (Corrected the same session: the figure first given to the user was 15 of 132.)

| Month | Rows | Rule says claim | Rule says confirmed |
| --- | --- | --- | --- |
| October | 454 | 23 | 431 |
| November | 1,372 | 689 | 683 |
| December (1 to 10) | 628 | 496 | 132 |

Consequence: October and November rows get no supplier names; their entry vector still comes from the rule.

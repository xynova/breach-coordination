---
title: Apply the notice match to the dataset
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: [10-match-notice-to-claim]
---

## Question

Which claims become confirmed when the dataset build applies the rule from [Decide how a notice matches a claim](10-match-notice-to-claim.md), and how does the dashboard show them?

## Answer

17 leak-site claims from 1 October to 10 December 2026 became confirmed incidents: 10 in October, 2 in November and 5 in December. In 8 of them the notice came before the claim. build.py now matches every row against confirmations.csv on each run, using the rule from [Decide how a notice matches a claim](10-match-notice-to-claim.md). A matched claim gets `claim_only` = no and `confirmed_by_notice` = yes, plus the notice sources, nearest notice date, gap in days and link. Four rows that were already confirmed (Proliance Surgeons, Osaic Wealth, NRG Energy, E Dating for Free) gained the notice columns too.

The dashboard ([December breach coordination test](https://claude.ai/artifact/W3yCEobPbDYq9eadVKHyFn), page version 45, incidents file of 11 Dec 2026 11:24 UTC) has a new card, "A few leak-site claims now have an official notice behind them", with the 17 claims and their notices. The card covers the whole period and doesn't change with the month picker. The October and November note and the method notes mention the match.

Numbers that moved:

| Figure | Before | After |
| --- | --- | --- |
| December confirmed incidents | 92 | 97 |
| December leak-site claims | 724 | 719 |
| Confirmed per day, 1 to 7 Dec | 9.3 | 10.0 |
| Confirmed per day, 8 to 10 Dec | 9.0 | 9.0 |
| October leak-site claims | 1,057 | 1,047 |
| November leak-site claims | 1,237 | 1,235 |

The finding that confirmed incidents didn't jump after the patch still holds, because all five December matches were posted on 1 or 2 December. Nobody had the page open, so its own check did not run on version 45. The new calculations were run in Node against the uploaded CSV and gave the counts above.

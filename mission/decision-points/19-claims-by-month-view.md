---
title: Show claims by month on the dashboard
type: task
milestone: We have October to December scored the same way
status: closed
claimed_by: hector
blocked_by: []
---

## Question

How do leak-site claims compare across October, November and December so far, by posting date and as daily rates?

## Answer

Leak-site claims in December's first ten days ran at about twice the pace of the same days in October and November. Shown on the dashboard as "December's first ten days brought twice the leak-site claims of October or November", from postings-by-month.csv (built by build_months.py).

| Days 1 to 10 | Posts | Per day | Per day outside batches | In batches | Australian | Top group |
| --- | --- | --- | --- | --- | --- | --- |
| October | 291 | 29.1 | 25.4 | 13% | 4 | The Gentlemen, 16% |
| November | 368 | 36.8 | 28.6 | 22% | 3 | N0n, 7% |
| December | 695 | 69.5 | 45.4 | 35% | 17 | N0n, 22% |

Findings later decision points need:

- These are claims only. Confirmed incidents for October and November wait on [Get Hackmageddon's October and November sheets](11-get-hackmageddon-oct-nov.md).
- Months go by posting time. ransomware.live files listings by attack date, so every monthly file from August is read and duplicates dropped.
- The December-only file behind incidents.csv and the dashboard's December charts missed 105 December posts (695 against 590). Those sections still use it, and the page says so.
- The dashboard calculation was run locally in Node against the CSV and matched the Python numbers. The page itself was not open, so its check has not run.

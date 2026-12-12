---
title: Rebuild December from the complete posts file
type: task
milestone: We have October to December scored the same way
status: closed
claimed_by: hector
blocked_by: []
---

## Question

Do the December results change when incidents.csv and the dashboard use all 695 December posts instead of the 590 in the December-only file?

## Answer

The conclusions hold; the claim counts grow. build.py now reads every ransomware.live monthly file and keeps listings posted from 1 to 10 December, and the dashboard (version 10) uses the rebuilt incidents.csv and ransomware-live-postings.csv.

- incidents.csv went from 817 to 853 rows: 36 more claims. The other 69 of the 105 missing posts were already in Hackmageddon.
- Confirmed incidents stay at 92 and advisories at 38, so the before-and-after test on confirmed incidents is unchanged.
- 4 December rose from 135 to 163 rows. The new Alduin batch (27 French victims in one hour) ranks fourth among one-hour batches; The Gentlemen's largest went from 43 to 44.
- Retail is still the one sector a single group leans on: N0n has 61 of 110 rows (concentration 0.32, was 0.35).
- Mean posts a day, all rows: 80.9 before 8 December (was 76.0) and 95.7 from 8 December (was 95.0).

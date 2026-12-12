---
title: Add a month selector and a truer title
type: task
milestone: We have October to December scored the same way
status: closed
claimed_by: hector
blocked_by: []
---

## Question

Can a reader switch the dashboard between October, November and December, with sections that lack data for a month saying so, under a title that matches the evidence?

## Answer

Yes. The dashboard (version 36) has a month picker under the cross-month comparison, defaulting to December, and a new title: "December's leak-site claims doubled, but confirmed incidents didn't jump after the NemesIIS patch". incidents.csv now runs from 1 October (3,147 rows, with a `month` column); December's 853 rows and the five tests are unchanged.

- Switch with the month: leak-site claims figure, daily chart, one-hour batches, sectors table and countries table and pie of all rows.
- December only, hidden for other months: confirmed-incident figures, before and after the patch, entry vectors, the Australian table, suppliers, the confirmed pie and the overlaps sentence. A note under the picker says why, and the confirmed figure reads "Not in yet".
- The sectors heading no longer names retail: in October the sector one group leaned on was transport (N0n, concentration 0.25), not retail.
- October and November rows are ransomware.live claims only, so their claim counts are not directly comparable with December's, which also includes Hackmageddon's claims. The comparison card at the top counts every month from ransomware.live alone.
- Nobody had the page open, so its check did not run. The new calculations were run in Node against the CSV and gave the expected month totals.

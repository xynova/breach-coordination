---
title: Get Hackmageddon's October and November sheets
type: task
milestone: We have October to December scored the same way
status: closed
claimed_by: hector
blocked_by: []
---

## Question

How do we get Hackmageddon's October and November 2026 timelines now that its sheet endpoint returns 403?

## Answer

Done: the posts load again, and pressing the "CSV export" button on each month's timeline post in a browser (headless Playwright, with the user's approval) downloads the sheet. A scripted request to the Google Sheets export is still refused, so the button is the way in each month.

- [October 2026 timeline](https://www.hackmageddon.com/2026/10/05/october-2026-cyber-attacks-timeline/): 454 rows, saved as `tmp/breach-dataset/raw/hackmageddon-oct.csv`
- [November 2026 timeline](https://www.hackmageddon.com/2026/11/03/november-2026-cyber-attacks-timeline/): 1,372 rows, saved as `tmp/breach-dataset/raw/hackmageddon-nov.csv`

Both have the same 13 columns as December, every row's reported date falls in its month, and no ID repeats.

Finding for later decision points: Hackmageddon's coverage of leak-site claims changed between October and November, so its row counts don't compare across months.

| Month | Rows | Technique "Ransomware" | Actor marked "(claimed)" | ransomware.live postings |
| --- | --- | --- | --- | --- |
| October | 454 | 43 | 43 | 1,057 |
| November | 1,372 | 741 | 744 | 1,237 |
| December (1 to 10) | 628 | 502 | 495 | 695 |

November 16 alone has 174 rows. The sheets are not yet merged into `incidents.csv`; that belongs with [Decide how to treat months without hand tags](13-oct-nov-without-hand-tags.md).

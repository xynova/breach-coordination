---
title: Show October and November confirmed incidents on the dashboard
type: task
milestone: We have October to December scored the same way
status: closed
claimed_by: hector
blocked_by: [30-merge-oct-nov-hackmageddon]
---

## Question

How does the dashboard take the rebuilt dataset, so October and November show their confirmed incidents, with page text that no longer says their Hackmageddon sheets are missing?

Context: approved by the user on 12 December 2026. The dashboard is shared with the whole organisation. Builds on [Merge October and November Hackmageddon into the dataset](30-merge-oct-nov-hackmageddon.md).

## Answer

Done on the dashboard ([December breach coordination test](https://claude.ai/artifact/W3yCEobPbDYq9eadVKHyFn), page version 65, incidents data version 6). The rebuilt `incidents.csv` replaced the old file. The confirmed-incidents figure and the countries card's confirmed paragraph and pie now show for every month; only the cards about the NemesIIS patch, Australia from 8 December and suppliers stay December-only. The month note, the claims card and the method section no longer say October and November are waiting on Hackmageddon, and the method section explains the merge and the rule.

Expected figures from the file (claims, advisories, confirmed): October 1,043, 34, 407 (was 1,047 claims and 10 confirmed); November 1,368, 78, 607 (was 1,235 and 2); December 708, 38, 99 (was 719 claims and 97 confirmed). December's headline confirmed per day moves from 10.0 to 10.1 before 8 December and from 9.0 to 9.3 after. The page's own check had not run on version 65 when this was closed; nobody had the page open.

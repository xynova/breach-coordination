---
title: Merge October and November Hackmageddon into the dataset
type: task
milestone: We have October to December scored the same way
status: closed
claimed_by: hector
blocked_by: []
---

## Question

How does the build bring Hackmageddon's October and November rows into `incidents.csv`, with claim status from the text rule alone and December's hand corrections in their own marked column?

Context: [Decide how to treat months without hand tags](13-oct-nov-without-hand-tags.md) settled that every month is scored on the rule alone. The sheets are in `tmp/breach-dataset/raw/` (see [Get Hackmageddon's October and November sheets](11-get-hackmageddon-oct-nov.md)). The build currently reads only the December sheet, and only matches ransomware.live claims against Hackmageddon for December.

## Answer

Done in `tmp/breach-dataset/build.py`; `incidents.csv` rebuilt on 12 December 2026 (4,382 rows). The dashboard still has the earlier file.

- The build reads all three Hackmageddon sheets. October and November rows carry `hackmageddon-2026-10#ID` and `hackmageddon-2026-11#ID`; December keeps `hackmageddon#ID`, which the hand tags are keyed on.
- `claim_only` and `entry_vector` come from the text rule for every month. December's hand corrections sit in `claim_only_hand` (3 rows: the Alduin batch and the two Nestle claims) and `entry_vector_hand` (empty: the hand tags agree with the rule there).
- A ransomware.live claim is dropped as a duplicate when a Hackmageddon row has the same victim name within 31 days, in any month (before: December only, any date).
- The name compare no longer cuts at the first full stop ("www.pierrefeu.fr" had become "www"); it cuts a web address to its name, drops text after " (" or " - ", and never matches masked names. This dropped two wrong December merges (masked "G..." and "H...n" with G.SKILL and H.J. Langdon) and one wrong stolen-data size, and caught real duplicates it had missed, "Nestle - Partial" among them.

| Month | Rows before | Rows after | Hackmageddon confirmed | Hackmageddon claims | ransomware.live claims added |
| --- | --- | --- | --- | --- | --- |
| October | 1,057 | 1,484 | 398 | 22 | 1,021 |
| November | 1,237 | 2,053 | 606 | 688 | 680 |
| December | 853 | 845 | 99 (was 97) | 491 (was 493) | 217 (was 225) |

December's tests moved slightly: confirmed per day 10.0 to 10.1 before 8 December and 9.0 to 9.3 from 8 December. Known limit: a victim two groups claim within a month becomes one row (Home Instead: Anubis on 14 November, lockbit5 on 7 December).

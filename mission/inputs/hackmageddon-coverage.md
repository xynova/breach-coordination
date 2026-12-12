# Hackmageddon's leak-site coverage by month

From Claude, 11 December 2026, after downloading the October and November sheets (see [Get Hackmageddon's October and November sheets](../decision-points/11-get-hackmageddon-oct-nov.md)).

Hackmageddon records far more leak-site claims from November onwards than in October, so its row counts don't compare across months.

| Month | Hackmageddon rows | Technique "Ransomware" | Actor marked "(claimed)" | ransomware.live postings |
| --- | --- | --- | --- | --- |
| October | 454 | 43 | 43 | 1,057 |
| November | 1,372 | 741 | 744 | 1,237 |
| December (1 to 10) | 628 | 502 | 495 | 695 |

- Hackmageddon counts come from `tmp/breach-dataset/raw/hackmageddon-*.csv`; ransomware.live counts come from `tmp/breach-dataset/monthly-claims.csv`.
- November 16 alone has 174 Hackmageddon rows, the largest single day across the three months.
- Unconfirmed: why the coverage changed. The sheets don't say, and nothing in the posts was checked for a note on method.

Claude's reading, not yet checked against the merged data: in October, a merged dataset would get most of its leak-site claims from ransomware.live, but in November and December it would get them from Hackmageddon. Hand tags and claim overrides keyed by Hackmageddon ID would then reach a different share of claims each month.

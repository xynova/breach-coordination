# Which date puts a listing in a month (11 December 2026)

ransomware.live's `/v2/victims/<year>/<month>` groups listings by `attackdate`, the date the group gives. The dashboard uses `discovered`, when the listing was posted.

| File | Listings | Posted in the same month | Posted later |
| --- | --- | --- | --- |
| October | 1,104 | 991 | 104 in November, 9 in December |
| November | 1,196 | 1,113 | 83 in December |
| December | 590 | 590 | 0 |

So about 7 to 9% of a month's listings are posted the next month. Mixing the two dates makes months overlap. December is also a part month (10 days on 11 December), so counts need per-day rates or a partial label.

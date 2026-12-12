---
title: Build a group profile table with dates active and known methods
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: []
---

## Question

For the thirty groups with the most claims from October to December 2026, when did each start and last post on its leak site, how many posts a month does it make, and which attack methods do published reports tie to it?

Sources: ransomware.live's group list (tracking start date, MITRE techniques, tools) and each group's full posting history (one API call a minute).

## Answer

**Most of this quarter's volume comes from young leak sites.** Of the 30 busiest groups (2,226 posts from 1 October to 10 December 2026), 16 first posted in 2026 and made 43% of the posts; 8 first posted since September 2026 and made 29%. Seven groups have posted for three years or more (Everest since September 2021, Qilin since October 2022, Play since November 2022, medusalocker, Akira, rhysida, INC Ransom) and made 29%.

| Group | Posts Oct to 10 Dec | First post | Months posting | Posts a month |
| --- | --- | --- | --- | --- |
| N0n | 384 | 18 Sep 2026 | 2.7 | 147 |
| The Gentlemen | 322 | 9 Sep 2025 | 15 | 82 |
| Qilin | 255 | 8 Oct 2022 | 50 | 53 |
| INC Ransom | 134 | 9 Aug 2023 | 40 | 27 |
| SilentRansomGroup | 77 | 6 May 2025 | 19 | 12 |
| Akira | 74 | 26 Apr 2023 | 44 | 39 |

The first post is the leak site's start, not the people's: a rename starts the clock again (lockbit5 is a new LockBit site). Three of the thirty stopped posting in November (PixelLeaks, settra, krybit).

**How they get in, as published reports say:** ransomware.live lists methods for 14 of the 30 groups. Stolen or bought logins (9 groups), phishing (7), unpatched internet-facing systems (6), remote access such as VPN or RDP (3), USB drives (2), infected websites (1). How they take data out: file transfer tools and uploads to cloud storage (5 each); the tools named most are AnyDesk (7 groups), Rclone and WinSCP (5 each), MEGA and WinRAR (3). These describe each group in general, not any one attack. The 16 groups without a list include all the newest ones, so their methods are unknown.

Supporting files, in tmp/breach-dataset: group-profiles.csv, fetch/rl_groups.py, build_profiles.py; method in README.md under "Group profiles".

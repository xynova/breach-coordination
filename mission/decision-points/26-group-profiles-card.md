---
title: Add a group profiles card to the dashboard
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: [24-group-profiles]
---

## Question

How does the dashboard show, beside each group's claims, when it started posting, how fast it posts, and how published reports say it gets in?

## Answer

A card titled "Many of the busiest groups are new leak sites, and little is known about how they get in" sits after the sectors card, in dashboard version 41. Its lead is computed from the data: 16 of the 30 busiest groups first posted in 2026 and made 43% of those groups' posts from 1 October to 10 December; 7 have posted for three years or more; published reports describe the methods of 14 groups, and 14 of the 16 that started this year have none. Below it, a table of the 30 groups: posts this quarter, first post, months posting, posts a month, busiest month, how they get in and tools named, with "Not listed" where ransomware.live has nothing. The card covers the whole quarter and doesn't change with the month picker; its note says so.

Data: the dataset group_profiles (group-profiles.csv, uploaded 11 Dec 2026). The page's own check had not yet run on version 41 when this was closed; it runs the next time the page is opened.

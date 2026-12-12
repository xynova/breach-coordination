---
title: Build a law-enforcement actions table from the Justice Department feed
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: [22-law-enforcement-by-group]
---

## Question

Which US Justice Department actions from 2025 to 2026 concern ransomware or data-extortion groups, with the group, the person's nationality, the kind of action, and the event and announcement dates?

## Answer

From 1 January 2025 to 10 December 2026 the Justice Department announced **23 steps** against ransomware or extortion actors, in 37 releases about them (74 releases mention ransomware at all; the rest are resignations, round-ups and money-laundering cases). A step is one announcement: 8 guilty pleas, 6 sentences, 3 extraditions, 3 charges, 2 seizures, 1 arrest. One defendant moving from extradition to sentence counts as several steps.

**Almost none touch the groups active now.** Of the twelve groups with the most claims from October to December 2026 (1,595 claims between them), one has a step: INC Ransom, through a Kazakh member of the "8-Digits Team", an affiliate of INC and Lynx, extradited from Italy on 16 November 2026 (134 claims). Akira is only mentioned, as one of the brands used by the organisation a Latvian negotiator worked for (sentenced 4 May 2026). N0n, The Gentlemen, Qilin, SilentRansomGroup and the rest have none. The steps fall on groups that no longer post: BlackCat (3), Ryuk (3), Nefilim (3), Conti (2), Phobos (2), Royal and BlackSuit, Karakurt, LockerGoga, MegaCortex, Ransom Cartel, Black Basta.

**Nationalities named:** Ukrainian 5, Armenian 3, Russian 2, American 2, and one each Iranian, Latvian, Belarusian, Israeli and Kazakh. Nine steps name none in the "X national" form; several of those are US residents (the BlackCat negotiators, a Massachusetts student, a North Carolina man, a Florida remediation-company owner).

**Dates:** only the announcement date is recorded. The arrest or charge date is in the text in too many forms to parse reliably, and the Strategy says no field is filled from a guess.

**Limits:** US federal actions only. Arrests by other countries (the source of the earlier Qilin lead) and sealed cases are not in the feed.

Supporting files, in tmp/breach-dataset: law-enforcement-actions.csv, law-enforcement-by-group.csv, fetch/doj.py, build_actions.py; method in README.md under "Law-enforcement actions".

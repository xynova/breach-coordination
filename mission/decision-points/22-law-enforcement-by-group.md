---
title: Find sources for law-enforcement actions by group
type: research
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: []
---

## Question

Which public sources list arrests, charges, sanctions and takedowns against ransomware and extortion groups, by group and date, and how far back and how completely do they go?

## Why

The user asked how many attackers are caught compared with attacks, where they operate from, and which groups they claim. Groups are already in the data; attacker countries are named in only 9 of December's 628 Hackmageddon rows; arrests appear in none. A per-group ratio (people charged or arrested against the group's claims, over a year or more) needs a source of law-enforcement actions.

## Answer

No ready-made dataset of arrests by group exists publicly; one has to be built. Start with the US Justice Department's JSON press-release API (complete for US charges, extraditions and sentencings, current to 9 Dec 2026, but it must be paged in full and filtered locally), then the Europol, Eurojust and UK NCA feeds, with The Record to fill in group names and nationality. ransomware.live's "seized" flag (since 22 Aug 2026) gives takedowns. Full findings: [Law-enforcement action sources](../inputs/law-enforcement-sources.md).

Findings later decision points need:

- Of the twelve most active groups (2,989 claims across 114 groups from 1 October to 10 December), only Qilin, INC Ransom and Akira show any 2025 to 2026 action, each a single person, and for INC and Akira an affiliate or multi-brand negotiator rather than a core operator. The two busiest, N0n (384 claims) and The Gentlemen (322), show none.
- A ratio has to keep event date and announcement date apart (the Qilin arrest was in May, announced in October), separate operators from affiliates and enablers, and use an alias table for rebrands.
- Meurs et al. (2024) built the same design, law-enforcement actions matched to leak-site victims; their data is on request from the authors.
- The "none found" results come from one or two searches per group, not a full pass over the DOJ data.

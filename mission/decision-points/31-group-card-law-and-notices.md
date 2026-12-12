---
title: Add law-enforcement actions and notice confirmations to the group profiles card
type: task
milestone: We have October to December scored the same way
status: closed
claimed_by: hector
blocked_by: []
---

## Question

How does the group profiles card show, beside each group's age and claims, how many of its claims a notice confirms and what US law-enforcement action has been taken against it?

Context: asked by the user on 12 December 2026 after seeing the combined view in chat. Data: `tmp/breach-dataset/law-enforcement-by-group.csv` and `confirmed_by_notice` in `incidents.csv`. Builds on [Add a group profiles card to the dashboard](26-group-profiles-card.md).

## Answer

Done on the dashboard ([December breach coordination test](https://claude.ai/artifact/W3yCEobPbDYq9eadVKHyFn), page version 53). The group profiles card has two new columns, "Confirmed by a notice" and "US law enforcement since 2025" (the kinds of action and the latest date, or "None found"), and two new sentences under its lead, computed from the data: how many of the 30 busiest groups US law enforcement has acted against since January 2025 and which (expected: 1, INC Ransom), how many of their claims a notice confirms (expected: 11), and the groups with a US case but no claims this quarter (expected: 13, from Black Basta to Ryuk). The card's note says the law-enforcement figures cover US federal press releases only.

Data: the new dataset law_by_group (law-enforcement-by-group.csv, uploaded 12 Dec 2026) and confirmed_by_notice in incidents. Groups are matched by name with case and punctuation ignored. The page's own check had not run on version 53 when this was closed; it runs the next time the page is opened.

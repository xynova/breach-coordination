---
title: Decide what counts as confirmed
type: research
milestone: We have a December dataset with the five tests on the dashboard
status: closed
claimed_by: hector
blocked_by: []
---

## Question

Which rows count as confirmed incidents rather than claims or advisories?

## Answer

A row is confirmed when `claim_only` = no and `advisory` = no. `claim_only` is a leak-site or forum listing with no word from the victim (a phrase rule plus 15 hand overrides by Hackmageddon ID); `advisory` is a vendor advisory naming no victim. December 1 to 10: 817 rows, 688 claims, 38 advisories, 92 confirmed.

---
title: Add a CISA KEV column
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: []
---

## Question

For rows that name a CVE, is it in CISA's Known Exploited Vulnerabilities list, and when was it added?

## Answer

incidents.csv now has `cves`, `kev_added` and `kev_ransomware`, from CISA's catalogue of 10 December 2026 (1,825 entries, saved in tmp/breach-dataset/raw/kev/). Nine December rows name 12 CVEs; 9 of those CVEs are in KEV. All nine rows are advisories with no named victim, so KEV describes flaws, not victims. The dashboard's incidents dataset was updated to the rebuilt file; nothing else in it changed.

Findings later decision points need:

- NemesIIS (CVE-2026-142748) went into KEV on 9 December, the day after Microsoft's patch, marked **Known** ransomware campaign use, with a federal due date of 12 December. CISA lists it as a .NET Framework code injection in ASP.NET's dynamic compilation, reached through IIS. The dashboard's note that Hackmageddon saw exploit attempts with no confirmed exploitation is now behind CISA's listing.
- CISA added six CVEs on 9 December: NemesIIS (the only one marked Known ransomware use), two F5, Cisco Secure Email Gateway, WhatsApp and the Linux kernel. Ping Identity PingIDM (two CVEs) went in on 4 December.
- KEV additions per month: 36 in October, 44 in November, 15 in December to the 10th. That is about 1.2, 1.5 and 1.5 a day, so December's KEV pace is not unusual. A candidate input for [Decide what goes into the monthly score](14-monthly-score.md).
- Three CVEs (Veeam's two and Ivanti ITSM's) are not in KEV yet.
- Afterwards, at the user's request, the dashboard's method note was updated (version 11) to say CISA confirmed NemesIIS exploitation on 9 December with known ransomware use, and that no victim in the data names it as the way in.

## Input so far

- [Perplexity source scan](../inputs/perplexity-source-scan.md), brought by Claude at the user's request; only the SEC, OAIC and RansomLook items were searched, the rest is unverified

---
title: Add attack types and stolen data from the notices
type: task
milestone: We can check claims against regulator notices and company filings
status: closed
claimed_by: hector
blocked_by: []
---

## Question

What kinds of attack hit the confirmed incidents, and what kinds of data did the attackers take, as far as the notices say?

Sources: Hackmageddon's attack type for confirmed incidents; the notice letters California publishes, which must list the types of personal information involved; the HHS records (health data, people affected); ransomware.live's data size where a group states one.

## Answer

The notices rarely name the attack, and when they do it is mostly not ransomware. Of the 252 notices from 1 October to 11 December 2026, 153 say only that someone got in without permission. The rest name phishing or a hacked email account (21), social engineering (15), a software flaw (15), a vendor or supplier (12), ransomware (10, seven of them from Washington's own field), an insider or a mistake (8), stolen logins (5), a network outage (5) or malware (2). Twenty say nothing about how.

None of the notices behind the 21 matched rows says ransomware, although every leak-site row carries `attack_type` = ransomware. Dexcom, posted as a ransomware claim, told its customers an attacker got in by social engineering and downloaded files. So `attack_type` on a leak-site row means the group runs a ransomware leak site, not that the victim confirmed encryption.

Among confirmed incidents, Hackmageddon's attack types for December are data theft 57, disruption 17, ransomware 13 and 10 others. The split barely moves after the patch: ransomware is 11 of 70 from 1 to 7 December and 2 of 27 from 8 to 10 December.

Stolen data, from the 86 California letters whose data list can be read:

| Data type | Letters | Share |
| --- | --- | --- |
| Name | 62 | 72% |
| Social Security number | 42 | 49% |
| Contact details | 35 | 41% |
| Date of birth | 28 | 33% |
| Government ID (driver's licence, passport) | 19 | 22% |
| Medical information | 19 | 22% |
| Financial account | 15 | 17% |
| Health insurance | 14 | 16% |
| Login credentials | 12 | 14% |
| Payment card | 9 | 10% |

The other 68 California letters can't say what was taken: 47 sample letters leave the list as a mail-merge field or blank, 17 are wholly or partly scanned images, and 4 use fonts that can't be decoded. All 51 HHS reports concern health data (10.6 million people in all). Washington gives no data types.

Groups state a data size on 402 rows; the median is 100 GB (December 80 GB over 65 rows), and 8 rows say "Encrypted Only".

What changed in the dataset (tmp/breach-dataset):

- `confirmations.csv` gained `attack`, `data_types` and `tagged_from`.
- `incidents.csv` gained `notice_attack` and `notice_data_types` (every matched notice's tags), plus `data_size` and `data_size_gb` from ransomware.live.
- New scripts: `fetch/ca_letters.py` (letters into `raw/ca-letters/`), `pdftext.py` (PDF text with the standard library) and `notice_text.py` (the tags). The README explains each.

The tags come from keywords, checked by reading a sample of letters; denials such as "did not include your Social Security number" are dropped before tagging. The shared dashboard is unchanged: it still reads the incidents file uploaded at 11:24 UTC.

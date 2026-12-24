# Cyber incident dataset, 1 October to 13 December 2026

One row per incident, built to test whether the December activity looks coordinated and to compare months. `incidents.csv` holds 1 October to 13 December 2026: each month merges Hackmageddon's sheet for that month with the ransomware.live claims Hackmageddon lacks, then adds the incidents two news trackers list that neither has: CyberSecurity Hunter (Australia and New Zealand) and Skylance's incident briefings (worldwide, mostly company notices). `month` is the first column, and `analyse.py` runs its tests on December alone.

Every month is scored the same way: `claim_only` and `entry_vector` come from a text rule, never from a hand tag. Hackmageddon's coverage of leak-site claims changed between months (43 in October, 744 in November), so Hackmageddon's own row counts don't compare across months; ransomware.live's do.

## Getting the data again

The tables in this repo were built from downloads made on 14 December 2026. The downloads themselves are not in the repo: every source is public, and the steps below fetch it again into `raw/`, which git ignores. The sources keep changing, so a fresh download gives slightly different numbers from the committed tables.

To have an agent do it, open this folder in Claude Code and say:

> Read README.md and follow "Getting the data again": download every source into raw/ in the order given, then run the build steps. Ask me before you open a browser for the Hackmageddon sheets.

It needs Python 3 (standard library only), curl, and about 300 MB of disk. The scripts wait between requests where a source limits them, so the whole download takes about two hours.

### 1. Download with the scripts

```sh
mkdir -p raw/backfill raw/kev
# ransomware.live victims by month (one call a minute)
for m in 08 09 10 11; do curl -sf -o raw/backfill/rl-2026-$m.json https://api.ransomware.live/v2/victims/2026/$m; sleep 61; done
curl -sf -o raw/rl-2026-12.json https://api.ransomware.live/v2/victims/2026/12
curl -sf -o raw/kev/kev.json https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
python3 -I fetch/sec.py 2026-10-01 2026-12-14  # EDGAR 8-K search and filing texts -> raw/sec/
python3 -I fetch/ag.py                  # California and Washington AG notice lists -> raw/ag/
python3 -I fetch/hhs.py                 # HHS breach portal open cases -> raw/hhs/
python3 -I fetch/ca_letters.py 2026-10-01 2026-12-13  # California's sample notice letters -> raw/ca-letters/ (about 25 minutes)
python3 -I fetch/doj.py 2025-01-01      # Justice Department press releases on ransomware or extortion -> raw/doj/ (about 35 minutes)
python3 -I fetch/rl_groups.py 30        # ransomware.live group list and the 30 busiest groups' posting histories -> raw/rl-groups/ (about 30 minutes)
python3 -I fetch/csh.py 2026-10-01      # CyberSecurity Hunter's "Data breaches" feed, page by page -> raw/news/csh/
python3 -I fetch/skylance.py 2026-10-01 2026-12-13  # Skylance's English incident briefings -> raw/news/skylance/ (about 25 minutes)
python3 -I fetch/articles.py 2026-12-01 2026-12-13  # the news report behind each December confirmed incident with no entry vector -> raw/articles/ (needs incidents.csv from step 3, so run it after build.py, then run build_entry.py; about 5 minutes)
python3 -I fetch/hygiene.py                # each confirmed victim's web domain and its public DNS records -> raw/hygiene/ (needs entry_vector_full from build_entry.py; about 10 minutes)
```

The SEC asks every client to name a contact in its requests. Before running `fetch/sec.py`, set the `SEC_UA` environment variable to a client name and your own email address.

### 2. Save Hackmageddon's sheets from a browser

Hackmageddon refuses scripted requests for its sheets (HTTP 403), so these three files come from a real browser. Open each month's timeline post, press its "CSV export" button, and save the file under the name shown. An agent can do this with Playwright.

| Month | Timeline post | Save as |
| --- | --- | --- |
| October | https://www.hackmageddon.com/2026/10/05/october-2026-cyber-attacks-timeline/ | `raw/hackmageddon-oct.csv` |
| November | https://www.hackmageddon.com/2026/11/03/november-2026-cyber-attacks-timeline/ | `raw/hackmageddon-nov.csv` |
| December | https://www.hackmageddon.com/2026/12/02/december-2026-cyber-attacks-timeline/ | `raw/hackmageddon-sheet.csv` |

On 14 December the sheets had 454, 1,372 and 916 rows. Hackmageddon keeps adding rows to the current month, including late rows for earlier days, so a later December sheet will be longer. It also renumbers rows when it inserts one, so `build.py` checks that each hand-tagged ID still names the victim it was tagged for (`HAND_TARGETS`) and stops if not.

### 3. Build the tables

```sh
python3 -I build_confirmations.py       # raw/sec/ + raw/ag/ + raw/hhs/ + raw/ca-letters/ -> confirmations.csv
python3 -I build.py                     # raw/ + raw/news/ + confirmations.csv -> incidents.csv
python3 -I build_entry.py               # raw/news/skylance/ + raw/articles/ + confirmations.csv -> entry_vector_full and entry_unknown_why in incidents.csv
python3 -I build_hygiene.py             # raw/hygiene/ -> hygiene-by-group.csv (email and remote-access settings, silent victims against those who named the way in)
python3 -I analyse.py > report-data.md  # the five tests
python3 -I build_months.py              # raw/backfill/ + raw/rl-2026-12.json -> postings-by-month.csv, monthly-claims.csv
python3 -I build_actions.py             # raw/doj/ + postings-by-month.csv -> law-enforcement-actions.csv, law-enforcement-by-group.csv
python3 -I build_profiles.py            # raw/rl-groups/ + postings-by-month.csv -> group-profiles.csv
python3 -I build_coordination.py        # postings-by-month.csv -> coordination-tests.csv, coordination-pairs.csv, shared-victims.csv
```

### What the 14 December downloads held

ransomware.live's December file (`rl-2026-12.json`) had 726 rows. CyberSecurity Hunter's feed had 107 items from 1 October to 13 December, and `build.py` added the 59 that no other source had. Skylance's sitemaps listed 871 English briefings dated 1 October to 13 December; 487 are notices or reported incidents that name an affected organisation, and `build.py` added the 341 that no other source had (none in October, 98 in November, 243 in December). IronSights refused with HTTP 429 and is not included. The October and November Hackmageddon sheets have the same columns as December and are merged into `incidents.csv`; their rows carry `hackmageddon-2026-10#ID` or `hackmageddon-2026-11#ID` in `source`, because each sheet numbers its rows from 1. December rows keep `hackmageddon#ID`.

The mission that planned and tracked this work, with every decision and a timestamped log, is in `mission/`.

## Columns that differ from the plan

- `country_note`: where the country came from, when the source gave none. Empty when the source states it (4,422 rows). `build_country.py` fills the rest from evidence the row already carries, and the first rule that applies wins: `name withheld` (the leak site masks the victim, 105 rows, country stays `UNKNOWN`), `many organisations` (everyone running a product or a kind of user, such as "Organizations running PAN-OS", 59 rows, country `MULTIPLE`), `read from briefing` (a Skylance briefing's facts or body name one country, 64), `read from summary` (an address, a "based in" phrase or "a German company" in the summary, 36), `read from web address` (a country ending such as `.de`, 1), `region only: Europe` and similar (11, country stays `UNKNOWN`), and `not stated` (326). Country names that describe the attacker ("a North Korean campaign", "China-linked") are not read as the victim's.
- `claim_only`: `yes` when the only evidence is a leak-site or forum listing and the victim has not confirmed anything. On Hackmageddon rows it comes from a text rule: the summary says the group lists the victim on its leak site, or the actor is marked claimed and the victim has not commented. Filter on `no` for test 5.
- `claim_only_hand`: December's hand correction (`CLAIM_OVERRIDE` in `build.py`), filled only where it differs from the rule: 2 rows, the Alduin leak-site batch and The Cabal's Nestle claim, which a person reading them called claims. A third, Emperador's Nestle claim, was dropped on 14 December: Hackmageddon's row now says Nestle confirmed attackers got in. Not used in any score.
- `entry_vector`: taken only from Hackmageddon's technique field and the summary text. Claim-only rows are always `unknown`.
- `entry_vector_hand`: December's hand-corrected entry vector (from `CLAIM_OVERRIDE` and `SUPPLIER`), filled only where it differs from `entry_vector`. Empty on 14 December 2026: the hand tags agree with the rule.
- `entry_vector_full`, `entry_unknown_why`, `entry_read_from`: `build_entry.py` reads the longer text behind each confirmed incident whose summary gives no entry vector: a Skylance briefing's vector line, the attack tags `build_confirmations.py` read from the nearest official notice, or the news report the row links to (`raw/articles/`, December only). In a news report only sentences about how access was gained count, and sentences that give advice or speculate are skipped. `entry_vector_full` is the vector after that reading (the same as `entry_vector` wherever the summary named one). For a confirmed incident still unknown, `entry_unknown_why` says why: `still investigating`, `not disclosed` (the victim has not said, or declined to comment), `not stated` (the report is silent) or `not read` (no full report could be read). Only these facts are stored, never the reports' wording.
- `hm_initial_access`: Hackmageddon's MITRE code, kept for reference only. In 87 of 91 groups every row carries the same code, so it records the group's usual method, not evidence about the victim.
- `cves`: CVE ids named in the summary. `kev_added` is the earliest date CISA added one of them to its Known Exploited Vulnerabilities list (`raw/kev/kev.json`, catalogue of 11 December 2026), and `kev_ransomware` is `Known` when CISA marks any as used in ransomware campaigns. Only advisory rows name CVEs, so these columns describe flaws, not victims.
- `supplier_name`: tagged by hand in `build.py` (`SUPPLIER`), December only; October and November rows were not read by hand. "victim is the vendor" means the breached company is itself the supplier.
- `group_status`: `claimed` (the group's own claim), `attributed` (a vendor or press attribution) or `n/a`.
- `second_source`: on Skylance rows, the primary source the briefing cites (the company's own notice or a news report). Empty elsewhere.
- `source_status`: a news tracker's own status for the row. CyberSecurity Hunter says `Confirmed`, `Media report, unconfirmed` or `Alleged by threat actor` (the last is a leak-site claim, so `claim_only` is `yes`); Skylance says `Official Notice` or `Reported Incident`. Both count as confirmed incidents here, because the victim or the press has spoken.
- `notice_sources`, `notice_date`, `notice_gap_days`, `notice_url`: the official notices or filings in `confirmations.csv` that name the victim within 90 days of the row's date, either way. Names match when they are the same after cleaning (lower case, no brackets, domain ending or legal suffix, at least 5 characters) or when every word of one is in the other, with two or more shared. `notice_sources` lists every matching source; the other three describe the nearest notice, and the gap is notice date minus row date. A leak-site claim with a match is no longer `claim_only`, and `confirmed_by_notice` is `yes` on it. `build.py` re-matches on every run, so late notices confirm older claims. On 14 December 2026, 46 rows matched: 23 claims (6 in December) and 23 rows already confirmed.
- `notice_attack`, `notice_data_types`: the `attack` and `data_types` tags of every matching notice (see `confirmations.csv` below). They describe what the notices say, and sit beside `attack_type`, which is Hackmageddon's technique for its rows and `ransomware` for every ransomware.live row, because the group runs a ransomware leak site, not because the victim says files were encrypted.
- `data_size`, `data_size_gb`: the size of stolen data the group states on its ransomware.live post, as written and in GB when it gives a number and unit. Hackmageddon rows take it from a ransomware.live post with the same victim name. 487 rows give a size; "Encrypted Only" (4 rows) means the group claims no theft.

## confirmations.csv

One row per official notice or filing that names a breached organisation, kept apart from `incidents.csv` so a claim is never counted as confirmed by accident; `build.py` ties a claim to a notice only by the rule under `notice_sources` above. Columns: `source`, `notice_date`, `organisation`, `ticker`, `detail` (the sentence that says what happened), `people_affected`, `url`, `attack`, `data_types`, `tagged_from`.

`attack` and `data_types` hold semicolon-separated tags from a fixed list (in `notice_text.py`); a blank means the notice does not say. `tagged_from` says where they came from:

- California: the sample letter the attorney general publishes for each report, read by `pdftext.py` (standard library only). Attacks come from the "What Happened?" section and data types from "What Information Was Involved?"; without those headings, only sentences saying information was involved or accessed are read. Clauses that deny ("did not include your Social Security number") are dropped first. `tagged_from` flags the letters whose data list cannot be used: 49 samples leave it as a mail-merge field or blank, 7 are scanned images, 10 more have an image page where the list should be and 4 use fonts that cannot be decoded. That leaves 92 of 162 with a readable list.
- Washington: the `cyberattacktype` field (Ransomware, Phishing, Malware). "Other" or blank on a cyberattack or unauthorised access becomes `unauthorised access`. Washington gives no data types.
- HHS: every report is about protected health information, so `data_types` is `medical information`; `attack` is `phishing or email account` when the breached information was in email, otherwise `unauthorised access`.
- SEC: the 2,500 characters after the item heading.

The tags are found by keyword, not read by a person: a letter's wording can still slip past them, so check the letter (`url`) before quoting one.

- `sec-8k-item-1.05` and `sec-8k-item-8.01`: 8-K filings where the text under that item says the company found an incident. EDGAR full-text search finds candidates with four phrases; merger agreements and risk text that deny an incident are dropped. 1 October to 14 December 2026 gave 10 filings.
- `ca-ag`: California attorney-general notices by reported date (162 from 1 October to 13 December). The export gives breach dates but no counts.
- `wa-ag`: Washington attorney-general notices by date submitted, with cause, industry and Washington residents affected (38). Washington publishes weeks late: December has 1 so far.
- `hhs-ocr`: HHS breach portal reports (US healthcare, 500 or more people), hacking and unauthorised access only, by submission date, with people affected (102). The portal has no API: `fetch/hhs.py` presses its "Export as CSV" button. Its newest report is from 13 November 2026, so late November and December are empty for now.
- Maine's public breach database has been offline since late 2026 (the attorney general cites abuse of the reporting system), so Maine is not included.

## Claims by month

`postings-by-month.csv` holds every ransomware.live listing posted from 1 October to 13 December 2026, one row each, with `month` taken from the posting time (`discovered`). `monthly-claims.csv` sums it per month. ransomware.live's monthly files go by the attack date the group gives, and about one listing in twelve is posted the next month, so `build_months.py` reads the August to December files and drops duplicates. The December-only file (`raw/rl-2026-12.json`, 726 rows) misses 108 December posts filed under earlier attack dates, so `build.py` reads every monthly file the same way for `incidents.csv` and `ransomware-live-postings.csv` (835 December posts).

## Law-enforcement actions

`law-enforcement-actions.csv` lists every US Justice Department press release from 1 January 2025 to 13 December 2026 that mentions ransomware, cyber extortion, data extortion or a leak site: 90 releases, read from the department's press release feed on 11 and 14 December (38,948 and 39,048 releases; two with no date were skipped each time). The feed's pages shift while a pass reads them, so each pass missed releases the other found; `raw/doj/matches.jsonl` holds both passes with duplicates dropped, and a single new pass will find fewer. `primary` marks the 48 whose title is about ransomware or extortion; the rest are resignations, annual round-ups and money-laundering cases that mention it in passing. `case` joins releases that announce the same step, because two offices often publish the same news: the 48 come to 28 steps. A step is one announcement (charged, extradited, pleaded guilty, sentenced, seized), so one defendant moving from extradition to sentence counts three times.

`groups` is the group a step is about: named in the title, or, when the title names none, the group the body names most. `mentioned` holds groups named in passing, such as the other brands a defendant's organisation used. `nationalities` are the words written before "national" or "citizen"; they are usually the defendant's, but nine of the 28 steps name none (the BlackCat negotiators, for example, are called "Americans"), and "American" can be a co-defendant's.

`law-enforcement-by-group.csv` sets each group's steps beside its ransomware.live claims from 1 October to 13 December 2026, matching names as ransomware.live writes them (`INC Ransom` and `incransom` are one group, and so are ALPHV and BlackCat). It covers US federal actions only: arrests or charges by other countries, and sealed cases, are not in it.

## Group profiles

`group-profiles.csv` describes the 30 groups with the most ransomware.live posts from 1 October to 10 December 2026, from ransomware.live's group list and each group's full posting history (read 11 December 2026). The columns are explained at the top of `build_profiles.py`. `first_post` and `months_posting` measure the life of a leak site, not of the people behind it: a group that renames starts again from zero (`lockbit5` is a new LockBit leak site, for example). `initial_access`, `data_theft` and `tools` are the MITRE techniques and tools ransomware.live gathers from published reports, in plain words; they describe the group in general, not any one attack, and are listed for 14 of the 30 groups. A blank means unknown, not none.

## Coordination tests

`build_coordination.py` asks whether groups post in the same hour, or name the same victims, more often than chance, using the 3,128 ransomware.live posts in `postings-by-month.csv`. The method is at the top of the script.

- `coordination-tests.csv`: one row per way of running the timing test. The 45 groups with 20 or more posts form 990 pairs, which share 431 posting hours (UTC) against 339 to 349 expected by chance (p = 0.0005, the smallest 2,000 shuffles can show). Most of that excess sits in 33 hours in which four or more groups posted; without them the pairs share 311 hours against 280 to 289 expected (p = 0.03 with day shifts, 0.09 with week shifts). Those crowded hours do not look like ransomware.live catching up after a pause: on average 0.9 empty hours come before one, against 1.0 before other hours, and a crowded hour's posts spread over a median 36 minutes. So they are busy hours for many groups at once, for reasons the data cannot show. The `discovered_utc` times appear to be when ransomware.live's scraper saw each post: they bunch at about 20 and 50 minutes past the hour, and ransomware.live says only that it visits every leak site "several times a day" (its about page, read 14 December 2026). No single pair stands out after adjusting for testing 990 pairs (no q below 0.05).
- `coordination-pairs.csv`: the pairs with p below 0.05 in each run, before adjustment. With 990 pairs, about 50 would pass that by chance alone, so these are leads, not findings.
- `shared-victims.csv`: the 18 of 2,907 cleaned victim names that two or more groups posted. Inception and Vortex are the only pair that share more than one (ARTHREX and Henry Schein, each group first once). Five names were posted by a second group within a day, three of them involving N0n.

A shared hour or victim does not show that groups work together: a group may repost an old leak, make a false claim, or rent the same ransomware as another. These tests only say where to look; confirming a link needs evidence such as shared servers, code or stolen files.

## Known gaps

- Dates are reporting or leak-site posting dates, not attack dates.
- Hackmageddon adds rows days after they are reported: between the 11 and 14 December downloads it added 124 rows dated 10 December. The last few days of any download are undercounts, so confirmed incidents on recent days will rise.
- A ransomware.live claim is dropped as already in Hackmageddon when a Hackmageddon row has the same victim name, posted within 31 days. Names are compared in lower case with only letters and digits, a web address cut to its name (`homeinstead.co.uk` is `homeinstead`) and text after " (" or " - " dropped; masked names such as `A... F...` never match. So a few duplicates under different spellings may remain, and a victim two groups claimed within a month (Home Instead: Anubis on 14 November, lockbit5 on 7 December) becomes one row. N0n's anonymised "Company #N" rows may later reappear under a real name.
- `records_exposed` is parsed from summary text and takes the largest number it finds. Woolworths' 10,000,000 on 8 December is the seller KrimCo's claim, not a confirmed count.
- Sectors from ransomware.live are mapped onto ISIC letters in `RL_SECTOR`, and CyberSecurity Hunter's in `CSH_SECTOR` (`build_news.py`). Skylance rows have no sector.
- Skylance lists no October incidents here, 98 in November and 243 in the first 13 days of December, so its rows lift recent months more than earlier ones. Compare months of confirmed incidents with that in mind.
- News rows count as already present when another row has the same victim within 31 days: the same name, the name in brackets (`Retail Zoo (Boost Juice)` matches `Boost Juice`), one name starting the other (8 characters or more), or every word of one inside the other. The looser tests also need a shared country. Some duplicates under different names may remain.
- News rows are dated by publication day in UTC, as ransomware.live is. Origin Energy told the ASX on 14 December Sydney time, which was 13 December in UTC.
- Skylance's terms claim its text, so `build.py` keeps only facts from each briefing (organisation, date, country, badge, primary-source link) and stores none of its wording. Global briefings get a country from the "Affected organization" line, Japanese or Korean script in the name, or else the briefing's other facts and body (see `country_note`); 13 rows have none.
- 442 rows have no country (`UNKNOWN`): 105 with the victim's name masked, 11 that name only a region and 326 that give nothing to go on, mostly leak-site listings with no description. `build_country.py` reads only what each row carries and looks nothing up on the web.
- `hygiene-by-group.csv` compares victims who named the way in with victims who stayed silent, using public DNS read on 15 December 2026, not on the day of each breach. Each victim's domain comes from a link its row carries or from Clearbit's company autocomplete; a spot check of 45 matches found a few wrong ones. Only counts are kept: the per-victim domains and records stay in `raw/hygiene/`, which git ignores, because a list of named companies with weak settings would point attackers at them. No victim server is contacted, and no scan or Shodan data is used.

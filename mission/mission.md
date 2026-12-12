# Breach coordination mission

## Objectives

1. [major] A dataset that compares months, with a monthly score kept up to date, covering October to December 2026 and adding each new month as it comes
2. [major] A supported answer on whether December's incidents show coordination around 4 and 8 December (the NemesIIS patch), shown on the dashboard
3. [minor] A private dashboard with the five tests and the country breakdown

## Strategy

- Fill fields from evidence only: no field is filled from a default; Hackmageddon's MITRE column stays for reference
- Never count a claim as confirmed: a leak-site posting stays a claim until a notice or filing names the victim
- Record a source that can't be fetched as a gap; don't work around it
- Treat recent months as provisional and recalculate their scores on every rebuild, because confirmations arrive weeks or months late
- Prefer free sources that have an API or a bulk download

## Plan

1. We have a December dataset with the five tests on the dashboard (objectives 3) (reached)
   - [Decide what sets a row's entry vector](decision-points/01-entry-vector-rule.md)
   - [Decide what counts as confirmed](decision-points/02-what-counts-as-confirmed.md)
   - [Check whether the daily spikes show coordination](decision-points/03-daily-spikes.md)
   - [Publish the dashboard](decision-points/04-publish-dashboard.md)
   - [Add the country table and pies](decision-points/05-country-table-and-pies.md)
2. We can check claims against regulator notices and company filings (objectives 1, 2) (reached)
   - [Add SEC 8-K Item 1.05 filings](decision-points/06-add-sec-8k.md)
   - [Add state attorney-general breach notices](decision-points/07-add-state-ag-notices.md)
   - [Add the HHS breach portal](decision-points/08-add-hhs-breach-portal.md)
   - [Add a CISA KEV column](decision-points/09-add-cisa-kev.md)
   - [Decide how a notice matches a claim](decision-points/10-match-notice-to-claim.md)
   - [Find sources for law-enforcement actions by group](decision-points/22-law-enforcement-by-group.md)
   - [Build a law-enforcement actions table from the Justice Department feed](decision-points/23-doj-actions-table.md)
   - [Build a group profile table with dates active and known methods](decision-points/24-group-profiles.md)
   - [Add attack types and stolen data from the notices](decision-points/25-attack-types-and-stolen-data.md)
   - [Add a group profiles card to the dashboard](decision-points/26-group-profiles-card.md)
   - [Apply the notice match to the dataset](decision-points/27-apply-notice-match.md)
3. We have October to December scored the same way (objectives 1)
   - [Get Hackmageddon's October and November sheets](decision-points/11-get-hackmageddon-oct-nov.md)
   - [Pull October and November from ransomware.live](decision-points/12-pull-ransomware-live-oct-nov.md)
   - [Decide how to treat months without hand tags](decision-points/13-oct-nov-without-hand-tags.md)
   - [Merge October and November Hackmageddon into the dataset](decision-points/30-merge-oct-nov-hackmageddon.md)
   - [Show October and November confirmed incidents on the dashboard](decision-points/32-publish-oct-nov-confirmed.md)
   - [Decide what goes into the monthly score](decision-points/14-monthly-score.md)
   - [Fix the Nestle triple count](decision-points/15-fix-nestle-triple-count.md)
   - [Show claims by month on the dashboard](decision-points/19-claims-by-month-view.md)
   - [Rebuild December from the complete posts file](decision-points/20-rebuild-december-complete-posts.md)
   - [Add a month selector and a truer title](decision-points/21-month-selector-and-title.md)
   - [Decide what a leak-site row's attack type should say](decision-points/28-leak-site-attack-type.md)
   - [Show attack types and stolen data on the dashboard](decision-points/29-attack-and-data-card.md)
   - [Add law-enforcement actions and notice confirmations to the group profiles card](decision-points/31-group-card-law-and-notices.md)
4. We have an answer on December coordination (objectives 2)
   - [Check the confirmed Australian incidents of 8 to 10 December](decision-points/16-au-confirmed-8-10-dec.md)
   - [Check 2027 Dataleaks' Australian health listings](decision-points/17-2027-dataleaks-au-health.md)
   - [Compare December against October and November](decision-points/18-december-against-oct-nov.md)

## Unknowns

- We can check claims against regulator notices and company filings: IronSights saved by hand from a browser; court filings (CourtListener) for records and vector; Have I Been Pwned (needs a paid key).

## Off-mission

None yet.

## Notes

Tracker: local markdown
Log: tmp/missions/breach-coordination/log.jsonl
Progress map: not built yet
This mission carries the work: the dataset, its scripts and the dashboard are built here, not handed off.
Data: tmp/breach-dataset/ (build.py, analyse.py, incidents.csv, README.md, raw/)
Dashboard: [December breach coordination test](https://claude.ai/artifact/W3yCEobPbDYq9eadVKHyFn) (shared with the whole organisation, so changes reach colleagues as soon as they are saved)
Terms: claim = leak-site or forum listing only; advisory = vendor advisory naming no victim; confirmed = neither.
Python standard library only; run scripts that read downloads with python3 -I, from outside raw/.

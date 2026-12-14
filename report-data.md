## Dataset

1355 rows: 916 from Hackmageddon, 171 extra from ransomware.live. 853 are claim-only, 46 are campaign or advisory rows with no named victim, 456 are victim-confirmed or press-reported incidents.

## Test 1: incidents per day

| day | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all rows | 96 | 136 | 94 | 186 | 32 | 44 | 100 | 91 | 138 | 194 | 121 | 82 | 41 |
| confirmed only | 28 | 35 | 36 | 45 | 14 | 13 | 37 | 35 | 34 | 77 | 62 | 32 | 8 |
| AU all | 0 | 0 | 3 | 7 | 1 | 1 | 5 | 6 | 3 | 13 | 4 | 3 | 2 |
| AU confirmed | 0 | 0 | 3 | 5 | 0 | 0 | 1 | 3 | 3 | 10 | 4 | 3 | 2 |

| group | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | active days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N0n | 2 | 44 |  | 12 |  |  | 26 |  | 41 | 24 | 1 |  | 1 | 8 |
| The Gentlemen | 8 | 7 |  | 27 |  |  |  |  |  | 26 | 20 | 1 |  | 6 |
| Qilin | 2 | 12 | 7 | 2 | 3 | 8 | 1 | 2 | 6 | 4 | 2 | 2 | 1 | 13 |
| M3rx |  |  |  | 32 |  |  |  |  |  | 1 |  |  | 1 | 3 |
| Alduin |  |  |  | 28 |  |  | 1 |  |  |  | 1 | 1 | 1 | 5 |
| 2027 Dataleaks |  |  |  |  |  | 8 | 5 | 2 | 3 | 4 | 7 |  |  | 6 |
| Vortex |  | 18 |  |  |  |  | 3 | 5 |  |  |  |  |  | 3 |
| BrainCipher |  |  |  |  |  |  |  | 22 | 1 |  |  |  |  | 2 |

| country | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US | 28 | 59 | 32 | 30 | 10 | 14 | 30 | 25 | 26 | 57 | 35 | 29 | 11 |
| UNKNOWN | 11 | 15 | 15 | 25 | 3 | 7 | 15 | 6 | 10 | 4 | 10 | 6 | 2 |
| JP | 9 | 11 | 10 | 12 | 1 | 2 | 14 | 10 | 14 | 25 | 14 | 4 | 1 |
| GB | 1 | 3 | 2 | 14 | 1 | 3 | 6 | 3 | 45 | 5 | 8 | 5 |  |
| FR | 2 | 2 |  | 28 | 1 |  | 2 | 1 |  | 5 | 6 | 9 | 2 |
| MULTIPLE | 4 | 2 | 6 | 9 | 1 | 2 | 3 | 2 | 8 | 11 | 7 | 1 | 1 |
| DE | 3 | 7 | 2 | 7 |  |  | 2 | 7 | 6 | 8 | 4 | 2 | 2 |
| KR | 1 | 4 | 2 | 7 | 3 | 3 | 6 | 4 | 4 | 9 | 5 | 2 |  |

- Mean per day, all: 98.3 before 8 Dec, 111.2 from 8 Dec.
- Mean per day, confirmed: 29.7 before 8 Dec, 41.3 from 8 Dec.

Largest single-hour leak-site postings (ransomware.live discovery time, UTC):

| group | victims in one hour | hour |
|---|---|---|
| thegentlemen | 43 | 2026-12-04T19:00 |
| N0n | 34 | 2026-12-09T18:00 |
| m3rx | 32 | 2026-12-04T02:00 |
| safepay | 9 | 2026-12-09T21:00 |
| h4x0r LAaB | 9 | 2026-12-04T18:00 |
| Shard | 9 | 2026-12-12T06:00 |
| ven0m | 8 | 2026-12-10T11:00 |
| Gorgona | 8 | 2026-12-13T08:00 |

## Test 2: groups and sectors

| group | rows | sectors hit | top sector | share |
|---|---|---|---|---|
| N0n | 151 | 12 | G - Wholesale and retail trade | 40% |
| The Gentlemen | 89 | 19 | C - Manufacturing | 19% |
| Qilin | 52 | 12 | M - Professional, scientific and technical ac | 29% |
| M3rx | 34 | 9 | UNKNOWN | 29% |
| Alduin | 32 | 10 | UNKNOWN | 34% |
| 2027 Dataleaks | 29 | 6 | Q - Human health and social work activities | 45% |
| Vortex | 26 | 8 | Q - Human health and social work activities | 50% |
| BrainCipher | 23 | 10 | M - Professional, scientific and technical ac | 26% |

Concentration index runs from near 0 (many groups) to 1 (one group).

| sector | rows | groups | top group | concentration |
|---|---|---|---|---|
| UNKNOWN | 165 | 43 | N0n (45) | 0.10 |
| G - Wholesale and retail trade | 123 | 37 | N0n (60) | 0.25 |
| C - Manufacturing | 110 | 46 | The Gentlemen (17) | 0.05 |
| M - Professional, scientific and technical ac | 98 | 36 | Qilin (15) | 0.06 |
| Q - Human health and social work activities | 91 | 33 | Vortex (13) | 0.07 |
| J - Information and communication | 80 | 36 | N0n (11) | 0.05 |
| K - Financial and insurance activities | 46 | 24 | N0n (8) | 0.07 |
| O - Public administration and defence | 31 | 19 | Booba Project (4) | 0.07 |
| H - Transportation and storage | 26 | 17 | Emperador (5) | 0.09 |
| P - Education | 19 | 13 | Booba Project (4) | 0.11 |

Health sector clusters by one group:

- 2027 Dataleaks: 29 rows, AU, CA, FR, GB, UNKNOWN, US; 06 Estia Health Pty Ltd; 07 4Cyte Pathology; 07 ForHealth Group Australia; 07 Cabrini Health Australia; 08 Latrobe Community Health Service; 08 Albury Wodonga Health; 10 Mind Australia; 10 Regis Healthcare; 10 Everlight Radiology
- Victims claimed by more than one group: 2: hn (SilentRansomGroup, payoutsking); nestle (Emperador, The Cabal)

## Test 3: supplier links

| supplier | victims linked | rows |
|---|---|---|
| NHN Cloud | 3 | 04 NHN Cloud (Pyeongchon KR2 region) (KR); 06 NHN Cloud (National AI Data Center, Gwan (KR); 08 NHN Payco (Payco payment service) (KR) |
| Shivam Medisoft | 1 | 01 Shivam Medisoft (IN) |
| INIT Cloud Solutions | 1 | 01 INIT Cloud Solutions (Deutschlandticket  (DE) |
| unnamed marketing vendor | 1 | 02 LifeStance Health (US) |
| unnamed partner-management system operator | 1 | 02 New Zealand Ministry of Foreign Affairs  (NZ) |
| unnamed claim-photo upload vendor | 1 | 03 Liberty Mutual (US) |
| unnamed third-party service provider | 1 | 03 Crown Resorts (Crown Rewards customers) (AU) |
| Acquia | 1 | 04 Acquia (US) |
| G.SKILL | 1 | 04 G.SKILL (website and its software downlo (TW) |
| Prodigy Solutions | 1 | 04 Prodigy Solutions and US county jails (i (US) |
| Mixpanel | 1 | 04 Mixpanel (subset of customers) (US) |
| unnamed website contractor | 1 | 05 Fina (Croatian Financial Agency) (HR) |
| ExtendThemes | 1 | 06 Sites running ExtendThemes plugins (Kubi (MULTIPLE) |
| HashiCorp | 1 | 07 HashiCorp (GitHub repositories and CI/CD (US) |
| NHN Techorus | 1 | 07 NHN Techorus (Cygames games) (JP) |
| Fortra | 1 | 08 Fortra (Cobalt Strike) (US) |
| Latitude.sh | 1 | 08 Latitude.sh (Megaport subsidiary) (UNKNOWN) |
| unnamed loyalty program provider | 1 | 10 Boost Juice (Retail Zoo loyalty program) (AU) |
| unnamed booking platform | 1 | 10 TFE Hotels (AU) |

## Test 4: entry vectors, confirmed incidents, before and after 8 Dec

| vector | 1-7 Dec (n=208) | 8-13 Dec (n=248) |
|---|---|---|
| vulnerability | 55 (26%) | 76 (31%) |
| supplier | 18 (9%) | 21 (8%) |
| credentials | 13 (6%) | 10 (4%) |
| phishing | 4 (2%) | 6 (2%) |
| unknown | 118 (57%) | 135 (54%) |

Advisory rows (exploitation seen, no named victim):

- 03 Dec: Organizations running the Acronis Backup plugin for cPanel/WHM and Ple
- 03 Dec: More than 100 organizations (about 80% financial, concentrated in Sout
- 04 Dec: Organizations running OpenEMR (observed on VulnCheck honeypots)
- 04 Dec: Organizations running JetBrains TeamCity On-Premises
- 04 Dec: Organizations running Veeam Service Provider Console
- 04 Dec: Organizations running Ping Identity PingIDM
- 06 Dec: Organizations running on-premises Microsoft Exchange Server
- 07 Dec: 123 organizations in Pakistan, China and Sri Lanka
- 09 Dec: Organizations running classic ASP.NET on IIS
- 09 Dec: Organizations running Ivanti ITSM
- 09 Dec: Organizations running Fortinet FortiManager
- 09 Dec: Organizations running Palo Alto Networks PAN-OS
- 10 Dec: Organizations running Microsoft IIS
- 10 Dec: Organizations running ASP.NET on IIS (NemesIIS)
- 11 Dec: Organizations running Microsoft IIS (IIS2Bleed)
- 12 Dec: Organizations running ASP.NET on IIS (NemesIIS)

Australian confirmed incidents from 8 Dec:

| day | victim | type | vector | supplier | records |
|---|---|---|---|---|---|
| 08 | St Vincent’s Hospital Melbourne | data theft | unknown |  |  |
| 08 | Australia Post | data theft | unknown |  | 5000000 |
| 08 | Woolworths Group (online shopping and Everyda | disruption | unknown |  | 10000000 |
| 09 | SwanCare | data theft | supplier |  |  |
| 09 | The Abnormal Beauty Company | data theft | supplier |  |  |
| 09 | National Australia Bank (NAB) | DDoS | unknown |  |  |
| 10 | Attorney-General’s Department | data theft | vulnerability |  |  |
| 10 | Black Dog Institute | data theft | unknown |  |  |
| 10 | James Cook University | data theft | unknown |  |  |
| 10 | JB Hi-Fi | data theft | supplier |  |  |
| 10 | Bunnings (Wesfarmers) | data theft | unknown |  | 70000 |
| 10 | Boost Juice (Retail Zoo loyalty program) | data theft | supplier | unnamed loyalty program provid | 15000 |
| 10 | 4WD Supacentre (Adventure Kings) | malware | unknown |  |  |
| 10 | McPherson's (Manicare, Lady Jayne, Dr LeWinn' | data theft | unknown |  |  |
| 10 | TFE Hotels | data theft | supplier | unnamed booking platform |  |
| 10 | Queensland Department of Justice | disruption | unknown |  |  |
| 11 | University of Sydney | data theft | unknown |  |  |
| 11 | Virgin Australia | data theft | supplier |  |  |
| 11 | Regional Australia Bank | data theft | unknown |  |  |
| 11 | David Jones | data theft | unknown |  |  |
| 12 | Tasmanian Government | disruption | unknown |  |  |
| 12 | Yurika | disruption | unknown |  |  |
| 12 | Queensland Rural and Industry Development Aut | data theft | unknown |  | 12 |
| 13 | Origin Energy (1Bill) | disruption | unknown |  |  |
| 13 | AFG | data theft | unknown |  |  |

## Test 5: claimed versus confirmed

- Confirmed incidents with a named group: 30 of 456: Payouts King 2, Redwire 2, Emperador 2, CyberAv3ngers 1, Netrunner 1, Matryoshka 424 1, INC Ransom 1, Vortex 1, Leakeddata 1, N0n 1, H4x0r Laab 1, Takahashi 1, Former Polish government security services ; NSO 1, The Cabal 1, KrimCo 1, Rhysida 1, CLOUDHAZE 1, Contracon ransomware affiliate 1, CyberSuperMan and other financially motivated groups 1, Plume Castle 1, Storm-2453 1, TeamPCP 1, Agent of an ENGIE sales partner 1, Everest 1, Booba Project 1, ScarlettGroup 1, StormBamboo 1
- Confirmed incidents with group unknown: 426
- Confirmed incidents by sector: UNKNOWN 249; J - Information and communication 33; O - Public administration and defence 32; K - Financial and insurance activities 30; Q - Human health and social work activit 18; G - Wholesale and retail trade 17

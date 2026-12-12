## Dataset

845 rows: 628 from Hackmageddon, 217 extra from ransomware.live. 708 are claim-only, 38 are campaign or advisory rows with no named victim, 99 are victim-confirmed or press-reported incidents.

## Test 1: incidents per day

| day | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| all rows | 76 | 118 | 68 | 159 | 23 | 39 | 75 | 69 | 110 | 108 |
| confirmed only | 8 | 16 | 10 | 16 | 4 | 8 | 9 | 13 | 5 | 10 |
| AU all | 0 | 0 | 2 | 4 | 1 | 1 | 6 | 5 | 1 | 6 |
| AU confirmed | 0 | 0 | 2 | 2 | 0 | 0 | 0 | 2 | 1 | 6 |

| group | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | active days |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N0n | 2 | 44 |  | 13 |  |  | 26 |  | 41 | 29 | 6 |
| The Gentlemen | 8 | 7 |  | 27 |  |  |  |  |  | 25 | 4 |
| Qilin | 2 | 12 | 7 | 2 | 3 | 8 | 1 | 2 | 6 | 4 | 10 |
| M3rx |  |  |  | 32 |  |  |  |  |  | 1 | 2 |
| Alduin |  |  |  | 28 |  |  | 1 |  |  |  | 2 |
| Vortex |  | 18 |  |  |  |  | 3 | 5 |  |  | 3 |
| BrainCipher |  |  |  |  |  |  |  | 22 | 1 |  | 2 |
| 2027 Dataleaks |  |  |  |  |  | 8 | 8 | 2 | 3 | 1 | 5 |

| country | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| US | 28 | 58 | 29 | 27 | 10 | 14 | 29 | 23 | 23 | 39 |
| UNKNOWN | 12 | 16 | 16 | 27 | 2 | 6 | 14 | 6 | 10 | 5 |
| GB | 1 | 3 | 1 | 15 | 1 | 3 | 6 | 3 | 45 | 4 |
| DE | 3 | 6 | 2 | 6 |  |  | 2 | 7 | 6 | 5 |
| FR | 2 | 2 |  | 28 |  |  | 1 | 1 |  | 1 |
| CA | 4 | 6 | 1 | 2 | 1 | 1 |  | 9 | 1 | 5 |
| AU |  |  | 2 | 4 | 1 | 1 | 6 | 5 | 1 | 6 |
| MULTIPLE | 2 | 1 | 4 | 6 | 1 | 2 | 2 | 2 | 4 | 1 |

- Mean per day, all: 79.7 before 8 Dec, 95.7 from 8 Dec.
- Mean per day, confirmed: 10.1 before 8 Dec, 9.3 from 8 Dec.

Largest single-hour leak-site postings (ransomware.live discovery time, UTC):

| group | victims in one hour | hour |
|---|---|---|
| thegentlemen | 43 | 2026-12-04T19:00 |
| N0n | 34 | 2026-12-09T18:00 |
| m3rx | 32 | 2026-12-04T02:00 |
| safepay | 9 | 2026-12-09T21:00 |
| h4x0r LAaB | 9 | 2026-12-04T18:00 |
| ven0m | 8 | 2026-12-10T11:00 |
| BrainCipher | 8 | 2026-12-08T18:00 |
| Booba Project | 8 | 2026-12-03T13:00 |

## Test 2: groups and sectors

| group | rows | sectors hit | top sector | share |
|---|---|---|---|---|
| N0n | 155 | 13 | G - Wholesale and retail trade | 39% |
| The Gentlemen | 67 | 16 | C - Manufacturing | 18% |
| Qilin | 47 | 11 | M - Professional, scientific and technical ac | 32% |
| M3rx | 33 | 9 | UNKNOWN | 30% |
| Alduin | 29 | 10 | UNKNOWN | 34% |
| Vortex | 26 | 7 | Q - Human health and social work activities | 54% |
| BrainCipher | 23 | 10 | M - Professional, scientific and technical ac | 26% |
| 2027 Dataleaks | 22 | 6 | Q - Human health and social work activities | 55% |

Concentration index runs from near 0 (many groups) to 1 (one group).

| sector | rows | groups | top group | concentration |
|---|---|---|---|---|
| UNKNOWN | 152 | 35 | N0n (46) | 0.12 |
| G - Wholesale and retail trade | 110 | 32 | N0n (61) | 0.32 |
| M - Professional, scientific and technical ac | 85 | 32 | Qilin (15) | 0.08 |
| C - Manufacturing | 82 | 39 | The Gentlemen (12) | 0.06 |
| Q - Human health and social work activities | 80 | 31 | Vortex (14) | 0.08 |
| J - Information and communication | 63 | 28 | N0n (12) | 0.07 |
| K - Financial and insurance activities | 35 | 17 | N0n (8) | 0.10 |
| O - Public administration and defence | 23 | 13 | Booba Project (4) | 0.10 |
| H - Transportation and storage | 20 | 15 | Emperador (5) | 0.11 |
| P - Education | 16 | 10 | Booba Project (4) | 0.14 |

Health sector clusters by one group:

- 2027 Dataleaks: 22 rows, AU, CA, FR, GB, UNKNOWN, US; 06 Estia Health Pty Ltd; 07 4Cyte Pathology; 07 ForHealth Group Australia; 07 Cabrini Health Australia; 07 Regis Healthcare; 07 Mind Australia; 08 Latrobe Community Health Service; 08 Albury Wodonga Health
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

| vector | 1-7 Dec (n=71) | 8-10 Dec (n=28) |
|---|---|---|
| vulnerability | 10 (14%) | 7 (25%) |
| supplier | 9 (13%) | 3 (11%) |
| credentials | 6 (8%) | 2 (7%) |
| phishing | 3 (4%) | 1 (4%) |
| unknown | 43 (61%) | 15 (54%) |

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

Australian confirmed incidents from 8 Dec:

| day | victim | type | vector | supplier | records |
|---|---|---|---|---|---|
| 08 | Australia Post | data theft | unknown |  | 5000000 |
| 08 | Woolworths Group (online shopping and Everyda | disruption | unknown |  | 10000000 |
| 09 | National Australia Bank (NAB) | DDoS | unknown |  |  |
| 10 | Bunnings (Wesfarmers) | data theft | unknown |  | 70000 |
| 10 | Boost Juice (Retail Zoo loyalty program) | data theft | supplier | unnamed loyalty program provid | 15000 |
| 10 | 4WD Supacentre (Adventure Kings) | malware | unknown |  |  |
| 10 | McPherson's (Manicare, Lady Jayne, Dr LeWinn' | data theft | unknown |  |  |
| 10 | TFE Hotels | data theft | supplier | unnamed booking platform |  |
| 10 | Queensland Department of Justice | disruption | unknown |  |  |

## Test 5: claimed versus confirmed

- Confirmed incidents with a named group: 17 of 99: Payouts King 2, Redwire 2, Emperador 2, CyberAv3ngers 1, Netrunner 1, Matryoshka 424 1, INC Ransom 1, Vortex 1, Leakeddata 1, N0n 1, H4x0r Laab 1, Former Polish government security services ; NSO 1, The Cabal 1, KrimCo 1
- Confirmed incidents with group unknown: 82
- Confirmed incidents by sector: K - Financial and insurance activities 18; J - Information and communication 16; O - Public administration and defence 13; Q - Human health and social work activit 11; C - Manufacturing 6; G - Wholesale and retail trade 5

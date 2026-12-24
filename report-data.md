## Dataset

2401 rows: 1667 from Hackmageddon, 444 extra from ransomware.live. 1553 are claim-only, 78 are campaign or advisory rows with no named victim, 770 are victim-confirmed or press-reported incidents.

## Test 1: incidents per day

| day | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all rows | 96 | 138 | 94 | 189 | 32 | 44 | 99 | 91 | 139 | 174 | 136 | 87 | 47 | 116 | 116 | 194 | 164 | 131 | 42 | 29 | 96 | 81 | 66 |
| confirmed only | 29 | 36 | 36 | 47 | 14 | 13 | 38 | 34 | 35 | 79 | 77 | 37 | 18 | 36 | 46 | 44 | 48 | 39 | 12 | 8 | 14 | 21 | 9 |
| AU all | 0 | 0 | 3 | 7 | 1 | 1 | 5 | 5 | 4 | 14 | 5 | 4 | 4 | 8 | 17 | 32 | 14 | 10 | 4 | 1 | 7 | 7 | 2 |
| AU confirmed | 0 | 0 | 3 | 5 | 0 | 0 | 1 | 2 | 4 | 11 | 5 | 4 | 4 | 6 | 16 | 25 | 13 | 10 | 3 | 1 | 2 | 7 | 2 |

| group | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | active days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N0n | 2 | 45 |  | 13 |  |  | 26 |  | 41 | 2 | 1 |  | 2 |  |  | 5 | 24 | 1 |  |  | 21 |  | 21 | 13 |
| 2027 Dataleaks |  |  |  |  |  | 8 | 5 | 2 | 3 | 4 | 7 |  |  | 16 |  | 68 |  | 2 | 1 |  | 30 |  |  | 11 |
| The Gentlemen | 8 | 7 |  | 27 |  |  |  |  |  | 26 | 20 | 1 |  |  |  |  | 25 |  |  |  |  |  |  | 7 |
| Qilin | 2 | 12 | 7 | 2 | 3 | 8 | 1 | 2 | 6 | 4 | 2 | 2 | 5 | 4 | 2 | 2 | 4 |  | 2 | 1 |  | 1 | 4 | 21 |
| Bavacai |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 50 | 1 |  |  |  |  | 2 |
| BrainCipher |  |  |  |  |  |  |  | 22 | 1 |  |  |  |  |  | 22 |  |  |  |  |  |  | 3 | 1 | 5 |
| Vortex |  | 18 |  |  |  |  | 3 | 5 |  |  |  |  |  |  |  | 5 | 1 | 2 |  |  | 2 |  |  | 7 |
| M3rx |  |  |  | 32 |  |  |  |  |  | 1 |  |  | 1 |  |  |  | 2 |  |  |  |  |  |  | 4 |

| country | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US | 28 | 59 | 32 | 30 | 10 | 14 | 31 | 25 | 26 | 42 | 41 | 30 | 18 | 28 | 35 | 63 | 48 | 16 | 10 | 14 | 37 | 33 | 31 |
| UNKNOWN | 11 | 15 | 15 | 25 | 3 | 7 | 13 | 6 | 10 | 3 | 8 | 6 | 1 | 4 | 6 | 24 | 30 | 40 | 2 | 3 | 8 | 4 | 4 |
| GB | 1 | 3 | 2 | 14 | 1 | 3 | 6 | 3 | 45 | 6 | 11 | 5 |  | 3 | 9 | 19 | 5 | 14 | 2 | 1 | 1 | 2 | 2 |
| AU |  |  | 3 | 7 | 1 | 1 | 5 | 5 | 4 | 14 | 5 | 4 | 4 | 7 | 16 | 32 | 13 | 9 | 4 | 1 | 7 | 7 | 2 |
| JP | 9 | 11 | 10 | 12 | 1 | 2 | 14 | 10 | 14 | 25 | 15 | 4 | 1 | 5 | 4 |  | 2 | 2 | 1 |  |  |  |  |
| MULTIPLE | 4 | 3 | 6 | 10 | 1 | 2 | 3 | 3 | 8 | 12 | 6 | 1 | 3 | 8 | 6 | 5 | 8 | 5 | 2 | 1 | 6 | 5 | 1 |
| FR | 2 | 2 |  | 28 | 1 |  | 2 | 1 |  | 4 | 6 | 9 | 4 | 5 | 4 | 6 | 3 | 3 | 1 | 1 |  | 2 | 1 |
| DE | 3 | 8 | 2 | 7 |  |  | 2 | 7 | 6 | 8 | 6 | 5 | 1 | 2 |  |  | 2 | 2 |  |  | 9 | 1 | 4 |

- Mean per day, all: 98.9 before 8 Dec, 106.8 from 8 Dec.
- Mean per day, confirmed: 30.4 before 8 Dec, 34.8 from 8 Dec.

Largest single-hour leak-site postings (ransomware.live discovery time, UTC):

| group | victims in one hour | hour |
|---|---|---|
| thegentlemen | 43 | 2026-12-04T19:00 |
| N0n | 34 | 2026-12-09T18:00 |
| m3rx | 32 | 2026-12-04T02:00 |
| 2027 Dataleaks | 24 | 2026-12-16T23:00 |
| Memory Hole | 13 | 2026-12-16T17:00 |
| Redwire | 12 | 2026-12-22T21:00 |
| BrainCipher | 12 | 2026-12-15T19:00 |
| Tempest | 10 | 2026-12-16T07:00 |

## Test 2: groups and sectors

| group | rows | sectors hit | top sector | share |
|---|---|---|---|---|
| N0n | 204 | 16 | G - Wholesale and retail trade | 35% |
| 2027 Dataleaks | 146 | 12 | M - Professional, scientific and technical ac | 42% |
| The Gentlemen | 114 | 19 | C - Manufacturing | 18% |
| Qilin | 76 | 14 | M - Professional, scientific and technical ac | 25% |
| Bavacai | 51 | 14 | UNKNOWN | 41% |
| BrainCipher | 49 | 12 | M - Professional, scientific and technical ac | 27% |
| Vortex | 36 | 8 | Q - Human health and social work activities | 42% |
| M3rx | 36 | 10 | UNKNOWN | 28% |

Concentration index runs from near 0 (many groups) to 1 (one group).

| sector | rows | groups | top group | concentration |
|---|---|---|---|---|
| UNKNOWN | 264 | 70 | N0n (33) | 0.04 |
| M - Professional, scientific and technical ac | 206 | 57 | 2027 Dataleaks (61) | 0.11 |
| C - Manufacturing | 202 | 74 | The Gentlemen (21) | 0.03 |
| Q - Human health and social work activities | 189 | 50 | 2027 Dataleaks (38) | 0.08 |
| G - Wholesale and retail trade | 176 | 51 | N0n (71) | 0.17 |
| J - Information and communication | 145 | 55 | N0n (20) | 0.05 |
| K - Financial and insurance activities | 102 | 45 | N0n (16) | 0.06 |
| O - Public administration and defence | 59 | 36 | Booba Project (4) | 0.03 |
| H - Transportation and storage | 57 | 32 | Emperador (6) | 0.05 |
| P - Education | 36 | 27 | Booba Project (4) | 0.05 |

Health sector clusters by one group:

- 2027 Dataleaks: 146 rows, AU, BE, CA, CH, CR, DE, DK, ES, FI, FR, GB, IL, IT, MULTIPLE, NZ, UNKNOWN, US; 06 Estia Health Pty Ltd; 07 4Cyte Pathology; 07 ForHealth Group Australia; 07 Cabrini Health Australia; 08 Latrobe Community Health Service; 08 Albury Wodonga Health; 10 Mind Australia; 10 Regis Healthcare; 10 Everlight Radiology; 14 cgw.com.au; 14 Macpherson Kelley; 16 amanaliving.com.au; 16 metrofin.com.au; 16 muh.org.au; 16 hearing.com.au; 16 warrigal.com.au; 21 matchworks.com.au; 21 wehi.edu.au; 21 uq.edu.au; 21 tonkin.com.au; 21 sw-au.com
- Victims claimed by more than one group: 3: hn (SilentRansomGroup, payoutsking); nestle (Emperador, The Cabal); stanleyblackdecker (Redwire, Takeover)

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

| vector | 1-7 Dec (n=213) | 8-23 Dec (n=557) |
|---|---|---|
| vulnerability | 55 (26%) | 112 (20%) |
| supplier | 19 (9%) | 136 (24%) |
| credentials | 13 (6%) | 30 (5%) |
| phishing | 4 (2%) | 20 (4%) |
| unknown | 122 (57%) | 259 (46%) |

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
- 14 Dec: Organizations running Trellix HX appliances
- 14 Dec: Microsoft 365 users (101 brands spoofed, incl. GitHub, Cisco, Hilton, 
- 15 Dec: Organizations running Citrix NetScaler SVM
- 15 Dec: Organizations running VMware Tools on ESXi
- 15 Dec: Organizations running ONLYOFFICE Workspace on Linux/Mono
- 15 Dec: Organizations running Cisco Secure Firewall ASA and FTD (remote-access
- 16 Dec: Organizations running SAP NetWeaver AS ABAP (SAML 2.0)
- 16 Dec: Organizations running Fortinet FortiWeb
- 17 Dec: Organizations running Zyxel, Veeam, Cisco, Fortinet, SAP, Microsoft an
- 17 Dec: Organizations running Barracuda Email Security Gateway
- 17 Dec: Sites running Drupal core JSON:API
- 17 Dec: Organizations running Ping Identity PingAM
- 18 Dec: Organizations running ServiceNow AI Platform
- 18 Dec: Organizations running SonicWall SMA 1000
- 18 Dec: Organizations running the Acronis Backup plugin for cPanel & WHM
- 18 Dec: Organizations running Mitel MiCollab and MiVoice Business
- 20 Dec: Organizations running Keycloak

Australian confirmed incidents from 8 Dec:

| day | victim | type | vector | supplier | records |
|---|---|---|---|---|---|
| 08 | Australia Post | data theft | unknown |  | 5000000 |
| 08 | Woolworths Group (online shopping and Everyda | disruption | unknown |  | 10000000 |
| 09 | SwanCare | data theft | supplier |  |  |
| 09 | The Abnormal Beauty Company | data theft | supplier |  |  |
| 09 | National Australia Bank (NAB) | DDoS | unknown |  |  |
| 09 | St Vincent's Hospital Melbourne | data theft | unknown |  |  |
| 10 | Bunnings (Wesfarmers) | data theft | unknown |  | 70000 |
| 10 | Boost Juice (Retail Zoo loyalty program) | data theft | supplier | unnamed loyalty program provid | 15000 |
| 10 | 4WD Supacentre (Adventure Kings) | malware | unknown |  |  |
| 10 | McPherson's (Manicare, Lady Jayne, Dr LeWinn' | data theft | unknown |  |  |
| 10 | TFE Hotels | data theft | supplier | unnamed booking platform |  |
| 10 | Queensland Department of Justice | phishing | phishing |  |  |
| 10 | Australian Attorney-General's Department (Fam | data theft | vulnerability |  |  |
| 10 | JB Hi-Fi (via Commercial and Education Portal | data theft | supplier |  |  |
| 10 | Black Dog Institute (via fundraising platform | data theft | supplier |  |  |
| 10 | Regional Australia Bank | data theft | unknown |  |  |
| 10 | Endeavour Group (Dan Murphy's, BWS; via Woolw | data theft | supplier |  |  |
| 11 | David Jones | data theft | unknown |  |  |
| 11 | Virgin Australia (via employee inquiry system | data theft | supplier |  |  |
| 11 | Queensland Parliamentary Service | disruption | unknown |  |  |
| 11 | University of Sydney (School of Mathematics a | data theft | unknown |  |  |
| 11 | North Sydney Council (eServices) | data theft | unknown |  |  |
| 12 | Yurika | data theft | supplier |  |  |
| 12 | Energy Queensland (Yurika meter data platform | disruption | supplier |  |  |
| 12 | Queensland Rural and Industry Development Aut | data theft | unknown |  |  |
| 12 | Tasmanian Government (internal ICT system) | disruption | unknown |  |  |
| 13 | AFG | data theft | unknown |  |  |
| 13 | Queensland Department of Housing and Public W | data theft | unknown |  |  |
| 13 | TAFE Queensland | data theft | unknown |  |  |
| 13 | Queensland Department of Transport and Main R | data theft | unknown |  |  |
| 14 | Workforce Health Assessors | data theft | supplier |  |  |
| 14 | Tasmania Legal Aid | disruption | unknown |  |  |
| 14 | Moorup Technology | data theft | supplier |  | 10000 |
| 14 | Australian Charities and Not-for-profits Comm | data theft | supplier |  | 352 |
| 14 | 1Bill (Origin Energy) | disruption | unknown |  |  |
| 14 | AFG (BrokerEngine) | disruption | unknown |  |  |
| 15 | nib (World Nomads) | data theft | unknown |  |  |
| 15 | Bondi Sands | data theft | supplier |  | 15 |
| 15 | Miele Australia | data theft | supplier |  |  |
| 15 | Designer Appliances | data theft | supplier |  | 15 |
| 15 | Kantoko | data theft | supplier |  |  |
| 15 | Austin Health | data theft | phishing |  |  |
| 15 | Bendigo Health | data theft | phishing |  |  |
| 15 | NSW Police Force (via third-party service pro | data theft | supplier |  |  |
| 15 | TAFE NSW | data theft | unknown |  |  |
| 15 | Origin Energy (online customer portal) | data theft | unknown |  |  |
| 15 | Rip Curl (KMD Brands, via Yotpo) | data theft | supplier |  |  |
| 15 | Kathmandu (KMD Brands, via Yotpo) | data theft | supplier |  |  |
| 15 | Oboz (KMD Brands, via Yotpo) | data theft | supplier |  |  |
| 15 | Purebaby (via Yotpo) | data theft | supplier |  |  |
| 15 | Antler Australia (via Yotpo) | data theft | supplier |  |  |
| 15 | Sportscraft (via Yotpo) | data theft | supplier |  |  |
| 16 | MEAA | data theft | supplier |  |  |
| 16 | CPSU | data theft | supplier |  |  |
| 16 | Corrective Services NSW | data theft | unknown |  | 550000 |
| 16 | Professionals Australia | data theft | supplier |  |  |
| 16 | Alliance Aviation Services | data theft | unknown |  |  |
| 16 | Berri Barmera Council | ransomware | unknown |  |  |
| 16 | Universal Store | data theft | unknown |  |  |
| 16 | Alpha-H (via Yotpo) | data theft | supplier |  |  |
| 16 | David Jones (via Yotpo) | data theft | supplier |  |  |
| 16 | Decjuba (via Yotpo) | data theft | supplier |  |  |
| 16 | Huxbaby (via Yotpo) | data theft | supplier |  |  |
| 16 | JAG (via Yotpo) | data theft | supplier |  |  |
| 16 | Kikki.K (via Yotpo) | data theft | supplier |  |  |
| 16 | LSKD (via Yotpo) | data theft | supplier |  |  |
| 16 | Mode Mischief (via Yotpo) | data theft | supplier |  |  |
| 16 | P.E. Nation (via Yotpo) | data theft | supplier |  |  |
| 16 | Quad Lock (via Yotpo) | data theft | supplier |  |  |
| 16 | SABA (via Yotpo) | data theft | supplier |  |  |
| 16 | Selfie Leslie (via Yotpo) | data theft | supplier |  |  |
| 16 | Volcom (via Yotpo) | data theft | supplier |  |  |
| 16 | Pushys (via Yotpo) | data theft | supplier |  |  |
| 16 | Nala (via Yotpo) | data theft | supplier |  |  |
| 16 | Inglewood Coffee Roasters (via Yotpo) | data theft | supplier |  |  |
| 16 | Unison Label (via Yotpo) | data theft | supplier |  |  |
| 16 | Meshki (via Yotpo) | data theft | supplier |  |  |
| 17 | Simpology | data theft | supplier |  |  |
| 17 | Klevo Group (Fly Wallet) | data theft | supplier |  | 1800 |
| 17 | Isentia | disruption | unknown |  |  |
| 17 | Funraisin | data theft | supplier |  |  |
| 17 | San Churro | data theft | supplier |  |  |
| 17 | Billini (via Yotpo) | data theft | supplier |  |  |
| 17 | Aje (via Yotpo) | data theft | supplier |  |  |
| 17 | MX Store (via Yotpo) | data theft | supplier |  |  |
| 17 | Independence Australia (via Yotpo) | data theft | supplier |  |  |
| 17 | Bras N Things (via Yotpo) | data theft | supplier |  |  |
| 17 | Orange Sherbet (via Yotpo) | data theft | supplier |  |  |
| 17 | Mingle (via Yotpo) | data theft | supplier |  |  |
| 17 | Muscle Nation (via Yotpo) | data theft | supplier |  |  |
| 18 | Sunshine Coast Council | data theft | unknown |  |  |
| 18 | Redcat | data theft | supplier |  |  |
| 18 | Kmart Australia and New Zealand (via Yotpo) | data theft | supplier |  |  |
| 18 | Bonds (via Yotpo) | data theft | supplier |  |  |
| 18 | Pablo & Rusty's (via Yotpo) | data theft | supplier |  |  |
| 18 | Early Settler (via Yotpo) | data theft | supplier |  |  |
| 18 | Nimble | data theft | unknown |  |  |
| 18 | AMP Bank (via Simpology) | data theft | supplier |  |  |
| 18 | Hearing Australia | data theft | unknown |  |  |
| 18 | Beacon Lighting (via Yotpo) | data theft | supplier |  |  |
| 19 | Officeworks | data theft | supplier |  |  |
| 19 | ALDI Australia | disruption | unknown |  |  |
| 19 | Golf Australia (via CONNECT) | disruption | supplier |  |  |
| 20 | Department of Home Affairs | disruption | unknown |  |  |
| 21 | Dye & Durham Australia | data theft | supplier |  |  |
| 21 | Wild Secrets | data theft | unknown |  |  |
| 22 | ACT Courts and Tribunal | data theft | supplier |  |  |
| 22 | Synergy Wholesale | data theft | supplier |  |  |
| 22 | nib Group | data theft | supplier |  |  |
| 22 | Marine and Safety Tasmania | data theft | unknown |  |  |
| 22 | State Trustees Victoria | data theft | unknown |  |  |
| 22 | Queensland Health | data theft | unknown |  | 29000 |
| 22 | Dicker Data (partners' Microsoft tenancies) | data theft | credentials |  |  |
| 23 | Praemium (Powerwrap) | data theft | credentials |  |  |
| 23 | Petbarn | data theft | unknown |  |  |

## Test 5: claimed versus confirmed

- Confirmed incidents with a named group: 64 of 770: Emperador 5, Ven0m 3, Payouts King 2, Redwire 2, N0n 2, ShinyHunters 2, Silver Fox 2, CyberAv3ngers 1, Netrunner 1, takahashi 1, Matryoshka 424 1, INC Ransom 1, Vortex 1, Leakeddata 1, H4x0r Laab 1, Takahashi 1, Former Polish government security services ; NSO 1, GOD 1, The Cabal 1, KrimCo 1, Rhysida 1, CLOUDHAZE 1, Contracon ransomware affiliate 1, CyberSuperMan and other financially motivated groups 1, Plume Castle 1, Storm-2453 1, TeamPCP 1, Agent of an ENGIE sales partner 1, Everest 1, Booba Project 1, ScarlettGroup 1, StormBamboo 1, Alduin 1, FSB Center 16 1, CartSiphon 1, Three suspects arrested in Operation Ravenloft 1, Insider 1, Rusty Boots 1, Azur 1, TA393 1, AuroraEx operators 1, Inception 1, UAT-10147 1, Storm-3358 1, Candiru 1, TraderTraitor 1, Suspected Iranian actor 1, 2027 Dataleaks 1, Blacknevas 1, Storm-3429 1, O-UNC-103 1, WhiteArmor 1, Paradox 1
- Confirmed incidents with group unknown: 706
- Confirmed incidents by sector: UNKNOWN 257; G - Wholesale and retail trade 101; J - Information and communication 70; O - Public administration and defence 70; K - Financial and insurance activities 63; Q - Human health and social work activit 35

# Law-enforcement action sources (research, 11 December 2026)

From a research subagent. Tags: [R] read on the page or live endpoint in that session; [S] search-result summaries only; [B] the agent's background knowledge. Treat [S] and [B] as unverified.

## Primary sources

- **US DOJ** (justice.gov/news and usao-* pages): charges, indictments, arrests, extraditions, pleas, sentencings, seizures. Names groups in the body, inconsistently (one defendant can span six brands). Usually gives nationality. Newest item 9 Dec 2026. JSON API at https://www.justice.gov/api/v1/press_releases.json (title, body, date, topic, component, url) ignored keyword and topic filters and returned all 277k releases: page through and filter locally on "ransomware" or the Cybercrime topic. [R]
- **US Treasury OFAC** (ofac.treasury.gov/recent-actions): cyber sanctions; 2026 items are enablers (First VPN, a cryptor seller, 13 Jul 2026) [S], and 19 Nov 2026 was SE-Asia scams [R]. Email alerts only; SDN data at sanctionslist.ofac.treas.gov. [R]
- **US State Department rewards**: ransomware bounties sit under the Transnational Organized Crime Rewards Program [B]; latest found 9 Sep 2025, Tymoshchuk [S]. Web pages only.
- **Europol**: RSS https://www.europol.europa.eu/cms/api/rss/news, last 10 items only [R]; newsroom rendered by JavaScript [R]; avoids naming suspects [B].
- **Eurojust** RSS https://www.eurojust.europa.eu/rss.xml [R]; **UK NCA** RSS https://www.nationalcrimeagency.gov.uk/news?format=feed&type=rss [R]; **AFP and ASD** occasional releases [B]; **Ukraine** police and SBU, frequent, often no group named [R]; **Japan NPA**, e.g. https://www.npa.go.jp/news/release/2026/20261008news.pdf [R].

## Secondary trackers

- **ransomware.live**: no arrests page. A "seized" field on leak-site locations since 22 Aug 2026 (API-Pro and group pages), and parent or successor groups since 14 Nov 2026. Takedown signals only. [R]
- **The Record** (therecord.media): most consistent on group, nationality and primary links; web plus RSS. [R], RSS [B]
- **Orange Cyberdefense**: 418 law-enforcement actions 2021 to mid-2025, typed [S]; page returned 403. Its rebrand map github.com/cert-orangecyberdefense/ransomware_map. [R]
- **Meurs et al.**, "What To Do Against Ransomware? Evaluating Law Enforcement Interventions", https://tmeurs.github.io/papers/2024Intervention.pdf: same design as this project (actions matched to leak-site victims); data on request. [R]
- No GitHub CSV or JSON of ransomware arrests found; CFR tracker is state operations only; Comparitech has roundups only. [S]

## Pitfalls

Rebrands and aliases (INC and Lynx, Royal and BlackSuit); event date versus announcement date (Qilin suspect arrested May 2026, announced Oct 2026); affiliates, core operators and enablers (hosting, VPN, cryptors) are different; unnamed groups ("former Conti"); sealed indictments surface late; duplicate DOJ releases; fake bounties (Aug 2025 "Europol Qilin reward"); name collisions ("Vortex").

## 2025 to 2026 actions for the twelve most active groups

| Group | Claims, 1 Oct to 10 Dec 2026 | Action found |
| --- | --- | --- |
| N0n | 384 | none |
| The Gentlemen | 322 | none (Krebs named a suspected administrator, 10 Jun 2026; no action) |
| Qilin | 255 | Russian national arrested in Osaka May 2026 on a German warrant, extradited; announced 8 Oct 2026 (dates conflict between outlets) https://therecord.media/japan-germany-ransomware-arrest [R] |
| INC Ransom | 134 | Affiliate ("8-Digits Team") arrested in Italy Jul 2025, in a US court 16 Nov 2026 [S] |
| SilentRansomGroup | 77 | none |
| Akira | 74 | Multi-brand negotiator Zolotarjovs sentenced 4 May 2026 https://www.justice.gov/opa/pr/member-prolific-russian-ransomware-group-sentenced-prison [R] |
| Safepay | 61 | none (an advisory, not enforcement) |
| Vortex | 56 | none |
| Everest | 48 | none |
| Play | 45 | operators none; hosting provider that served Play indicted Jul 2026 [S] |
| M3rx | 33 | none |
| Interlock | 32 | none |

"None found" means one or two searches per group, not an exhaustive check of DOJ data. Claims are ransomware.live posts by posting date.

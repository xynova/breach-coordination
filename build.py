"""Build incidents.csv (one row per incident) from Hackmageddon's October, November and
December 2026 sheets and the ransomware.live listings posted from 1 October to 23 December 2026,
then add the incidents CyberSecurity Hunter and Skylance list that neither has (build_news.py),
and fill the country of rows whose source gave none (build_country.py).

Claim status and entry vector come from the text rule alone, the same way for every month
(settled in the mission's "Decide how to treat months without hand tags"). December's hand
corrections are kept beside them in claim_only_hand and entry_vector_hand, filled only where
they differ from the rule.

Run from tmp/breach-dataset:  python3 -I build.py
"""
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python3 -I leaves the script's own folder off the path
from build_news import from_csh, from_skylance  # noqa: E402
from build_country import fill_countries  # noqa: E402
RAW = HERE / "raw"

COLUMNS = [
    "month", "date", "victim", "country", "country_note", "sector", "group", "group_status",
    "claim_only", "claim_only_hand", "advisory", "entry_vector", "entry_vector_hand", "hm_initial_access", "cves", "kev_added", "kev_ransomware", "supplier_name",
    "attack_type", "records_exposed", "source", "source_url",
    "second_source", "notice_sources", "notice_date", "notice_gap_days", "notice_url", "confirmed_by_notice",
    "notice_attack", "notice_data_types", "data_size", "data_size_gb", "source_status", "summary",
]

# Hackmageddon's monthly sheets, saved from the "CSV export" button on each timeline post.
# The December sheet's IDs are written plain in `source`; other months carry their month,
# because each sheet numbers its rows from 1.
SHEETS = [("hackmageddon-oct.csv", "2026-10"), ("hackmageddon-nov.csv", "2026-11"), ("hackmageddon-sheet.csv", "2026-12")]
HAND_MONTH = "2026-12"

# Hand tags from reading the 137 December Hackmageddon rows that are not plain
# leak-site listings. Key is the Hackmageddon ID. They fill the *_hand columns only.
SUPPLIER = {
    "40": "Shivam Medisoft (victim is the vendor; 264 hospitals)",
    "64": "INIT Cloud Solutions (victim is the vendor; transit ticketing apps)",
    "154": "unnamed marketing vendor",
    "171": "unnamed partner-management system operator",
    "211": "unnamed claim-photo upload vendor",
    "239": "unnamed third-party service provider",
    "242": "Acquia (victim is the vendor; customer environments)",
    "316": "Prodigy Solutions (victim is the vendor; county jails)",
    "343": "Mixpanel (victim is the vendor) via unnamed open-source component",
    "371": "unnamed website contractor",
    "404": "NHN Cloud (victim is the vendor)",
    "349": "NHN Cloud (victim is the vendor)",
    "512": "NHN Cloud",
    "465": "NHN Techorus (victim is the vendor; Cygames)",
    "458": "HashiCorp (victim is the vendor; release pipeline)",
    "481": "Fortra (victim is the vendor; Cobalt Strike licences)",
    "482": "Latitude.sh (victim is the vendor; hosting customers)",
    "411": "ExtendThemes (WordPress plugin vendor)",
    "311": "G.SKILL (software download site)",
    "638": "unnamed loyalty program provider",
    "641": "unnamed booking platform",
}

# Rows the regex would misclassify. True = only a leak-site or forum claim,
# the victim has not confirmed an incident.
CLAIM_OVERRIDE = {
    "452": True, "454": True, "455": True, "456": True,  # 2027 Dataleaks, "has not commented"
    "249": True,   # Alduin leak-site batch
    "316": True,   # Handala via Reuters, vendor has not confirmed
    "475": True,  # Nestle via The Cabal: group claim; Emperador row dropped 14 Dec, Nestle has since confirmed access
    "211": False,  # Liberty Mutual suspended the vendor's access
    "485": False,  # Woolworths took services offline
    "109": False, "339": False, "105": False, "154": False, "597": False,
}

# Hackmageddon renumbers its sheet when it inserts rows, so the IDs above go stale.
# Each hand-tagged ID must still name the victim it was tagged for; build.py stops if not.
# Re-keyed to the sheet downloaded on 24 December 2026.
HAND_TARGETS = {
    "40": "Shivam Medisoft",
    "64": "INIT Cloud Solutions (Deutschlandticket ",
    "105": "Proliance Surgeons",
    "109": "Accenture",
    "154": "LifeStance Health",
    "171": "New Zealand Ministry of Foreign Affairs ",
    "211": "Liberty Mutual",
    "239": "Crown Resorts (Crown Rewards customers)",
    "242": "Acquia",
    "249": "Organizations listed on Alduin's leak si",
    "311": "G.SKILL (website and its software downlo",
    "316": "Prodigy Solutions and US county jails (i",
    "339": "Mooney S.p.A.",
    "343": "Mixpanel (subset of customers)",
    "349": "NHN Cloud (Pyeongchon KR2 region)",
    "371": "Fina (Croatian Financial Agency)",
    "404": "NHN Cloud (National AI Data Center, Gwan",
    "411": "Sites running ExtendThemes plugins (Kubi",
    "452": "Avery Healthcare",
    "454": "4Cyte Pathology",
    "455": "ForHealth Group Australia",
    "456": "Cabrini Health Australia",
    "458": "HashiCorp (GitHub repositories and CI/CD",
    "465": "NHN Techorus (Cygames games)",
    "475": "Nestle",
    "481": "Fortra (Cobalt Strike)",
    "482": "Latitude.sh (Megaport subsidiary)",
    "485": "Woolworths Group (online shopping and Ev",
    "512": "NHN Payco (Payco payment service)",
    "597": "A financial services company and a high-",
    "638": "Boost Juice (Retail Zoo loyalty program)",
    "641": "TFE Hotels"
}

LEAK_PHRASE = re.compile(r"on (its|their) (leak|data leak|dark web|extortion)", re.I)


def entry_vector(technique, summary):
    """Evidence only: the technique Hackmageddon recorded and what the summary says.
    Hackmageddon's MITRE column is a per-group or default guess, so it is not used."""
    s = summary
    if technique in ("Third-Party Breach", "Supply Chain Attack") or re.search(
        r"third-party (service|platform|vendor|provider)|external contractor|vendor that|loyalty program provider", s, re.I
    ):
        return "supplier"
    if technique == "Vulnerability Exploitation" or re.search(
        r"vulnerab|flaw|CVE-|SQL injection|SSRF|exploit|webshell|web shell|scraping", s, re.I
    ):
        return "vulnerability"
    if technique in ("Phishing", "Impersonation") or re.search(r"phish|social engineering|ClickFix|lure", s, re.I):
        return "phishing"
    if technique in ("Account Takeover", "Credential Theft") or re.search(
        r"credential|password spray|bot accounts|signing key|hijacked accounts", s, re.I
    ):
        return "credentials"
    return "unknown"


# ransomware.live sector names onto Hackmageddon's ISIC Rev.4 letters.
RL_SECTOR = {
    "healthcare": "Q - Human health and social work activities",
    "manufacturing": "C - Manufacturing",
    "construction": "F - Construction",
    "education": "P - Education",
    "financial services": "K - Financial and insurance activities",
    "technology": "J - Information and communication",
    "telecommunication": "J - Information and communication",
    "business services": "M - Professional, scientific and technical activities",
    "professional services": "M - Professional, scientific and technical activities",
    "consumer services": "S - Other service activities",
    "retail": "G - Wholesale and retail trade",
    "transportation/logistics": "H - Transportation and storage",
    "public sector": "O - Public administration and defence",
    "government": "O - Public administration and defence",
    "agriculture and food production": "A - Agriculture, forestry and fishing",
    "energy": "D - Electricity, gas, steam and air conditioning supply",
    "hospitality and tourism": "I - Accommodation and food service activities",
    "retail & e-commerce": "G - Wholesale and retail trade",
    "transportation": "H - Transportation and storage",
    "government & defense": "O - Public administration and defence",
    "hospitality": "I - Accommodation and food service activities",
    "energy & utilities": "D - Electricity, gas, steam and air conditioning supply",
    "other": "UNKNOWN",
    "not found": "UNKNOWN",
}


def attack_type(technique, summary):
    if technique == "DDoS":
        return "DDoS"
    if technique == "Ransomware":
        return "ransomware"
    if technique in ("Defacement", "Remote Device Manipulation"):
        return "disruption"
    if re.search(r"offline|outage|disrupt|halts|force majeure", summary, re.I) and not re.search(
        r"stole|exposed|exposing|accessed|copied|leak", summary, re.I
    ):
        return "disruption"
    if technique in ("Malware", "Phishing", "Financial Fraud", "Crypto Theft", "Prompt Injection"):
        return technique.lower()
    return "data theft"


RECORDS = re.compile(
    r"(?<![\d/])(?:about |up to |over |nearly |some )?([\d][\d,.]*)\s*(million)?\s+"
    r"(?:\w+\s){0,3}?(people|customers|records|patients|users|members|individuals|employees|merchant owners|workers|guests)",
    re.I,
)


def records(summary):
    best = 0
    for num, mil, _ in RECORDS.findall(summary):
        try:
            n = float(num.replace(",", ""))
        except ValueError:
            continue
        n = n * 1_000_000 if mil else n
        best = max(best, int(n))
    return str(best) if best else ""


def clean_group(actor):
    a = re.sub(r"\s*\(.*?\)\s*", " ", actor).strip()
    a = re.sub(r"\s+(ransomware group|ransomware|group|Ransom group)$", "", a, flags=re.I).strip()
    a = re.sub(r"\s+Ransom$", "", a).strip() if a == "INC Ransom" else a
    return a or "unknown"


def claim_rule(actor, summ):
    """The text rule: a leak-site phrase, or a claimed actor and a victim that has not commented."""
    return bool(LEAK_PHRASE.search(summ)) or (
        "claim" in actor.lower() and re.search(r"ha(s|ve) not (commented|confirmed)", summ, re.I) is not None
    )


def from_hackmageddon():
    rows = []
    for sheet, month in SHEETS:
        hand = month == HAND_MONTH
        for x in csv.DictReader(open(RAW / sheet, encoding="utf-8-sig")):
            if not x["ID"].strip():
                continue
            i = x["ID"].strip()
            if hand and i in HAND_TARGETS and not x["Target"].strip().startswith(HAND_TARGETS[i]):
                sys.exit(f"Hackmageddon ID {i} now names {x['Target'].strip()[:40]!r}, not {HAND_TARGETS[i]!r}: "
                         "the sheet was renumbered, so re-key SUPPLIER, CLAIM_OVERRIDE and HAND_TARGETS")
            actor = x["Threat Actor"].strip()
            summ = x["Summary"].strip()
            tech = x["Technique"].strip()
            claim_only = claim_rule(actor, summ)
            ev = "unknown" if claim_only else entry_vector(tech, summ)
            # December's hand layer: what a person reading the row decided, kept only where it differs.
            claim_hand, ev_hand = claim_only, ev
            if hand:
                claim_hand = CLAIM_OVERRIDE.get(i, claim_only)
                ev_hand = "unknown" if claim_hand else entry_vector(tech, summ)
                if i in SUPPLIER and "victim is the vendor" not in SUPPLIER[i]:
                    ev_hand = "supplier"
            group = "unknown" if actor.lower().startswith("unknown") else clean_group(actor)
            dd, mm, yy = x["Date Reported"].split("/")
            rows.append({
                "date": f"{yy}-{mm}-{dd}",
                "victim": x["Target"].strip(),
                "country": x["Target Country"].strip().replace("\n", ";"),
                "sector": x["Sector (ISIC Rev.4)"].strip().replace("\n", ";"),
                "group": group,
                "group_status": "n/a" if group == "unknown" else ("claimed" if "claim" in actor.lower() else "attributed"),
                "claim_only": "yes" if claim_only else "no",
                "claim_only_hand": ("yes" if claim_hand else "no") if claim_hand != claim_only else "",
                "entry_vector": ev,
                "entry_vector_hand": ev_hand if ev_hand != ev else "",
                "hm_initial_access": x["Initial Access (MITRE ATT&CK)"].strip(),
                "supplier_name": SUPPLIER.get(i, "") if hand else "",
                "attack_type": attack_type(tech, summ),
                "records_exposed": records(summ),
                "source": f"hackmageddon#{i}" if hand else f"hackmageddon-{month}#{i}",
                "source_url": x["Link"].strip(),
                "second_source": "",
                "summary": summ,
            })
    return rows


FIRST_DAY, LAST_DAY = "2026-10-01", "2026-12-23"
DEC_FIRST = "2026-12-01"


def rl_posted(first=FIRST_DAY, last=LAST_DAY):
    """ransomware.live listings posted from first to last, from every downloaded monthly file.
    Its monthly files go by the attack date the group gives, so one month's file alone
    misses that month's posts filed under earlier attack dates."""
    files = sorted((RAW / "backfill").glob("rl-2026-*.json")) + [RAW / "rl-2026-12.json"]
    seen, out = set(), []
    for f in files:
        for x in json.load(open(f, encoding="utf-8")):
            key = (x["group"].lower(), re.sub(r"[^a-z0-9]", "", x["victim"].lower()))
            if key in seen or not (first <= x["discovered"][:10] <= last):
                continue
            seen.add(key)
            out.append(x)
    return sorted(out, key=lambda x: x["discovered"])


DOMAIN = re.compile(r"^(www\.)?([a-z0-9-]+(\.[a-z0-9-]+)*?)\.[a-z]{2,6}(\.[a-z]{2})?$")


def norm(s):
    """A victim name for matching across sources: a web address keeps only its name
    ("homeinstead.co.uk" -> "homeinstead"), other names keep every letter and digit, and text
    after " (" or " - " is dropped ("ironSource Ltd. (a Unity company)" -> "ironsourceltd").
    Masked names ("A... F...", "M****C") and names under 2 characters match nothing."""
    s = s.lower().strip()
    if "..." in s or "*" in s:
        return ""
    s = re.split(r"\s+\(|\s+-\s+", s)[0].strip()
    m = DOMAIN.match(s) if " " not in s else None
    k = re.sub(r"[^a-z0-9]", "", m.group(2) if m else s)
    return k if len(k) >= 2 else ""


# A ransomware.live claim is already in Hackmageddon when a row there has the same victim
# name and a date this close to the posting.
SAME_CLAIM_DAYS = 31


def from_ransomware_live(known):
    """ransomware.live claims Hackmageddon lacks. known maps a victim name to its Hackmageddon dates."""
    rows = []
    for x in rl_posted():
        posted = date.fromisoformat(x["discovered"][:10])
        k = norm(x["victim"])
        if k and any(abs((date.fromisoformat(d) - posted).days) <= SAME_CLAIM_DAYS for d in known.get(k, ())):
            continue
        rows.append({
            "date": x["discovered"][:10],
            "victim": x["victim"],
            "country": x.get("country") or "UNKNOWN",
            "sector": RL_SECTOR.get((x.get("activity") or "not found").strip().lower(), x.get("activity")),
            "group": x["group"],
            "group_status": "claimed",
            "claim_only": "yes",
            "entry_vector": "unknown",
            "hm_initial_access": "",
            "supplier_name": "",
            "attack_type": "ransomware",
            "records_exposed": "",
            "source": "ransomware.live",
            "source_url": x["url"],
            "second_source": "",
            "data_size": (x.get("data_size") or "").strip(),
            "summary": (x.get("description") or "")[:300].replace("\n", " "),
        })
    return rows


# ransomware.live spells group names its own way; map to Hackmageddon's.
GROUP_ALIAS = {
    "thegentlemen": "The Gentlemen", "qilin": "Qilin", "incransom": "INC Ransom",
    "akira": "Akira", "m3rx": "M3rx", "play": "Play", "safepay": "Safepay",
    "inc": "INC Ransom", "everest": "Everest", "interlock": "Interlock",
}


# Campaign or advisory rows that name no single victim ("Organizations running X").
ADVISORY = re.compile(r"^(Organizations running|Organizations listed|Sites running|Developers|Windows users|macOS users|"
                      r"Android users|Mobile users|Gamers|Roblox|Visitors|Unknown targets|Routers|Cryptocurrency users|"
                      r"Microsoft (Store|365)|Internet-exposed|German-speaking|Companies targeted|More than|"
                      r"Facebook account|Users of|State unemployment|US tech|Government, scientific|\d+ (organizations|entities))", re.I)


def write_postings():
    """ransomware.live posting times, for the batch-posting chart."""
    with open(HERE / "ransomware-live-postings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["discovered_utc", "group", "victim", "country"])
        for x in rl_posted(DEC_FIRST):
            w.writerow([x["discovered"][:19] + "Z", GROUP_ALIAS.get(x["group"].lower(), x["group"]), x["victim"], x.get("country") or ""])


CVE = re.compile(r"CVE-\d{4}-\d{4,7}", re.I)


def add_kev(rows):
    """CVEs named in the summary, and for those in CISA's Known Exploited Vulnerabilities list the
    earliest date CISA added one and whether CISA marks any as used in ransomware campaigns."""
    kev = {v["cveID"]: v for v in json.load(open(RAW / "kev" / "kev.json", encoding="utf-8"))["vulnerabilities"]}
    for r in rows:
        cves = sorted({c.upper() for c in CVE.findall(r["summary"])})
        hits = [kev[c] for c in cves if c in kev]
        r["cves"] = ";".join(cves)
        r["kev_added"] = min((v["dateAdded"] for v in hits), default="")
        r["kev_ransomware"] = ("Known" if any(v.get("knownRansomwareCampaignUse") == "Known" for v in hits)
                               else "Unknown" if hits else "")


# Matching a notice to a claim, as settled in the mission's "Decide how a notice matches a claim".
NOTICE_WINDOW_DAYS = 90
LEGAL_SUFFIX = re.compile(r"\b(inc|incorporated|corp|corporation|co|company|llc|ltd|limited|lp|llp|plc|pllc|pc|pa|"
                          r"group|holdings|the|of|and|dba)\b")


def name_key(s):
    """Lower-case, drop brackets, a domain ending and legal suffixes; "L.L.P." counts as "llp"."""
    s = re.sub(r"\(.*?\)", " ", s.lower()).split(" d/b/a ")[0]
    s = re.sub(r"^www\.", "", s)
    s = re.sub(r"\.(com|net|org|io|co|us)\b.*", "", s)
    s = " ".join(re.sub(r"[^a-z0-9 ]", " ", s).split())
    while True:  # join runs of single letters: "l l p" -> "llp"
        t = re.sub(r"\b([a-z]) ([a-z])\b", r"\1\2", s)
        if t == s:
            break
        s = t
    return " ".join(LEGAL_SUFFIX.sub(" ", s).split())


def names_match(a, b):
    """Exact after cleaning (5 characters or more), or one name's words all inside the other's, two or more shared."""
    if len(a) < 5 or len(b) < 5:
        return False
    if a == b:
        return True
    wa, wb = set(a.split()), set(b.split())
    small, big = (wa, wb) if len(wa) <= len(wb) else (wb, wa)
    return len(small) >= 2 and small <= big


UNIT_GB = {"k": 1e-6, "m": 1e-3, "g": 1, "t": 1e3}


def size_gb(stated):
    """The group's stated size in GB, when it gives a number and a unit; otherwise blank."""
    m = re.match(r"~?\s*([\d.,]+)\s*\+?\s*([kmgt])(i?b)?\b", stated.strip(), re.I)
    if not m:
        return ""
    try:
        n = float(m.group(1).replace(",", "")) * UNIT_GB[m.group(2).lower()]
    except ValueError:
        return ""
    return f"{n:.3f}".rstrip("0").rstrip(".")


def add_data_size(rows):
    """ransomware.live's data_size, as the group stated it. Hackmageddon rows take it from
    the ransomware.live post with the same victim name, when there is one."""
    stated = {}
    for x in rl_posted():
        if (x.get("data_size") or "").strip():
            if norm(x["victim"]):
                stated.setdefault(norm(x["victim"]), x["data_size"].strip())
    for r in rows:
        r["data_size"] = r.get("data_size") or (stated.get(norm(r["victim"]) or None, "") if r["source"] != "ransomware.live" else "")
        r["data_size_gb"] = size_gb(r["data_size"])


def add_notices(rows):
    """Tie each row to the official notices or filings in confirmations.csv that name it within
    NOTICE_WINDOW_DAYS either way. A matched leak-site claim stops being claim-only."""
    notices = [(name_key(n["organisation"]), n) for n in csv.DictReader(open(HERE / "confirmations.csv", encoding="utf-8"))]
    for r in rows:
        r.update(notice_sources="", notice_date="", notice_gap_days="", notice_url="", confirmed_by_notice="no",
                 notice_attack="", notice_data_types="")
        if r["advisory"] == "yes":
            continue
        k, day = name_key(r["victim"]), date.fromisoformat(r["date"])
        hits = []
        for nk, n in notices:
            gap = (date.fromisoformat(n["notice_date"]) - day).days
            if abs(gap) <= NOTICE_WINDOW_DAYS and names_match(k, nk):
                hits.append((abs(gap), gap, n))
        if not hits:
            continue
        hits.sort(key=lambda h: (h[0], h[2]["notice_date"], h[2]["source"]))
        _, gap, nearest = hits[0]
        r["notice_sources"] = ";".join(sorted({h[2]["source"] for h in hits}))
        r["notice_date"] = nearest["notice_date"]
        r["notice_gap_days"] = str(gap)
        r["notice_url"] = nearest["url"]
        # every matching notice's tags, so a California letter adds data types to an HHS report
        for col, key in (("notice_attack", "attack"), ("notice_data_types", "data_types")):
            tags = []
            for h in hits:
                tags += [t for t in (h[2].get(key) or "").split(";") if t and t not in tags]
            r[col] = ";".join(tags)
        if r["claim_only"] == "yes":
            r["confirmed_by_notice"] = "yes"
            r["claim_only"] = "no"


def name_forms(victim):
    """Every match key for a victim: the whole name, and the part in brackets as a second name
    ("Retail Zoo (Boost Juice)" -> "retailzoo", "boostjuice")."""
    forms = {norm(victim)}
    forms |= {norm(b) for b in re.findall(r"\(([^)]+)\)", victim)}
    return {f for f in forms if len(f) >= 5}


def same_victim(a, b):
    """News rows against existing rows: the same victim within SAME_CLAIM_DAYS, when a name form
    is equal, or one is the start of the other (8 characters or more, "flightcentre" and
    "flightcentretravelgroup"), or one name's words all sit inside the other's (names_match).
    The two looser tests also need a shared country, or a row with none stated."""
    if abs((date.fromisoformat(a["date"]) - date.fromisoformat(b["date"])).days) > SAME_CLAIM_DAYS:
        return False
    fa, fb = name_forms(a["victim"]), name_forms(b["victim"])
    if fa & fb:
        return True
    ca, cb = set(a["country"].split(";")), set(b["country"].split(";"))
    if not (ca & cb or "UNKNOWN" in ca | cb):
        return False
    if any(x.startswith(y) or y.startswith(x) for x in fa for y in fb if min(len(x), len(y)) >= 8):
        return True
    return names_match(name_key(a["victim"]), name_key(b["victim"]))


def add_news(rows):
    """CyberSecurity Hunter, then Skylance, rows that no earlier row already has."""
    added = {}
    for name, found in (("cybersecurityhunter", from_csh(FIRST_DAY, LAST_DAY, entry_vector, attack_type, records)),
                        ("skylance", from_skylance(FIRST_DAY, LAST_DAY, entry_vector, attack_type, records))):
        new = [r for r in found if not any(same_victim(r, x) for x in rows)]
        rows += new
        added[name] = (len(found), len(new))
    return added


def main():
    hm = from_hackmageddon()
    known = {}
    for r in hm:
        if norm(r["victim"]):
            known.setdefault(norm(r["victim"]), []).append(r["date"])
    rl = from_ransomware_live(known)
    rows = hm + rl
    news = add_news(rows)
    filled = fill_countries(rows)
    for r in rows:
        r["group"] = GROUP_ALIAS.get(r["group"].lower(), r["group"])
        r["group"] = {"INC Ransom group": "INC Ransom", "INC": "INC Ransom"}.get(r["group"], r["group"])
        r["advisory"] = "yes" if ADVISORY.search(r["victim"]) else "no"
        r["month"] = r["date"][:7]
    rows.sort(key=lambda r: (r["date"], r["source"]))
    add_kev(rows)
    add_notices(rows)
    add_data_size(rows)
    with open(HERE / "incidents.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    write_postings()
    print(f"hackmageddon {len(hm)}  ransomware.live extra {len(rl)}  "
          + "  ".join(f"{k} {n} found, {a} added" for k, (n, a) in news.items())
          + f"  total {len(rows)}  "
          f"with a notice {sum(bool(r['notice_sources']) for r in rows)}")
    print("country: " + "  ".join(f"{k} {n}" for k, n in sorted(filled.items(), key=lambda kv: -kv[1])))


if __name__ == "__main__":
    main()

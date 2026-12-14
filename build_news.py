"""Incidents from two news trackers that list company disclosures and press reports within a
day or so, which Hackmageddon may add weeks later or not at all:

- CyberSecurity Hunter (cybersecurityhunter.com): Australian and New Zealand breaches, from its
  "Data breaches" RSS feed (fetch/csh.py).
- Skylance Security briefings (skylancesecurity.com/briefings): global incident briefings, from
  each briefing page (fetch/skylance.py). Only facts are kept from Skylance: the organisation,
  date, evidence badge and the primary-source link it cites, never its own wording.

build.py adds a row from either source only when no Hackmageddon or ransomware.live row
already has the same victim within SAME_CLAIM_DAYS, and adds Skylance rows only when
CyberSecurity Hunter lacks them too. Dates are the publication date in UTC, as for ransomware.live.
"""
import html
import re
import xml.etree.ElementTree as ET
from datetime import timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

NEWS = Path(__file__).resolve().parent / "raw" / "news"

# CyberSecurity Hunter's sector categories onto Hackmageddon's ISIC Rev.4 letters.
CSH_SECTOR = {
    "Health": "Q - Human health and social work activities",
    "Retail": "G - Wholesale and retail trade",
    "Government": "O - Public administration and defence",
    "Technology": "J - Information and communication",
    "Hospitality": "I - Accommodation and food service activities",
    "Education": "P - Education",
    "Financial services": "K - Financial and insurance activities",
    "Media": "J - Information and communication",
    "Professional services": "M - Professional, scientific and technical activities",
    "Transport": "H - Transportation and storage",
    "Energy and utilities": "D - Electricity, gas, steam and air conditioning supply",
    "Not-for-profit": "S - Other service activities",
    "Mining and resources": "B - Mining and quarrying",
    "Events": "R - Arts, entertainment and recreation",
    "Manufacturing": "C - Manufacturing",
    "Construction and property": "F - Construction",
}
CSH_COUNTRY = {"Australia": "AU", "New Zealand": "NZ"}
CSH_STATUS = {"Confirmed", "Media report, unconfirmed", "Alleged by threat actor"}
# "Origin Energy (1Bill) cyber incident" -> "Origin Energy (1Bill)"
CSH_SUFFIX = re.compile(r"\s+(data breach|cyber ?incident|cyber ?attack|ransomware attack|security incident|data leak|breach)$", re.I)


# Skylance files a briefing under a region, the first part of its address ("br-2026-12-04-...");
# "global" covers every other country.
SKY_REGION = {"br": "BR", "mx": "MX", "id": "ID", "th": "TH", "my": "MY", "ae": "AE", "ph": "PH", "sa": "SA"}
# A briefing led by a police force or prosecutor reports an operation, not a victim's incident.
SKY_AGENCY = re.compile(r"\b(police|polícia|europol|interpol|fbi|justice department|department of justice|prosecutor)\b", re.I)
# For a Global briefing, the countries named in its "Affected organization" line.
SKY_COUNTRY = [
    (r"\b(US|U\.S\.|United States|American)\b", "US"), (r"\b(UK|United Kingdom|British|England)\b", "GB"),
    (r"\bAustralia(n)?\b", "AU"), (r"\bNew Zealand\b", "NZ"), (r"\bCanad(a|ian)\b", "CA"), (r"\bJapan(ese)?\b", "JP"),
    (r"\b(South Korea|Korean)\b", "KR"), (r"\b(France|French)\b", "FR"), (r"\b(Germany|German)\b", "DE"),
    (r"\b(Ital(y|ian))\b", "IT"), (r"\b(Spain|Spanish)\b", "ES"), (r"\b(Netherlands|Dutch)\b", "NL"),
    (r"\bIndia(n)?\b", "IN"), (r"\b(China|Chinese)\b", "CN"), (r"\b(Taiwan(ese)?)\b", "TW"), (r"\bSingapore(an)?\b", "SG"),
    (r"\b(Hong Kong)\b", "HK"), (r"\bIsrael(i)?\b", "IL"), (r"\b(Switzerland|Swiss)\b", "CH"), (r"\b(Belgi(um|an))\b", "BE"),
    (r"\b(Swed(en|ish))\b", "SE"), (r"\b(Norw(ay|egian))\b", "NO"), (r"\b(Denmark|Danish)\b", "DK"), (r"\b(Ireland|Irish)\b", "IE"),
    (r"\b(Poland|Polish)\b", "PL"), (r"\b(Turkey|Turkish|Türkiye)\b", "TR"), (r"\bSouth Africa(n)?\b", "ZA"),
]
SKY_KEEP = {"Official Notice", "Reported Incident"}
# Briefings about flaws rather than victims, such as CISA's Known Exploited Vulnerabilities additions.
SKY_ADVISORY = re.compile(r"\bCISA\b|\bKEV\b|known exploited|kev-additions|patch tuesday|zero-day in", re.I)


def plain(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or ""))).strip()


def from_csh(first, last, entry_vector, attack_type, records):
    """CyberSecurity Hunter items published from first to last (UTC dates), one row each.
    Items its status calls "Alleged by threat actor" are leak-site claims; "Confirmed" and
    "Media report, unconfirmed" are confirmed incidents in this dataset's sense (reported by
    the victim or the press)."""
    items = {}
    for f in sorted((NEWS / "csh").glob("page-*.xml")):
        for it in ET.parse(f).getroot().findall("./channel/item"):
            items[it.findtext("link")] = it
    rows = []
    for link, it in items.items():
        day = parsedate_to_datetime(it.findtext("pubDate")).astimezone(timezone.utc).date().isoformat()
        if not (first <= day <= last):
            continue
        cats = [c.text for c in it.findall("category")]
        status = next((c for c in cats if c in CSH_STATUS), "")
        claim = status == "Alleged by threat actor"
        desc = plain(it.findtext("description"))[:300]
        ev = "unknown" if claim else entry_vector("", desc)
        if not claim and "Supply chain attacks" in cats:
            ev = "supplier"
        sectors = [CSH_SECTOR[c] for c in cats if c in CSH_SECTOR]
        rows.append({
            "date": day,
            "victim": CSH_SUFFIX.sub("", plain(it.findtext("title"))),
            "country": ";".join(CSH_COUNTRY[c] for c in cats if c in CSH_COUNTRY) or "UNKNOWN",
            "sector": sectors[0] if sectors else "UNKNOWN",
            "group": "unknown",
            "group_status": "n/a",
            "claim_only": "yes" if claim else "no",
            "entry_vector": ev,
            "hm_initial_access": "",
            "supplier_name": "",
            "attack_type": "ransomware" if "Ransomware" in cats else attack_type("", desc),
            "records_exposed": records(desc),
            "source": "cybersecurityhunter",
            "source_url": link,
            "source_status": status,
            "second_source": "",
            "summary": desc,
        })
    return rows


def sky_fact(page, kind):
    m = re.search(rf'data-fact-kind="{kind}".*?<dd class="skp-facts-value">(.*?)</dd>', page, re.S)
    return plain(m.group(1)) if m else ""


def sky_victim(title, target):
    """The organisation: the title's lead before ": " ("PostHog: Confirms ..."), else the
    "Affected organization" line up to its first comma, bracket or full stop."""
    title = re.sub(r"^Late addition:\s*", "", title)
    lead = title.split(": ")[0] if ": " in title else ""
    # "Todoist breached", "Jeonbuk Bank (Korea) hit by an AI-agent attack" -> the name alone
    lead = re.sub(r"\s+(breached|hacked|hit by\b.*|suffers\b.*|reports\b.*|confirms\b.*|discloses\b.*)$", "", lead, flags=re.I)
    if lead and len(lead) <= 60:
        return lead
    return re.split(r",\s|\s\(|;\s|\.\s", target)[0].strip()[:80]


def from_skylance(first, last, entry_vector, attack_type, records):
    """Skylance briefings dated first to last that its badge calls an Official Notice or a
    Reported Incident and that name an affected organisation (the "Deep Dive" briefings).
    Actor-claim briefings are left out, because ransomware.live already lists leak-site
    claims. Regulator guidance, police operations and fraud alerts carry no affected
    organisation, so they fall out too. Only facts are kept: organisation, date, country,
    badge and the primary-source link; Skylance's text only feeds the vector, type and
    record rules and is not stored."""
    rows = []
    for f in sorted((NEWS / "skylance").glob("*.html")):
        day = re.match(r"[a-z]+-(\d{4}-\d{2}-\d{2})-", f.name).group(1)
        if not (first <= day <= last):
            continue
        page = f.read_text(encoding="utf-8", errors="replace")
        target = sky_fact(page, "target")
        head = plain(re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S))
        badge = next((b for b in ("Official Notice", "Reported Incident", "Unconfirmed Actor Claim")
                      if re.search(rf"min read {b}\b", head)), "")
        if badge not in SKY_KEEP or not target:
            continue
        title = plain(re.search(r"<title[^>]*>(.*?)</title>", page, re.S).group(1)).replace(" | Skylance", "")
        victim = sky_victim(title, target)
        if SKY_AGENCY.search(victim) or SKY_ADVISORY.search(title + " " + f.stem):
            continue
        region = f.name.split("-")[0]
        if region in SKY_REGION:
            country = SKY_REGION[region]
        else:
            found = sorted({code for pat, code in SKY_COUNTRY if re.search(pat, target)})
            if not found:  # names written in Japanese or Korean script
                found = ["JP"] if re.search(r"[\u3040-\u30ff]|株式会社", victim + target) else \
                        ["KR"] if re.search(r"[\uac00-\ud7af]", victim + target) else []
            country = found[0] if len(found) == 1 else ("MULTIPLE" if found else "UNKNOWN")
        links = [u for u in re.findall(r'href="(https?://[^"]+)"', page)
                 if not re.search(r"skylancesecurity\.com|linkedin\.com|twitter\.com|x\.com/|facebook\.com", u)]
        facts = " ".join(sky_fact(page, k) for k in ("incident", "vector", "data"))
        rows.append({
            "date": day,
            "victim": victim,
            "country": country,
            "sector": "UNKNOWN",
            "group": "unknown",
            "group_status": "n/a",
            "claim_only": "no",
            "entry_vector": entry_vector("", sky_fact(page, "vector") or facts),
            "hm_initial_access": "",
            "supplier_name": "",
            "attack_type": "ransomware" if re.search(r"\bransomware\b", title, re.I) else attack_type("", facts),
            "records_exposed": records(sky_fact(page, "data")),
            "source": "skylance",
            "source_url": f"https://skylancesecurity.com/briefings/{f.stem}",
            "source_status": badge,
            "second_source": links[0] if links else "",
            "summary": "",
        })
    return rows

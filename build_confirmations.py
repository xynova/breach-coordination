"""Build confirmations.csv: one row per official notice or filing that names a breached organisation.

Run from tmp/breach-dataset, after the fetch/ scripts:  python3 -I build_confirmations.py

Sources so far:
  sec  SEC 8-K filings (Item 1.05 or Item 8.01) whose item text says the company found an incident.
  ca   California attorney-general breach notices, by reported date.
  wa   Washington attorney-general breach notices, by date submitted, with cause and residents affected.
  hhs  HHS OCR breach portal (US healthcare, 500 or more people), hacking and unauthorised access only.

Each notice also gets `attack` and `data_types` tags (see notice_text.py) and `tagged_from`, which says
where they came from: California's letters, Washington's attack field, HHS's fields or the 8-K item text.
"""
import csv
import sys
import html
import json
import re
import urllib.parse
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from notice_text import SAYS_INVOLVED, attack_tags, data_tags, read_letter  # noqa: E402
from pdftext import pdf_text  # noqa: E402

RAW = HERE / "raw"
FIRST, LAST = "2026-10-01", "2026-12-14"   # notices kept: the months the incident data covers
COLUMNS = ["source", "notice_date", "organisation", "ticker", "detail", "people_affected", "url",
           "attack", "data_types", "tagged_from"]

# An item heading, then within 2,500 characters a sentence where the company found an incident.
SEC_HEAD = re.compile(r"Item\s*(1\.05|8\.01)", re.I)
SEC_EVENT = re.compile(
    r"(became aware|detected|identified|discovered|experienced|determined that)[^.]{0,250}"
    r"(cybersecurity incident|unauthori[sz]ed (access|third part|actor|activity)|ransomware|threat actor|"
    r"cyber ?attack|suspicious activity|anomalous activity)", re.I)
# Merger agreements and risk text use the same words to say nothing happened.
SEC_DENY = re.compile(r"has not|have not|neither|\bno (person|target|group|member|loan party|company)|"
                      r"knowledge of|vulnerable to|could|may ", re.I)
NAME = re.compile(r"^(.*?)\s+\((?:([A-Z.,\- ]+)\)\s+\()?CIK")


def from_sec():
    rows = {}
    for search in sorted((RAW / "sec").glob("efts-*.json")):
        hits = {h["_id"]: h["_source"] for h in json.load(open(search, encoding="utf-8"))}
        for f in sorted((RAW / "sec" / "docs").iterdir()):
            adsh, fname = f.name[:-4].split("--", 1)
            s = hits.get(f"{adsh}:{fname}")
            if s is None or adsh in rows:
                continue
            url, text = f.read_text(encoding="utf-8").split("\n", 1)
            text = html.unescape(text)
            for h in SEC_HEAD.finditer(text):
                m = SEC_EVENT.search(text, h.end(), h.end() + 2500)
                if not m or SEC_DENY.search(text[max(h.end(), m.start() - 120): m.end()]):
                    continue
                n = NAME.match(s["display_names"][0])
                item = text[h.end(): h.end() + 2500]
                rows[adsh] = {
                    "source": f"sec-8k-item-{h.group(1)}",
                    "notice_date": s["file_date"],
                    "organisation": (n.group(1) if n else s["display_names"][0]).strip(),
                    "ticker": ((n.group(2) or "") if n else "").split(",")[0].strip(),
                    "detail": text[m.start(): m.end() + 160].strip(),
                    "people_affected": "",
                    "url": url.strip(),
                    "attack": ";".join(attack_tags(item)),
                    "data_types": ";".join(data_tags(" ".join(x.group(0) for x in SAYS_INVOLVED.finditer(item)))),
                    "tagged_from": "8-K item text",
                }
                break
    return list(rows.values())


def ca_letters():
    """Tags from the letters fetch/ca_letters.py saved, keyed by (organisation, reported date)."""
    index = RAW / "ca-letters" / "index.csv"
    out = {}
    if not index.exists():
        return out
    for x in csv.DictReader(open(index, encoding="utf-8")):
        attack, data, hows = [], [], []
        for name in filter(None, x["letters"].split(";")):
            a, d, how = read_letter(pdf_text((RAW / "ca-letters" / x["report_id"] / name).read_bytes()))
            attack += [t for t in a if t not in attack]
            data += [t for t in d if t not in data]
            hows.append(how)
        how = ("letter headings" if "letter headings" in hows else hows[0]) if hows else x["status"]
        out[(squash(x["organisation"]), x["reported_date"])] = (x["report_url"], attack, data, "California " + how)
    return out


def squash(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def from_ca():
    letters = ca_letters()
    rows = []
    for x in csv.DictReader(open(RAW / "ag" / "ca.csv", encoding="utf-8-sig")):
        reported = datetime.strptime(x["Reported Date"].strip(), "%m/%d/%Y").date().isoformat()
        if not FIRST <= reported <= LAST:
            continue
        name = x["Organization Name"].strip()
        url, attack, data, how = letters.get((squash(name), reported), ("", [], [], "California letter not fetched"))
        rows.append({
            "source": "ca-ag", "notice_date": reported, "organisation": name, "ticker": "",
            "detail": "Breach dates: " + (x["Date(s) of Breach  (if known)"].strip() or "not given"),
            "people_affected": "",
            "url": url or "https://oag.ca.gov/privacy/databreach/list?field_sb24_org_name_value=" + urllib.parse.quote(name),
            "attack": ";".join(attack), "data_types": ";".join(data), "tagged_from": how,
        })
    return rows


# Washington's cyberattacktype; "Other" or blank on a cyberattack says only that someone got in.
WA_ATTACK = {"Ransomware": "ransomware", "Phishing": "phishing or email account", "Malware": "malware",
             "Skimmers": "malware"}


def from_wa():
    rows = []
    for x in json.load(open(RAW / "ag" / "wa.json", encoding="utf-8")):
        submitted = (x.get("datesubmitted") or "")[:10]
        if not FIRST <= submitted <= LAST:
            continue
        rows.append({
            "source": "wa-ag", "notice_date": submitted, "organisation": x["name"].strip().rstrip(",").strip(), "ticker": "",
            "detail": "; ".join(filter(None, [x.get("databreachcause"), x.get("industrytype"),
                                              "aware " + x["dateaware"][:10] if x.get("dateaware") else ""])),
            "people_affected": x.get("washingtoniansaffected", ""),
            "url": "https://data.wa.gov/Consumer-Protection/Data-Breach-Notifications-Affecting-Washington-Res/sb4j-ca4h",
            "attack": WA_ATTACK.get(x.get("cyberattacktype") or "", "unauthorised access"
                                    if x.get("databreachcause") in ("Cyberattack", "Unauthorized Access") else ""),
            "data_types": "", "tagged_from": "Washington attack field",
        })
    return rows


HHS_CYBER = {"Hacking/IT Incident", "Unauthorized Access/Disclosure"}


def from_hhs():
    """The export's first and eighth headers come out as Java object names, so columns are read by position:
    name, state, entity type, individuals affected, submission date, breach type, location, business associate."""
    rows = []
    with open(RAW / "hhs" / "under-investigation.csv", encoding="utf-8") as f:
        r = csv.reader(f)
        next(r)
        for name, state, etype, affected, submitted, btype, location, ba, *_ in r:
            day = datetime.strptime(submitted.strip(), "%m/%d/%Y").date().isoformat()
            if btype.strip() not in HHS_CYBER or not FIRST <= day <= LAST:
                continue
            rows.append({
                "source": "hhs-ocr", "notice_date": day, "organisation": name.strip(), "ticker": "",
                "detail": f"{btype.strip()}; {location.strip()}; {etype.strip()}, {state.strip()}"
                          + ("; business associate involved" if ba.strip() == "Yes" else ""),
                "people_affected": affected.strip(),
                "url": "https://ocrportal.hhs.gov/ocr/breach/breach_report.jsf",
                # HHS reports cover protected health information by definition; "Email" is where it was held.
                "attack": "phishing or email account" if "Email" in location else "unauthorised access",
                "data_types": "medical information", "tagged_from": "HHS fields",
            })
    return rows


def main():
    rows = sorted(from_sec() + from_ca() + from_wa() + from_hhs(), key=lambda r: (r["notice_date"], r["organisation"]))
    with open(HERE / "confirmations.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by[r["source"]] = by.get(r["source"], 0) + 1
    print(f"confirmations {len(rows)}", by)


if __name__ == "__main__":
    main()

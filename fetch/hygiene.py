"""Find each confirmed victim's web domain and read its public DNS records, into raw/hygiene/.

Usage, from the repo root:  python3 -I fetch/hygiene.py

Covers the confirmed incidents (claim_only "no") that build_entry.py either gave a way in
(entry_vector_full is not "unknown") or left unknown because the victim has not said or is still
investigating. Those two groups are what build_hygiene.py compares.

The domain comes from the first link the row carries (the Skylance primary source, the news report
or the official notice) whose address shares a word with the victim's name. Failing that, Clearbit's
free company autocomplete is asked for the name, and its answer is kept only when it shares at least
two of the name's words (one, for a one-word name). Answers are cached in raw/hygiene/lookup.json.

For each domain the script reads, with dig, the DMARC record (_dmarc.<domain>), the SPF record, the
mail servers, and the addresses of the domain, www and a few remote-access names (vpn, remote,
sslvpn, citrix, access, owa, gw, fw). Only public DNS answers are read; no victim server is contacted.
Results go to raw/hygiene/domains.csv and raw/hygiene/dns.json. Domains already read are skipped.
"""
import concurrent.futures as cf
import csv
import json
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "raw" / "hygiene"
SECOND_LEVEL = {"co", "or", "ne", "ac", "go", "gov", "com", "net", "org", "edu", "ed", "lg", "gr"}
STOP = {"the", "inc", "ltd", "corp", "company", "group", "bank", "official", "officially", "japan", "firm",
        "systems", "system", "certain", "its", "and", "for", "one", "internal", "holdings", "co"}
SUBS = ["", "www.", "vpn.", "remote.", "sslvpn.", "portal.", "mail.", "owa.", "webmail.", "gw.", "fw.",
        "access.", "citrix."]


def group(row):
    vector = row["entry_vector_full"] or row["entry_vector"]
    if vector != "unknown":
        return "named"
    if row["entry_unknown_why"] in ("not disclosed", "still investigating"):
        return "silent"
    return ""


def registered(host):
    """www.toho-gas.co.jp -> toho-gas.co.jp; news.example.com -> example.com."""
    parts = host.lower().split(".")
    if len(parts) >= 3 and (parts[-2] in SECOND_LEVEL or (len(parts[-1]) == 2 and len(parts[-2]) <= 3)):
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def words(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return [w for w in re.findall(r"[a-z0-9]+", text) if len(w) >= 3 and w not in STOP]


def clean_name(victim):
    """'Certain customer-facing systems of education-technology company Turnitin' -> 'Turnitin'."""
    name = re.sub(r"\(.*?\)", "", victim)
    m = re.search(r"\b(?:of|at|used by)\s+(?:[a-z\-–\s]+?\s(?:company|firm)\s+)?([A-Z].*)$", name)
    if m and re.match(r"^(Certain|One|A |An |The |Some|Customer|Internal)", name):
        name = m.group(1)
    name = re.sub(r"^(Japan|Korea|Brazil|Taiwan)('s)?\s+(IT\s+)?(firm\s+)?", "", name)
    name = re.sub(r"\s+(officially|publishes.*|data breach.*)$", "", name, flags=re.I)
    return name.strip(" ’'\"")


def link_domain(name, urls):
    for url in urls:
        host = urllib.parse.urlparse(url).netloc.lower().split(":")[0]
        if not host:
            continue
        domain = registered(host)
        label = domain.split(".")[0].replace("-", "")
        for w in words(name):
            if w in label or (len(label) >= 4 and label in w) or (len(w) >= 4 and label.startswith(w[:4])):
                return domain
    return ""


def close_enough(name, suggestion):
    a, b = set(words(name)), set(words(suggestion))
    hits = sum(1 for x in a if x in b or any(len(x) >= 5 and x[:5] == y[:5] for y in b))
    return hits > 0 and hits >= min(2, len(a))


def lookup(name, cache):
    if name not in cache:
        query = urllib.parse.quote(name[:60])
        try:
            with urllib.request.urlopen(f"https://autocomplete.clearbit.com/v1/companies/suggest?query={query}",
                                        timeout=10) as r:
                cache[name] = json.load(r)
        except Exception:
            cache[name] = []
        time.sleep(0.25)
    for s in cache[name][:3]:
        if close_enough(name, s["name"]):
            return s["domain"].lower(), s["name"]
    return "", ""


def dig(name, kind):
    try:
        out = subprocess.run(["dig", "+short", "+time=3", "+tries=1", kind, name],
                             capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return []
    return [line.strip().strip('"') for line in out.splitlines() if line.strip()]


def read_dns(domain):
    dmarc = " ".join("".join(x.split('" "')) for x in dig("_dmarc." + domain, "TXT"))
    spf = any("v=spf1" in x for x in dig(domain, "TXT"))
    mx = [x.split()[-1].rstrip(".").lower() for x in dig(domain, "MX") if " " in x]
    ips = {}
    for sub in SUBS:
        for ip in dig(sub + domain, "A"):
            if re.match(r"^\d+\.\d+\.\d+\.\d+$", ip):
                ips.setdefault(ip, []).append(sub or "@")
    return domain, {"dmarc": dmarc, "spf": spf, "mx": mx, "ips": ips}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cache_file, dns_file = OUT / "lookup.json", OUT / "dns.json"
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    rows = []
    with open(ROOT / "incidents.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["claim_only"] != "no" or not group(row):
                continue
            name = clean_name(row["victim"])
            domain = link_domain(name, (row["second_source"], row["source_url"], row["notice_url"]))
            found = "link" if domain else ""
            if not domain and words(name):
                domain, match = lookup(name, cache)
                found = f"lookup: {match}" if domain else ""
            rows.append({"date": row["date"], "victim": row["victim"], "source_url": row["source_url"],
                         "domain": domain, "domain_from": found})
    cache_file.write_text(json.dumps(cache, ensure_ascii=False))
    with open(OUT / "domains.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    records = json.loads(dns_file.read_text()) if dns_file.exists() else {}
    todo = sorted({r["domain"] for r in rows if r["domain"]} - set(records))
    with cf.ThreadPoolExecutor(8) as pool:
        for domain, rec in pool.map(read_dns, todo):
            records[domain] = rec
    dns_file.write_text(json.dumps(records))
    print(f"{len(rows)} incidents, {sum(1 for r in rows if r['domain'])} with a domain, "
          f"{len(todo)} domains read now", file=sys.stderr)


if __name__ == "__main__":
    main()

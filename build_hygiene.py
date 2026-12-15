"""Compare the email and remote-access settings of victims who named the way in with victims who stayed silent.

Usage, from the repo root:  python3 -I build_hygiene.py   (after fetch/hygiene.py)

Reads raw/hygiene/domains.csv and raw/hygiene/dns.json and writes hygiene-by-group.csv: one row per
region (all, Japan, outside Japan) and group, with how many victim domains show each signal.

- named: a confirmed incident whose way in is known (entry_vector_full is not "unknown").
- silent: a confirmed incident still unknown because the victim has not said or is still investigating.

A domain counts once per group. Domains that appear in both groups are left out of both, so the
groups never share a victim. Only counts are written, never a domain or a victim's settings: the
per-victim results stay in raw/, which git ignores.

Signals, from public DNS as read on the fetch day (not on the day of the breach):
- dmarc_enforced: the DMARC record tells mail servers to quarantine or reject mail that fails checks.
- dmarc_monitor_only: a DMARC record with p=none, which only reports.
- dmarc_missing: no DMARC record.
- no_spf: no SPF record listing the servers allowed to send the domain's mail.
- own_mail_server: every mail server sits under the victim's own domain and none is a known hosted
  mail or filtering service.
- remote_access_name: vpn, remote, sslvpn, citrix, access, owa, gw or fw under the domain resolves to
  an address other than the website's. Left out when every name resolves to the same addresses,
  which means the domain answers any name (a wildcard).
"""
import collections
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw" / "hygiene"
HOSTED = re.compile(
    r"outlook\.com|google|googlemail|pphosted|mimecast|barracuda|messagelabs|iphmx|trendmicro|fireeye|sophos|"
    r"hornet|cloudflare|zoho|amazonaws|naver|daum|kakao|secureserver|ovh|ionos|gandi|proofpoint|forcepoint|"
    r"symantec|mailgun|sendgrid|yahoo|icloud|fastmail|mxrecord|spamexperts|antispam|mailcontrol|cisco|"
    r"messagingengine|qq\.com|aliyun|163\.com|sakura|kagoya|xserver|onamae|cybermail|nifty|bizmail|ocn|plala|"
    r"biglobe|so-net|kddi|odn|cpi|wadax|heteml|lolipop|cloudmail|mx\.sina", re.I)
REMOTE = {"vpn.", "remote.", "sslvpn.", "citrix.", "access.", "owa.", "gw.", "fw."}
SIGNALS = ["dmarc_enforced", "dmarc_monitor_only", "dmarc_missing", "no_spf", "own_mail_server",
           "remote_access_name"]


def group(row):
    vector = row["entry_vector_full"] or row["entry_vector"]
    if vector != "unknown":
        return "named"
    if row["entry_unknown_why"] in ("not disclosed", "still investigating"):
        return "silent"
    return ""


def signals(domain, rec):
    text = rec["dmarc"].lower()
    m = re.search(r"\bp=\s*(\w+)", text)
    policy = m.group(1) if "v=dmarc1" in text and m else "missing"
    mx = rec["mx"]
    names = collections.defaultdict(set)
    for ip, subs in rec["ips"].items():
        for sub in subs:
            names[sub].add(ip)
    website = names.get("@", set()) | names.get("www.", set())
    wildcard = len(names) > 5 and len({frozenset(v) for v in names.values()}) == 1
    remote = any(sub in REMOTE and ip not in website for ip, subs in rec["ips"].items() for sub in subs)
    return {
        "dmarc_enforced": policy in ("quarantine", "reject"),
        "dmarc_monitor_only": policy == "none",
        "dmarc_missing": policy == "missing",
        "no_spf": not rec["spf"],
        "own_mail_server": bool(mx) and all(m.endswith(domain) and not HOSTED.search(m) for m in mx),
        "remote_access_name": remote and not wildcard,
    }


def main():
    incidents = {}
    with open(ROOT / "incidents.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            incidents[(row["date"], row["victim"], row["source_url"])] = row
    records = json.loads((RAW / "dns.json").read_text())
    domains = collections.defaultdict(dict)  # group -> domain -> country
    with open(RAW / "domains.csv", newline="", encoding="utf-8") as f:
        for d in csv.DictReader(f):
            row = incidents.get((d["date"], d["victim"], d["source_url"]))
            if row and d["domain"] and row["claim_only"] == "no" and group(row) and d["domain"] in records:
                domains[group(row)][d["domain"]] = row["country"]
    shared = set(domains["silent"]) & set(domains["named"])
    regions = [("all", lambda c: True), ("Japan", lambda c: c == "JP"), ("outside Japan", lambda c: c != "JP")]
    out = []
    for region, keep in regions:
        for g in ("silent", "named"):
            found = [signals(d, records[d]) for d, c in domains[g].items() if d not in shared and keep(c)]
            out.append({"region": region, "group": g, "victims": len(found),
                        **{s: sum(1 for x in found if x[s]) for s in SIGNALS}})
    with open(ROOT / "hygiene-by-group.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r)
    print(f"{len(shared)} domains in both groups left out")


if __name__ == "__main__":
    main()

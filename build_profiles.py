"""Build group-profiles.csv from what fetch/rl_groups.py saved.

Run from tmp/breach-dataset:  python3 -I build_profiles.py

One row per group, for the groups fetch/rl_groups.py fetched (the busiest from 1 October to
10 December 2026), busiest first.

  claims_oct_dec_2026  posts from 1 October to 10 December 2026 (postings-by-month.csv)
  tracked_since        the day ransomware.live started tracking the group
  first_post           the earliest post in the group's history on ransomware.live; a leak
                       site's start, not the people's: a group that renames starts again
  last_post            the latest post
  months_posting       first_post to last_post, in months of 30.44 days
  posts_total          every post in the history
  posts_per_month      posts_total over months_posting (at least one month)
  posts_last_90_days   posts from 12 September to 10 December 2026
  busiest_month        the calendar month with the most posts, and its count
  top_countries        the three countries with the most posts, with counts
  top_sectors          the three sectors with the most posts, with counts
  initial_access       how published reports say the group gets in, in plain words, from the
                       MITRE techniques ransomware.live lists under Initial Access (only
                       MITRE's own Initial Access techniques)
  data_theft           the Exfiltration techniques it lists, in plain words
  tools                the tools it lists for remote access and moving data out
  methods_listed       yes when ransomware.live lists any technique for the group; no means
                       unknown, not none
"""
import csv
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "rl-groups"
CUTOFF = date(2026, 12, 10)

PLAIN = [
    ("Valid Accounts", "stolen or bought logins"),
    ("External Remote Services", "remote access such as VPN or RDP"),
    ("Exploit Public-Facing Application", "unpatched internet-facing systems"),
    ("Phishing", "phishing"),
    ("Drive-by Compromise", "infected websites"),
    ("Replication Through Removable Media", "USB drives"),
    ("Trusted Relationship", "a trusted supplier's access"),
    ("Supply Chain Compromise", "supply chain"),
    ("Exfiltration Over Web Service", "uploads to cloud storage"),
    ("Exfiltration Over Alternative Protocol", "file transfer outside the usual channels"),
    ("Exfiltration Over Other Network Medium", "a separate network link"),
    ("Exfiltration Over C2 Channel", "through the attackers' control channel"),
    ("Automated Exfiltration", "automated copying out"),
    ("Exfiltration Over Physical Medium", "physical media"),
    ("Exfiltration over USB", "USB drives"),
    ("Data Transfer Size Limits", "small batches to avoid notice"),
    ("Exfiltration Over Webhook", "webhooks"),
    ("Transfer Data to Cloud Account", "copying to the attackers' cloud account"),
]
TOOL_KINDS = ("RMM-Tools", "Exfiltration")
# MITRE ATT&CK's Initial Access techniques. ransomware.live sometimes files other techniques
# under that tactic (Rhysida's "Abusing Elevation Control Mechanism"); those are left out.
INITIAL_ACCESS_IDS = {"T1078", "T1133", "T1190", "T1566", "T1189", "T1091", "T1199", "T1195", "T1200", "T1659", "T1669"}


def key(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def plain(technique):
    base = technique.split(":")[0].strip()
    return next((p for name, p in PLAIN if base.lower() == name.lower()), base)


def techniques(group, tactic, ids=None):
    out = []
    for t in group.get("ttps") or []:
        if t.get("tactic_name") == tactic:
            for te in t.get("techniques") or []:
                if ids and (te.get("technique_id") or "").split(".")[0] not in ids:
                    continue
                p = plain(te.get("technique_name") or "")
                if p and p not in out:
                    out.append(p)
    return out


def tools(group):
    out = []
    for block in group.get("tools") or []:
        for kind in TOOL_KINDS:
            for name in block.get(kind) or []:
                if name.lower() not in {o.lower() for o in out}:
                    out.append(name)
    return out


def day(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).date() if ts else None


def top(counter, n=3):
    return "; ".join(f"{k} {v}" for k, v in counter.most_common(n) if k)


def main():
    log = json.loads((RAW / "fetch-log.json").read_text())
    groups = {key(g["name"]): g for g in json.loads((RAW / "groups.json").read_text())}
    claims = Counter(r["group"] for r in csv.DictReader(open(HERE / "postings-by-month.csv", encoding="utf-8")))
    rows = []
    for name, slug in log["groups"]:
        posts = json.loads((RAW / "victims" / f"{slug}.json").read_text())
        days = sorted(d for d in (day(p.get("discovered")) for p in posts) if d and d <= CUTOFF)
        g = groups.get(key(slug), {})
        first, last = (days[0], days[-1]) if days else (None, None)
        months = (last - first).days / 30.44 if days else 0
        by_month = Counter(d.strftime("%Y-%m") for d in days)
        busiest = by_month.most_common(1)
        ia, ex = techniques(g, "Initial Access", INITIAL_ACCESS_IDS), techniques(g, "Exfiltration")
        rows.append({
            "group": name,
            "claims_oct_dec_2026": claims[name],
            "tracked_since": g.get("added_date") or "",
            "first_post": first or "",
            "last_post": last or "",
            "months_posting": round(months, 1) if days else "",
            "posts_total": len(days),
            "posts_per_month": round(len(days) / max(months, 1), 1) if days else "",
            "posts_last_90_days": sum(d > CUTOFF - timedelta(days=90) for d in days),
            "busiest_month": f"{busiest[0][0]} ({busiest[0][1]})" if busiest else "",
            "top_countries": top(Counter(p.get("country") for p in posts)),
            "top_sectors": top(Counter(p.get("activity") for p in posts if p.get("activity") not in (None, "", "Not Found"))),
            "initial_access": "; ".join(ia),
            "data_theft": "; ".join(ex),
            "tools": "; ".join(tools(g)),
            "methods_listed": "yes" if g.get("ttps") else "no",
        })
    rows.sort(key=lambda r: -r["claims_oct_dec_2026"])
    with open(HERE / "group-profiles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} groups, {sum(r['methods_listed'] == 'yes' for r in rows)} with methods listed")


if __name__ == "__main__":
    main()

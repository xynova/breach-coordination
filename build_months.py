"""Build the claims-by-month files from ransomware.live, by posting date.

Run from tmp/breach-dataset:  python3 -I build_months.py

ransomware.live's monthly files group listings by the attack date the group gives, and 7 to 9% of
a month's listings are posted the next month. So every downloaded month is read, duplicates are
dropped, and each listing is placed by `discovered` (when it was posted).

Writes:
  postings-by-month.csv  one row per listing posted from FIRST_DAY to LAST_DAY
  monthly-claims.csv     one row per month: counts, daily rate, concentration and batch share
"""
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
FIRST_DAY, LAST_DAY = "2026-10-01", "2026-12-10"   # last full day before the downloads on 11 December
BATCH = 10   # a group posting this many victims within one clock hour counts as a batch

GROUP_ALIAS = {
    "thegentlemen": "The Gentlemen", "qilin": "Qilin", "incransom": "INC Ransom", "inc": "INC Ransom",
    "akira": "Akira", "m3rx": "M3rx", "play": "Play", "safepay": "Safepay", "everest": "Everest",
    "interlock": "Interlock",
}


def files():
    return sorted((RAW / "backfill").glob("rl-2026-*.json")) + [RAW / "rl-2026-12.json"]


def load():
    seen, rows = set(), []
    for f in files():
        for x in json.load(open(f, encoding="utf-8")):
            group = GROUP_ALIAS.get(x["group"].lower(), x["group"])
            key = (group.lower(), re.sub(r"[^a-z0-9]", "", x["victim"].lower()))
            day = x["discovered"][:10]
            if key in seen or not (FIRST_DAY <= day <= LAST_DAY):
                continue
            seen.add(key)
            rows.append({
                "month": day[:7], "discovered_utc": x["discovered"][:19] + "Z", "attack_date": (x.get("attackdate") or "")[:10],
                "group": group, "victim": x["victim"], "country": x.get("country") or "",
            })
    rows.sort(key=lambda r: r["discovered_utc"])
    return rows


def days_in(month):
    y, m = map(int, month.split("-"))
    start = date(y, m, 1)
    end = date(y + (m == 12), m % 12 + 1, 1)
    last = date.fromisoformat(LAST_DAY)
    return min((end - start).days, (last - start).days + 1)


def summary(rows):
    by_month = defaultdict(list)
    for r in rows:
        by_month[r["month"]].append(r)
    out = []
    for month, rs in sorted(by_month.items()):
        n, days = len(rs), days_in(month)
        groups = Counter(r["group"] for r in rs)
        hours = Counter((r["group"], r["discovered_utc"][:13]) for r in rs)
        in_batch = sum(c for c in hours.values() if c >= BATCH)
        top = groups.most_common(3)
        out.append({
            "month": month, "days": days, "partial": "yes" if days < 28 else "no",
            "postings": n, "per_day": round(n / days, 1), "groups": len(groups),
            "top_group": top[0][0], "top_group_share": round(top[0][1] / n, 3),
            "top3_share": round(sum(c for _, c in top) / n, 3),
            "hhi_groups": round(sum((c / n) ** 2 for c in groups.values()), 3),
            "batch_share": round(in_batch / n, 3),
            "au_postings": sum(r["country"] == "AU" for r in rs),
            "posted_after_attack_month": sum(bool(r["attack_date"]) and r["attack_date"][:7] < month for r in rs),
        })
    return out


def write(path, rows):
    with open(HERE / path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    rows = load()
    write("postings-by-month.csv", rows)
    s = summary(rows)
    write("monthly-claims.csv", s)
    for r in s:
        print(r)


if __name__ == "__main__":
    main()

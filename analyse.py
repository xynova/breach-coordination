"""Run the five tests on incidents.csv and print Markdown tables.

Run from tmp/breach-dataset:  python3 -I analyse.py > report-data.md
"""
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The tests are about December; incidents.csv also holds October and November claims.
ROWS = [r for r in csv.DictReader(open(HERE / "incidents.csv", encoding="utf-8")) if r["month"] == "2026-12"]
DAYS = sorted({r["date"] for r in ROWS})
PATCH = "2026-12-08"  # NemesIIS patch day

ADVISORY = re.compile(r"^(Organizations running|Organizations listed|Sites running|Developers|Windows users|macOS users|"
                      r"Android users|Mobile users|Gamers|Roblox|Visitors|Unknown targets|Routers|Cryptocurrency users|"
                      r"Microsoft (Store|365)|Internet-exposed|German-speaking|Companies targeted|More than|"
                      r"Facebook account|Users of|State unemployment|US tech|Government, scientific|\d+ (organizations|entities))", re.I)
for r in ROWS:
    r["advisory"] = "yes" if ADVISORY.search(r["victim"]) else "no"

CONFIRMED = [r for r in ROWS if r["claim_only"] == "no" and r["advisory"] == "no"]


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def per_day(rows, key):
    c = defaultdict(Counter)
    for r in rows:
        c[r[key]][r["date"]] += 1
    return c


def short(d):
    return d[8:]


print("## Dataset\n")
print(f"{len(ROWS)} rows: {sum(r['source'].startswith('hack') for r in ROWS)} from Hackmageddon, "
      f"{sum(r['source'] == 'ransomware.live' for r in ROWS)} extra from ransomware.live. "
      f"{sum(r['claim_only'] == 'yes' for r in ROWS)} are claim-only, "
      f"{sum(r['advisory'] == 'yes' for r in ROWS)} are campaign or advisory rows with no named victim, "
      f"{len(CONFIRMED)} are victim-confirmed or press-reported incidents.\n")

# 1. Time series
print("## Test 1: incidents per day\n")
all_day = Counter(r["date"] for r in ROWS)
conf_day = Counter(r["date"] for r in CONFIRMED)
au_all = Counter(r["date"] for r in ROWS if "AU" in r["country"].split(";"))
au_conf = Counter(r["date"] for r in CONFIRMED if "AU" in r["country"].split(";"))
print(table(["day"] + [short(d) for d in DAYS],
            [["all rows"] + [all_day[d] for d in DAYS],
             ["confirmed only"] + [conf_day[d] for d in DAYS],
             ["AU all"] + [au_all[d] for d in DAYS],
             ["AU confirmed"] + [au_conf[d] for d in DAYS]]))
print()
groups = per_day(ROWS, "group")
top = [g for g, _ in Counter(r["group"] for r in ROWS).most_common(9) if g != "unknown"][:8]
print(table(["group"] + [short(d) for d in DAYS] + ["active days"],
            [[g] + [groups[g][d] or "" for d in DAYS] + [len(groups[g])] for g in top]))
print()
ctry = per_day(ROWS, "country")
topc = [c for c, _ in Counter(r["country"] for r in ROWS).most_common(8)]
print(table(["country"] + [short(d) for d in DAYS], [[c] + [ctry[c][d] or "" for d in DAYS] for c in topc]))
print()
pre = [d for d in DAYS if d < PATCH]
post = [d for d in DAYS if d >= PATCH]
for label, rows in (("all", ROWS), ("confirmed", CONFIRMED)):
    a = sum(1 for r in rows if r["date"] < PATCH) / len(pre)
    b = sum(1 for r in rows if r["date"] >= PATCH) / len(post)
    print(f"- Mean per day, {label}: {a:.1f} before 8 Dec, {b:.1f} from 8 Dec.")
print()

# Leak-site batch posting (ransomware.live timestamps)
rl = json.load(open(HERE / "raw" / "rl-2026-12.json", encoding="utf-8"))
batches = defaultdict(Counter)
for x in rl:
    batches[x["group"]][x["discovered"][:13]] += 1
big = sorted(((max(h.values()), g, max(h, key=h.get)) for g, h in batches.items()), reverse=True)[:8]
print("Largest single-hour leak-site postings (ransomware.live discovery time, UTC):\n")
print(table(["group", "victims in one hour", "hour"], [[g, n, h + ":00"] for n, g, h in big]))
print()

# 2. Group-sector matrix
print("## Test 2: groups and sectors\n")
claims = [r for r in ROWS if r["group"] != "unknown"]
gs = defaultdict(Counter)
for r in claims:
    gs[r["group"]][r["sector"]] += 1
rows = []
for g in top:
    s, n = gs[g].most_common(1)[0]
    tot = sum(gs[g].values())
    rows.append([g, tot, len(gs[g]), s[:45], f"{n / tot:.0%}"])
print(table(["group", "rows", "sectors hit", "top sector", "share"], rows))
print()
sg = defaultdict(Counter)
for r in claims:
    sg[r["sector"]][r["group"]] += 1
rows = []
for s, c in sorted(sg.items(), key=lambda kv: -sum(kv[1].values()))[:10]:
    tot = sum(c.values())
    hhi = sum((v / tot) ** 2 for v in c.values())
    g, n = c.most_common(1)[0]
    rows.append([s[:45], tot, len(c), f"{g} ({n})", f"{hhi:.2f}"])
print("Concentration index runs from near 0 (many groups) to 1 (one group).\n")
print(table(["sector", "rows", "groups", "top group", "concentration"], rows))
print()
print("Health sector clusters by one group:\n")
for g in ("2027 Dataleaks",):
    hits = [r for r in ROWS if r["group"] == g]
    print(f"- {g}: {len(hits)} rows, " + ", ".join(sorted({r['country'] for r in hits})) + "; " +
          "; ".join(f"{r['date'][8:]} {r['victim'][:35]}" for r in hits if "AU" in r["country"]))
dup = defaultdict(set)
for r in claims:
    dup[re.sub(r"[^a-z0-9]", "", r["victim"].lower())].add(r["group"])
multi = {v: g for v, g in dup.items() if len(g) > 1}
print(f"- Victims claimed by more than one group: {len(multi)}: " +
      "; ".join(f"{v} ({', '.join(sorted(g))})" for v, g in sorted(multi.items())))
print()

# 3. Supplier graph
print("## Test 3: supplier links\n")
sup = defaultdict(list)
for r in ROWS:
    if r["supplier_name"]:
        key = re.sub(r"\s*\(.*", "", r["supplier_name"])
        sup[key].append(f"{r['date'][8:]} {r['victim'][:40]} ({r['country']})")
print(table(["supplier", "victims linked", "rows"],
            [[k, len(v), "; ".join(v)] for k, v in sorted(sup.items(), key=lambda kv: -len(kv[1]))]))
print()

# 4. Entry vectors before and after the patch
print("## Test 4: entry vectors, confirmed incidents, before and after 8 Dec\n")
b = Counter(r["entry_vector"] for r in CONFIRMED if r["date"] < PATCH)
a = Counter(r["entry_vector"] for r in CONFIRMED if r["date"] >= PATCH)
vec = ["vulnerability", "supplier", "credentials", "phishing", "unknown"]
print(table(["vector", f"1-7 Dec (n={sum(b.values())})", f"8-{int(DAYS[-1][8:])} Dec (n={sum(a.values())})"],
            [[v, f"{b[v]} ({b[v] / sum(b.values()):.0%})", f"{a[v]} ({a[v] / sum(a.values()):.0%})"] for v in vec]))
print()
print("Advisory rows (exploitation seen, no named victim):\n")
print("\n".join(f"- {r['date'][8:]} Dec: {r['victim'][:70]}" for r in ROWS
                if r["advisory"] == "yes" and r["entry_vector"] == "vulnerability"))
print()
print("Australian confirmed incidents from 8 Dec:\n")
print(table(["day", "victim", "type", "vector", "supplier", "records"],
            [[r["date"][8:], r["victim"][:45], r["attack_type"], r["entry_vector"], r["supplier_name"][:30], r["records_exposed"]]
             for r in CONFIRMED if "AU" in r["country"] and r["date"] >= PATCH]))
print()

# 5. Claimed versus confirmed
print("## Test 5: claimed versus confirmed\n")
cg = Counter(r["group"] for r in CONFIRMED if r["group"] != "unknown")
print(f"- Confirmed incidents with a named group: {sum(cg.values())} of {len(CONFIRMED)}: " +
      ", ".join(f"{g} {n}" for g, n in cg.most_common()))
print(f"- Confirmed incidents with group unknown: {sum(1 for r in CONFIRMED if r['group'] == 'unknown')}")
cs = Counter(r["sector"] for r in CONFIRMED)
print("- Confirmed incidents by sector: " + "; ".join(f"{s[:40]} {n}" for s, n in cs.most_common(6)))

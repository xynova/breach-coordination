import csv, re, sys
from pathlib import Path
H = Path(sys.argv[1])
STOP = r"\b(inc|incorporated|corp|corporation|co|company|llc|l l c|ltd|limited|lp|llp|plc|pllc|pc|pa|group|holdings|the|of|and|dba|d b a)\b"
def key(s):
    s = re.sub(r"\(.*?\)", " ", s.lower()).split(" d/b/a ")[0]
    s = re.sub(r"\.(com|net|org|io|co|us)\b.*", "", s)
    s = re.sub(STOP, " ", re.sub(r"[^a-z0-9 ]", " ", s))
    return " ".join(s.split())
notices = {}
for c in csv.DictReader(open(H/"confirmations.csv")):
    k = key(c["organisation"])
    if len(k) >= 5: notices.setdefault(k, []).append(c)
def match(v):
    k = key(v)
    return notices.get(k) if len(k) >= 5 else None
claims = [(r["date"], r["victim"], r["group"]) for r in csv.DictReader(open(H/"incidents.csv")) if r["claim_only"] == "yes"]
claims += [(r["discovered_utc"][:10], r["victim"], r["group"]) for r in csv.DictReader(open(H/"postings-by-month.csv")) if r["month"] != "2026-12"]
hits = {}
for d, v, g in claims:
    m = match(v)
    if m: hits[(v, g)] = (d, [(c["source"], c["notice_date"]) for c in m])
print(len(claims), "claims;", len(hits), "with a notice of the same name")
for (v, g), (d, m) in sorted(hits.items(), key=lambda x: x[1][0]): print(d, v[:40], "|", g, "|", m)

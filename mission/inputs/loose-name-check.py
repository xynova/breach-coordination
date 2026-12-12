import csv, re, sys
from pathlib import Path
from datetime import date
H = Path(sys.argv[1])
STOP = r"\b(inc|incorporated|corp|corporation|co|company|llc|l l c|ltd|limited|lp|llp|plc|pllc|pc|pa|group|holdings|the|of|and|dba|d b a)\b"
def key(s):
    s = re.sub(r"\(.*?\)", " ", s.lower()).split(" d/b/a ")[0]
    s = re.sub(r"^(www\.)", "", s)
    s = re.sub(r"\.(com|net|org|io|co|us)\b.*", "", s)
    s = re.sub(STOP, " ", re.sub(r"[^a-z0-9 ]", " ", s))
    return " ".join(s.split())
N = list(csv.DictReader(open(H/"confirmations.csv")))
claims = [(r["date"], r["victim"], r["group"]) for r in csv.DictReader(open(H/"incidents.csv")) if r["claim_only"] == "yes"]
claims += [(r["discovered_utc"][:10], r["victim"], r["group"]) for r in csv.DictReader(open(H/"postings-by-month.csv")) if r["month"] != "2026-12"]
claims = list(dict.fromkeys(claims))
print("unique claims", len(claims))
nk = [(key(n["organisation"]), n) for n in N]
exact, squash, contain = set(), [], []
for d, v, g in claims:
    k = key(v)
    if len(k) < 5: continue
    for kk, n in nk:
        if len(kk) < 5: continue
        gap = (date.fromisoformat(n["notice_date"]) - date.fromisoformat(d)).days
        if kk == k: exact.add((v, n["organisation"])); continue
        if kk.replace(" ", "") == k.replace(" ", ""):
            squash.append((d, v, g, n["organisation"], n["source"], gap)); continue
        a, b = set(k.split()), set(kk.split())
        small, big = (a, b) if len(a) <= len(b) else (b, a)
        if len(small) >= 2 and small <= big:
            contain.append((d, v, g, n["organisation"], n["source"], gap))
print("exact pairs", len(exact))
print("--- squash (spaces/punctuation only)", len(squash))
for x in squash: print(" ", x)
print("--- containment (>=2 shared words, one name inside the other)", len(contain))
for x in contain: print(" ", x)

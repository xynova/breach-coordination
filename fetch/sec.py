"""Fetch 8-K filings that may disclose a cyber incident, from EDGAR full-text search.

Usage, from tmp/breach-dataset:  python3 -I fetch/sec.py 2026-10-01 2026-12-14

Writes raw/sec/efts-<start>-<end>.json (search hits) and raw/sec/docs/<adsh>.txt (the filing text
of each Item 1.05, 7.01 or 8.01 hit), so build.py can classify without the network.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "raw" / "sec"
UA = os.environ.get("SEC_UA", "breach-dataset research client admin@example.org")  # SEC wants a real contact
QUERIES = ['"Item 1.05"', '"cybersecurity incident"', '"unauthorized access"', '"ransomware"']
# EDGAR search returns nothing when forms lists two forms, so each form is its own pass.
FORMS = ("8-K", "8-K/A")
KEEP_ITEMS = {"1.05", "7.01", "8.01"}


def get(url):
    for attempt in range(4):
        time.sleep(0.15 + attempt * 2)  # SEC asks for at most 10 requests a second
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 3:
                raise


def search(start, end):
    hits = {}
    for q in QUERIES:
        for form in FORMS:
            frm = 0
            while True:
                url = ("https://efts.sec.gov/LATEST/search-index?q=" + urllib.request.quote(q) +
                       f"&forms={form}&dateRange=custom&startdt={start}&enddt={end}&from={frm}")
                d = json.loads(get(url))
                page = d["hits"]["hits"]
                for h in page:
                    hits.setdefault(h["_id"], h)
                frm += len(page)
                if not page or frm >= d["hits"]["total"]["value"]:
                    break
            print(f"{q} {form} {frm}")
    return list(hits.values())


def text_of(html):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"&#160;|&nbsp;", " ", t)
    return re.sub(r"\s+", " ", t)


def main():
    start, end = sys.argv[1], sys.argv[2]
    RAW.mkdir(parents=True, exist_ok=True)
    hits = search(start, end)
    (RAW / f"efts-{start}-{end}.json").write_text(json.dumps(hits))
    docs = RAW / "docs"
    docs.mkdir(exist_ok=True)
    n = 0
    for h in hits:
        s = h["_source"]
        if not KEEP_ITEMS & set(s.get("items") or []):
            continue
        adsh, fname = h["_id"].split(":", 1)
        out = docs / f"{adsh}--{fname}.txt"
        if out.exists():
            continue
        cik = s["ciks"][0].lstrip("0")
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{fname}"
        out.write_text(url + "\n" + text_of(get(url).decode("utf-8", "replace")))
        n += 1
    print(f"{len(hits)} hits, {n} documents fetched")


if __name__ == "__main__":
    main()

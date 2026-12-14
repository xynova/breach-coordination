"""Fetch the report behind each confirmed incident whose summary gives no entry vector, into raw/articles/.

Usage, from the repo root:  python3 -I fetch/articles.py [FIRST LAST]
FIRST and LAST are row dates (YYYY-MM-DD); they default to 2026-12-01 and 2026-12-13.

Only Hackmageddon and CyberSecurity Hunter rows are fetched: Skylance briefings are already in
raw/news/skylance/, and official notices in raw/ca-letters/ and raw/sec/. Each page is saved as
raw/articles/<sha1 of the address>.html, and raw/articles/index.csv records every address with its
HTTP status, so a site that refuses shows up as "not read" rather than as silence. Pages already
saved are skipped, and requests go out two seconds apart.
"""
import csv
import hashlib
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "raw" / "articles"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"


def page_path(url):
    return OUT / (hashlib.sha1(url.encode("utf-8")).hexdigest() + ".html")


def wanted(row, first, last):
    return (first <= row["date"] <= last and row["claim_only"] == "no" and row["advisory"] == "no"
            and row["entry_vector"] == "unknown" and row["source_url"].startswith("http")
            and (row["source"].startswith("hackmageddon") or row["source"] == "cybersecurityhunter"))


def main():
    first, last = (sys.argv[1], sys.argv[2]) if len(sys.argv) == 3 else ("2026-12-01", "2026-12-13")
    OUT.mkdir(parents=True, exist_ok=True)
    index = OUT / "index.csv"
    seen = {}
    if index.exists():
        seen = {r["url"]: r for r in csv.DictReader(index.open(encoding="utf-8"))}
    urls = sorted({r["source_url"] for r in csv.DictReader((ROOT / "incidents.csv").open(encoding="utf-8"))
                   if wanted(r, first, last)})
    print(f"{len(urls)} reports to read, {sum(page_path(u).exists() for u in urls)} already saved", flush=True)
    for i, url in enumerate(urls, 1):
        if page_path(url).exists():
            continue
        status = ""
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.8",
                                                       "Accept-Language": "en"})
            with urllib.request.urlopen(req, timeout=40) as r:
                page_path(url).write_bytes(r.read())
                status = str(r.status)
        except urllib.error.HTTPError as e:
            status = str(e.code)
        except Exception as e:  # timeouts, TLS and DNS failures
            status = type(e).__name__
        seen[url] = {"url": url, "file": page_path(url).name, "status": status}
        print(f"{i}/{len(urls)} {status} {url}", flush=True)
        time.sleep(2)
    with index.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["url", "file", "status"])
        w.writeheader()
        for u in sorted(seen):
            w.writerow(seen[u])


if __name__ == "__main__":
    main()

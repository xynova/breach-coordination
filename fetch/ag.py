"""Fetch US state attorney-general breach notice lists into raw/ag/.

Usage, from tmp/breach-dataset:  python3 -I fetch/ag.py

  ca.csv   California OAG export: organisation, breach dates, reported date (all years)
  wa.json  Washington AG notices from data.wa.gov: dates, cause, residents affected, industry

Maine's public database has been offline since late 2026 (the AG cites abuse of the reporting
system), so it is not fetched.
"""
import time
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "raw" / "ag"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"
SOURCES = {
    "ca.csv": "https://oag.ca.gov/privacy/databreach/list-export",
    "wa.json": "https://data.wa.gov/resource/sb4j-ca4h.json?$limit=50000&$order=datesubmitted%20DESC",
}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        body = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read()
        (RAW / name).write_bytes(body)
        print(name, len(body))
        time.sleep(1)


if __name__ == "__main__":
    main()

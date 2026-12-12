"""Fetch the sample notice letters California publishes for each breach report into raw/ca-letters/.

Usage, from tmp/breach-dataset:  python3 -I fetch/ca_letters.py 2026-10-01 2026-12-10

Walks oag.ca.gov's breach list (50 reports a page, newest reported first) until it passes the
start date, opens each report in the range and saves every PDF it links to under
raw/ca-letters/<report id>/. index.csv records one row per report, including reports whose page
or letters could not be fetched, so a gap stays visible. One request a second.
"""
import csv
import html
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "raw" / "ca-letters"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"
LIST = "https://oag.ca.gov/privacy/databreach/list?page={}"
ROW_RE = re.compile(
    r'reports/(sb24-\d+)">(.*?)</a>.*?views-field-created[^>]*>\s*(\d\d/\d\d/\d{4})', re.S
)


def get(url):
    time.sleep(1)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=120).read()


def reports(start, end):
    page = 0
    while True:
        page_html = get(LIST.format(page)).decode("utf-8", "replace")
        rows = ROW_RE.findall(page_html)
        if not rows:
            return
        for rid, name, reported in rows:
            d = datetime.strptime(reported, "%m/%d/%Y").date()
            if d < start:
                return
            if d <= end:
                yield rid, html.unescape(re.sub(r"\s+", " ", name)).strip(), d.isoformat()
        page += 1


def main():
    start = date.fromisoformat(sys.argv[1])
    end = date.fromisoformat(sys.argv[2])
    RAW.mkdir(parents=True, exist_ok=True)
    out = []
    for rid, name, reported in reports(start, end):
        url = f"https://oag.ca.gov/ecrime/databreach/reports/{rid}"
        folder = RAW / rid
        folder.mkdir(exist_ok=True)
        status, files = "ok", []
        try:
            report_html = get(url).decode("utf-8", "replace")
            links = sorted(set(re.findall(r'href="(https://oag\.ca\.gov/system/files/[^"]+\.pdf)"', report_html, re.I)))
            if not links:
                status = "no letter linked"
            for link in links:
                fname = re.sub(r"[^A-Za-z0-9._-]+", "_", urllib.parse.unquote(link.rsplit("/", 1)[1]))
                target = folder / fname
                if not target.exists():
                    try:
                        target.write_bytes(get(link))
                    except Exception as e:  # keep going; the gap is recorded
                        status = f"letter failed: {e}"
                        continue
                files.append(fname)
        except Exception as e:
            status = f"report failed: {e}"
        out.append({"report_id": rid, "organisation": name, "reported_date": reported,
                    "report_url": url, "letters": ";".join(files), "status": status})
        print(reported, rid, name[:50], len(files), status, flush=True)
    with open(RAW / "index.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "reports")


if __name__ == "__main__":
    main()

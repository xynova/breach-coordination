"""Fetch CyberSecurity Hunter's "Data breaches" RSS feed, page by page, into raw/news/csh/.

Usage, from tmp/breach-dataset:  python3 -I fetch/csh.py [FIRST]
FIRST is the earliest publication date to reach (YYYY-MM-DD, default 2026-10-01).

CyberSecurity Hunter tracks Australian and New Zealand breaches. Its WordPress feed holds ten
items a page, newest first, so this walks ?paged=1, 2, ... until a page's oldest item is older
than FIRST or the site returns 404. robots.txt allows everything. Each item's categories carry
its country, sector and status ("Confirmed" or "Media report, unconfirmed").
"""
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from email.utils import parsedate_to_datetime

OUT = Path(__file__).resolve().parent.parent / "raw" / "news" / "csh"
FEED = "https://cybersecurityhunter.com/category/data-breaches/feed/?paged={}"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"


def main():
    first = sys.argv[1] if len(sys.argv) == 2 else "2026-10-01"
    OUT.mkdir(parents=True, exist_ok=True)
    page = 1
    while True:
        req = urllib.request.Request(FEED.format(page), headers={"User-Agent": UA})
        try:
            xml = urllib.request.urlopen(req, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                break
            raise
        (OUT / f"page-{page:03d}.xml").write_bytes(xml)
        dates = [parsedate_to_datetime(d).date().isoformat()
                 for d in re.findall(r"<pubDate>([^<]+)</pubDate>", xml.decode("utf-8", "replace"))]
        print(f"page {page}: {len(dates)} items, oldest {min(dates) if dates else '-'}")
        if not dates or min(dates) < first:
            break
        page += 1
        time.sleep(1.5)


if __name__ == "__main__":
    main()

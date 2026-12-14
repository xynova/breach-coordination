"""Fetch Skylance Security's English incident briefings into raw/news/skylance/, one HTML file each.

Usage, from tmp/breach-dataset:  python3 -I fetch/skylance.py [FIRST LAST]
FIRST and LAST are briefing dates (YYYY-MM-DD); they default to 2026-10-01 and 2026-12-13.

Skylance has no feed, so the briefing addresses come from its two briefing sitemaps. Each
address carries the briefing's date ("/briefings/global-2026-12-11-posthog-security-breach").
Pages already saved are skipped, and requests go out 1.5 seconds apart. robots.txt allows
/briefings/; its terms grant use for internal purposes and claim the site's text, so the build
keeps only facts from each page (organisation, date, evidence badge, primary-source link),
never Skylance's own wording.
"""
import re
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "raw" / "news"
OUT = RAW / "skylance"
BASE = "https://skylancesecurity.com"
SITEMAPS = ["sitemap-briefings-recent.xml", "sitemap-briefings-archive-en.xml"]
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"
# English briefings only: other languages sit under /es/, /pt/, /zh/ and so on.
BRIEFING = re.compile(r"<loc>https://skylancesecurity\.com/briefings/([a-z]+-(\d{4}-\d{2}-\d{2})-[a-z0-9-]+)</loc>")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    first, last = (sys.argv[1], sys.argv[2]) if len(sys.argv) == 3 else ("2026-10-01", "2026-12-13")
    OUT.mkdir(parents=True, exist_ok=True)
    slugs = set()
    for name in SITEMAPS:
        xml = get(f"{BASE}/{name}").decode("utf-8", "replace")
        (RAW / f"skylance-{name}").write_text(xml, encoding="utf-8")
        slugs |= {m.group(1) for m in BRIEFING.finditer(xml) if first <= m.group(2) <= last}
        time.sleep(1.5)
    todo = sorted(s for s in slugs if not (OUT / f"{s}.html").exists())
    print(f"{len(slugs)} briefings from {first} to {last}, {len(todo)} to fetch")
    failed = []
    for i, slug in enumerate(todo, 1):
        try:
            (OUT / f"{slug}.html").write_bytes(get(f"{BASE}/briefings/{slug}"))
        except Exception as e:  # keep going; a rerun fetches only what is missing
            failed.append(slug)
            print(f"  {slug}: {e}")
        if i % 100 == 0:
            print(f"  {i}/{len(todo)}")
        time.sleep(1.5)
    print(f"done, {len(failed)} failed" + (" (run again to retry them)" if failed else ""))


if __name__ == "__main__":
    main()

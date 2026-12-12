"""Fetch US Justice Department press releases that mention ransomware or data extortion.

Usage, from tmp/breach-dataset:  python3 -I fetch/doj.py 2025-01-01

Pages through https://www.justice.gov/api/v1/press_releases.json newest first (50 a page, the
most it serves) until releases are older than the start date. The feed's keyword and topic
filters are ignored by the server, so every release is read and matched here. Writes
raw/doj/matches.jsonl (one matching release per line, body included) and raw/doj/fetch-log.json
(pages read, releases seen, undated releases skipped, date range). Both are saved every
20 pages, so a crash keeps what was read; fetch-log.json says complete: true only at the end.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "raw" / "doj"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"
URL = "https://www.justice.gov/api/v1/press_releases.json?sort=date&direction=DESC&pagesize=50&page={}"
MATCH = re.compile(r"ransomware|cyber[- ]?extortion|data extortion|leak site", re.I)


def get(page):
    for attempt in range(5):
        try:
            req = urllib.request.Request(URL.format(page), headers={"User-Agent": UA})
            return json.load(urllib.request.urlopen(req, timeout=120))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            if attempt == 4:
                raise
            time.sleep(5 * (attempt + 1))


def day(r):
    """The release date, or the date it was created when the date is blank; None when both are."""
    for k in ("date", "created"):
        ts = str(r.get(k) or "").strip()
        if ts.isdigit():
            return datetime.fromtimestamp(int(ts), tz=timezone.utc).date().isoformat()
    return None


def save(kept, log):
    with open(RAW / "matches.jsonl", "w", encoding="utf-8") as f:
        for r in sorted(kept.values(), key=lambda r: r["date"]):
            f.write(json.dumps(r) + "\n")
    (RAW / "fetch-log.json").write_text(json.dumps(log))


def main():
    start = sys.argv[1]
    RAW.mkdir(parents=True, exist_ok=True)
    seen, undated, kept, page, oldest, newest = 0, 0, {}, 0, None, None
    while True:
        rows = get(page).get("results") or []
        if not rows:
            break
        for r in rows:
            d = day(r)
            if d is None:
                undated += 1
                continue
            newest = newest or d
            oldest = d
            seen += 1
            text = (r.get("title") or "") + " " + ((r.get("body") or "") if isinstance(r.get("body"), str) else "")
            if d >= start and MATCH.search(text):
                kept[r["uuid"]] = {"date": d, "title": r.get("title"), "url": r.get("url"), "component": r.get("component"),
                                   "topic": r.get("topic"), "body": r.get("body")}
        log = {"pages": page + 1, "seen": seen, "undated": undated, "kept": len(kept),
               "newest": newest, "oldest_read": oldest, "start": start, "complete": False}
        if oldest and oldest < start:
            break
        page += 1
        if page % 20 == 0:
            save(kept, log)
            print(f"page {page} at {oldest}, kept {len(kept)}", flush=True)
        time.sleep(0.5)
    log["complete"] = True
    save(kept, log)
    print(f"done: {page + 1} pages, {seen} releases read, {undated} undated skipped, {len(kept)} kept, {oldest} to {newest}")


if __name__ == "__main__":
    main()

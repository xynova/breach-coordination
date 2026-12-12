"""Fetch ransomware.live's group list and the full posting history of the busiest groups.

Usage, from tmp/breach-dataset:  python3 -I fetch/rl_groups.py 30

Reads postings-by-month.csv, takes the N groups with the most posts from 1 October to
10 December 2026, and saves raw/rl-groups/groups.json once (every group: tracking start date,
MITRE techniques, tools) and raw/rl-groups/victims/<slug>.json (every post the group ever
made). The API allows one call a minute, so it waits 61 seconds between calls, retries when
told to slow down, and skips files it already has, so a stopped run can be started again.
"""
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
RAW = HERE / "raw" / "rl-groups"
API = "https://api.ransomware.live/v2/"
UA = "breach-dataset/1.0"
GAP = 61


def get(path):
    for attempt in range(6):
        try:
            req = urllib.request.Request(API + path, headers={"User-Agent": UA})
            data = json.load(urllib.request.urlopen(req, timeout=120))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            data = {"message": f"HTTP {e.code}"}
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            data = {"message": str(e)}
        if isinstance(data, list):
            return data
        print(f"  {path}: {data.get('message')}, waiting", flush=True)
        time.sleep(GAP)
    raise RuntimeError(f"{path} failed six times")


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def key(name):
    """Posts write "The Gentlemen" and "INC Ransom"; the group list writes thegentlemen and incransom."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    posts = Counter(r["group"] for r in csv.DictReader(open(HERE / "postings-by-month.csv", encoding="utf-8")))
    if not (RAW / "groups.json").exists():
        save(RAW / "groups.json", get("groups"))
        time.sleep(GAP)
    slugs = {key(g["name"]): g["name"] for g in json.loads((RAW / "groups.json").read_text())}
    top = [[name, slugs.get(key(name), name.lower())] for name, _ in posts.most_common(n)]
    todo = [(f"groupvictims/{urllib.parse.quote(slug)}", RAW / "victims" / f"{slug}.json") for _, slug in top]
    first = True
    for path, out in todo:
        if out.exists():
            continue
        if not first:
            time.sleep(GAP)
        first = False
        data = get(path)
        save(out, data if data is not None else [])
        print(f"{path}: {len(data or [])} rows", flush=True)
    save(RAW / "fetch-log.json", {"groups": top,  # [name in the posts, slug in the API]
 "fetched": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    print("done")


if __name__ == "__main__":
    main()

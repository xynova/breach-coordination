"""Test whether ransomware groups post in the same hour, or name the same victims, more often
than chance, from postings-by-month.csv (ransomware.live posts, 1 October to 23 December 2026).

Timing test. For each pair of groups with 20 or more posts, count the UTC hours in which both
posted. The null shifts each group's whole posting history by a random whole number of days
(or weeks), wrapping round the 74-day period. That keeps each group's own bursts, time of day
(and weekday) but breaks any link between groups. p is the share of 2,000 shuffles with at
least the observed overlap, and q is the Benjamini-Hochberg adjustment across all pairs.
The test runs four ways: day or week shifts, with or without the hours in which four or more
groups posted, to see how much of any excess sits in a few busy hours. Those hours do not
follow pauses in ransomware.live's record, so they are not its scraper catching up.

Shared victims. A cleaned victim name (build.norm) that two or more groups posted.

Run from the repository root:  python3 -I build_coordination.py
Writes coordination-tests.csv, coordination-pairs.csv and shared-victims.csv.
"""
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python3 -I leaves the script's own folder off the path
from build import norm  # noqa: E402

START = datetime(2026, 10, 1, tzinfo=timezone.utc)
DAYS = 84  # 1 October to 23 December
HOURS = DAYS * 24
MIN_POSTS = 20
CROWD = 4  # groups in one hour that make it "crowded"
SHUFFLES = 2000
SEED = 7


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def hour(s):
    return int((ts(s) - START).total_seconds() // 3600)


def bh(pv):
    """Benjamini-Hochberg q for a dict of p values."""
    order = sorted(pv, key=pv.get)
    q, run, m = {}, 1.0, len(order)
    for i in range(m - 1, -1, -1):
        run = min(run, pv[order[i]] * m / (i + 1))
        q[order[i]] = run
    return q


def timing(hours, step, drop_crowded, crowd):
    groups = sorted(hours)
    hrs = {g: {h for h in hours[g] if not (drop_crowded and crowd[h] >= CROWD)} for g in groups}
    pairs = [(a, b) for i, a in enumerate(groups) for b in groups[i + 1:]]
    obs = {p: len(hrs[p[0]] & hrs[p[1]]) for p in pairs}
    rng = random.Random(SEED)
    ge, null_sum, totals = Counter(), Counter(), []
    for _ in range(SHUFFLES):
        sh = {g: {(h + 24 * step * rng.randrange(DAYS // step)) % HOURS for h in hrs[g]} for g in groups}
        tot = 0
        for a, b in pairs:
            k = len(sh[a] & sh[b])
            tot += k
            null_sum[(a, b)] += k
            if k >= obs[(a, b)]:
                ge[(a, b)] += 1
        totals.append(tot)
    pv = {p: (1 + ge[p]) / (SHUFFLES + 1) for p in pairs}
    q = bh(pv)
    total = sum(obs.values())
    summary = {
        "shift": "day" if step == 1 else "week",
        "crowded_hours": "dropped" if drop_crowded else "kept",
        "groups": len(groups),
        "pairs": len(pairs),
        "shared_hours": total,
        "expected_hours": round(sum(totals) / SHUFFLES, 1),
        "p": round((1 + sum(t >= total for t in totals)) / (SHUFFLES + 1), 4),
        "pairs_q_below_0_05": sum(1 for p in pairs if q[p] < 0.05),
        "best_q": round(min(q.values()), 3),
    }
    rows = [{"shift": summary["shift"], "crowded_hours": summary["crowded_hours"], "group_a": a, "group_b": b,
             "shared_hours": obs[(a, b)], "expected_hours": round(null_sum[(a, b)] / SHUFFLES, 2),
             "p": round(pv[(a, b)], 4), "q": round(q[(a, b)], 3)} for a, b in pairs if pv[(a, b)] < 0.05]
    return summary, rows


def main():
    posts = list(csv.DictReader(open(HERE / "postings-by-month.csv", encoding="utf-8")))
    by_group = defaultdict(list)
    for r in posts:
        by_group[r["group"]].append(r)
    hours = {g: {hour(r["discovered_utc"]) for r in v} for g, v in by_group.items() if len(v) >= MIN_POSTS}
    crowd = Counter(h for g in by_group for h in {hour(r["discovered_utc"]) for r in by_group[g]})

    tests, pair_rows = [], []
    for step in (1, 7):
        for drop in (False, True):
            s, rows = timing(hours, step, drop, crowd)
            s["crowded_hours_n"] = sum(1 for n in crowd.values() if n >= CROWD)
            tests.append(s)
            pair_rows += rows
    pair_rows.sort(key=lambda r: (r["shift"], r["crowded_hours"], r["p"]))

    by_name = defaultdict(list)
    for r in posts:
        k = norm(r["victim"])
        if k and not re.fullmatch(r"company\d*|unknown|na|test", k):
            by_name[k].append(r)
    shared = []
    for v in by_name.values():
        if len({r["group"].lower() for r in v}) < 2:
            continue
        v = sorted(v, key=lambda r: r["discovered_utc"])
        shared.append({
            "victim": v[0]["victim"],
            "first_group": v[0]["group"],
            "first_posted": v[0]["discovered_utc"][:10],
            "groups_in_order": " -> ".join(r["group"] for r in v),
            "dates_in_order": " -> ".join(r["discovered_utc"][:10] for r in v),
            "groups": len({r["group"].lower() for r in v}),
            "days_apart": (ts(v[-1]["discovered_utc"]) - ts(v[0]["discovered_utc"])).days,
            "country": v[0]["country"],
        })
    shared.sort(key=lambda r: r["first_posted"])

    for name, rows in (("coordination-tests.csv", tests), ("coordination-pairs.csv", pair_rows), ("shared-victims.csv", shared)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    for s in tests:
        print(s)
    print(f"shared victims {len(shared)} of {len(by_name)} names")


if __name__ == "__main__":
    main()

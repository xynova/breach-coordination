"""Build law-enforcement-actions.csv from the Justice Department releases fetch/doj.py saved.

Run from tmp/breach-dataset, after fetch/doj.py and build.py:  python3 -I build_actions.py

One row per release. The release date is when the action was announced; the arrest or charge
itself is often months earlier, and the text rarely gives that date in a form worth parsing, so
no event date is guessed.

  action         the first of sentenced, pleaded guilty, extradited, arrested, charged, seized,
                 forfeiture, sanctioned found in the title, else in the body
  case           one number per case: releases within three days of each other with the same
                 action and the same or overlapping groups (named or mentioned) are one case,
                 because two offices often publish the same news, sometimes a day apart
  groups         the groups the case is about: those named in the title, or, when the title
                 names none, the group named most often in the body
  mentioned      other groups the body names in passing (a defendant's earlier crews, say)
  nationalities  demonyms written before "national" or "citizen"; these are usually the
                 defendant's, but a release can also name a victim's or a co-defendant's
  primary        yes when the title names ransomware, extortion or a group, so ransomware is
                 the subject rather than a passing mention (resignations and annual round-ups
                 are not)

Also writes law-enforcement-by-group.csv: for each group in a primary release, and for the
twelve groups with the most claims, its cases, the cases that only mention it, and the claims ransomware.live recorded for it
from 1 October to 23 December 2026. Only primary releases count, and only for the groups the
case is about.
"""
import csv
import html
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "doj"

ACTIONS = [
    ("sentenced", r"\bsentenced\b"),
    ("pleaded guilty", r"\bplead(?:s|ed)? guilty\b|\bpled guilty\b"),
    ("extradited", r"\bextradit"),
    ("arrested", r"\barrest"),
    ("charged", r"\bcharged\b|\bindict|\bunseal|\bcomplaint\b"),
    ("seized", r"\bseiz|\bdisrupt|\btakedown|\bdismantl"),
    ("forfeiture", r"\bforfeit"),
    ("sanctioned", r"\bsanction"),
]
# Older brands that DOJ releases name but our leak-site data may not.
EXTRA_GROUPS = [
    "LockBit", "BlackCat", "ALPHV", "Conti", "REvil", "Sodinokibi", "Hive", "Royal", "BlackSuit", "Ryuk",
    "Karakurt", "Phobos", "8Base", "Ragnar Locker", "NetWalker", "Trickbot", "Scattered Spider", "ShinyHunters",
    "Black Basta", "Zeppelin", "Dharma", "Yanluowang", "Nefilim", "MegaCortex", "LockerGoga", "Ransom Cartel",
    "Lynx", "Rhysida", "Medusa", "BianLian", "Cl0p", "Clop", "DarkSide", "BlackMatter", "Babuk", "Maze", "Egregor",
]
NATIONALITY = re.compile(r"\b([A-Z][a-z]+(?: [A-Z][a-z]+)?) (?:national|citizen)s?\b")
NOT_NATIONALITY = {"The", "A", "An", "Foreign", "Federal", "United States", "U", "Other", "Each", "Both", "Ensuring"}
NATIONALITY_ALIAS = {"Kazak": "Kazakh", "United Kingdom": "British"}
# Names one group goes by; the release text uses either.
GROUP_ALIAS = {"ALPHV": "BlackCat", "INC": "INC Ransom"}
# Short names too common to match as plain words, with the context that makes them a group.
SHORT_GROUPS = {"INC": r"\bINC\b(?=[^.]{0,40}\bransomware)"}


def key(g):
    """Compare group names as ransomware.live's slugs do: "INC Ransom" and "incransom" match."""
    return re.sub(r"[^a-z0-9]", "", g.lower())


def nationalities(body):
    out = set()
    for n in NATIONALITY.findall(body):
        n = re.sub(r"^(?:An?|The) ", "", n)
        n = NATIONALITY_ALIAS.get(n, n)
        if n not in NOT_NATIONALITY:
            out.add(n)
    return sorted(out)


def plain(body):
    t = re.sub(r"<[^>]+>", " ", body or "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def known_groups():
    names = set(EXTRA_GROUPS)
    for f in ("incidents.csv", "postings-by-month.csv"):
        for r in csv.DictReader(open(HERE / f, encoding="utf-8")):
            g = r["group"].strip()
            # An all-digit name (the "2019" seller in October) would match every year in a release.
            if g and g != "unknown" and len(g) >= 4 and not g.isdigit():
                names.add(g)
    # Longest first, so "INC Ransom" is tried before shorter names inside it.
    return sorted(names, key=len, reverse=True)


def main():
    groups = known_groups()
    pats = [(g, re.compile(r"(?<![\w-])" + re.escape(g) + r"(?![\w-])", re.I if len(g) > 5 else 0)) for g in groups]
    pats += [(g, re.compile(p)) for g, p in SHORT_GROUPS.items()]
    rows = []
    for line in open(RAW / "matches.jsonl", encoding="utf-8"):
        r = json.loads(line)
        title = plain(r["title"])
        body = plain(r["body"] if isinstance(r["body"], str) else "")
        action = next((a for a, p in ACTIONS if re.search(p, title, re.I)), None) or \
            next((a for a, p in ACTIONS if re.search(p, body, re.I)), "other")
        hits = {}
        for g, p in pats:
            n = len(p.findall(title + " " + body))
            if n and not any(g.lower() in h.lower() for h in hits):
                hits[g] = n
        in_title = [g for g in hits if any(p.search(title) for gg, p in pats if gg == g)]
        if in_title:
            about = in_title
        elif hits:
            top = max(hits.values())
            about = [g for g, n in hits.items() if n == top]
        else:
            about = []
        about = sorted({GROUP_ALIAS.get(g, g) for g in about})
        mentioned = sorted({GROUP_ALIAS.get(g, g) for g in hits} - set(about))
        nats = nationalities(body)
        primary = bool(re.search(r"ransomware|extortion", title, re.I) or in_title)
        rows.append({
            "date": r["date"], "case": 0, "action": action, "groups": ";".join(sorted(about)),
            "mentioned": ";".join(sorted(mentioned)), "nationalities": ";".join(nats),
            "primary": "yes" if primary else "no", "title": title, "component": ";".join(
                c.get("name", "") for c in (r.get("component") or []) if isinstance(c, dict)),
            "url": r["url"],
        })
    rows.sort(key=lambda x: (x["date"], x["action"], x["groups"]))
    def names(r):
        return set(filter(None, (r["groups"] + ";" + r["mentioned"]).split(";")))

    def same_case(r, prev):
        if (date.fromisoformat(r["date"]) - date.fromisoformat(prev["date"])).days > 3:
            return False
        same = r["groups"] == prev["groups"] or (r["groups"] and prev["groups"] and names(r) & names(prev))
        return prev["action"] == r["action"] and prev["primary"] == r["primary"] and bool(same)

    n = 0
    for i, r in enumerate(rows):
        prev = next((p for p in reversed(rows[:i]) if same_case(r, p)), None)
        if prev:
            r["case"] = prev["case"]
        else:
            n += 1
            r["case"] = n
    with open(HERE / "law-enforcement-actions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    claims, display = Counter(), {}
    for r in csv.DictReader(open(HERE / "postings-by-month.csv", encoding="utf-8")):
        claims[key(r["group"])] += 1
    for r in csv.DictReader(open(HERE / "incidents.csv", encoding="utf-8")):
        display.setdefault(key(r["group"]), r["group"])
    for g in EXTRA_GROUPS:
        display[key(g)] = g
    acts, ment = defaultdict(list), defaultdict(set)
    for r in rows:
        if r["primary"] == "yes":
            for g in filter(None, r["groups"].split(";")):
                acts[key(g)].append(r)
            for g in filter(None, r["mentioned"].split(";")):
                ment[key(g)].add(r["case"])
    out = []
    for k in sorted(set(acts) | {k for k, _ in claims.most_common(12)}, key=lambda k: (-claims.get(k, 0), k)):
        a = acts.get(k, [])
        out.append({
            "group": display.get(k, k), "claims_oct_dec_2026": claims.get(k, 0),
            "doj_cases_2025_2026": len({x["case"] for x in a}), "doj_releases_2025_2026": len(a),
            "cases_mentioning_only": len(ment.get(k, set()) - {x["case"] for x in a}),
            "actions": ";".join(sorted({x["action"] for x in a})),
            "nationalities": ";".join(sorted({n for x in a for n in x["nationalities"].split(";") if n})),
            "latest": max((x["date"] for x in a), default=""),
        })
    with open(HERE / "law-enforcement-by-group.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    prim = [r for r in rows if r["primary"] == "yes"]
    print(f"releases {len(rows)}, primary {len(prim)} in {len({r['case'] for r in prim})} cases, groups with a case {len(acts)}")


if __name__ == "__main__":
    main()

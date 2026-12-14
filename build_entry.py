"""Read the full report behind each confirmed incident whose summary gives no entry vector.

Usage, from the repo root, after build.py:  python3 -I build_entry.py

build.py takes entry_vector from each row's one-line summary. This step reads the longer text
behind every confirmed incident it left as unknown, and adds three columns to incidents.csv:

- entry_vector_full: the entry vector after reading the full report. It equals entry_vector
  wherever the summary already named one; claims and advisories stay unknown.
- entry_unknown_why: for a confirmed incident still unknown, why. `still investigating` (the
  report says the cause is under investigation), `not disclosed` (the report says the victim has
  not said, or declined to comment), `not stated` (the report says nothing about it), or
  `not read` (no full report could be read: the site refused, or nothing was downloaded).
- entry_read_from: the text read: `Skylance briefing`, `official notice` or `news report`.

The texts: a Skylance briefing's "vector" fact (raw/news/skylance/); the attack tags that
build_confirmations.py read from the nearest official notice (confirmations.csv, matched on
notice_url); and the news report each Hackmageddon or CyberSecurity Hunter row links to
(raw/articles/, from fetch/articles.py). Only facts are stored, never the reports' wording.

In a news report, only sentences about how access was gained are read for a vector, and
sentences that give advice or speculate ("customers should beware of phishing emails",
"attackers could use the data to...") are skipped. A Skylance vector line that opens with
"Not disclosed" stays unknown even when it goes on to repeat a rumour.
"""
import csv
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python3 -I leaves the script's own folder off the path
from build import entry_vector  # noqa: E402
from build_news import sky_fact  # noqa: E402

RAW = HERE / "raw"

# Ways in that the summary rule doesn't look for, read only from text about the way in.
EXTRA = [
    ("supplier", r"third[- ]party (digital |software |IT |cloud )?(service|system|provider|vendor|software|platform|tool|application|contractor)|"
                 r"\bsupplier\b|outsourc\w+ (system |IT )?(vendor|provider|partner)|vendor[- ]side|(via|through|at|on) (the |a |an )?(third[- ]party )?(cloud|hosting|e-?mail|IT) (service )?provider|provider'?s (infrastructure|servers?|facility|systems?)|"
                 r"IT (contractor|partner)"),
    ("vulnerability", r"\bVPN (device|appliance|gateway)|unpatched|misconfigur|without authentication|unauthenticated|"
                      r"(publicly|openly) (accessible|exposed)|reachable from the (public )?internet|remote code|command injection|"
                      r"arbitrary (code|commands)|zero[- ]day|\bbypass(ed|ing)?\b"),
    ("credentials", r"passwords? (was |were )?(guessed|stolen|compromised|leaked|reused)|compromised (user |employee |staff )?"
                    r"(accounts?|credentials|logins?)|e-?mail accounts?\b|stolen (logins?|accounts?|credentials)|valid accounts?|"
                    r"brute[- ]forc|account takeover|leaked (access |API )?keys?|access key|info-?stealer|passwords? (were |was )?saved"),
]
NOTICE_TAG = {"software flaw": "vulnerability", "vendor or supplier": "supplier", "phishing or email account": "phishing",
              "social engineering": "phishing", "stolen login": "credentials"}
INVESTIGATING = re.compile(
    r"(still|currently|continu\w*|ongoing|remains?) (\w+ ){0,2}investigat|investigations? (is|are|remains?|was) (still )?(ongoing|continuing|under ?way)|"
    r"under investigation|forensic\w* (investigation|review|analysis|work)[^.;]{0,40}(ongoing|continu|under ?way)|forensics will continue|"
    r"(working|trying|seeking) to (determine|establish|understand)|(has|have) not (yet )?(determined|established)", re.I)
NOT_DISCLOSED = re.compile(
    r"^\W*(not disclosed|undisclosed|unknown|not stated|not specified)|\b(not|never) (been )?(publicly )?(disclosed|published)|\bundisclosed\b|"
    r"(do|does|did|has|have) not (yet )?(disclose|say|said|specify|specified|reveal|revealed|explain|explained|describe|described|state|stated)"
    r"[^.;]{0,60}\b(how (the |they |it |an? |anyone |someone )?(\w+ ){0,2}(access|attack|breach|intru|happen|got|gain|enter|compromis|occur|broke)|"
    r"cause|method|entry|vector|path|technique|technical details|nature of the (attack|incident)|source of)|"
    r"declined to (comment|say|disclose|provide|elaborate)|not (been |yet )?explained|"
    r"did not (immediately )?respond|no details (on|about|regarding) how|how[^.;]{0,60}\b(remains|is) (unclear|unknown)|unclear how", re.I)
ACCESS = re.compile(
    r"\b(gain(ed|ing|s)?|obtain(ed|ing)?|got|initial|first) (unauthori[sz]ed )?access|access(ed)? (was |were )?(gained |obtained )?(via|through|using|by)|"
    r"broke into|(breach|intrusion|attack|incident|compromise) (was |were )?(caused|enabled|carried out|made possible|stemmed|originated|began|started|traced)|"
    r"entry (point|vector|path)|attack vector|by exploiting|exploited|through (a|an|the) (compromised|stolen|third|vulnerab|flaw|phishing)|"
    r"via (a|an|the) (compromised|stolen|third|vulnerab|flaw|phishing)|intrusion (via|through)", re.I)
SPECULATES = re.compile(r"\b(could|may|might|can|should|would|urge[sd]?|advise[sd]?|warn(ed|s)?|wary|cautious|beware|vigilant|alert to|"
                        r"recommend\w*|remind\w*|tips?|often|typically|usually|commonly|pattern)\b|in the wild|Known Exploited|catalog|"
                        r"\b(In|On) (January|February|March|April|May|June|July|August|September|October|November)\b|"
                        r"^\W*(Earlier|Last (year|month)|Previously)", re.I)
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'“\[])|\s*\[\d+\]\s*")


def vector_in(text):
    v = entry_vector("", text)
    if v != "unknown":
        return v
    return next((name for name, rx in EXTRA if re.search(rx, text, re.I)), "unknown")


def _plain(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def page_text(raw):
    """The story's own paragraphs: the <p> elements inside the page's <article> when it has one, leaving out
    short lines and paragraphs that are mostly links, so menus, bylines and related-story lists stay out."""
    page = re.sub(r"<(script|style|noscript|aside|nav|footer|header)\b.*?</\1>", " ", raw, flags=re.S | re.I)
    m = re.search(r"<article\b.*?</article>", page, re.S | re.I)
    if m and len(_plain(m.group(0))) > 500:
        page = m.group(0)
    keep = []
    for p in re.findall(r"<p\b[^>]*>(.*?)</p>", page, re.S | re.I):
        text = _plain(p)
        linked = sum(len(_plain(a)) for a in re.findall(r"<a\b[^>]*>(.*?)</a>", p, re.S | re.I))
        if len(text) >= 60 and linked <= 0.5 * len(text):
            keep.append(text)
    return " ".join(keep)


def read_article(text):
    """(vector, why) from a news report's paragraphs."""
    about_access = [s for s in SENTENCE.split(text) if ACCESS.search(s) and not SPECULATES.search(s)]
    v = vector_in(" ".join(about_access)) if about_access else "unknown"
    if v != "unknown":
        return v, ""
    return "unknown", ("still investigating" if INVESTIGATING.search(text) else
                       "not disclosed" if NOT_DISCLOSED.search(text) else "not stated")


def read_skylance(vector_line):
    if not vector_line:
        return "unknown", "not stated"
    silent = (re.match(r"^\W*(not disclosed|undisclosed|(initial |specific )?(entry vector|intrusion (method|path)) not disclosed)", vector_line, re.I)
              or re.search(r"(do|does|did|has|have) not (yet )?disclose[sd]? (the )?(initial |specific )?(entry|intrusion|access|attack)", vector_line, re.I)
              or re.search(r"\bneither\b.{0,80}\bdisclose", vector_line, re.I))
    hearsay = re.search(r"\b(suspect\w*|unconfirmed|not (yet )?confirmed|allegedly|reportedly|claimed|rumou?r\w*)\b", vector_line, re.I)
    if not silent and not hearsay:
        v = vector_in(vector_line)
        if v != "unknown":
            return v, ""
    return "unknown", ("still investigating" if INVESTIGATING.search(vector_line) else
                       "not disclosed" if NOT_DISCLOSED.search(vector_line) else "not stated")


def main():
    path = HERE / "incidents.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    fields = [f for f in rows[0].keys() if f not in ("entry_vector_full", "entry_unknown_why", "entry_read_from")]
    fields += ["entry_vector_full", "entry_unknown_why", "entry_read_from"]
    notices = {}
    for c in csv.DictReader((HERE / "confirmations.csv").open(encoding="utf-8")):
        notices.setdefault(c["url"], set()).update(t for t in c["attack"].split(";") if t)
    articles = {}
    index = RAW / "articles" / "index.csv"
    if index.exists():
        articles = {r["url"]: r for r in csv.DictReader(index.open(encoding="utf-8"))}
    counts = {}
    for r in rows:
        r.update(entry_vector_full=r["entry_vector"], entry_unknown_why="", entry_read_from="")
        if r["claim_only"] != "no" or r["advisory"] != "no" or r["entry_vector"] != "unknown":
            continue
        found, why, read = "unknown", "not read", []
        if r["source"] == "skylance":
            page = RAW / "news" / "skylance" / (r["source_url"].rsplit("/", 1)[1] + ".html")
            if page.exists():
                found, why = read_skylance(sky_fact(page.read_text(encoding="utf-8", errors="replace"), "vector"))
                read.append("Skylance briefing")
        else:
            a = articles.get(r["source_url"])
            if a and a["status"] == "200" and (RAW / "articles" / a["file"]).exists():
                text = page_text((RAW / "articles" / a["file"]).read_text(encoding="utf-8", errors="replace"))
                if len(text) > 200:
                    found, why = read_article(text)
                    read.append("news report")
        if found == "unknown" and r["notice_url"] in notices:
            v = next((NOTICE_TAG[t] for t in sorted(notices[r["notice_url"]]) if t in NOTICE_TAG), "unknown")
            read.append("official notice")
            if v != "unknown":
                found, why = v, ""
            elif why == "not read":
                why = "not stated"
        r.update(entry_vector_full=found, entry_unknown_why=why if found == "unknown" else "", entry_read_from="; ".join(read))
        key = (r["month"], found if found != "unknown" else "unknown: " + why)
        counts[key] = counts.get(key, 0) + 1
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    for k in sorted(counts):
        print(k[0], k[1], counts[k])


if __name__ == "__main__":
    main()

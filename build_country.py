"""Fill the country of rows whose source gave none, from evidence the row already carries,
and say in country_note where each filled country came from.

A row keeps the country its source states. Only rows marked UNKNOWN are looked at, in
this order, and the first rule that applies wins:

1. name withheld: the leak site masks the victim ("H...", "R***C"), so nothing can place it.
2. many organisations: the row is about everyone running a product or a kind of user
   ("Organizations running PAN-OS", "Windows users"), so the country becomes MULTIPLE.
3. read from briefing: a Skylance briefing's facts or body name one country.
4. read from summary: the summary says the victim is in, or based in, one country.
5. read from web address: the victim's domain ends in a country code (".de", ".com.au").
6. region only: the text names a region but no country ("Unnamed European bank").
7. not stated: none of the above.

Country names that describe an attacker ("North Korean campaign", "China-linked operator")
are not read as the victim's country.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKYLANCE = HERE / "raw" / "news" / "skylance"

# Country names (and, in briefings, adjectives) mapped to ISO codes.
NAMES = [
    (r"United States|U\.S\.|USA", "US"), (r"United Kingdom|Britain|England|Scotland|Wales", "GB"),
    (r"Australia", "AU"), (r"New Zealand", "NZ"), (r"Canada", "CA"), (r"Japan", "JP"),
    (r"South Korea|Republic of Korea", "KR"), (r"France", "FR"), (r"Germany", "DE"), (r"Italy", "IT"),
    (r"Spain", "ES"), (r"Portugal", "PT"), (r"Netherlands", "NL"), (r"Belgium", "BE"), (r"Switzerland", "CH"),
    (r"Austria", "AT"), (r"Ireland", "IE"), (r"Sweden", "SE"), (r"Norway", "NO"), (r"Denmark", "DK"),
    (r"Finland", "FI"), (r"Poland", "PL"), (r"Czech Republic|Czechia", "CZ"), (r"Greece", "GR"),
    (r"Romania", "RO"), (r"Ukraine", "UA"), (r"Turkey|Türkiye", "TR"), (r"Israel", "IL"), (r"India", "IN"),
    (r"Pakistan", "PK"), (r"Bangladesh", "BD"), (r"China", "CN"), (r"Hong Kong", "HK"), (r"Macau|Macao", "MO"),
    (r"Taiwan", "TW"), (r"Singapore", "SG"), (r"Malaysia", "MY"), (r"Indonesia", "ID"), (r"Thailand", "TH"),
    (r"Vietnam|Viet Nam", "VN"), (r"Philippines", "PH"), (r"Brazil", "BR"), (r"Mexico", "MX"),
    (r"Argentina", "AR"), (r"Chile", "CL"), (r"Colombia", "CO"), (r"Peru", "PE"), (r"South Africa", "ZA"),
    (r"Nigeria", "NG"), (r"Kenya", "KE"), (r"Egypt", "EG"), (r"Saudi Arabia", "SA"),
    (r"United Arab Emirates|UAE|Dubai|Abu Dhabi", "AE"), (r"Qatar", "QA"), (r"Kuwait", "KW"),
    (r"Lebanon", "LB"), (r"Jordan", "JO"), (r"Iraq", "IQ"), (r"Oman", "OM"), (r"Bahrain", "BH"), (r"Morocco", "MA"),
    (r"Tunisia", "TN"), (r"Algeria", "DZ"), (r"Ghana", "GH"), (r"Sri Lanka", "LK"), (r"Nepal", "NP"),
    (r"Panama", "PA"), (r"Costa Rica", "CR"), (r"Guatemala", "GT"), (r"Dominican Republic", "DO"),
    (r"Puerto Rico", "PR"), (r"Ecuador", "EC"), (r"Venezuela", "VE"), (r"Uruguay", "UY"), (r"Paraguay", "PY"),
    (r"Bolivia", "BO"), (r"Hungary", "HU"), (r"Bulgaria", "BG"), (r"Croatia", "HR"), (r"Serbia", "RS"),
    (r"Slovakia", "SK"), (r"Slovenia", "SI"), (r"Lithuania", "LT"), (r"Latvia", "LV"), (r"Estonia", "EE"),
    (r"Luxembourg", "LU"), (r"Cyprus", "CY"), (r"Malta", "MT"), (r"Iceland", "IS"),
]
# What a person or company from each country is called.
DEMONYMS = [
    (r"American|U\.S\.", "US"), (r"British", "GB"), (r"Australian", "AU"), (r"Canadian", "CA"), (r"Japanese", "JP"),
    (r"South Korean|Korean", "KR"), (r"French", "FR"), (r"German", "DE"), (r"Italian", "IT"), (r"Spanish", "ES"),
    (r"Portuguese", "PT"), (r"Dutch", "NL"), (r"Belgian", "BE"), (r"Swiss", "CH"), (r"Austrian", "AT"), (r"Irish", "IE"),
    (r"Swedish", "SE"), (r"Norwegian", "NO"), (r"Danish", "DK"), (r"Finnish", "FI"), (r"Polish", "PL"), (r"Czech", "CZ"),
    (r"Greek", "GR"), (r"Romanian", "RO"), (r"Ukrainian", "UA"), (r"Turkish", "TR"), (r"Israeli", "IL"), (r"Indian", "IN"),
    (r"Pakistani", "PK"), (r"Chinese", "CN"), (r"Taiwanese", "TW"), (r"Singaporean", "SG"), (r"Malaysian", "MY"),
    (r"Indonesian", "ID"), (r"Thai", "TH"), (r"Vietnamese", "VN"), (r"Filipino|Philippine", "PH"), (r"Brazilian", "BR"),
    (r"Mexican", "MX"), (r"Argentin(e|ian)", "AR"), (r"Chilean", "CL"), (r"Colombian", "CO"), (r"Peruvian", "PE"),
    (r"South African", "ZA"), (r"Nigerian", "NG"), (r"Kenyan", "KE"), (r"Egyptian", "EG"), (r"Saudi", "SA"),
    (r"Emirati", "AE"), (r"Lebanese", "LB"), (r"Jordanian", "JO"), (r"Moroccan", "MA"), (r"Hungarian", "HU"),
]
US_STATES = ("Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho"
             "|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota"
             "|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York"
             "|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina"
             "|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming")
US_STATE_CODES = ("AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ"
                  "|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC")
ANY_COUNTRY = re.compile(r"\b(" + "|".join(p for p, _ in NAMES) + r")\b")

# Adjectives and city names, used only on Skylance briefings, whose text is about the victim.
BRIEFING_EXTRA = DEMONYMS + [
    (r"US", "US"), (US_STATES, "US"), (r"Tokyo|Osaka|Kyoto|Nagoya|Fukuoka|Sapporo|Yokohama", "JP"),
    (r"Korea|Seoul|Busan", "KR"), (r"Paris", "FR"), (r"Berlin|Munich", "DE"), (r"Taipei", "TW"), (r"Bangkok", "TH"),
    (r"Jakarta", "ID"), (r"Manila", "PH"), (r"Kuala Lumpur", "MY"), (r"Czech", "CZ"),
]
# Words that make a nearby country the attacker's, not the victim's.
ATTACKER = re.compile(r"North Korea|DPRK|-linked|-nexus|state-sponsored|state-backed|attributed to|developed by"
                      r"|hackers?\b|threat actor|\bAPT\d*\b|espionage|engineer known as|point(s|ed)? to|attribution", re.I)

WITHHELD = re.compile(r"\.\.\.|\*\*|masked name|redacted name|\bredacted\b|name truncated", re.I)
MANY = re.compile(
    r"^(organi[sz]ations?\b|online stores|wordpress sites|websites|users of|victims of|employees|customers of"
    r"|more than|(?!(19|20)\d\d\b)\d[\d,]* |two |three |four |five |several |multiple |hundreds"
    r"|(windows|macos|android|ios|linux|chrome|firefox) (users|systems|devices)"
    r"|[a-z0-9 .-]+ (users|customers|creators|owners|developers|staff|managers|holders)\b)", re.I)
REGIONS = [
    (r"\bEurop(e|ean)\b", "Europe"), (r"\bNATO\b", "a NATO country"), (r"\bMiddle East(ern)?\b", "Middle East"),
    (r"\bAfric(a|an)\b", "Africa"), (r"\bEast Asia(n)?\b", "East Asia"), (r"\bSouth(east| East) Asia(n)?\b", "Southeast Asia"),
    (r"\bLatin America(n)?\b", "Latin America"), (r"\bGulf\b", "Gulf states"),
]
# Two-letter endings that sites use for their look, not their country.
VANITY_TLD = {"io", "co", "ai", "me", "tv", "cc", "ws", "fm", "ly", "gg", "to", "sh", "so", "is", "la", "nu", "vc"}
DOMAIN = re.compile(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.([a-z]{2})\b(?![.\w])", re.I)


def countries(text, pairs):
    """The country codes text names, leaving out any named beside an attacker word."""
    found = set()
    for pat, code in pairs:
        for m in re.finditer(rf"\b({pat})\b", text):
            near = text[max(0, m.start() - 40):m.end() + 25]
            if not ATTACKER.search(near):
                found.add(code)
    return found


def briefing_country(url):
    """The one country a Skylance briefing's facts name, else its body paragraphs."""
    page = SKYLANCE / (url.rstrip("/").split("/")[-1] + ".html")
    if not page.exists():
        return ""
    html = page.read_text(encoding="utf-8", errors="replace")
    plain = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))
    facts = " ".join(plain(m) for m in re.findall(r'<dd class="skp-facts-value">(.*?)</dd>', html, re.S))
    body = " ".join(plain(m) for m in re.findall(r'class="skp-details-para">(.*?)</p>', html, re.S))
    target = re.search(r'data-fact-kind="target".*?<dd class="skp-facts-value">(.*?)</dd>', html, re.S)
    for text in (plain(target.group(1)) if target else "", facts, body):
        found = countries(text, NAMES + BRIEFING_EXTRA)
        if len(found) == 1:
            return found.pop()
    return ""


def summary_country(summary):
    """The country a summary places the victim in. A "based in" phrase or an address wins
    ("headquartered in Peru", "a manufacturer in Anaheim, California"), the first one in the
    text if there are several; an address whose leading parts are themselves countries is a
    list of offices, not an address. Otherwise the summary must name one country only,
    after "in" or "from" ("a provider in Italy")."""
    hits = []
    for pat, code in NAMES + [(US_STATES, "US")]:
        for m in re.finditer(rf"\b(based|headquartered|located|registered|incorporated) in (the )?({pat})\b", summary):
            hits.append((m.start(), code))
        for m in re.finditer(rf"\bin ((?:[A-Z][\w.'-]+(?: [A-Z][\w.'-]+)?,\s){{1,3}})({pat})\b", summary):
            if not ANY_COUNTRY.search(m.group(1)) and not ATTACKER.search(summary[max(0, m.start() - 40):m.end()]):
                hits.append((m.start(), code))
    m = re.search(r"\bCountry:\s*([A-Z][\w ]+)", summary)
    if m and (found := countries(m.group(1), NAMES)):
        return sorted(found)[0] if len(found) == 1 else ""
    states = r"\b(?:in|located in|based in) (?:[A-Z][\w.'-]+(?: [A-Z][\w.'-]+)?, )?(" + US_STATE_CODES + r")\b"
    if re.search(states, summary):
        hits.append((re.search(states, summary).start(), "US"))
    for pat, code in DEMONYMS:
        kinds = (r"company|firm|provider|manufacturer|maker|group|bank|university|hospital|business|contractor"
                 r"|retailer|agency|organi[sz]ation|corporation|institution|insurer|operator|platform|school"
                 r"|developer|distributor|producer|chain|brand|enterprise|subsidiary|leader|specialist|carrier")
        for m in re.finditer(rf"\b({pat})(\s+[\w&-]+){{0,3}}?\s+({kinds})\b", summary):
            if not ATTACKER.search(summary[max(0, m.start() - 40):m.end() + 25]):
                hits.append((m.start(), code))
    for pat, code in NAMES:
        for m in re.finditer(rf"\b(is|was) an? ([\w-]+ ){{0,2}}?({pat})-based\b|\ba leader in ({pat})\b", summary):
            hits.append((m.start(), code))
    if hits:
        return min(hits)[1]
    named = countries(summary, NAMES)
    if len(named) == 1:
        code = named.pop()
        pat = next(p for p, c in NAMES if c == code)
        if re.search(rf"\b(in|from)\s+(the\s+)?({pat})\b", summary):
            return code
    return ""


def domain_country(text):
    m = DOMAIN.search(text.lower())
    if not m or m.group(1) in VANITY_TLD:
        return ""
    return "GB" if m.group(1) == "uk" else m.group(1).upper()


def fill_countries(rows):
    """Set country and country_note on every row; returns a count per note."""
    counts = {}
    for r in rows:
        note = ""
        if r["country"] in ("", "UNKNOWN"):
            r["country"] = "UNKNOWN"
            victim, summary = r["victim"], r.get("summary", "")
            region = next((name for pat, name in REGIONS if re.search(pat, victim + " " + summary)), "")
            if WITHHELD.search(victim):
                note = "name withheld"
            elif MANY.search(victim) and r["source"] != "skylance":
                r["country"], note = "MULTIPLE", "many organisations"
            elif r["source"] == "skylance" and (code := briefing_country(r["source_url"])):
                r["country"], note = code, "read from briefing"
            elif code := summary_country(summary):
                r["country"], note = code, "read from summary"
            elif code := domain_country(victim):
                r["country"], note = code, "read from web address"
            elif region:
                note = f"region only: {region}"
            else:
                note = "not stated"
        r["country_note"] = note
        counts[note or "stated by source"] = counts.get(note or "stated by source", 0) + 1
    return counts

"""Tag what a breach notice says about the attack and the data taken.

California's model notice has the headings "What Happened?" and "What Information Was Involved?".
When a letter has them, attacks are read from the first and data types from the second only, so
advice further down ("review your payment card statements") is not mistaken for stolen data.
Without the headings, only sentences that say information was involved, accessed or acquired are
read. A tag needs the letter to name it; an empty result means the letter does not say.

Some PDFs place every character on its own ("O n O c t o b e r"). Those letters are read with all
spaces removed, using the SQUASHED keyword lists, and `how` says so.
"""
import re

from pdftext import IMAGE_PAGE

# (label, pattern on normal text, keywords on text with every space and mark removed)
ATTACK = [
    ("ransomware", r"ransomware|encrypt(ed|ion) (certain|some|our|its|files|systems|data)|encrypted (certain|some)",
     ["ransomware"]),
    ("phishing or email account", r"phishing|e-?mail accounts?\b|business e-?mail compromise",
     ["phishing", "emailaccount"]),
    ("social engineering", r"social engineering|impersonat|vishing|help ?desk", ["socialengineering", "impersonat"]),
    ("malware", r"malware|malicious (software|code|program)|skimm", ["malware", "malicioussoftware", "maliciouscode"]),
    ("software flaw", r"vulnerabilit|zero[- ]day|\bexploit", ["vulnerabilit", "zeroday"]),
    ("vendor or supplier", r"\b(vendor|service provider|third[- ]party (service|provider|vendor|platform|software|administrator)|"
                           r"supplier|business associate)\b", ["vendor", "serviceprovider", "businessassociate"]),
    ("stolen login", r"(compromised|stolen|harvest\w*|obtained|valid) (user |login |account )?(credentials|passwords?)|"
                     r"credential (harvesting|stuffing|theft)|compromised (user |employee )?(accounts?|logins?)",
     ["compromisedcredentials", "stolencredentials", "credentialharvesting", "compromisedaccount"]),
    ("insider or mistake", r"(former|an|one of our) (\w+ )?employees? (had |who )?(violated|misappropriat|improperly|uploaded|took|downloaded)|"
                           r"by a former (\w+ )?employee|"
                           r"human error|incorrect (e-?mail|address|recipient)|wrong (e-?mail|address|recipient)|"
                           r"inadvertent|mistakenly|misdirected|misdelivered",
     ["formeremployee", "humanerror", "inadvertent", "mistakenly", "misdirected", "incorrectemail"]),
    ("network disruption", r"network (operability|disruption|outage)|systems? (outage|disruption)|disrupt(ed|ion) (to|of) (our|certain|its)",
     ["networkoperability", "networkdisruption", "networkoutage", "systemsoutage"]),
]
GENERIC_ATTACK = (r"unauthori[sz]ed|threat actor|cyber ?(attack|security incident|incident)|hack|criminal|intru|"
                  r"suspicious activity|(network|data|security) (security )?incident")
GENERIC_SQUASHED = ["unauthorized", "unauthorised", "threatactor", "cyberattack", "securityincident", "suspiciousactivity",
                    "cybersecurityincident", "criminal", "intrusion"]

DATA = [
    ("name", r"\bnames?\b", ["yourname", "fullname", "firstname", "lastname", "nameand", "name,"]),
    ("contact details", r"\b(postal |mailing |home |e-?mail )?address(es)?\b|phone|telephone|e-?mail",
     ["address", "phonenumber", "telephone"]),
    ("date of birth", r"date of birth|birth ?date|\bDOB\b", ["dateofbirth", "birthdate"]),
    ("Social Security number", r"social security|\bSSNs?\b", ["socialsecurity"]),
    ("government ID", r"driver'?s'? licen[cs]e|passport|state (identification|ID)|government[- ](issued|identification|ID)|"
                      r"tax(payer)? identification|\bITIN\b|military (ID|identification)|identification (card|number)|ID numbers?",
     ["driverslicense", "driverlicense", "driverslicence", "passport", "stateidentification", "governmentissued",
      "governmentidentification", "taxpayeridentification", "taxidentification"]),
    ("financial account", r"financial account|bank account|account (and routing )?numbers?|routing number",
     ["financialaccount", "bankaccount", "accountnumber", "routingnumber"]),
    ("payment card", r"(credit|debit|payment) card|card numbers?", ["creditcard", "debitcard", "paymentcard", "cardnumber"]),
    ("medical information", r"medical|diagnos|treatment|prescription|clinical|health information|health condition|"
                            r"lab(oratory)? results?|patient (ID|identification|record)|\bMRN\b|provider names?|dates? of service",
     ["medicalinformation", "medicalrecord", "diagnos", "treatmentinformation", "healthinformation", "prescription"]),
    ("health insurance", r"health insurance|insurance (information|policy|plan|member|subscriber|claim)|medicare|medicaid|"
                         r"member (ID|identification|number)|subscriber|group number",
     ["healthinsurance", "insuranceinformation", "medicare", "medicaid", "memberid", "subscriber"]),
    ("login credentials", r"user ?names?|passwords?|log-?in|credentials|security (questions?|codes?)|\bPINs?\b",
     ["username", "password", "logincredential"]),
    ("employment or payroll", r"employment|payroll|salary|wages?|W-?2|compensation|employee (ID|identification|number)",
     ["payroll", "employment"]),
    ("biometric", r"biometric|fingerprint|face ?(scan|geometry)|retina", ["biometric", "fingerprint"]),
]


def _heading(phrase):
    """The heading in Title Case or capitals, with a space allowed between any two letters, as letters
    print headings in fragments ("W hat Information"). Lower-case mentions in the opening paragraph
    ("this notice explains what happened") are not headings."""
    forms = []
    for form in (phrase, phrase.upper()):
        forms.append(r"\s?".join(re.escape(c) for c in form.replace(" ", "")))
    return "(?:" + "|".join(forms) + ")"


def _section(start, ends):
    return re.compile(_heading(start) + r"\s?\??(.*?)(?=" + "|".join(map(_heading, ends)) + r"|$)", re.S)


HAPPENED = _section("What Happened", ["What Information Was Involved", "What We Are Doing", "What You Can Do"])
INVOLVED = _section("What Information Was Involved", ["What We Are Doing", "What You Can Do", "For More Information"])
# The sample letter leaves each person's data list as a mail-merge field, or blank.
PLACEHOLDER = re.compile(r"<<[^>]*>>|<[A-Z][A-Z _]{5,}>|\[(Extra|Variable|Data|Insert)[^\]]*\]|Variable (Text|Data)|"
                         r"\b(includ|involv|contain)\w*:?\s+your\s*[.:]\s", re.I)
SAYS_INVOLVED = re.compile(
    r"[^.]*\b(information|data)\b[^.]*\b(involved|included|includes|include|contained|contains|acquired|accessed|"
    r"exfiltrated|taken|copied|affected|impacted|exposed|viewed)\b[^.]*\.|"
    r"[^.]*\b(involved|included|includes|contained|acquired|accessed|exfiltrated|copied|exposed)\b[^.]*\b(information|data)\b[^.]*\.",
    re.I,
)


def _tags(rules, text, squashed=False):
    flat = re.sub(r"[^a-z,]", "", text.lower())
    out = []
    for label, rx, keys in rules:
        if (not squashed and re.search(rx, text, re.I)) or any(k in flat for k in keys if len(k) > 6 or squashed):
            out.append(label)
    return out


def attack_tags(text, squashed=False):
    tags = _tags(ATTACK, text, squashed)
    flat = re.sub(r"[^a-z]", "", text.lower())
    if not tags and (re.search(GENERIC_ATTACK, text, re.I) or any(k in flat for k in GENERIC_SQUASHED)):
        tags = ["unauthorised access"]
    return tags


# "This incident did not affect your driver's license" names data that was not taken, so clauses
# that deny are dropped before tagging. Bulleted lists often lack full stops, so a new sentence
# starting with a capitalised opener ("... under review The following information was NOT involved")
# also starts a clause. "Not limited to" introduces a list rather than denying one.
NEGATED = re.compile(r"\b(did not|does not|was not|were not|not (involved|affected|impacted|included)|no evidence|"
                     r"do not (store|collect|maintain|keep))\b|"
                     r"\bno\b[^.]{0,120}\b(were|was) (exposed|involved|affected|accessed|included|impacted|compromised)", re.I)
# A list headed "The following information was NOT involved:" runs to the end of the section.
NOT_INVOLVED_LIST = re.compile(r"\b(following|these|this) (types of )?(information|data)[^.:]{0,40}\bnot\b[^.:]{0,20}:", re.I)
CLAUSE = re.compile(r"(?<=[.;])\s+|\s+(?=(?:The|Your|This|Please|Importantly|However|We|Our)\b)")
NEGATED_SQUASHED = re.compile(r"(didnot|doesnot|wasnot|werenot)[^.]*\.?")


def data_tags(text, squashed=False):
    if squashed:
        text = NEGATED_SQUASHED.sub(" ", text)
    else:
        text = NOT_INVOLVED_LIST.split(text)[0]
        text = " ".join(c for c in CLAUSE.split(text)
                        if c and not NEGATED.search(re.sub(r"not limited to", "", c, flags=re.I)))
    return _tags(DATA, text, squashed)


def _blank_list(section):
    """The sample letter's list ends before naming anything ("your full name and the following:")."""
    first = re.split(r"(?<=[.:])\s+(?=[A-Z])", section.strip(), maxsplit=1)[0].strip()
    return bool(re.search(r"(\band|the following|includ\w*|,)\s*[:.]?$", first, re.I)) or bool(re.search(r",\s*\.", first))


def _longest(rx, text):
    best = None
    for m in rx.finditer(text):
        if best is None or len(m.group(1)) > len(best):
            best = m.group(1)
    return best


def read_letter(text):
    """(attack tags, data tags, how they were found) from one letter's text."""
    text = re.sub(r"\s+", " ", text)
    readable = text.replace(IMAGE_PAGE, "")
    visible = re.sub(r"\s", "", readable)
    if not visible:
        return [], [], "letter is images only and was not read"
    words = readable.split()
    squashed = sum(len(w) == 1 for w in words) > 0.5 * len(words)
    if squashed:
        text = re.sub(r" ", "", text)
    elif sum(c.isalpha() for c in visible) / len(visible) < 0.6 or not re.search(r"\b(the|and|your)\b", readable, re.I):
        return [], [], "letter text could not be decoded"
    happened, involved = _longest(HAPPENED, text), _longest(INVOLVED, text)
    if involved is not None:
        how = "letter headings"
        section = involved[:2500]
        data = data_tags(section, squashed)
        attack = attack_tags((happened if happened is not None else text[:3000])[:4000], squashed)
        if PLACEHOLDER.search(section) or _blank_list(section):
            how += "; data list is a mail-merge placeholder"
    else:
        how = "letter sentences"
        lead = text[:6000]
        data = data_tags(" ".join(m.group(0) for m in SAYS_INVOLVED.finditer(lead)), squashed)
        attack = attack_tags(lead[:3000], squashed)
    if squashed:
        how += "; letter-spaced text read without spaces"
    if IMAGE_PAGE in text and len(data) <= 1:
        how += "; a page is an image and was not read"
    return attack, data, how

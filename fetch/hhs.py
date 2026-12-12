"""Fetch the HHS OCR breach portal's open cases ("under investigation") as CSV into raw/hhs/.
These are breaches of 500 or more people reported in the last 24 months.

Usage, from tmp/breach-dataset:  python3 -I fetch/hhs.py

The portal is a JSF application with no API: open the front page, follow "View HIPAA Breach
Reports", then press "Export as CSV", each time posting the form's own state back. Control ids
are generated, so they are found by their labels on each run.
"""
import http.cookiejar
import re
import urllib.request
import uuid
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "raw" / "hhs"
BASE = "https://ocrportal.hhs.gov"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
opener.addheaders = [("User-Agent", UA)]


def form_fields(page, form_id):
    """Every named input inside the form, as (name, value) pairs."""
    start = page.index(f'<form id="{form_id}"')
    form = page[start: page.index("</form>", start)]
    fields = []
    for tag in re.findall(r"<input\b[^>]*>", form):
        name = re.search(r'name="([^"]+)"', tag)
        if not name or re.search(r'type="(submit|image|button|file)"', tag):
            continue
        if re.search(r'type="(checkbox|radio)"', tag) and "checked" not in tag:
            continue
        value = re.search(r'value="([^"]*)"', tag)
        fields.append((name.group(1), value.group(1) if value else ""))
    action = re.search(r'action="([^"]+)"', page[start: start + 400]).group(1)
    return action, fields


def post(action, fields):
    boundary = uuid.uuid4().hex
    body = b"".join(
        f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields
    ) + f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(BASE + action, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    return opener.open(req, timeout=180)


def press(page, label_pattern):
    """Post ocrForm as if the link whose text or icon title matches label_pattern was clicked."""
    for m in re.finditer(r"jsfcljs\(document\.getElementById\('ocrForm'\),\{'([^']+)'[^>]*>\s*(?:<img[^>]*title=\"([^\"]*)\"|([^<]*))", page):
        if re.search(label_pattern, (m.group(2) or m.group(3) or ""), re.I):
            action, fields = form_fields(page, "ocrForm")
            return post(action, fields + [(m.group(1), m.group(1))])
    raise SystemExit(f"no control labelled {label_pattern!r}")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    front = opener.open(BASE + "/ocr/breach/breach_report.jsf", timeout=60).read().decode("utf-8", "replace")
    report = press(front, r"^View HIPAA Breach Reports$").read().decode("utf-8", "replace")
    resp = press(report, r"^Export as CSV$")
    body = resp.read()
    if not body.lstrip().startswith(b'"') and b"Name of Covered Entity" not in body[:500]:
        raise SystemExit("export did not return CSV: " + body[:200].decode("utf-8", "replace"))
    (RAW / "under-investigation.csv").write_bytes(body)
    print("under-investigation.csv", len(body))


if __name__ == "__main__":
    main()

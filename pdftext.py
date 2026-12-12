"""Pull the text out of a PDF with the Python standard library only.

Good enough for breach notice letters: it reads plain and compressed objects, object streams,
page content streams and form XObjects, and decodes text through each font's ToUnicode map or,
failing that, WinAnsi. It ignores layout beyond line breaks, so the result suits keyword search,
not display. A scanned letter (images only) gives no text; callers should treat that as a gap.

    python3 -I pdftext.py letter.pdf
"""
import base64
import re
import sys
import zlib

OBJ_RE = re.compile(rb"(\d+)\s+(\d+)\s+obj\b(.*?)\bendobj", re.S)
REF_RE = re.compile(rb"(\d+)\s+0\s+R")


def _stream(body):
    """Return (dictionary bytes, decoded stream bytes or None) for one object body."""
    m = re.search(rb"stream\r?\n", body)
    if not m:
        return body, None
    head, data = body[: m.start()], body[m.end():]
    end = data.rfind(b"endstream")
    data = data[:end] if end >= 0 else data
    fm = re.search(rb"/Filter\s*(\[[^\]]*\]|/\w+)", head)
    for name in re.findall(rb"/(\w+)", fm.group(1)) if fm else []:
        try:
            if name in (b"FlateDecode", b"Fl"):
                data = zlib.decompressobj().decompress(data)
            elif name in (b"ASCII85Decode", b"A85"):
                body85 = re.sub(rb"\s", b"", data)
                body85 = body85[2:] if body85.startswith(b"<~") else body85
                data = base64.a85decode(body85.split(b"~>")[0])
            elif name in (b"ASCIIHexDecode", b"AHx"):
                data = _hex(data.split(b">")[0])
            else:
                return head, None  # DCT images and other filters carry no text
        except (zlib.error, ValueError):
            return head, None
    return head, data


def load_objects(pdf):
    objs = {}
    for m in OBJ_RE.finditer(pdf):
        objs[int(m.group(1))] = m.group(3)
    # objects packed inside object streams
    for num, body in list(objs.items()):
        head, data = _stream(body)
        if data is None or b"/ObjStm" not in head:
            continue
        n = int(re.search(rb"/N\s+(\d+)", head).group(1))
        first = int(re.search(rb"/First\s+(\d+)", head).group(1))
        nums = list(map(int, data[:first].split()))
        pairs = [(nums[i], nums[i + 1]) for i in range(0, 2 * n, 2)]
        for i, (onum, off) in enumerate(pairs):
            end = pairs[i + 1][1] if i + 1 < len(pairs) else len(data) - first
            objs.setdefault(onum, data[first + off: first + end])
    return objs


def _dict_value(d, key):
    """The raw value after /key in a dictionary: a reference, a nested dict or a name."""
    m = re.search(rb"/" + key + rb"\s*(\d+\s+0\s+R|<<)", d)
    if not m:
        return None
    if m.group(1) != b"<<":
        return m.group(1)
    depth, i = 0, m.start(1)
    while i < len(d):
        if d[i:i + 2] == b"<<":
            depth += 1
            i += 2
        elif d[i:i + 2] == b">>":
            depth -= 1
            i += 2
            if depth == 0:
                return d[m.start(1):i]
        else:
            i += 1
    return None


def _resolve(objs, v):
    if v is None:
        return b""
    m = REF_RE.fullmatch(v.strip())
    return objs.get(int(m.group(1)), b"") if m else v


def _hex(s):
    s = re.sub(rb"\s", b"", s)
    if len(s) % 2:
        s += b"0"
    return bytes.fromhex(s.decode())


def parse_cmap(data):
    """ToUnicode map: code bytes -> text, plus the code lengths it uses."""
    cmap, widths = {}, set()
    for block in re.findall(rb"beginbfchar(.*?)endbfchar", data, re.S):
        for src, dst in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]*)>", block):
            k = _hex(src)
            cmap[k] = _hex(dst).decode("utf-16-be", "ignore")
            widths.add(len(k))
    for block in re.findall(rb"beginbfrange(.*?)endbfrange", data, re.S):
        for lo, hi, dst in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(<[0-9A-Fa-f]*>|\[[^\]]*\])", block):
            lo_b, hi_b = _hex(lo), _hex(hi)
            n = len(lo_b)
            widths.add(n)
            a, b = int.from_bytes(lo_b, "big"), int.from_bytes(hi_b, "big")
            if dst.startswith(b"["):
                outs = [_hex(x) for x in re.findall(rb"<([0-9A-Fa-f]*)>", dst)]
                for i, c in enumerate(range(a, b + 1)):
                    if i < len(outs):
                        cmap[c.to_bytes(n, "big")] = outs[i].decode("utf-16-be", "ignore")
            else:
                base = _hex(dst[1:-1])
                start = int.from_bytes(base, "big")
                for c in range(a, min(b, a + 5000) + 1):
                    v = (start + c - a).to_bytes(len(base), "big")
                    cmap[c.to_bytes(n, "big")] = v.decode("utf-16-be", "ignore")
    return cmap, widths or {1}


class Font:
    def __init__(self, objs, d):
        self.cmap, self.widths = {}, {1}
        tu = _dict_value(d, b"ToUnicode")
        if tu:
            _, data = _stream(_resolve(objs, tu))
            if data:
                self.cmap, self.widths = parse_cmap(data)
        self.two_byte = b"/Type0" in d or b"Identity-H" in d

    def decode(self, raw):
        if self.cmap:
            out, i, ws = [], 0, sorted(self.widths, reverse=True)
            while i < len(raw):
                for w in ws:
                    k = raw[i:i + w]
                    if k in self.cmap:
                        out.append(self.cmap[k])
                        i += w
                        break
                else:
                    i += 2 if self.two_byte else 1
            return "".join(out)
        if self.two_byte:
            return ""
        return raw.decode("cp1252", "ignore")


def _fonts(objs, res):
    fonts = {}
    fd = _resolve(objs, _dict_value(res, b"Font"))
    for name, ref in re.findall(rb"/([^\s/<>\[\]()]+)\s*(\d+\s+0\s+R)", fd):
        fonts[name] = Font(objs, _resolve(objs, ref))
    return fonts


def _xobjects(objs, res):
    xd = _resolve(objs, _dict_value(res, b"XObject"))
    return {n: int(r) for n, r in re.findall(rb"/([^\s/<>\[\]()]+)\s*(\d+)\s+0\s+R", xd)}


def _unescape(s):
    out, i = bytearray(), 0
    esc = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f"}
    while i < len(s):
        c = s[i:i + 1]
        if c == b"\\" and i + 1 < len(s):
            n = s[i + 1:i + 2]
            if n in esc:
                out += esc[n]
                i += 2
            elif n.isdigit():
                m = re.match(rb"[0-7]{1,3}", s[i + 1:])
                out.append(int(m.group(0), 8) & 0xFF)
                i += 1 + len(m.group(0))
            elif n in b"\r\n":
                i += 2
            else:
                out += n
                i += 2
        else:
            out += c
            i += 1
    return bytes(out)


TOKEN_RE = re.compile(
    rb"\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>|\[|\]|/[^\s/<>\[\]()]+|[-+]?\d*\.?\d+|[A-Za-z'\"*]+",
    re.S,
)


def _strings_in(tok):
    if tok.startswith(b"("):
        return _unescape(tok[1:-1])
    return _hex(tok[1:-1])


def run_content(objs, data, res, depth=0):
    fonts, xobjs = _fonts(objs, res), _xobjects(objs, res)
    font, out, stack, arr = None, [], [], None
    # nested parentheses inside strings are rare in letters; balance them crudely
    for tok in TOKEN_RE.findall(data):
        if tok == b"[":
            arr = []
        elif tok == b"]":
            stack.append(arr or [])
            arr = None
        elif arr is not None:
            if tok[:1] in b"(<":
                arr.append(tok)
            else:
                try:
                    if float(tok) < -200:
                        arr.append(b" ")
                except ValueError:
                    pass
        elif tok == b"Tf" and len(stack) >= 2:
            font = fonts.get(stack[-2][1:]) if isinstance(stack[-2], bytes) else None
            stack = []
        elif tok in (b"Tj", b"'", b'"') and stack:
            if tok != b"Tj":
                out.append("\n")
            s = stack[-1]
            if isinstance(s, bytes) and s[:1] in b"(<":
                out.append(font.decode(_strings_in(s)) if font else "")
            stack = []
        elif tok == b"TJ" and stack:
            for s in stack[-1] if isinstance(stack[-1], list) else []:
                out.append(" " if s == b" " else (font.decode(_strings_in(s)) if font else ""))
            stack = []
        elif tok in (b"Td", b"TD", b"T*", b"Tm", b"ET"):
            out.append("\n" if tok != b"Tm" else " ")
            stack = []
        elif tok == b"Do" and stack and depth < 4:
            num = xobjs.get(stack[-1][1:]) if isinstance(stack[-1], bytes) else None
            body = objs.get(num, b"")
            head, sub = _stream(body)
            if sub and b"/Form" in head:
                sub_res = _resolve(objs, _dict_value(head, b"Resources")) or res
                out.append(run_content(objs, sub, sub_res, depth + 1))
            stack = []
        elif re.fullmatch(rb"[A-Za-z'\"*]+", tok):
            stack = []
        else:
            stack.append(tok)
    return "".join(out)


def _page_resources(objs, num, inherited=b""):
    body = objs.get(num, b"")
    res = _dict_value(body, b"Resources")
    if res:
        return _resolve(objs, res)
    parent = re.search(rb"/Parent\s+(\d+)\s+0\s+R", body)
    return _page_resources(objs, int(parent.group(1))) if parent else inherited


IMAGE_PAGE = "[[page with no text, probably an image]]"


def _page_order(objs):
    """Page object numbers in reading order, from the catalogue's page tree."""
    cat = next((b for b in objs.values() if re.search(rb"/Type\s*/Catalog\b", b)), b"")
    root = re.search(rb"/Pages\s+(\d+)\s+0\s+R", cat)
    out, seen = [], set()

    def walk(num):
        if num in seen or len(seen) > 5000:
            return
        seen.add(num)
        body = objs.get(num, b"")
        kids = re.search(rb"/Kids\s*\[([^\]]*)\]", body)
        if kids:
            for r in REF_RE.findall(kids.group(1)):
                walk(int(r))
        elif re.search(rb"/Type\s*/Page(?!s)\b", body):
            out.append(num)

    if root:
        walk(int(root.group(1)))
    return out


def pdf_text(pdf):
    objs = load_objects(pdf)
    pages = _page_order(objs) or sorted(n for n, b in objs.items() if re.search(rb"/Type\s*/Page(?!s)\b", b))
    texts = []
    for num in pages:
        body = objs[num]
        res = _page_resources(objs, num)
        cm = re.search(rb"/Contents\s*(\[[^\]]*\]|\d+\s+0\s+R)", body)
        refs = REF_RE.findall(cm.group(1)) if cm else []
        data = b"\n".join(filter(None, (_stream(objs.get(int(r), b""))[1] for r in refs)))
        page = run_content(objs, data, res)
        texts.append(page if page.strip() else IMAGE_PAGE)
    text = "\n".join(texts)
    text = re.sub(r"[ \t ]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n", text).strip()


if __name__ == "__main__":
    print(pdf_text(open(sys.argv[1], "rb").read()))

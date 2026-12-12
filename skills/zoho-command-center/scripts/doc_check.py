"""Doc-to-page checker: does a built page carry its source document verbatim? Any tool, Python 3 stdlib only.

    python doc_check.py <source> <page> [--json out.json] [--expect-slug SLUG] [--title T] [--meta M] [--links]
    python doc_check.py --selftest     plants faults in a matching page and proves each one fails

source: .md, .docx, .html/.htm (e.g. a Google Doc export) or .txt. page: an http(s) URL or a local .html file.
Rows (PASS / FAIL / NOT IN SOURCE / INFO): title, meta description, H1, every source heading as a page heading,
every paragraph, list item, table cell and FAQ question/answer verbatim in the page's visible text, slug, cache
headers (URLs), internal links 200 (--links). Title, meta, slug and H1 come from label lines at the top of the
source ("Meta title:", "Meta description:", "Slug:", "H1:"; the H1 is otherwise the first heading); an option only
fills a line the source lacks, and one that differs from the source's line is an error (exit 2).
Only whitespace, NBSP, curly quotes and dashes are normalised (reported); never case, never words.
Exit 0 only with no FAIL; 1 on any FAIL; 2 on a usage or read error. No option skips or forces a check.
"""
import argparse, difflib, json, os, re, ssl, sys, tempfile, unicodedata, zipfile  # noqa: E401
import urllib.error, urllib.parse, urllib.request  # noqa: E401
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

PASS, FAIL, NIS, INFO = "PASS", "FAIL", "NOT IN SOURCE", "INFO"
UA = {"User-Agent": "doc_check/1.0"}
MAX_FAIL_LINES, MAX_LINKS = 25, 300
NORMALISATION = ["Unicode NFC", "whitespace runs incl. NBSP and thin spaces -> one space",
                 "zero-width characters and soft hyphens removed", "curly quotes -> straight quotes",
                 "en/em dashes, minus and non-breaking hyphens -> hyphen"]
_TRANS = str.maketrans({**{c: "'" for c in "\u2018\u2019\u201a\u201b"}, **{c: '"' for c in "\u201c\u201d\u201e\u201f"},
                        **{c: "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"},
                        **{c: " " for c in "\u00a0\u2002\u2003\u2007\u2009\u202f"},
                        **{c: None for c in "\u200b\u200c\u200d\u2060\ufeff\u00ad"}})
LABELS = {"meta title": "title", "seo title": "title", "page title": "title", "title": "title",
          "meta description": "meta", "seo description": "meta", "meta desc": "meta", "description": "meta",
          "url slug": "slug", "slug": "slug", "url": "slug", "permalink": "slug", "h1": "h1"}
LABEL_RE = "(%s)" % "|".join(sorted(LABELS, key=len, reverse=True))
KEYVAL_RE = r"\**[A-Za-z][\w /&()-]{0,30}\**\s*[:\uff1a]\**(\s|$)"  # "Meta title: ...", "Client: ..."
BLOCK = set("p div li ul ol h1 h2 h3 h4 h5 h6 td th tr table dt dd dl section article header footer nav main aside "
            "blockquote figure figcaption form fieldset button summary details pre address hr label option".split())
SKIP = {"script", "style", "noscript", "template", "svg", "title"}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class Err(Exception):
    pass


def ws(s):
    return re.sub(r"\s+", " ", s or "").strip()


def norm(s):
    return ws(unicodedata.normalize("NFC", s or "").translate(_TRANS))


def contains(hay, needle):
    """needle in hay, not cut out of a longer word."""
    i = hay.find(needle) if needle else -1
    while i >= 0:
        before, j = hay[i - 1] if i else " ", i + len(needle)
        after = hay[j] if j < len(hay) else " "
        if not (needle[0].isalnum() and before.isalnum()) and not (needle[-1].isalnum() and after.isalnum()):
            return True
        i = hay.find(needle, i + 1)
    return False


def closest(text, candidates):
    found = difflib.get_close_matches(text, candidates, 1, 0.0) if candidates else []
    return found[0] if found else ""


def hint(a, b):
    """The first differing words of a (source) and b (page); page-only text at either end is ignored."""
    aw, bw = a.split(), b.split()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, aw, bw, autojunk=False).get_opcodes():
        if op != "equal" and not (op == "insert" and i1 in (0, len(aw))):
            return 'source "%s" vs page "%s"' % (" ".join(aw[i1:i2][:8]), " ".join(bw[j1:j2][:8]))
    return ""


class Html(HTMLParser):
    """Visible text blocks (tag, class, text), headings (level, text), title, meta description, canonical, links."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = self.meta = self.canonical = self.base = self.tbuf = self.hbuf = None
        self.blocks, self.headings, self.links, self.buf, self.stack, self.skip = [], [], [], [], [("body", "")], 0

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "meta" and a.get("name", "").lower() == "description" and self.meta is None:
            self.meta = a.get("content", "")
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical = a.get("href")
        elif tag == "base" and a.get("href"):
            self.base = a["href"]
        elif tag == "a" and a.get("href") and not self.skip:
            self.links.append(a["href"])
        elif tag == "title" and self.title is None and not self.skip:
            self.tbuf = []
        if tag in SKIP:
            self.skip += 1
        elif tag == "br":
            self.buf.append(" ")
        elif tag in BLOCK:
            self.flush()
            if tag in ("p", "li") and self.stack[-1][0] == tag:  # an unclosed <p> or <li>
                self.stack.pop()
            if tag != "hr":
                self.stack.append((tag, a.get("class", "")))
            if re.fullmatch(r"h[1-6]", tag):
                self.hbuf = (int(tag[1]), [])

    def handle_endtag(self, tag):
        if tag in SKIP:
            if tag == "title" and self.tbuf is not None:
                self.title, self.tbuf = ws("".join(self.tbuf)), None
            self.skip = max(0, self.skip - 1)
            return
        if self.hbuf and tag == "h%d" % self.hbuf[0]:
            self.headings.append((self.hbuf[0], ws("".join(self.hbuf[1]))))
            self.hbuf = None
        if tag in BLOCK:
            self.flush()
            for i in range(len(self.stack) - 1, 0, -1):
                if self.stack[i][0] == tag:
                    del self.stack[i:]
                    break

    def handle_data(self, data):
        if self.tbuf is not None:
            self.tbuf.append(data)
        if not self.skip:
            self.buf.append(data)
            if self.hbuf:
                self.hbuf[1].append(data)

    def flush(self):
        text, self.buf = ws("".join(self.buf)), []
        if text:
            self.blocks.append(self.stack[-1] + (text,))


def parse_html(text):
    p = Html()
    p.feed(text)
    p.close()
    p.flush()
    return p


def html_blocks(text):
    out = []
    for tag, cls, t in parse_html(text).blocks:
        if re.fullmatch(r"h[1-6]", tag) or "title" in cls.split():  # Google Docs: Title style = <p class="title">
            out.append(("heading", int(tag[1]) if tag[0] == "h" else 1, t))
        else:
            out.append(("list item" if tag == "li" else "cell" if tag in ("td", "th") else "paragraph", 0, t))
    return out


def md_inline(s):
    s = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|>])", lambda m: "\x00%d\x00" % ord(m.group(1)), s)  # keep escapes
    for pattern, repl in ((r"!\[[^\]]*\]\([^)]*\)", ""), (r"\[([^\]]*)\]\([^)]*\)", r"\1"),
                          (r"<(https?://[^>]+)>", r"\1"), (r"(?i)<br\s*/?>", " "), (r"</?[A-Za-z][^>]*>", ""),
                          (r"(\*\*|__|~~)(.+?)\1", r"\2"),
                          (r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1"),
                          (r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)", r"\1")):
        s = re.sub(pattern, repl, s)
    return ws(re.sub(r"\x00(\d+)\x00", lambda m: chr(int(m.group(1))), s.replace("`", "")))


def md_blocks(text, inline=True):
    out, para, clean = [], [], md_inline if inline else ws

    def flush():
        if para:
            out.append(("paragraph", 0, clean(" ".join(para))))
            para.clear()
    for line in text.splitlines():
        s = line.strip()
        head = re.fullmatch(r"(#{1,6})\s+(.*?)\s*#*", s)
        item = re.fullmatch(r"(?:[-*+\u2022]|\d+[.)])\s+(.*)", s)
        if not s or head or item or s.startswith("|") or re.match(KEYVAL_RE, s) or \
                re.fullmatch(r"-{3,}|\*{3,}|_{3,}|`{3}.*|~{3}.*|!\[[^\]]*\]\([^)]*\)", s):
            flush()
        if not s or re.fullmatch(r"-{3,}|\*{3,}|_{3,}|`{3}.*|~{3}.*|!\[[^\]]*\]\([^)]*\)", s):
            continue
        if head:
            out.append(("heading", len(head.group(1)), clean(head.group(2))))
        elif item:
            out.append(("list item", 0, clean(item.group(1))))
        elif s.startswith("|"):
            out += [("cell", 0, clean(c)) for c in s.strip("|").split("|") if c.strip() and
                    not re.fullmatch(r"[:\-\s]+", c)]
        elif re.match(KEYVAL_RE, s):
            out.append(("paragraph", 0, clean(s)))
        elif line[:1] in (" ", "\t") and not para and out and out[-1][0] == "list item":
            out[-1] = ("list item", 0, out[-1][2] + " " + clean(s))
        else:
            para.append(re.sub(r"^>\s?", "", s))
    flush()
    return out


def docx_blocks(path):
    with zipfile.ZipFile(path) as z:
        body = ET.fromstring(z.read("word/document.xml")).find(W + "body")
    out = []

    def text(el):
        return ws("".join(n.text or "" if n.tag == W + "t" else " " for n in el.iter()
                          if n.tag in (W + "t", W + "tab", W + "br", W + "cr")))

    def para(p):
        t, ppr = text(p), p.find(W + "pPr")
        ppr = ppr if ppr is not None else ET.Element("pPr")
        style, outline = ppr.find(W + "pStyle"), ppr.find(W + "outlineLvl")
        style = style.get(W + "val", "") if style is not None else ""
        m = re.fullmatch(r"(?i)heading\s*(\d)", style)
        level = int(m.group(1)) if m else 1 if style.lower() == "title" else \
            int(outline.get(W + "val", "9")) + 1 if outline is not None else 0
        if t:
            listed = ppr.find(W + "numPr") is not None or style.lower().startswith("list")
            out.append(("heading", level, t) if 1 <= level <= 6 else ("list item" if listed else "paragraph", 0, t))

    def walk(el):
        for c in el:
            if c.tag == W + "p":
                para(c)
            elif c.tag == W + "tbl":
                out.extend(("cell", 0, t) for t in (ws(" ".join(text(p) for p in tc.iter(W + "p")))
                                                    for tc in c.iter(W + "tc")) if t)
            else:
                walk(c)
    walk(body)
    return out


def last_segment(url):
    segs = [s for s in urllib.parse.urlparse(url or "").path.split("/") if s]
    return urllib.parse.unquote(segs[-1]) if segs else ""


def split_source(blocks):
    """Labels (title/meta/slug/h1), doc-info lines before the first heading, and the content items."""
    src = {"title": None, "meta": None, "slug": None, "h1": None, "doc_info": [], "items": []}
    has_heading, seen_heading, faq, skip_next = any(b[0] == "heading" for b in blocks), False, None, False
    for i, (kind, level, t) in enumerate(blocks):
        if skip_next:
            skip_next = False
            continue
        top = i < 12 or not seen_heading
        inline = re.fullmatch(r"(?i)%s\s*[:\uff1a]\s*(.+)" % LABEL_RE, t) if top else None
        alone = re.fullmatch(r"(?i)%s\s*[:\uff1a]?" % LABEL_RE, t) if top and kind != "heading" else None
        if inline or (alone and i + 1 < len(blocks)):  # "Label: value", or "Label" then the value (a table row)
            key, val = LABELS[(inline or alone).group(1).lower()], inline.group(2) if inline else blocks[i + 1][2]
            skip_next = not inline
            if src[key] is None:
                src[key] = last_segment(val) if key == "slug" and "/" in val else val.strip()
            continue
        if has_heading and not seen_heading and kind != "heading" and re.match(r"[A-Z][\w /&()-]{0,30}:\s*\S", t):
            src["doc_info"].append(t)  # "Client: ...", "Keywords: ..." above the content: shown, not checked
            continue
        if kind == "heading":
            seen_heading = True
            if faq is not None and level <= faq:
                faq = None
            if faq is None:
                src["items"].append(("heading", level, t))
                faq = level if re.search(r"(?i)\bFAQs?\b|frequently asked", t) else None
                continue
        if faq is not None:  # in a FAQ section: questions (headings or "?") and answers, as visible text
            src["items"].append(("faq question" if kind == "heading" or t.endswith("?") else "faq answer", level, t))
        else:
            src["items"].append((kind, level, t))
    if src["h1"] is None:
        src["h1"] = next((t for k, _, t in blocks if k == "heading"), None)
    elif not any(k == "heading" and norm(t) == norm(src["h1"]) for k, _, t in src["items"]):
        src["items"].insert(0, ("heading", 1, src["h1"]))
    return src


def read_source(path):
    ext = os.path.splitext(path)[1].lower()
    if not os.path.isfile(path):
        raise Err("source not found: %s" % path)
    if ext not in (".md", ".markdown", ".docx", ".html", ".htm", ".txt"):
        raise Err("unsupported source type %s (use .md, .docx, .html/.htm or .txt)" % ext)
    try:
        if ext == ".docx":
            blocks = docx_blocks(path)
        else:
            with open(path, encoding="utf-8-sig") as f:
                text = f.read()
            blocks = html_blocks(text) if ext in (".html", ".htm") else md_blocks(text, ext != ".txt")
    except (OSError, zipfile.BadZipFile, KeyError, ET.ParseError, UnicodeDecodeError) as e:
        raise Err("cannot read source %s: %s" % (path, e))
    src = split_source(blocks)
    if not src["items"]:
        raise Err("no content found in source %s" % path)
    return src


def local_context(page):
    """A local site (.test, .localhost, localhost, 127.0.0.1) often has a self-signed HTTPS certificate: accept it
    there only; every other host keeps full certificate checks."""
    host = (urllib.parse.urlsplit(page).hostname or "").lower()
    if host in ("localhost", "127.0.0.1", "::1") or host.endswith((".test", ".localhost")):
        return ssl._create_unverified_context()
    return None


def read_page(page):
    url = headers = None
    if re.match(r"(?i)https?://", page):
        try:
            with urllib.request.urlopen(urllib.request.Request(page, headers=UA), timeout=20,
                                        context=local_context(page)) as r:
                html = r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")
                url, headers = r.geturl(), {k.lower(): v for k, v in r.headers.items()}
        except urllib.error.HTTPError as e:
            raise Err("page returned HTTP %s: %s" % (e.code, page))
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise Err("cannot fetch page %s: %s" % (page, getattr(e, "reason", e)))
    elif os.path.isfile(page):
        with open(page, encoding="utf-8-sig", errors="replace") as f:
            html = f.read()
    else:
        raise Err("page not found: %s" % page)
    p = parse_html(html)
    if not p.blocks:
        raise Err("page has no visible text: %s" % page)
    slug = last_segment(url or p.canonical) if url or p.canonical else os.path.splitext(os.path.basename(page))[0]
    return {"html": p, "url": url, "headers": headers, "slug": slug}


def link_status(url):
    code = None
    for method in ("HEAD", "GET"):  # GET when HEAD is not a 200 (some servers refuse HEAD)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method=method, headers=UA), timeout=10) as r:
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        except (urllib.error.URLError, OSError, ValueError) as e:
            code = "error: %s" % getattr(e, "reason", e)
        if code == 200:
            break
    return code


def check_links(p, base):
    host, urls = urllib.parse.urlparse(base).netloc, []
    for href in p.links:
        u = urllib.parse.urldefrag(urllib.parse.urljoin(base, href.strip()))[0]
        parts = urllib.parse.urlparse(u)
        if parts.scheme in ("http", "https") and parts.netloc == host and u not in urls:
            urls.append(u)
    with ThreadPoolExecutor(8) as pool:
        codes = list(pool.map(link_status, urls[:MAX_LINKS]))
    bad = [{"kind": "link", "text": u, "status": FAIL, "hint": "status %s" % c}
           for u, c in zip(urls, codes) if c != 200]
    more = " (first %d of %d links)" % (MAX_LINKS, len(urls)) if len(urls) > MAX_LINKS else ""
    return bad, "%d of %d return 200%s" % (len(codes) - len(bad), len(codes), more)


def check(source, page, expect_slug=None, title=None, meta=None, links=False):
    src, pg = read_source(source), read_page(page)
    p, rows, items = pg["html"], [], []
    raw = [t for _, _, t in p.blocks]
    blocks = [norm(t) for t in raw]
    text, raw_text, heads = " ".join(blocks), " ".join(raw), [(lvl, norm(t)) for lvl, t in p.headings]

    def row(name, status, detail="", items=None, expected=None, found=None):
        rows.append({"check": name, "status": status, "detail": detail, "expected": expected, "found": found,
                     "items": items or []})

    def single(name, expected, found, missing):
        if expected is None:
            return row(name, NIS)
        if found is None:
            return row(name, FAIL, 'expected "%s"; %s' % (expected, missing), expected=expected)
        ok = norm(expected) == norm(found)
        row(name, PASS if ok else FAIL, "" if ok else 'expected "%s", page "%s" (%s)' % (
            expected, found, hint(norm(expected), norm(found))), expected=expected, found=found)

    def expected(flag, value, label):
        # A flag fills a value the source lacks; it never replaces the source's own line (no way to pass a wrong page).
        if flag is not None and value is not None and norm(flag) != norm(value):
            raise Err('the flag "%s" differs from the source\'s own %s line "%s": fix the source or drop the flag'
                      % (flag, label, value))
        return flag if flag is not None else value

    single("title", expected(title, src["title"], "title"), p.title, "page has no <title>")
    single("meta description", expected(meta, src["meta"], "meta"), p.meta, "page has no meta description")
    h1s = [t for lvl, t in p.headings if lvl == 1]
    single("h1", src["h1"], h1s[0] if h1s else None, "page has no <h1>")
    if len(h1s) > 1:
        rows[-1]["detail"] = ("%s; " % rows[-1]["detail"] if rows[-1]["detail"] else "") + "%d h1 tags" % len(h1s)
    for kind, level, t in src["items"]:
        n, it = norm(t), {"kind": kind, "text": t, "status": PASS}
        if kind == "heading":
            lv = next((lv for lv, h in heads if h == n), None)
            it["level"] = "source h%d, page %s" % (level, "h%d" % lv if lv else "none")
            if lv is None:
                it.update(status=FAIL, closest=closest(n, [h for _, h in heads]))
                it["hint"] = "on the page as plain text, not a heading" if contains(text, n) else hint(n, it["closest"])
        elif contains(text, n) if kind in ("paragraph", "faq answer") else any(contains(b, n) for b in blocks):
            it["normalised"] = not contains(raw_text, ws(unicodedata.normalize("NFC", t)))
        else:  # short items (list items, cells, FAQ questions) must sit inside one page block
            it.update(status=FAIL, closest=closest(n, blocks))
            it["hint"] = hint(n, it["closest"])
        items.append(it)
    for name, kinds in (("headings", ("heading",)), ("paragraphs", ("paragraph",)), ("list items", ("list item",)),
                        ("table cells", ("cell",)), ("faq", ("faq question", "faq answer"))):
        group = [i for i in items if i["kind"] in kinds]
        bad = sum(i["status"] == FAIL for i in group)
        row(name, FAIL if bad else PASS if group else NIS,
            "%d of %d found" % (len(group) - bad, len(group)) if group else "", group)
    if expect_slug is not None and "/" in expect_slug:  # read like the source's "Slug: /x/" line
        expect_slug = last_segment(expect_slug)
    single("slug", expected(expect_slug, src["slug"], "Slug:"), pg["slug"], "no slug")
    cache = ("cache-control", "x-litespeed-cache", "cf-cache-status")
    row("cache headers", INFO, "local file: no headers" if pg["headers"] is None else
        "; ".join("%s=%s" % (h, pg["headers"].get(h, "(none)")) for h in cache))
    if links:
        base = pg["url"] or p.base or p.canonical
        if not base:
            row("internal links", FAIL, "no host to check links against: give the page as a URL")
        else:
            bad, detail = check_links(p, base)
            row("internal links", FAIL if bad else PASS, detail, bad)
    if src["doc_info"]:
        row("doc info", INFO, "%d line(s) before the first heading not checked: %s" % (
            len(src["doc_info"]), " | ".join(src["doc_info"])))
    fails = any(r["status"] == FAIL for r in rows)
    return {"source": source, "page": page, "final_url": pg["url"], "normalisation": NORMALISATION,
            "normalised_matches": sum(bool(i.get("normalised")) for i in items),
            "checks": rows, "result": FAIL if fails else PASS, "exit": 1 if fails else 0}


def short(s, width):
    s = ws(s)
    return s if len(s) <= width else s[:width - 3] + "..."


def report(res):
    lines, fails = ["doc_check  source: %s  page: %s" % (res["source"], res["final_url"] or res["page"])], []
    for r in res["checks"]:
        lines.append("%-17s %-14s %s" % (r["check"], r["status"], short(r["detail"], 100)))
        fails += [(r["check"], i) for i in r["items"] if i["status"] == FAIL]
    for name, i in fails[:MAX_FAIL_LINES]:
        lines.append('  FAIL %s: expected "%s"' % (name, short(i["text"], 90)) +
                     ('; closest "%s"' % short(i["closest"], 90) if i.get("closest") else "") +
                     ("; %s" % i["hint"] if i.get("hint") else ""))
    if len(fails) > MAX_FAIL_LINES:
        lines.append("  ... %d more failing items (see --json)" % (len(fails) - MAX_FAIL_LINES))
    lines.append("normalisation: whitespace/NBSP, curly quotes, dashes only (%d item(s) matched only after it)"
                 % res["normalised_matches"])
    return "\n".join(lines + ["Result: %s" % res["result"]])


SELF_SOURCE = """Meta title: Selftest Page | Example
Meta description: A short page used to prove the checker fails on planted faults.
Slug: selftest-page
# Selftest Page
The quick brown fox jumps over the lazy dog, and it's a "test".
## Services
- Leak repairs
- Blocked drains
## FAQ
### Is this a test?
Yes - it is only a test.
"""
SELF_PAGE = """<!DOCTYPE html><html><head><title>Selftest Page | Example</title>
<meta name="description" content="A short page used to prove the checker fails on planted faults.">
<link rel="canonical" href="https://example.test/selftest-page/"></head><body><nav><a href="/">Home</a></nav>
<h1>Selftest Page</h1><p>The quick brown fox jumps over the lazy&nbsp;dog, and it&rsquo;s a &ldquo;test&rdquo;.</p>
<h2>Services</h2><ul><li>Leak repairs</li><li>Blocked drains</li></ul>
<h2>FAQ</h2><button>Is this a test?</button><div><p>Yes &ndash; it is only a test.</p></div></body></html>"""
FAULTS = [("a changed word in a paragraph", "brown fox", "brown cat", "paragraphs"),
          ("a missing heading", "<h2>Services</h2>", "", "headings"),
          ("a heading demoted to plain text", "<h2>Services</h2>", "<p>Services</p>", "headings"),
          ("a wrong title", "<title>Selftest Page", "<title>Self-test Page", "title"),
          ("a wrong meta description", "prove the checker", "show the checker", "meta description"),
          ("a wrong slug", "/selftest-page/", "/self-test-page/", "slug"),
          ("a missing list item", "<li>Blocked drains</li>", "", "list items"),
          ("a wrong H1", "<h1>Selftest Page</h1>", "<h1>Selftest page</h1>", "h1"),
          ("a case change only", "The quick", "the quick", "paragraphs"),
          ("a changed FAQ answer", "only a test", "just a test", "faq")]


def selftest():
    with tempfile.TemporaryDirectory() as tmp:
        src, page = os.path.join(tmp, "source.md"), os.path.join(tmp, "page.html")
        for path, text in ((src, SELF_SOURCE), (page, SELF_PAGE)):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        clean = check(src, page)
        if clean["exit"] != 0:
            print(report(clean) + "\nselftest: the matching page did not pass")
            return 1
        caught = 0
        for name, old, new, group in FAULTS:
            with open(page, "w", encoding="utf-8") as f:
                f.write(SELF_PAGE.replace(old, new, 1))
            res = check(src, page)
            ok = old in SELF_PAGE and res["exit"] == 1 and any(
                r["check"] == group and r["status"] == FAIL for r in res["checks"])
            caught += ok
            print("  %s: %s (%s)" % ("caught" if ok else "MISSED", name, group))
    print("selftest: %d of %d faults caught" % (caught, len(FAULTS)))
    return 0 if caught == len(FAULTS) else 1


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser(prog="doc_check.py", description="Check a built page against its source document, "
                                 "verbatim. Exit 0 = no FAIL, 1 = a FAIL, 2 = usage or read error.")
    ap.add_argument("source", nargs="?", help=".md, .docx, .html/.htm (Google Doc export) or .txt")
    ap.add_argument("page", nargs="?", help="http(s) URL or local .html file")
    ap.add_argument("--json", metavar="FILE", help="write the full result here")
    ap.add_argument("--expect-slug", help='expected slug when the source has no "Slug:" line (never replaces it)')
    ap.add_argument("--title", help='expected title when the source has no "Meta title:" line (never replaces it)')
    ap.add_argument("--meta", help='expected meta when the source has none (never replaces it)')
    ap.add_argument("--links", action="store_true", help="check the page's same-host links return 200")
    ap.add_argument("--selftest", action="store_true", help="prove planted faults fail, then exit")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if not (args.source and args.page):
        ap.error("give a source and a page (or --selftest)")
    try:
        res = check(args.source, args.page, args.expect_slug, args.title, args.meta, args.links)
    except Err as e:
        res = {"source": args.source, "page": args.page, "result": "ERROR", "error": str(e), "exit": 2}
        print("ERROR: %s" % e, file=sys.stderr)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
    if res["exit"] != 2:
        print(report(res))
    return res["exit"]


if __name__ == "__main__":
    sys.exit(main())

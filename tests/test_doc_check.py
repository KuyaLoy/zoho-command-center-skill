"""Item 22: doc_check.py, the shared doc-to-page checker (a source document against a built page)."""
import contextlib
import functools
import io
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import zipfile
from xml.sax.saxutils import escape

from zcc_testlib import REPO, load, load_module, run_main, save

SCRIPT = os.path.join(REPO, "skills", "zoho-command-center", "scripts", "doc_check.py")
dc = load_module("doc_check", "skills/zoho-command-center/scripts/doc_check.py")
DATA = os.path.join(REPO, "tests", "data", "doc_check")
SOURCE_MD, SOURCE_HTML, PAGE = (os.path.join(DATA, n) for n in ("source.md", "source.html", "page.html"))
WNS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def make_docx(path, md_text):
    """A minimal .docx from the md fixture: meta labels in a two-column table, Heading styles, numbered lists, and
    one paragraph split over two runs (Word does that), so the docx reader is tested on its own XML."""
    rows, body = [], []
    for line in md_text.splitlines():
        line = line.strip()
        m = re.match(r"\**(Meta title|Meta description|Slug):?\**:?\s*(.*)", line)
        if m:
            rows.append((m.group(1), m.group(2)))
            continue
        if not line or ":" in line.split(" ")[0]:
            continue
        line = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line.replace("**", ""))
        head = re.match(r"(#+)\s+(.*)", line)
        if head:
            ppr, text = '<w:pPr><w:pStyle w:val="Heading%d"/></w:pPr>' % len(head.group(1)), head.group(2)
        elif line.startswith("- "):
            ppr, text = '<w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr>', line[2:]
        elif body and body[-1][0] == "" and not body[-1][1].endswith((".", "?")):
            body[-1] = ("", body[-1][1] + " " + line)  # a wrapped md paragraph line
            continue
        else:
            ppr, text = "", line
        body.append((ppr, text))
    cell = '<w:tc><w:p><w:r><w:t>%s</w:t></w:r></w:p></w:tc>'
    table = "<w:tbl>%s</w:tbl>" % "".join("<w:tr>%s%s</w:tr>" % (cell % escape(k), cell % escape(v)) for k, v in rows)
    paras = []
    for ppr, text in body:
        half = len(text) // 2
        cut = text.rfind(" ", 0, half) + 1 or half
        runs = "".join('<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % escape(t) for t in (text[:cut], text[cut:]))
        paras.append("<w:p>%s%s</w:p>" % (ppr, runs))
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="%s"><w:body>%s%s'
           '</w:body></w:document>' % (WNS, table, "".join(paras)))
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/'
                   'package/2006/content-types"/>')
        z.writestr("word/document.xml", doc)


# (fault, text in page.html, replacement, the check that must fail)
FAULTS = [("a changed word in a paragraph", "every job, from", "every task, from", "paragraphs"),
          ("a missing heading", "<h3>Upfront pricing</h3>", "", "headings"),
          ("a heading demoted to plain text", "<h2>What we do</h2>", "<p>What we do</p>", "headings"),
          ("a wrong title", "<title>Gas Fitting", "<title>Gas Fitters", "title"),
          ("a wrong meta description", "for a free quote", "for a quote", "meta description"),
          ("a wrong slug", "example.test/gas-fitting/", "example.test/gas-fitter/", "slug"),
          ("a missing list item", "<li><span class=\"icon\"></span>Hot water system servicing</li>", "",
           "list items"),
          ("a case change only", "Gas leak detection", "Gas Leak detection", "list items"),
          ("a wrong H1", "<h1>Gas Fitting Services in Brisbane</h1>", "<h1>Gas Fitting in Brisbane</h1>", "h1"),
          ("a changed FAQ answer", "the nearest fitter", "a fitter", "faq")]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class DocCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, *argv):
        out = os.path.join(self.t, "result.json")
        with contextlib.redirect_stderr(io.StringIO()):
            code, text = run_main(dc, list(argv) + ["--json", out])
        return code, text, json.loads(load(out))

    def rows(self, res):
        return {r["check"]: r for r in res["checks"]}

    def test_matching_page_passes_for_md_html_export_and_docx(self):
        docx = os.path.join(self.t, "source.docx")
        make_docx(docx, load(SOURCE_MD))
        for source in (SOURCE_MD, SOURCE_HTML, docx):
            with self.subTest(source=os.path.basename(source)):
                code, out, res = self.run_check(source, PAGE)
                self.assertEqual(code, 0, out)
                self.assertIn("Result: PASS", out)
                rows = self.rows(res)
                for name in ("title", "meta description", "h1", "headings", "paragraphs", "list items", "faq",
                             "slug"):
                    self.assertEqual(rows[name]["status"], "PASS", name)
                self.assertEqual(rows["headings"]["detail"], "5 of 5 found")
                self.assertEqual(rows["faq"]["detail"], "4 of 4 found")
                self.assertLessEqual(len(out.splitlines()), 40)

    def test_normalisation_is_reported_and_never_touches_case_or_words(self):
        code, out, res = self.run_check(SOURCE_MD, PAGE)
        self.assertEqual(code, 0)
        self.assertTrue(any("quotes" in n for n in res["normalisation"]))
        self.assertEqual(res["normalised_matches"], 2)  # We're vs We&rsquo;re, " - " vs &mdash;
        self.assertIn("2 item(s) matched only after it", out)
        self.assertEqual(dc.norm("It’s “ok” – a b"), 'It\'s "ok" - a b')
        self.assertEqual(dc.norm("Gas Leak"), "Gas Leak")

    def test_doc_info_lines_before_the_first_heading_are_shown_not_checked(self):
        res = self.run_check(SOURCE_MD, PAGE)[2]
        self.assertIn("Client: Example Plumbing", self.rows(res)["doc info"]["detail"])

    def test_each_planted_fault_fails_with_expected_and_closest_text(self):
        page = load(PAGE)
        bad = os.path.join(self.t, "page.html")
        for name, old, new, check in FAULTS:
            with self.subTest(fault=name):
                self.assertIn(old, page)
                save(bad, page.replace(old, new, 1))
                code, out, res = self.run_check(SOURCE_MD, bad)
                self.assertEqual(code, 1, out)
                self.assertEqual(self.rows(res)[check]["status"], "FAIL", out)
                self.assertIn("Result: FAIL", out)
        save(bad, page.replace("every job, from", "every task, from"))
        out = self.run_check(SOURCE_MD, bad)[1]
        self.assertIn('FAIL paragraphs: expected "Our licensed gas fitters handle every job', out)
        self.assertIn('closest "Our licensed gas fitters handle every task', out)
        self.assertIn('source "job," vs page "task,"', out)
        save(bad, page.replace("<h2>What we do</h2>", "<p>What we do</p>"))
        self.assertIn("on the page as plain text, not a heading", self.run_check(SOURCE_MD, bad)[1])

    def test_options_override_the_source_and_missing_labels_are_not_in_source(self):
        bare = os.path.join(self.t, "bare.md")
        save(bare, "# Gas Fitting Services in Brisbane\n\nWe're fast, tidy and fully insured.\n")
        code, out, res = self.run_check(bare, PAGE)
        self.assertEqual(code, 0, out)
        rows = self.rows(res)
        for name in ("title", "meta description", "slug"):
            self.assertEqual(rows[name]["status"], "NOT IN SOURCE")
        code, out, res = self.run_check(bare, PAGE, "--title", "Gas Fitting | Example", "--expect-slug", "gas")
        self.assertEqual(code, 1)
        self.assertEqual(self.rows(res)["title"]["status"], "FAIL")
        self.assertEqual(self.rows(res)["slug"]["status"], "FAIL")

    def test_a_flag_never_replaces_the_source_line(self):  # QA pass 1 finding 2
        for flag, value in (("--title", "Wrong title"), ("--meta", "Wrong meta"), ("--expect-slug", "wrong")):
            code, out, res = self.run_check(SOURCE_MD, PAGE, flag, value)
            self.assertEqual(code, 2, flag)
            self.assertIn("differs from the source", res["error"])
        code, out, res = self.run_check(SOURCE_MD, PAGE, "--title", "Gas Fitting Services in Brisbane | Example Plumbing")
        self.assertEqual(code, 0, out)
        for slug in ("/gas-fitting/", "gas-fitting"):  # QA pass 2: the source's own form is accepted
            code, out, res = self.run_check(SOURCE_MD, PAGE, "--expect-slug", slug)
            self.assertEqual(code, 0, slug)

    def test_unreadable_source_or_missing_page_is_an_error_never_a_pass(self):
        broken = os.path.join(self.t, "broken.docx")
        save(broken, "not a zip file")
        empty = os.path.join(self.t, "empty.md")
        save(empty, "\n\n")
        for argv in ([os.path.join(self.t, "nope.md"), PAGE], [broken, PAGE], [empty, PAGE],
                     [SOURCE_MD, os.path.join(self.t, "nope.html")], [os.path.join(self.t, "x.pdf"), PAGE]):
            with self.subTest(argv=argv):
                code, out, res = self.run_check(*argv)
                self.assertEqual(code, 2)
                self.assertEqual(res["result"], "ERROR")
                self.assertNotIn("PASS", out)

    def test_no_option_skips_or_forces_a_pass(self):
        for flag in ("--no-network", "--force", "--skip", "--allow"):
            with self.subTest(flag=flag), self.assertRaises(SystemExit) as e, \
                    contextlib.redirect_stderr(io.StringIO()):
                run_main(dc, [SOURCE_MD, PAGE, flag])
            self.assertEqual(e.exception.code, 2)

    def test_links_without_a_reachable_host_fail(self):
        page = os.path.join(self.t, "page.html")
        save(page, load(PAGE).replace('<link rel="canonical" href="https://example.test/gas-fitting/">', ""))
        code, out, res = self.run_check(SOURCE_MD, page, "--links")
        self.assertEqual(code, 1)
        self.assertIn("no host to check links against", self.rows(res)["internal links"]["detail"])

    def test_selftest_catches_every_planted_fault(self):
        out = subprocess.run([sys.executable, SCRIPT, "--selftest"], capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        m = re.search(r"selftest: (\d+) of (\d+) faults caught", out.stdout)
        self.assertTrue(m and m.group(1) == m.group(2) and int(m.group(1)) >= 7, out.stdout)
        self.assertNotIn("MISSED", out.stdout)

    def test_help_is_short(self):
        out = subprocess.run([sys.executable, SCRIPT, "--help"], capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 0)
        self.assertLessEqual(len(out.stdout.splitlines()), 30)
        self.assertIn("--selftest", out.stdout)


class DocCheckUrlTest(unittest.TestCase):
    """The page as a URL from a local http.server (offline): slug from the URL, cache headers, --links."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        save(os.path.join(self.root, "gas-fitting", "index.html"), load(PAGE))
        for name in ("about", "contact"):
            save(os.path.join(self.root, name, "index.html"), "<html><body><p>%s</p></body></html>" % name)
        save(os.path.join(self.root, "index.html"), "<html><body><p>home</p></body></html>")
        handler = functools.partial(Quiet, directory=self.root)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = "http://127.0.0.1:%d" % self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def check(self, *argv):
        out = os.path.join(self.root, "result.json")
        with contextlib.redirect_stderr(io.StringIO()):
            code, text = run_main(dc, list(argv) + ["--json", out])
        return code, text, {r["check"]: r for r in json.loads(load(out)).get("checks", [])}

    def test_url_mode_with_links(self):
        code, out, rows = self.check(SOURCE_MD, self.base + "/gas-fitting/", "--links")
        self.assertEqual(code, 0, out)
        self.assertEqual(rows["slug"]["status"], "PASS")
        self.assertEqual(rows["internal links"]["detail"], "4 of 4 return 200")  # /, /about/, /contact/, #main (itself)
        self.assertEqual(rows["cache headers"]["status"], "INFO")
        self.assertIn("cache-control=", rows["cache headers"]["detail"])

    def test_a_404_link_fails(self):
        shutil.rmtree(os.path.join(self.root, "contact"))
        code, out, rows = self.check(SOURCE_MD, self.base + "/gas-fitting/", "--links")
        self.assertEqual(code, 1, out)
        self.assertEqual(rows["internal links"]["status"], "FAIL")
        self.assertIn("/contact/", out)
        self.assertIn("status 404", out)

    def test_slug_from_the_url_and_a_missing_page_is_an_error(self):
        os.rename(os.path.join(self.root, "gas-fitting"), os.path.join(self.root, "gas-fitter"))
        code, out, rows = self.check(SOURCE_MD, self.base + "/gas-fitter/")
        self.assertEqual(code, 1)
        self.assertEqual(rows["slug"]["status"], "FAIL")
        code, out, rows = self.check(SOURCE_MD, self.base + "/gas-fitting/")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()

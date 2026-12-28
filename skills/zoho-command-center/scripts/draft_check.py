"""Reads a Zoho comment or client email draft before the lead sees it and warns about what a done comment never holds
(close-out.md > Done means done): a question or "please confirm", a to-do on the SEO team's own routine (Search
Console, indexing, sitemaps, rankings), and a remark on the length of supplied content.

    python draft_check.py <draft file>      ("-" reads the draft from stdin)
    python draft_check.py --selftest

One WARN line per hit (a false alarm on a true done line: keep the line), then "draft_check: <n> warning(s)". It never blocks: exit 0 with warnings too (a real blocker
may be asked, close-out.md > A clarification); exit 2 only when the draft cannot be read.
"""
import re
import sys

URL = re.compile(r"https?://\S+")
QUOTED = re.compile(r"\"[^\"\n]*\"|\u201c[^\u201d\n]*\u201d")
# "Indexing is on the SEO side" is the one plain line the rule allows; the rest of its sentence is still read.
SEO_SIDE = re.compile(r"[^.;,]*\bon the SEO(?: team's)? side\b", re.I)
NEW_ITEM = re.compile(r"\s*(?:[-*+>#|]|\d+[.)]|@|https?://|CC:)", re.I)
SENTENCE = re.compile(r"(?<=[.!?;])\s+")
WORDS = r"(?:\s+[\w'-]+){0,3}?\s+"  # up to three words between a verb and its object
KINDS = (
    ("asks", re.compile(
        r"\b(?:please|kindly|pls)\b(?!\s+(?:find|see|note)\b)"
        r"|\b(?:can|could|would) (?:you|someone|anyone|the (?:\w+ )?(?:team|client))\b"
        r"|\b(?:let (?:us|me) know|tell (?:us|me) (?:if|whether|which|what))\b"
        r"|\b(?:team|client|you|@\w+(?: \w+)?) to (?:confirm|verify|check|review|approve|advise|provide|send)\b"
        r"|\b(?:need|needs|await|awaiting|waiting (?:for|on))\b[^.?!]*?"
        r"\b(?:confirmation|approval|answer|reply|access|confirm|approve)\b", re.I)),
    # A question; an FAQ, heading or title named in the sentence is page content, not a question to the reader.
    ("asks", re.compile(r"^(?!.*\b(?:FAQs?|headings?|H[1-6]|titled?)\b).*\?(?=\s|$|[)*_])", re.I)),
    ("SEO's own routine", re.compile(
        r"\b(?:search console|GSC)\b(?!\s+(?:verification|tag|meta))"
        r"|\brequest(?:s|ed|ing)?" + WORDS + r"(?:re-?)?(?:index|crawl)\w*"
        r"|\b(?:re-?)?submit(?:s|ted|ting)?" + WORDS + r"(?:sitemaps?|index\w*)\b"
        r"|\b(?:sitemaps?|indexing|(?:re)?crawl)" + WORDS + r"(?:requested|(?:re-?)?submitted)\b"
        r"|\b(?:indexing|sitemaps?) (?:requested|(?:re-?)?submitted)\b|\bask google\b"
        r"|\b(?:check|monitor|watch|track)(?:s|ed|ing)?" + WORDS + r"(?:indexing|indexation|rankings?)\b", re.I)),
    ("length remark", re.compile(
        r"\b(?:titles?|descriptions?|headings?|h1|excerpts?|copy|content|text)\b[^.?!]*?(?:"
        r"\b\d+(?:\s*(?:to|-|\u2013|/)\s*\d+)?[ -]*(?:characters?|chars?)\b"
        r"|\b(?:too|a bit|a little|quite|rather|very) (?:long|short)\b|\b(?:longer|shorter) than\b"
        r"|\bover the (?:recommended )?(?:length|limit)\b|\b(?:is|are|gets?|be) (?:cut off|truncated)\b)"
        r"|\b\d+(?:\s*(?:to|-|\u2013)\s*\d+)?[ -]*(?:characters?|chars?)\b[^.?!]*?\b(?:titles?|descriptions?)\b"
        r"|\byoast\b[^.?!]*?\b(?:bar|green|orange|red|length)\b", re.I)),
)
SAY = {
    "asks": "a done comment asks nothing; keep it only when the task can't be finished without the answer",
    "SEO's own routine": "never a to-do and never claimed as ours; at most \"Indexing is on the SEO side\"",
    "length remark": "the SEO team's content is final; leave it out (an SEO audit task excepted)",
}


def units(text):
    """[(line number, text)]: a wrapped line joins the one before it, so an ask over two lines is still one sentence."""
    out, joined = [], False
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            joined = False
        elif joined and not NEW_ITEM.match(line):
            out[-1] = (out[-1][0], out[-1][1] + " " + line.strip())
        else:
            out.append((n, line.strip()))
            joined = not URL.match(line.strip())
    return out


def warnings(text):
    """[(line number, kind, the sentence)], one per kind and sentence."""
    found = []
    for n, unit in units(text):
        for sentence in SENTENCE.split(QUOTED.sub("\"...\"", URL.sub("<link>", unit))):
            for kind, pattern in KINDS:
                plain = SEO_SIDE.sub("", sentence) if kind == "SEO's own routine" else sentence
                if pattern.search(plain) and (n, kind, sentence) not in found:
                    found.append((n, kind, sentence))
    return found


ASKS = (
    ("asks", "- The schema says open 24/7, the listing shows \"Opens 9 AM\". Please confirm the right hours."),
    ("asks", "Could you please\nconfirm the opening hours."),
    ("asks", "The listing is locked. Could\n  the client confirm the hours."),
    ("asks", "We kept it as the task asks; tell us if you prefer it as visible text only."),
    ("asks", "Which hours are right?"),
    ("asks", "Can the SEO team confirm the hours."),
    ("asks", "SEO team to verify the schema."),
    ("asks", "We need you to confirm the hours."),
    ("asks", "Awaiting your confirmation."),
    ("asks", "Waiting for your approval."),
    ("asks", "Please send us the logo."),
    ("asks", "Indexing is on the SEO side, please request it."),
    ("SEO's own routine", "- Search Console: please request indexing for the three suburb pages above."),
    ("SEO's own routine", "Please resubmit the page sitemaps."),
    ("SEO's own routine", "We requested indexing for the new page."),
    ("SEO's own routine", "Indexing requested for the new page."),
    ("SEO's own routine", "The sitemap was resubmitted."),
    ("SEO's own routine", "New sitemap submitted in Google."),
    ("SEO's own routine", "Please ask Google to recrawl the page."),
    ("SEO's own routine", "Kindly request a crawl in GSC."),
    ("length remark", "The title is 54 characters and the meta description is 145."),
    ("length remark", "The meta description from the sheet is too long."),
    ("length remark", "The meta title is a bit long."),
    ("length remark", "The title is longer than recommended."),
    ("length remark", "The meta description is over the recommended length."),
)
CLEAN = """Hi @Alex Example,

The schema updates are live on example.com.
https://www.example.com/faq/?page=2

Done:
1. FAQPage: added to the 3 suburb pages, with the 4 questions from the sheet shown on the page.
2. Meta descriptions: set on all 130 pages exactly as in the sheet. The sitemap lists every page.
3. New FAQ "How much does a repair cost?" added.
4. FAQ added: How much does a repair cost?
5. Opening hours: not done, the listing is locked by its owner.
6. Search Console verification tag added to the header, as in the task.
7. The form's message field now accepts 500 characters.
8. Text no longer truncated on mobile.
9. Tracking code added; the ranking table shows on mobile.
10. Requested changes to the sitemap are done.
11. Submit button on the request form fixed; sitemap page updated.
Indexing is on the SEO side.

Live stays unchanged until the client approves.
CC: @Sam Example
"""


def selftest():
    missed = [line for kind, line in ASKS if kind not in [k for _, k, _ in warnings(line)]]
    false = warnings(CLEAN)
    for line in missed:
        print("MISS " + line.replace("\n", " / "))
    for hit in false:
        print("FALSE ALARM %d %s: %s" % hit)
    print("selftest: %d of %d caught, %d false alarm(s)" % (len(ASKS) - len(missed), len(ASKS), len(false)))
    return 1 if missed or false else 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv[:1] in (["-h"], ["--help"]) else 2
    try:
        if argv[0] == "-":
            text = sys.stdin.buffer.read().decode("utf-8", "replace")
        else:
            with open(argv[0], encoding="utf-8", errors="replace") as f:
                text = f.read()
    except OSError as e:
        print("draft_check: cannot read the draft: %s" % e)
        return 2
    found = warnings(text)
    for n, kind, line in found:
        print("WARN line %d, %s: %s\n     %s" % (n, kind, line[:160], SAY[kind]))
    print("draft_check: %d warning(s)" % len(found))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))

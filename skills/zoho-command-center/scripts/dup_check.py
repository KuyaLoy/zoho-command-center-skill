"""The DRY check (code-quality.md > DRY, KISS and SOLID (S)), any tool with Python 3. Added in 3.8.0 (item 31).

    python dup_check.py [--min N] <file or folder> ...   repeated blocks of N+ lines (default 10) across the files
    python dup_check.py --selftest

Lines are compared with their whitespace collapsed and blank lines skipped, so a copy with other indentation still
counts. A block counts only when at least 3 of its lines carry real code (4+ letters or digits), not just braces or
closing tags. Folders are walked for code files (vendor, node_modules, .git and build output skipped). Prints
"OK: no repeated block of N+ lines in <k> files" (exit 0), or "FAIL: <n> repeated blocks" and one "DUP" line per block
with both places (exit 1). Bad arguments: exit 2.
"""
import os
import re
import sys
import tempfile

CODE = {".php", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".css", ".scss", ".html", ".htm", ".twig", ".vue",
        ".svelte", ".astro", ".py", ".liquid"}
SKIP = {"node_modules", "vendor", ".git", "dist", "build", ".next", "out", "coverage"}
REAL = re.compile(r"[A-Za-z0-9_]{4,}")


def files_of(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = sorted(d for d in dirs if d not in SKIP)
                out += [os.path.join(root, n) for n in sorted(names) if os.path.splitext(n)[1].lower() in CODE]
        elif os.path.isfile(p):
            out.append(p)
        else:
            raise SystemExit("FAIL: no file or folder %s" % p)
    return out


def code_lines(path):
    """[(line number, collapsed text)] without blank lines."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            raw = f.read()
    except OSError:
        return []
    return [(i, " ".join(t.split())) for i, t in enumerate(raw.splitlines(), 1) if t.strip()]


def find(paths, size):
    seen, blocks = {}, []
    for path in files_of(paths):
        rows = code_lines(path)
        for k in range(len(rows) - size + 1):
            window = tuple(t for _, t in rows[k:k + size])
            if sum(1 for t in window if REAL.search(t)) < 3:
                continue
            here = (path, rows[k][0], rows[k + size - 1][0])
            first = seen.setdefault(window, here)
            if first is not here and not (first[0] == path and first[2] >= here[1]):
                blocks.append((first, here))
    merged = []
    for a, b in blocks:  # windows that slide along the same copy become one block
        if merged:
            pa, pb = merged[-1]
            if pa[0] == a[0] and pb[0] == b[0] and a[1] <= pa[2] + 1 and b[1] <= pb[2] + 1:
                merged[-1] = ((pa[0], pa[1], max(pa[2], a[2])), (pb[0], pb[1], max(pb[2], b[2])))
                continue
        merged.append((a, b))
    return merged


def report(paths, size):
    blocks = find(paths, size)
    if not blocks:
        return "OK: no repeated block of %d+ lines in %d files" % (size, len(files_of(paths))), 0
    out = ["FAIL: %d repeated blocks" % len(blocks)]
    for a, b in blocks:
        out.append("DUP %d lines: %s:%d-%d = %s:%d-%d" % (a[2] - a[1] + 1, a[0], a[1], a[2], b[0], b[1], b[2]))
    return "\n".join(out), 1


def selftest():
    block = "".join("    $v%d = get_field('field_%d', $id);\n" % (i, i) for i in range(11))
    with tempfile.TemporaryDirectory() as tmp:
        def put(name, text):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                f.write(text)
            return os.path.join(tmp, name)
        a = put("a.php", "<?php\n" + block)  # a copy with other indentation and a blank line still counts
        b = put("b.php", "<?php\n\n" + block.replace("    ", "  "))
        c = put("c.php", "<?php\n" + "}\n" * 30)  # braces only: not a block
        d = put("d.php", "// d\n" + block[:block.index("    $v9")])  # 9 shared lines: under the minimum
        e = put("e.php", block + "echo 1;\n" + block)  # a copy inside one file counts too
        checks = [report([a, b], 10)[1] == 1, "DUP 12 lines: %s:1-12 = %s:1-13" % (a, b) in report([a, b], 10)[0],
                  report([a, c], 10)[1] == 0, report([a, d], 10)[1] == 0, report([e], 10)[1] == 1,
                  report([a, d], 9)[1] == 1]
    print("selftest: %s (%d of %d)" % ("OK" if all(checks) else "FAIL", sum(checks), len(checks)))
    return 0 if all(checks) else 1


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    size = 10
    if argv[:1] == ["--min"]:
        if len(argv) < 2 or not argv[1].isdigit() or int(argv[1]) < 3:
            print("--min needs a number of 3 or more")
            return 2
        size, argv = int(argv[1]), argv[2:]
    if not argv:
        print(__doc__.strip().split("\n\n")[0])
        return 2
    text, code = report(argv, size)
    print(text)
    return code


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))

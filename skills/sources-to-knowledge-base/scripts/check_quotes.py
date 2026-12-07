"""Verify that each quoted line in a knowledge file appears in the cited source's transcript.

Exact match after normalising case/punctuation counts as FOUND; otherwise the best fuzzy window match
is reported (>=0.85 CLOSE, else MISSING); every CLOSE and MISSING quote is printed. Also checks example blocks ("- Example:" and, for a book's summarized examples, "- Quote:" (older bases: "- Hook/text:"), "Before:"/"After:"); "..." joins verified fragments.
Usage: python3 check_quotes.py <part.md> <transcripts_dir>
The part file must start with "SOURCE: <source_id> | ...".
"""
import re, sys, pathlib, difflib
part, tdir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
def norm(s):
    s = s.lower().replace("’", "'").replace("‘", "'")
    s = re.sub(r"(?<!\w)'|'(?!\w)", " ", s)          # keep apostrophes inside words, drop quote marks
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s']", " ", s)).strip()
text = part.read_text(encoding="utf-8")
vid = re.search(r"SOURCE:\s*([\w-]+)", text).group(1)
words = norm((tdir / f"{vid}.txt").read_text(encoding="utf-8")).split()
hay = " ".join(words)
counts = {"FOUND": 0, "CLOSE": 0, "MISSING": 0}
def quotes():
    for line in text.splitlines():
        line = line.replace("“", '"').replace("”", '"')
        m = re.search(r'—\s*"(.+)"\s*[.;,]?\s*$', line)   # greedy: a quote may hold inner quotation marks; a stray end mark is tolerated
        if m:
            yield m.group(1)
        elif re.match(r"\s*- (Example|Quote|Hook/text|Before|After)", line) or "Before:" in line:
            for q in re.findall(r'"([^"]+)"', line):  # example text, every quoted span
                yield q
for raw in quotes():
    if "[sic-fixed]" in raw:
        counts["CLOSE"] += 1; print(f"  CLOSE (sic-fixed, not compared): {raw}"); continue
    parts = [p for p in re.split(r"\s*(?:\.\.\.|…)\s*", raw) if p.strip()]
    if len(parts) > 1 and all(norm(p) in hay for p in parts):
        counts["FOUND"] += 1; continue
    m = type("M", (), {"group": lambda self, i: raw})()
    q = norm(raw)
    if q in hay:
        counts["FOUND"] += 1; continue
    n, best = len(q.split()), 0.0
    for i in range(0, max(1, len(words) - n + 1)):
        r = difflib.SequenceMatcher(None, q, " ".join(words[i:i + n])).ratio()
        best = max(best, r)
        if best > 0.97: break
    k = "CLOSE" if best >= 0.85 else "MISSING"
    counts[k] += 1
    print(f"  {k} ({best:.2f}): {m.group(1)}")
# rule items with no checked quote (a rules file only): they must be templates, or be reformatted
head, loose = None, []
for line in text.splitlines():
    if line.startswith("## "): head = line[3:]
    elif line.startswith("- ") and head and not head.lower().startswith("worked examples") and "### E" not in text:
        if not re.search(r'—\s*"(.+)"\s*[.;,]?\s*$', line.replace("“", '"').replace("”", '"')): loose.append(line)
if loose:
    print(f"  {len(loose)} rule item(s) with no checked quote:"); [print("    ", l[:150]) for l in loose]
print(vid, counts)

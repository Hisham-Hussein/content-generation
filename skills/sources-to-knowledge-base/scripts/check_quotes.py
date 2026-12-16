"""Verify that each quoted line in a knowledge file appears in the cited source's transcript.

Exact match after normalising case/punctuation counts as FOUND; otherwise the best fuzzy window match
is reported (>=0.85 CLOSE, else MISSING); every CLOSE and MISSING quote is printed. Also checks example blocks ("- Example:" and, for a book's summarized examples, "- Quote:" (older bases: "- Hook/text:"), "Before:"/"After:"); "..." joins verified fragments.
Usage: python3 check_quotes.py <part.md> <transcripts_dir>
The part file must start with "SOURCE: <source_id> | ...".
In a watched video, [screen 12:34] "text" is compared with that moment of screen/<id>.md (the folder next
to the transcripts), never with the transcript, and strictly: case, signs and punctuation must match.
"""
import re, sys, pathlib, difflib
sys.dont_write_bytecode = True          # no __pycache__ in the skill folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from screen_record import ANY_MARK, QUOTED_MARK, mark_time, stamp, evidence, shown
part, tdir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
def norm(s):
    s = s.lower().replace("’", "'").replace("‘", "'")
    s = re.sub(r"(?<!\w)'|'(?!\w)", " ", s)          # keep apostrophes inside words, drop quote marks
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s']", " ", s)).strip()
text = part.read_text(encoding="utf-8")
vid = re.search(r"SOURCE:\s*([\w-]+)", text).group(1)
# on-screen evidence first: each [screen T] "text" is checked and taken out, the rest of the line is checked as speech
record, on_screen, bad_screen, marked = evidence(tdir.resolve().parent, vid), 0, [], set()
def take_screen(n, line):
    global on_screen
    plain = line.replace("“", '"').replace("”", '"')
    found = QUOTED_MARK.findall(plain)
    for inside, quote in found:
        t = mark_time(inside)
        if t is None: bad_screen.append(f"unreadable screen mark [screen{inside}]: {quote}"); continue
        if record is None: bad_screen.append(f"[screen{inside}] but this source has no screen record: {quote}"); continue
        if shown(quote, record.get(t, "")): on_screen += 1; continue
        at = [stamp(x)[3:] if x < 3600 else stamp(x) for x, hay in sorted(record.items()) if shown(quote, hay)]
        bad_screen.append(f"[screen{inside}] {'is not a recorded moment' if t not in record else 'does not show this'}{', it is at ' + ', '.join(at[:4]) if at else ''}: {quote}")
    rest = QUOTED_MARK.sub("", plain) if found else line
    if found and re.search(r'—\s*(".+"\s*[.;,]?)?\s*$', rest): marked.add(n)     # nothing but a checked spoken quote may stand beside the marks
    if record is not None:
        bad_screen.extend(f"screen mark with no quoted text after it: {line.strip()[:120]}" for i in ANY_MARK.findall(rest) if mark_time(i) is not None)
        if re.match(r"\s*- Shown on screen:", line) and not found and not re.match(r"\s*- Shown on screen:\s*none\.?\s*$", line, re.I):
            bad_screen.append(f"Shown on screen without a [screen T] \"text\" from the record: {line.strip()[:120]}")
    return rest
text = "\n".join(take_screen(n, l) for n, l in enumerate(text.splitlines()))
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
for n, line in enumerate(text.splitlines()):
    if line.startswith("## "): head = line[3:]
    elif line.startswith("- ") and head and not head.lower().startswith("worked examples") and "### E" not in text:
        if n not in marked and not re.search(r'—\s*"(.+)"\s*[.;,]?\s*$', line.replace("“", '"').replace("”", '"')): loose.append(line)
if loose:
    print(f"  {len(loose)} rule item(s) with no checked quote:"); [print("    ", l[:150]) for l in loose]
for b in bad_screen: print("  SCREEN MISSING:", b)
if record is not None or on_screen or bad_screen: print(f"screen quotes: {on_screen} found, {len(bad_screen)} missing")
print(vid, counts)

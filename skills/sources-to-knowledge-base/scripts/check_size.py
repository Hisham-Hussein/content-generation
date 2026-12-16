"""Measure a knowledge base against the text it was built from, and enforce a book's size cap.

  python3 -I check_size.py <base_dir> [--prefix <id prefix>] [--cap 25] [--parts]

Counts the words of the picked sources' transcripts, of knowledge.md's rule lines and of the
examples, and prints rules, examples and their total as a share of the source text.
For a watched video the text includes its screen record, but the rules per 1,000 words compare the rules that rest
on speech with the transcript alone.
Run it before the merge too: with no knowledge.md, or with --parts, rules are estimated from
knowledge-parts/. The table's rule items always come from knowledge-parts/ (per source, before the merge) and shows them per 1,000 words of text; above
about 20 the rules file is restating ideas under several headings or splitting them into fragments.
With --prefix (a book's id, e.g. "influence" for parts influence-01, influence-02 ...) only that
book is measured (before it is in picked.tsv too): its transcripts, its examples, and the rule lines that cite one of its parts.
The cap is --cap, else the "Size cap:" line of base.md ("Size cap: 25%" or "Size cap: none").
Exit code 1 when a cap is set and the total is over it; the per-source table shows where the
words are, so the longest example files can be shortened first. Rules are never cut to fit.
"""
import re, sys, pathlib
sys.dont_write_bytecode = True          # no __pycache__ in the skill folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from screen_record import ITEM_END
a = sys.argv[1:]
opt = {}
for f in ("--prefix", "--cap"):
    if f in a:
        i = a.index(f); opt[f] = a[i + 1]; del a[i:i + 2]
from_parts = "--parts" in a
a = [x for x in a if x != "--parts"]
d = pathlib.Path(a[0])
pre = opt.get("--prefix")
mine = lambda sid: pre is None or sid == pre or sid.startswith(pre + "-")
picked = [l.split("\t")[0] for l in (d / "picked.tsv").read_text(encoding="utf-8").splitlines() if l.strip()]
ids = [s for s in picked if mine(s)] or sorted(p.stem for p in (d / "knowledge-parts").glob("*.md") if pre and mine(p.stem))
if not ids:
    sys.exit(f"no picked source matches prefix '{pre}'")
wc = lambda p: len(p.read_text(encoding="utf-8").split()) if p.exists() else 0
cap = opt.get("--cap")
if cap is None and (d / "base.md").exists():
    m = re.search(r"^Size cap:\s*(\d+)\s*%", (d / "base.md").read_text(encoding="utf-8"), re.M)
    cap = m.group(1) if m else None
src_w = {s: wc(d / "transcripts" / f"{s}.txt") + wc(d / "screen" / f"{s}.md") for s in ids}
ex_w = {s: wc(d / "examples" / f"{s}.md") for s in ids}
rules_w = n_rules = 0
merged = (d / "knowledge.md").exists() and not from_parts
if merged:
    for line in (d / "knowledge.md").read_text(encoding="utf-8").splitlines():
        m = re.search(r"\(src: ([^)]*)\) \[ex: [^\]]*\]\s*$", line)
        if line.startswith("- ") and m and any(mine(s.strip()) for s in m.group(1).split(",")):
            rules_w += len(line.split()); n_rules += 1
else:                                # before the merge: estimate from the per-source rules files, without their quotes
    for s in ids:
        head = None
        for line in ((d / "knowledge-parts" / f"{s}.md").read_text(encoding="utf-8").splitlines() if (d / "knowledge-parts" / f"{s}.md").exists() else []):
            if line.startswith("## "):
                head = line[3:]
            elif line.startswith("- ") and head and not head.lower().startswith("worked examples"):
                rules_w += len(ITEM_END.sub("", line).split()) + 5; n_rules += 1   # +5: the (src) [ex] ending a merged rule carries
S, E = sum(src_w.values()), sum(ex_w.values())
if not S:
    sys.exit("the picked sources have no transcripts to measure against")
def part_items(s):
    f, n, spoken, head = d / "knowledge-parts" / f"{s}.md", 0, 0, None
    for line in (f.read_text(encoding="utf-8").splitlines() if f.exists() else []):
        if line.startswith("## "):
            head = line[3:]
        elif line.startswith("- ") and head and not head.lower().startswith("worked examples"):
            n += 1; spoken += not re.search(r'—\s*\[screen\b', line)
    return n, spoken
print(f"{'source':<26}{'text':>9}{'examples':>10}{'share':>8}{'rule items':>12}{'per 1,000 words':>17}")
for s in ids:
    n, spoken = part_items(s); dens = 1000 * spoken / max(1, wc(d / "transcripts" / f"{s}.txt"))
    print(f"{s:<26}{src_w[s]:>9}{ex_w[s]:>10}{100 * ex_w[s] / max(1, src_w[s]):>7.0f}%{n:>12}{dens:>17.0f}{'   <-- restated or fragmented: redo this knowledge pass' if dens > 20 else ''}")
total = rules_w + E
print(("" if merged else "\n(no knowledge.md yet: rules are counted from knowledge-parts/, before repeats are merged)") + f"\nsource text {S} words | {n_rules} rules {rules_w} words ({100 * rules_w / S:.1f}%) | examples {E} words ({100 * E / S:.1f}%) | total {total} words = {100 * total / S:.1f}% of the source")
if cap:
    over = total - int(S * int(cap) / 100)
    print(f"cap {cap}%: " + (f"OVER by {over} words. Shorten the example summaries and drop the weakest examples first; never cut a distinct rule." if over > 0 else "OK"))
    sys.exit(1 if over > 0 else 0)
print("no size cap set for this base")

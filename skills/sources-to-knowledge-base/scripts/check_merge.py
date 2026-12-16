"""List rule items of the per-source rules files that the merged knowledge.md may have dropped.

  python3 -I check_merge.py <base_dir> [--file knowledge.md] [--min 0.45]

For every rule item in knowledge-parts/<id>.md (every heading except Worked examples) of a picked
source, finds the line of knowledge.md citing that source that shares most of its content words.
An item whose best match shares less than --min of its words is printed with that match. It is a
word-overlap test, not a judgment: read each printed item. A real repeat that was folded into
another rule is fine; a distinct rule with no home was dropped by the merge and must be restored.
For a watched video it also lists the [screen T] marks of rule items that knowledge.md no longer carries.
Exit 0 always; the last line gives the count.
"""
import re, sys, pathlib
sys.dont_write_bytecode = True          # no __pycache__ in the skill folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from screen_record import ANY_MARK, ITEM_END, kb_marks, mark_time, stamp
a = sys.argv[1:]
def opt(name, default):
    if name in a:
        i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
    return default
kname, lo = opt("--file", "knowledge.md"), float(opt("--min", "0.45"))
d = pathlib.Path(a[0])
STOP = set("a an the and or but of to in on for with by at from as is are was were be been it its this that these those than then so not no we you they he she i our your their his her them us can will may must should do does did have has had when if what which who how why more most very much also only such into out up over about after before because while one two".split())
def toks(s):
    s = re.sub(r"\(src:[^)]*\)|\[ex:[^\]]*\]|\[screen [^\]]*\d:\d\d\]", " ", s.lower().replace("’", "'"))
    return {w[:6] for w in re.findall(r"[a-z0-9']+", s) if w not in STOP and len(w) > 2}
picked = [l.split("\t")[0] for l in (d / "picked.tsv").read_text(encoding="utf-8").splitlines() if l.strip()]
merged = {}
for line in (d / kname).read_text(encoding="utf-8").splitlines():
    m = re.search(r"\(src:([^)]*)\)", line)
    if line.startswith("- ") and m:
        for s in m.group(1).split(","):
            merged.setdefault(s.strip(), []).append((toks(line), line))
have = {m for l in (d / kname).read_text(encoding="utf-8").splitlines() for m in kb_marks(l)}
lost = []
total = flagged = 0
for s in picked:
    f, head = d / "knowledge-parts" / f"{s}.md", None
    if not f.exists(): continue
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "): head = line[3:]; continue
        if not line.startswith("- ") or not head or head.lower().startswith("worked examples"): continue
        stmt = ITEM_END.sub("", line); t = toks(stmt); total += 1
        for at in (mark_time(i) for i in ANY_MARK.findall(line[len(stmt):])):
            if at is not None and (s, at) not in have: lost.append(f"[screen {s} {stamp(at)}] {stmt}")
        if not t: continue
        best, bl = 0.0, ""
        for mt, ml in merged.get(s, []):
            r = len(t & mt) / len(t)
            if r > best: best, bl = r, ml
        if best < lo:
            flagged += 1
            print(f"{s} ({best:.2f}): {stmt}\n      closest: {bl[:160] or '(no line cites this source)'}")
if lost: print(f"{len(lost)} screen mark(s) lost in the merge: put each back at the end of its rule, before (src: ...)"); [print("  ", l) for l in lost]
print(f"{flagged} of {total} rule items have no close line in {kname}: read each one")

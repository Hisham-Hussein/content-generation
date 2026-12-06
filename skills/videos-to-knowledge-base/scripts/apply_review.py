"""Apply the accepted review fixes in <base_dir>/review-<N>.md to knowledge.md, exactly as written.

  python3 -I apply_review.py <base_dir> <N>

Makes knowledge.pre-review-<N>.md (a copy of knowledge.md) if it is not there yet; the fix file's
line numbers refer to that copy. Validates every fix first and writes nothing unless all are valid.

Fix format in review-<N>.md (anything before the first "## Line" heading is free text):

  ## Line <n>: REPLACE            (or DELETE, or INSERT AFTER)
  Was: <line n of the pre-review copy, word for word>      (optional for INSERT AFTER)
  New: <the full new line>                                 (not for DELETE; repeat New: to insert several)
  Why: <the transcript evidence>

A fix is valid when "Was:" equals line n of the pre-review copy and each line is touched by at
most one REPLACE or DELETE. Run check_knowledge.py afterwards.
"""
import re, sys, shutil, pathlib
base, n = pathlib.Path(sys.argv[1]), sys.argv[2]
kfile, snap, rfile = base / "knowledge.md", base / f"knowledge.pre-review-{n}.md", base / f"review-{n}.md"
if not snap.exists():
    shutil.copyfile(kfile, snap)
elif snap.read_bytes() != kfile.read_bytes():
    sys.exit(f"knowledge.md differs from {snap.name}: these fixes were already applied, or the file changed. Nothing done.")
k = snap.read_text(encoding="utf-8").splitlines()
fixes, cur = [], None
for line in rfile.read_text(encoding="utf-8").splitlines():
    m = re.match(r"## Line (\d+): (REPLACE|DELETE|INSERT AFTER)\s*$", line)
    if m:
        cur = {"n": int(m.group(1)), "op": m.group(2), "was": None, "new": []}; fixes.append(cur)
    elif line.startswith("## "):
        cur = None
    elif cur and line.startswith("Was: "):
        cur["was"] = line[5:].rstrip()
    elif cur and line.startswith("New: "):
        cur["new"].append(line[5:].rstrip())
err, touched = [], set()
for f in fixes:
    tag = f"Line {f['n']} {f['op']}"
    if not 0 < f["n"] <= len(k):
        err.append(f"{tag}: the pre-review copy has {len(k)} lines"); continue
    if f["was"] is None and f["op"] != "INSERT AFTER":
        err.append(f"{tag}: no 'Was:' line")
    elif f["was"] is not None and f["was"] != k[f["n"] - 1].rstrip():
        err.append(f"{tag}: 'Was:' is not line {f['n']} of {snap.name}, which reads: {k[f['n'] - 1][:90]}")
    if f["op"] == "DELETE" and f["new"]:
        err.append(f"{tag}: a DELETE has no 'New:' line")
    if f["op"] != "DELETE" and not f["new"]:
        err.append(f"{tag}: no 'New:' line")
    if f["op"] == "REPLACE" and len(f["new"]) > 1:
        err.append(f"{tag}: a REPLACE has one 'New:' line; add the others with INSERT AFTER")
    if f["op"] != "INSERT AFTER":
        if f["n"] in touched:
            err.append(f"{tag}: line {f['n']} is replaced or deleted twice")
        touched.add(f["n"])
if not fixes:
    err.append(f"{rfile.name} has no '## Line <n>: REPLACE|DELETE|INSERT AFTER' fixes")
if err:
    print(f"REVIEW FIXES NOT APPLIED, {len(err)} problem(s):"); [print("  -", e) for e in err]; sys.exit(1)
out = {i: [l] for i, l in enumerate(k, 1)}
for f in fixes:
    if f["op"] == "REPLACE": out[f["n"]][0] = f["new"][0]
    elif f["op"] == "DELETE": out[f["n"]][0] = None
    else: out[f["n"]] += f["new"]
kfile.write_text("\n".join(l for i in sorted(out) for l in out[i] if l is not None) + "\n", encoding="utf-8")
c = lambda op: sum(1 for f in fixes if f["op"] == op)
print(f"applied {len(fixes)} fixes: {c('REPLACE')} replaced, {c('DELETE')} deleted, {c('INSERT AFTER')} insert(s). Now run check_knowledge.py.")

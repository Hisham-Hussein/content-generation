"""Build or extend <base_dir>/examples.md from the per-source files in <base_dir>/examples/.

Walks picked.tsv in order. For each source whose section is not yet in examples.md, appends
"## <title> (<id>)" and that source's blocks, with the SOURCE line and END removed and "### E<n>"
renamed to "### <id>-E<n>". Sections already in examples.md are never rewritten, so example IDs
that knowledge.md links to stay stable when a source is added later.
Usage: python3 -I build_examples.py <base_dir> [--rebuild]
--rebuild writes examples.md afresh from examples/. Use it only during a first build, before the
review, when example files were redone (a book trimmed to its size cap): it renumbers nothing by
itself, but redone files have new numbering, so knowledge.md must be merged again afterwards.
"""
import re, sys, pathlib
d = pathlib.Path([a for a in sys.argv[1:] if a != "--rebuild"][0])
dst = d / "examples.md"
if dst.exists() and "--rebuild" not in sys.argv:
    text = dst.read_text(encoding="utf-8").rstrip("\n") + "\n"
else:
    title = "Examples"
    if (d / "base.md").exists():
        m = re.match(r"# (.+?)(?: knowledge base)?\s*$", (d / "base.md").read_text(encoding="utf-8").splitlines()[0])
        if m: title = f"{m.group(1)}: examples"
    text = (f"# {title}\nThe examples of the sources in picked.tsv, verbatim (a book's are summaries with one verbatim quote each); examples/ has the per-source originals. "
            "IDs are <source>-E<n>; knowledge.md links rules to them.\n")
FIELD = re.compile(r"- (Example|Quote|Hook/text|Before|After|Tag|Medium|Illustrates|Why it works or fails[^:]*|Result cited|Shown on screen):")
have = set(re.findall(r"^## .*\(([\w-]+)\)\s*$", text, re.M))
added = []
for line in (d / "picked.tsv").read_text(encoding="utf-8").splitlines():
    if not line.strip(): continue
    vid, title = line.split("\t")[:2]
    if vid in have: continue
    src = (d / "examples" / f"{vid}.md").read_text(encoding="utf-8").splitlines()
    if not src or not src[0].startswith("SOURCE:") or f"SOURCE: {vid}" not in src[0]:
        sys.exit(f"examples/{vid}.md must start with 'SOURCE: {vid} | ...'")
    body = [l for l in src[1:] if l.strip() != "END"]
    body = [re.sub(r"^### E(\d+)\s*$", rf"### {vid}-E\1", l) for l in body]
    n = sum(1 for l in body if l.startswith(f"### {vid}-E"))
    odd = sorted({l.split(":")[0][:60] for l in body if l.startswith("- ") and not FIELD.match(l)})
    if odd: print(f"examples/{vid}.md has lines that are no field of brief 4. A wrong field name: correct it here and in examples.md (--rebuild only in a first build before the merge). A bullet inside a quoted example is fine: {'; '.join(odd)}")
    if n == 0 and any(l.startswith("#") for l in body):
        sys.exit(f"examples/{vid}.md has headings but no '### E<n>' blocks: fix its format")
    # a source may have no examples at all (a short chapter): it still gets its section
    text += f"\n## {title.strip()} ({vid})\n\n" + ("\n".join(body).strip("\n") or "(no examples in this source)") + "\n"
    added.append(f"{vid} ({n})")
dst.write_text(text, encoding="utf-8")
print("examples.md: added", ", ".join(added) or "nothing (all picked sources already present)",
      "| total", len(re.findall(r"^### [\w-]+-E\d+", text, re.M)))

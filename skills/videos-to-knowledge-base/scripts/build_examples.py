"""Build or extend <base_dir>/examples.md from the per-video files in <base_dir>/examples/.

Walks picked.tsv in order. For each video whose section is not yet in examples.md, appends
"## <title> (<id>)" and that video's blocks, with the SOURCE line and END removed and "### E<n>"
renamed to "### <id>-E<n>". Sections already in examples.md are never rewritten, so example IDs
that knowledge.md links to stay stable when a video is added later.
Usage: python3 -I build_examples.py <base_dir>
"""
import re, sys, pathlib
d = pathlib.Path(sys.argv[1])
dst = d / "examples.md"
if dst.exists():
    text = dst.read_text(encoding="utf-8").rstrip("\n") + "\n"
else:
    title = "Examples"
    if (d / "base.md").exists():
        m = re.match(r"# (.+?)(?: knowledge base)?\s*$", (d / "base.md").read_text(encoding="utf-8").splitlines()[0])
        if m: title = f"{m.group(1)}: examples"
    text = (f"# {title}\nVerbatim from the videos in picked.tsv (examples/ has the per-video originals). "
            "IDs are <video>-E<n>; knowledge.md links rules to them.\n")
have = set(re.findall(r"^## .*\(([\w-]{11})\)\s*$", text, re.M))
added = []
for line in (d / "picked.tsv").read_text(encoding="utf-8").splitlines():
    if not line.strip(): continue
    vid, title = line.split("\t", 1)
    if vid in have: continue
    src = (d / "examples" / f"{vid}.md").read_text(encoding="utf-8").splitlines()
    if not src or not src[0].startswith("SOURCE:") or f"SOURCE: {vid}" not in src[0]:
        sys.exit(f"examples/{vid}.md must start with 'SOURCE: {vid} | ...'")
    body = [l for l in src[1:] if l.strip() != "END"]
    body = [re.sub(r"^### E(\d+)\s*$", rf"### {vid}-E\1", l) for l in body]
    n = sum(1 for l in body if l.startswith(f"### {vid}-E"))
    if n == 0: sys.exit(f"examples/{vid}.md has no '### E<n>' blocks")
    text += f"\n## {title.strip()} ({vid})\n\n" + "\n".join(body).strip("\n") + "\n"
    added.append(f"{vid} ({n})")
dst.write_text(text, encoding="utf-8")
print("examples.md: added", ", ".join(added) or "nothing (all picked videos already present)",
      "| total", len(re.findall(r"^### [\w-]{11}-E\d+", text, re.M)))

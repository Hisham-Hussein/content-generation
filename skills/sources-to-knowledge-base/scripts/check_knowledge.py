"""Structural check of a base's knowledge.md against examples.md, picked.tsv and base.md.

Reports: items per heading, bad tags, items without sources, unknown source IDs, unknown example IDs,
examples never linked, items with no example. Exit code 1 if any of those that must be zero is not.
Usage: python3 -I check_knowledge.py <base_dir>
Tags come from the "Tags:" line of base.md ("Tags: none" or "Tags: a, b, c"). A folder with no
base.md (a base built before this skill) is checked without tag rules.
"""
import re, sys, pathlib, collections
d = pathlib.Path(sys.argv[1])
kb = (d / "knowledge.md").read_text(encoding="utf-8")
ex_ids = set(re.findall(r"^### ([\w-]+-E\d+)", (d / "examples.md").read_text(encoding="utf-8"), re.M))
picked = {l.split("\t")[0] for l in (d / "picked.tsv").read_text(encoding="utf-8").splitlines() if l.strip()}
tags = "any"
if (d / "base.md").exists():
    m = re.search(r"^Tags:\s*(.+)$", (d / "base.md").read_text(encoding="utf-8"), re.M)
    if not m: sys.exit("base.md has no 'Tags:' line")
    tags = None if m.group(1).strip().lower() == "none" else {t.strip() for t in m.group(1).split(",")}
else:
    print("note: no base.md, tags not checked")
per, head = collections.Counter(), None
nosrc, badtag, badsrc, badex, noex, linked = [], [], set(), set(), 0, set()
noexfield = []
for n, line in enumerate(kb.splitlines(), 1):
    if line.startswith("## "):
        head = line[3:].strip(); continue
    if head is None or head == "Unlinked examples" or not line.startswith("- "):
        continue
    per[head] += 1
    t = re.match(r"- \[([^\]]+)\] ", line)
    if tags not in ("any", None) and (t.group(1) if t else None) not in tags:   # no tag rules in a base without tags: a leading [slot] is a template
        badtag.append(f"L{n}: {line[:70]}")
    src = re.search(r"\(src:([^)]*)\)", line)
    if not src: nosrc.append(f"L{n}: {line[:70]}")
    else: badsrc |= {s.strip() for s in src.group(1).split(",") if s.strip() and s.strip() not in picked}
    ex = re.search(r"\[ex:([^\]]*)\]\s*$", line)
    ids = set(re.findall(r"[\w-]+-E\d+", ex.group(1))) if ex else set()
    if not ids: noex += 1
    if not ex: noexfield.append(f"L{n}: {line[:70]}")
    badex |= ids - ex_ids; linked |= ids & ex_ids
m = re.search(r"^## Unlinked examples\s*\n(.*?)(?=^END\s*$|\Z)", kb, re.M | re.S)
declared = set(re.findall(r"[\w-]+-E\d+", m.group(1))) if m else set()
never = sorted(ex_ids - linked)
undeclared = sorted(set(never) - declared)
print("items per heading:", dict(per), "total", sum(per.values()))
print("items with no example:", noex)
print("items with a wrong or missing tag:", len(badtag), badtag[:5])
print("items without sources:", len(nosrc), nosrc[:5])
print("items not ending in [ex: ...] (write [ex: none] when there is no example):", len(noexfield), noexfield[:5])
print("unknown source ids:", sorted(badsrc))
print("unknown example ids:", sorted(badex))
print(f"examples linked: {len(linked)}/{len(ex_ids)}; never linked:", never)
print("never linked and not listed under '## Unlinked examples':", undeclared)
bad = bool(badtag or nosrc or noexfield or badsrc or badex or undeclared)
print("RESULT:", "FAIL" if bad else ("OK" if not never else "OK (with declared unlinked examples)"))
sys.exit(1 if bad else 0)

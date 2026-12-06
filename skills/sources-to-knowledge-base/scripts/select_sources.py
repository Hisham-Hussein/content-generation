"""Greedy set cover over a coverage map.

A concept counts as covered by a source only if that source teaches it at the best depth any source
reaches for it (capped at 2: 'explained' is enough). Prints the pick order with marginal gains,
cumulative coverage, and what each remaining source would still add.
Usage: python3 -I select_sources.py <coverage-map.md> <sources.tsv>
"""
import re, sys
cmap, vids = sys.argv[1], sys.argv[2]
titles = dict(l.rstrip("\n").split("\t")[:2] for l in open(vids, encoding="utf-8") if l.strip())
concepts = {}
for line in open(cmap, encoding="utf-8"):
    if not re.match(r"^C\d+\s*\|", line):
        continue
    parts = [p.strip() for p in line.split("|")]
    cov = {}
    for m in re.finditer(r"([\w-]+):(\d)", parts[-1]):
        cov[m.group(1)] = max(cov.get(m.group(1), 0), int(m.group(2)))
    concepts[parts[0]] = (parts[1], cov)
need = {c: min(2, max(cov.values())) for c, (_, cov) in concepts.items() if cov}
good = {v: {c for c, (_, cov) in concepts.items() if cov.get(v, 0) >= need.get(c, 9)} for v in titles}
total, covered, picked = len(need), set(), []
print(f"{total} concepts, {len(titles)} sources\n")
while True:
    v = max((v for v in titles if v not in picked), key=lambda v: len(good[v] - covered), default=None)
    if v is None or not good[v] - covered:
        break
    gain = good[v] - covered
    covered |= gain; picked.append(v)
    print(f"{len(picked)}. {v}  +{len(gain):3d}  -> {100*len(covered)/total:5.1f}%  {titles[v]}")
    if len(gain) <= 3:
        print("     adds only:", ", ".join(f"{c} {concepts[c][0]}" for c in sorted(gain)))
print("\nNever needed:", ", ".join(titles[v] for v in titles if v not in picked) or "none")
print("\nSole source (concepts only one source teaches):")
for v in titles:
    solo = [c for c, (_, cov) in concepts.items() if list(cov) == [v]]
    print(f"  {v} {len(solo):3d}  {titles[v]}")

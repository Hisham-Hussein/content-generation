"""Find a phrase in a transcript and print each hit with the words around it.

Case, punctuation and line breaks are ignored, so a phrase that runs across lines is still found.
Use it for every spot-check instead of grep: transcripts are wrapped (older ones are a single line).
Usage: python3 -I find_in_transcript.py <transcript.txt | transcripts_dir> "<phrase>" [words of context, default 40]
"""
import re, sys, pathlib
p, phrase = pathlib.Path(sys.argv[1]), sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 40
norm = lambda s: re.sub(r"[^\w\s']", " ", s.lower().replace("’", "'")).split()
q, hits = norm(phrase), 0
for f in (sorted(p.glob("*.txt")) if p.is_dir() else [p]):
    raw = f.read_text(encoding="utf-8").split()
    keys = [(norm(w) or [""]) for w in raw]
    flat = [(k, i) for i, ks in enumerate(keys) for k in ks if k]
    for j in range(len(flat) - len(q) + 1):
        if [k for k, _ in flat[j:j + len(q)]] == q:
            a, b = flat[j][1], flat[j + len(q) - 1][1]
            hits += 1
            print(f"{f.name} @word {a}: ... {' '.join(raw[max(0, a - ctx):a])} >>> {' '.join(raw[a:b + 1])} <<< {' '.join(raw[b + 1:b + 1 + ctx])} ...\n")
print(f"{hits} hit(s)")
sys.exit(0 if hits else 1)

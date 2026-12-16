"""Find a phrase in a transcript and print each hit with the words around it.

Case, punctuation and line breaks are ignored, so a phrase that runs across lines is still found.
Use it for every spot-check instead of grep: transcripts are wrapped (older ones are a single line).
For a written source it also prints where the hit is in the original, e.g. [p. 12] or
[Chapter 3 > Heading], from the location map that ingest_text.py wrote next to the transcript.
For a watched video's screen record (screen/<id>.md, or the screen folder) it prints the moment, e.g. [screen 00:12:34].
Usage: python3 -I find_in_transcript.py <transcript.txt | transcripts_dir> "<phrase>" [words of context, default 40]
"""
import re, sys, pathlib
p, phrase = pathlib.Path(sys.argv[1]), sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 40
norm = lambda s: re.sub(r"[^\w\s']", " ", re.sub(r"(?<!\w)'|'(?!\w)", " ", s.lower().replace("’", "'").replace("‘", "'"))).split()
q, hits = norm(phrase), 0
for f in ((sorted(p.glob("*.txt")) or sorted(p.glob("*.md"))) if p.is_dir() else [p]):
    raw = f.read_text(encoding="utf-8").split()
    keys = [(norm(w) or [""]) for w in raw]
    flat = [(k, i) for i, ks in enumerate(keys) for k in ks if k]
    for j in range(len(flat) - len(q) + 1):
        if [k for k, _ in flat[j:j + len(q)]] == q:
            a, b = flat[j][1], flat[j + len(q) - 1][1]
            hits += 1
            where = ""
            if f.suffix == ".md":
                at = [raw[i + 1] for i in range(a) if raw[i] == "##" and re.fullmatch(r"\d\d:\d\d:\d\d", raw[i + 1])]
                where = f" [screen {at[-1]}]" if at else ""
            mp = f.with_name(f.stem + ".map.tsv")
            if mp.exists():                       # written sources: the page or heading this word falls under
                rows = [l.split("\t", 1) for l in mp.read_text(encoding="utf-8").splitlines() if "\t" in l]
                at = [lab for w, lab in rows if int(w) <= a]
                where = f" [{at[-1]}]" if at else ""
            print(f"{f.name}{where} @word {a}: ... {' '.join(raw[max(0, a - ctx):a])} >>> {' '.join(raw[a:b + 1])} <<< {' '.join(raw[b + 1:b + 1 + ctx])} ...\n")
print(f"{hits} hit(s)")
sys.exit(0 if hits else 1)

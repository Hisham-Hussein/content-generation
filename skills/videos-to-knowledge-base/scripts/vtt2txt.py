"""Convert YouTube auto-caption VTT to clean text.

Drops timing, markup tags, rolling duplicate lines and bracketed sound tags such as [music], turns
HTML entities into plain characters, and wraps the text at about 100 characters a line so that tools
which cut off very long lines still read all of it.
Usage: python3 -I vtt2txt.py <captions.vtt> <transcript.txt>
"""
import re, sys, html, pathlib, textwrap
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out, prev = [], None
for line in src.read_text(encoding="utf-8").splitlines():
    if "-->" in line or not line.strip() or line.startswith(("WEBVTT", "Kind:", "Language:")):
        continue
    line = html.unescape(re.sub(r"<[^>]+>", "", line)).replace("\xa0", " ")
    line = re.sub(r"\[[A-Za-z ]+\]", " ", line)
    line = re.sub(r"\s+", " ", line).strip()
    if line and line != prev:
        out.append(line); prev = line
words = " ".join(out)
dst.write_text(textwrap.fill(words, 100, break_long_words=False, break_on_hyphens=False) + "\n", encoding="utf-8")
print(dst.name, len(words.split()), "words")

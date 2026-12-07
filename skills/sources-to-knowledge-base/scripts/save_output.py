"""Save a reader model's final message as a base file, without its chatter.

Keeps the text from the first line that starts with VIDEO:, SOURCE:, CONCEPTS: or "# " up to the
last line that is exactly END. Refuses (exit 1, nothing written) when there is no such start line
or no END line: that output was cut off or malformed, so run the pass again.
Usage: python3 -I save_output.py <result.md> <destination>
"""
import re, sys, pathlib
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
if not src.exists(): sys.exit(f"REFUSED {src.name}: no output file, the run did not start or failed")
lines = src.read_text(encoding="utf-8").splitlines()
start = next((i for i, l in enumerate(lines) if re.match(r"(VIDEO:|SOURCE:|CONCEPTS:|# )", l)), None)
ends = [i for i, l in enumerate(lines) if l.strip() == "END"]
if any("\ufffd" in l for l in lines):
    print(f"WARNING {src.name}: {sum(l.count(chr(0xfffd)) for l in lines)} unreadable character(s) (U+FFFD); find and repair those lines, an item with one is not checked")
if start is None: sys.exit(f"REFUSED {src.name}: no VIDEO:/SOURCE:/CONCEPTS:/# start line")
if not ends or ends[-1] < start: sys.exit(f"REFUSED {src.name}: no END line, the output was cut off")
after = [l for l in lines[ends[-1] + 1:] if l.strip() and not l.strip().startswith("```")]
if after: print(f"note: dropped {len(after)} line(s) after END, first: {after[0][:80]}")
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text("\n".join(lines[start:ends[-1] + 1]) + "\n", encoding="utf-8")
print(f"saved {dst} ({ends[-1] + 1 - start} lines, dropped {start} before the start line)")

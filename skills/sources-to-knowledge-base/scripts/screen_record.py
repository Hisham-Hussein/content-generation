"""Shared by the other scripts: the format of a watched video's screen record and of the marks that cite it.

screen/<id>.md holds one block per recorded moment: '## HH:MM:SS', then '- Frame:', '- Shows:' and
'- Text:' with the exact on-screen text. Rules and example files cite it as [screen 12:34] "text";
knowledge.md as [screen <id> 12:34]. Import it after adding this folder to sys.path (python3 -I does not).
"""
import re
TIME = r"\d{1,2}:\d\d(?::\d\d)?"
HEAD = re.compile(rf"^## ({TIME})\s*$")
ANY_MARK = re.compile(r"\[screen\b([^\]]*)\]")
QUOTED_MARK = re.compile(r'\[screen\b([^\]]*)\]\s*"([^"]*)"')          # rules and example files
ITEM_END = re.compile(r'\s*—\s*(?:\[screen\b[^\]]*\]\s*)?".*$')        # the evidence a rule item ends with


def secs(t):
    n = 0
    for x in t.split(":"): n = n * 60 + int(x)
    return n


def stamp(s, sep=":"):
    return f"{s // 3600:02d}{sep}{s // 60 % 60:02d}{sep}{s % 60:02d}"


def mark_time(inside):
    """Seconds of a '[screen 12:34]' mark, or None when it cannot be read."""
    return secs(inside.strip()) if re.fullmatch(TIME, inside.strip()) else None


def kb_marks(line):
    """[(id, second)] of the '[screen <id> 12:34]' marks of a knowledge.md line."""
    return [(i, secs(t)) for i, t in re.findall(rf"\[screen ([\w-]+) ({TIME})\]", line)]


def blocks(text):
    """{second: [[lines], ...]} of a screen record or a reader's output; on-screen text may itself hold '## ' lines."""
    out, cur = {}, None
    lines = text.rstrip().splitlines()
    if lines and lines[-1].strip() == "END": lines.pop()
    for line in lines:
        m = HEAD.match(line)
        if m: cur = []; out.setdefault(secs(m.group(1)), []).append(cur)
        elif cur is not None: cur.append(line)
    return out


def flat(s):
    """Whitespace and the kind of quotation mark do not count on screen; case, signs and punctuation do."""
    return re.sub(r"\s+", " ", re.sub(r"[“”„‘’\"]", "'", s).replace("`", "")).strip()


def evidence(base, vid):
    """{second: what the moment shows, flattened} from screen/<vid>.md, or None for a source that was not watched."""
    f = base / "screen" / f"{vid}.md"
    if not f.exists(): return None
    out = {}
    for t, bs in blocks(f.read_text(encoding="utf-8")).items():
        lines = [re.sub(r"^- (Shows|Text):", "", l) for b in bs for l in b if not l.startswith("- Frame:")]
        out[t] = flat(" ".join(lines))
    return out


def shown(quote, hay):
    """True when every '...'-separated piece of the quote stands in the moment's text, in order and as whole words."""
    at, pieces = 0, [p for p in re.split(r"\s*(?:\.\.\.|…)\s*", flat(quote)) if p]
    for p in pieces:
        m = re.compile((r"(?<!\w)" if re.match(r"\w", p[0]) else "") + re.escape(p) + (r"(?!\w)" if re.match(r"\w", p[-1]) else "")).search(hay, at)
        if not m: return False
        at = m.end()
    return bool(pieces)

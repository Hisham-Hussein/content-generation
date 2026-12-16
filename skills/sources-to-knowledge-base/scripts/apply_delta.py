"""Add one new source's rules to an existing knowledge.md, mechanically, from a checked delta file.

Three commands:

  python3 -I apply_delta.py prepare <base_dir> <source_id>
      Copies knowledge.md to knowledge.pre-add-<source_id>.md (the frozen copy the delta's K line
      numbers refer to) and prints the item counts. Run it before the delta pass.

  python3 -I apply_delta.py apply <base_dir> <source_id> <delta.md> [--allow-unlinked]
      Validates the delta, and only if it is fully valid rewrites knowledge.md and writes
      additions/<source_id>.md (what the source adds). Nothing is written when validation fails.

Delta format (K<n> = line n of knowledge.pre-add-<source_id>.md, P<n> = line n of
knowledge-parts/<source_id>.md):

  SOURCE: <source_id> | <title>
  SAME:
  K<n> <= P<n>[, P<n>] | ex: <source_id>-E<n>, ...        (or "ex: none")
  REFINE:
  K<n> <= P<n>[, P<n>] | <the full replacement item line>
  NEW:
  <Heading> <= P<n>[, P<n>] | <the full new item line>
  END

What "valid" means:
  - every rule item of the new source's part file (all headings except Worked examples) is used by
    at least one SAME, REFINE or NEW line, so no rule is dropped silently;
  - every K is an item line of the frozen copy, and no K is refined twice;
  - a REFINE line keeps the old tag, every old source and every old example link, and adds the new
    source;
  - a NEW line cites only the new source, sits under a heading that exists, and carries a valid tag;
  - a REFINE or NEW line carries [screen <source_id> T] for every [screen T] its P items end with, and
    a REFINE line keeps the old line's screen marks;
  - every example ID exists in examples.md;
  - every example of the new source is linked at least once (or --allow-unlinked lists the rest
    under "## Unlinked examples").
Everything the delta does not name stays byte-for-byte the same.

  python3 -I apply_delta.py report <base_dir> <source_id>
      Rewrites additions/<source_id>.md from the frozen copy and the current knowledge.md. Run it
      after review fixes, so the report says what the source adds as the base now stands.
"""
import re, sys, shutil, pathlib, datetime, collections
sys.dont_write_bytecode = True          # no __pycache__ in the skill folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from screen_record import ANY_MARK, kb_marks, mark_time, stamp

ITEM = re.compile(r"^- (?:\[(?P<tag>[^\]]+)\] )?(?P<body>.*) \(src: (?P<src>[^)]*)\) \[ex: (?P<ex>[^\]]*)\]\s*$")
EXID = re.compile(r"[\w-]+-E\d+")
ROW = re.compile(r"^(?P<left>.+?) <= (?P<ps>P\d+(?:\s*,\s*P\d+)*)\s*\|\s?(?P<right>.*)$")


def ids(s):
    return [x.strip() for x in s.split(",") if x.strip() and x.strip().lower() != "none"]


def fmt(tag, body, src, ex):
    return f"- {'[' + tag + '] ' if tag else ''}{body} (src: {', '.join(src)}) [ex: {', '.join(ex) or 'none'}]"


def parse_item(line, tags):
    """Match an item line. In a base without tags a leading [bracket] is a template slot, part of the statement."""
    m = ITEM.match(line)
    if not m:
        return None
    d = m.groupdict()
    if tags is None and d["tag"]:
        d["body"], d["tag"] = f"[{d['tag']}] {d['body']}", None
    return d


def read_tags(base):
    f = base / "base.md"
    if not f.exists():
        return "any"
    m = re.search(r"^Tags:\s*(.+)$", f.read_text(encoding="utf-8"), re.M)
    if not m:
        sys.exit("base.md has no 'Tags:' line")
    return None if m.group(1).strip().lower() == "none" else {t.strip() for t in m.group(1).split(",")}


def write_report(base, vid):
    """Write additions/<vid>.md by comparing the frozen pre-add copy with the current knowledge.md."""
    import difflib
    snap = base / f"knowledge.pre-add-{vid}.md"
    old = [m for m in map(ITEM.match, snap.read_text(encoding="utf-8").splitlines()) if m]
    old_by_body = {m.group("body"): m for m in old}
    cur_lines = (base / "knowledge.md").read_text(encoding="utf-8").splitlines()
    new, refined, same, head = collections.OrderedDict(), [], [], None
    for line in cur_lines:
        if line.startswith("## "):
            head = line[3:].strip(); continue
        m = ITEM.match(line)
        if not m or vid not in ids(m.group("src")):
            continue
        if ids(m.group("src")) == [vid]:
            new.setdefault(head, []).append(line)
        elif m.group("body") in old_by_body:
            if vid not in ids(old_by_body[m.group("body")].group("src")):
                same.append(m.group("body"))
        else:
            others = set(ids(m.group("src"))) - {vid}
            cands = [o for o in old if others <= set(ids(o.group("src")))] or old
            before = max(cands, key=lambda o: difflib.SequenceMatcher(None, o.group("body"), m.group("body")).ratio())
            refined.append((before.group(0), line))
    part, n_part, phead = (base / "knowledge-parts" / f"{vid}.md").read_text(encoding="utf-8").splitlines(), 0, None
    for line in part:
        if line.startswith("## "):
            phead = line[3:].split(":")[0].strip()
        elif line.startswith("- ") and phead and not phead.lower().startswith("worked examples"):
            n_part += 1
    ex_text = (base / "examples.md").read_text(encoding="utf-8")
    new_ex = set(re.findall(rf"^### ({re.escape(vid)}-E\d+)", ex_text, re.M))
    linked = set(EXID.findall(" ".join(l for l in cur_lines if ITEM.match(l))))
    unlinked = new_ex - linked
    title = next((l.split("\t", 1)[1].strip() for l in (base / "picked.tsv").read_text(encoding="utf-8").splitlines()
                  if l.startswith(vid + "\t")), vid)
    topic = (base / "base.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip() if (base / "base.md").exists() else base.resolve().name
    n_new = sum(len(v) for v in new.values())
    rep = [f"# What \"{title}\" ({vid}) adds", "",
           f"Added to: {topic}. Written {datetime.date.today().isoformat()} by comparing {snap.name} with knowledge.md, so it includes any review fixes made since.", "",
           f"- Rule items in this source's rules file: {n_part}",
           f"- New rules, taught by no earlier source: {n_new}",
           f"- Rules refined (reworded since the pre-add copy: a new detail, two views, or a review fix): {len(refined)}",
           f"- Rules already in the base, which now cite this source too: {len(same)}",
           f"- Examples added: {len(new_ex)}" + (f" ({len(unlinked)} linked to no rule)" if unlinked else ""), "",
           "## New rules"]
    for h, rows in new.items():
        rep += ["", f"### {h}"] + rows
    if not new:
        rep += ["", "none"]
    rep += ["", "## Refined rules"]
    for before, after in refined:
        rep += ["", f"Before: {before}", f"After:  {after}"]
    if not refined:
        rep += ["", "none"]
    rep += ["", "## Already in the base (now also cite this source)", ""]
    rep += [f"- {b}" for b in same] or ["none"]
    (base / "additions").mkdir(exist_ok=True)
    (base / "additions" / f"{vid}.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    return f"{n_new} new, {len(refined)} refined, {len(same)} gained this source, {len(new_ex)} examples ({len(unlinked)} unlinked)"


def main():
    args = [a for a in sys.argv[1:] if a != "--allow-unlinked"]
    allow_unlinked = "--allow-unlinked" in sys.argv
    if len(args) < 3 or args[0] not in ("prepare", "apply", "report"):
        sys.exit(__doc__)
    cmd, base, vid = args[0], pathlib.Path(args[1]), args[2]
    if cmd == "report":
        print("report rewritten:", write_report(base, vid)); return
    kfile, snap = base / "knowledge.md", base / f"knowledge.pre-add-{vid}.md"
    if cmd == "prepare":
        if snap.exists():
            sys.exit(f"{snap.name} already exists: this source was prepared before. Delete it only if no delta used it.")
        shutil.copyfile(kfile, snap)
        n = sum(1 for l in snap.read_text(encoding="utf-8").splitlines() if ITEM.match(l))
        print(f"frozen copy: {snap} ({n} items). The delta's K numbers are line numbers of this file.")
        return
    if len(args) != 4:
        sys.exit(__doc__)
    delta = pathlib.Path(args[3]).read_text(encoding="utf-8").splitlines()
    if not snap.exists():
        sys.exit(f"missing {snap.name}: run 'prepare' first")
    if snap.read_bytes() != kfile.read_bytes():
        sys.exit(f"knowledge.md changed since {snap.name} was made (or this delta was already applied). Nothing done.")
    part = (base / "knowledge-parts" / f"{vid}.md").read_text(encoding="utf-8").splitlines()
    k = snap.read_text(encoding="utf-8").splitlines()
    tags = read_tags(base)
    all_ex = set(re.findall(r"^### ([\w-]+-E\d+)", (base / "examples.md").read_text(encoding="utf-8"), re.M))
    new_ex = {e for e in all_ex if e.startswith(vid + "-E")}
    picked = {l.split("\t")[0] for l in (base / "picked.tsv").read_text(encoding="utf-8").splitlines() if l.strip()}
    err = []
    if vid not in picked:
        err.append(f"{vid} is not in picked.tsv")
    if not re.search(rf"^## .*\({re.escape(vid)}\)\s*$", (base / "examples.md").read_text(encoding="utf-8"), re.M):
        err.append(f"examples.md has no section for {vid}: run build_examples.py first")
    if not delta or not re.match(rf"SOURCE:\s*{re.escape(vid)}\b", delta[0]):
        err.append(f"the delta must start with 'SOURCE: {vid} | ...'")

    # rule items of the new source's part file: every "- " line outside Worked examples
    part_items, head = {}, None
    for n, line in enumerate(part, 1):
        if line.startswith("## "):
            head = line[3:].split(":")[0].strip()
        elif line.startswith("- ") and head and not head.lower().startswith("worked examples"):
            part_items[n] = line
    k_heads = {l[3:].strip(): i for i, l in enumerate(k) if l.startswith("## ")}

    same, refine, new, section, used, shown_same = collections.OrderedDict(), {}, [], None, collections.Counter(), []
    for n, line in enumerate(delta[1:], 2):
        s = line.strip()
        if not s:
            continue
        if s in ("SAME:", "REFINE:", "NEW:"):
            section = s[:-1]; continue
        if s == "END":
            break
        if s.lower() == "none":
            continue
        m = ROW.match(s)
        if not m or section is None:
            err.append(f"delta line {n}: not '<left> <= P<n>[, P<n>] | <right>' inside SAME:/REFINE:/NEW: -> {s[:80]}"); continue
        ps = [int(p.strip()[1:]) for p in m.group("ps").split(",")]
        for p in ps:
            if p not in part_items:
                err.append(f"delta line {n}: P{p} is not a rule item line of knowledge-parts/{vid}.md")
            used[p] += 1
        left, right = m.group("left").strip(), m.group("right").strip()
        if section == "SAME":
            shown_same += [(left, p) for p in ps if ANY_MARK.search(part_items.get(p, ""))]
        else:
            need = {(vid, mark_time(i)) for p in ps for i in ANY_MARK.findall(part_items.get(p, "")) if mark_time(i) is not None}
            for sid, t in sorted(need - set(kb_marks(right))):
                err.append(f"delta line {n}: lost the screen mark [screen {sid} {stamp(t)}] of its P item(s); it goes at the end of the statement, before (src: ...)")
        if section in ("SAME", "REFINE"):
            km = re.fullmatch(r"K(\d+)", left)
            ki = int(km.group(1)) if km else 0
            old = parse_item(k[ki - 1], tags) if 0 < ki <= len(k) else None
            if not old:
                err.append(f"delta line {n}: {left} is not an item line of {snap.name}"); continue
        if section == "SAME":
            if not right.lower().startswith("ex:"):
                err.append(f"delta line {n}: SAME needs '| ex: <ids>' or '| ex: none'"); continue
            ex = ids(right[3:])
            for e in ex:
                if e not in all_ex:
                    err.append(f"delta line {n}: example {e} is not in examples.md")
            same.setdefault(ki, {"ps": [], "ex": []})
            same[ki]["ps"] += ps; same[ki]["ex"] += ex
        elif section == "REFINE":
            new_m = parse_item(right, tags)
            if not new_m:
                err.append(f"delta line {n}: the replacement is not '- [tag] statement (src: ...) [ex: ...]'"); continue
            if ki in refine:
                err.append(f"delta line {n}: K{ki} is refined twice"); continue
            if (new_m["tag"] or None) != (old["tag"] or None):
                err.append(f"delta line {n}: K{ki} tag changed from {old['tag']} to {new_m['tag']}")
            lost = set(ids(old["src"])) - set(ids(new_m["src"]))
            if lost:
                err.append(f"delta line {n}: K{ki} lost source(s) {sorted(lost)}")
            if vid not in ids(new_m["src"]):
                err.append(f"delta line {n}: K{ki} replacement does not cite {vid}")
            lost = set(ids(old["ex"])) - set(ids(new_m["ex"]))
            if lost:
                err.append(f"delta line {n}: K{ki} lost example link(s) {sorted(lost)}")
            for e in ids(new_m["ex"]):
                if e not in all_ex:
                    err.append(f"delta line {n}: example {e} is not in examples.md")
            for sid, t in sorted(set(kb_marks(old["body"])) - set(kb_marks(new_m["body"]))):
                err.append(f"delta line {n}: K{ki} lost its screen mark [screen {sid} {stamp(t)}]")
            if new_m["body"].strip() == old["body"].strip():
                err.append(f"delta line {n}: K{ki} statement is unchanged: that is SAME, not REFINE")
            refine[ki] = {"ps": ps, "line": right, "old": k[ki - 1]}
        else:
            new_m = parse_item(right, tags)
            if not new_m:
                err.append(f"delta line {n}: the new item is not '- [tag] statement (src: ...) [ex: ...]'"); continue
            if left not in k_heads or left == "Unlinked examples":
                err.append(f"delta line {n}: heading '{left}' is not in knowledge.md (headings: {', '.join(h for h in k_heads if h != 'Unlinked examples')})"); continue
            if ids(new_m["src"]) != [vid]:
                err.append(f"delta line {n}: a NEW item cites only {vid}, got ({new_m['src']})")
            if tags not in ("any", None) and (new_m["tag"] or None) not in tags:
                err.append(f"delta line {n}: tag {new_m['tag']} is not one of the base's tags")
            for e in ids(new_m["ex"]):
                if e not in all_ex:
                    err.append(f"delta line {n}: example {e} is not in examples.md")
            new.append({"head": left, "ps": ps, "line": right})
    if not any(l.strip() == "END" for l in delta):
        err.append("the delta has no END line: it was cut off")
    both = set(same) & set(refine)
    if both:
        err.append(f"in both SAME and REFINE (put the example links in the REFINE line): {', '.join('K%d' % x for x in sorted(both))}")
    missing = [p for p in part_items if p not in used]
    if missing:
        err.append(f"{len(missing)} rule item(s) of the part file are used by no delta line: " + ", ".join(f"P{p}" for p in missing))

    # build the new knowledge.md
    out = list(k)
    for ki, v in same.items():
        if ki in refine:
            continue
        m = parse_item(k[ki - 1], tags)
        src = ids(m["src"]); ex = ids(m["ex"])
        src += [vid] if vid not in src else []
        ex += [e for e in dict.fromkeys(v["ex"]) if e not in ex]
        out[ki - 1] = fmt(m["tag"], m["body"], src, ex)
    for ki, v in refine.items():
        out[ki - 1] = v["line"]
    inserts = collections.defaultdict(list)       # index in out after which the new lines go
    for item in new:
        h = k_heads[item["head"]]
        end = next((i for i in range(h + 1, len(k)) if k[i].startswith("## ") or k[i].strip() == "END"), len(k))
        last = max((i for i in range(h + 1, end) if k[i].startswith("- ") or k[i].startswith("  ")), default=None)
        inserts[last if last is not None else h].append((item["line"], last is None))
    for i in sorted(inserts, reverse=True):
        lines = [l for l, _ in inserts[i]]
        if inserts[i][0][1]:                       # empty heading: keep a blank line after the heading
            lines = [""] + lines
        out[i + 1:i + 1] = lines
    text = "\n".join(out)
    linked = set(EXID.findall(" ".join(l for l in out if ITEM.match(l))))
    unlinked = sorted(new_ex - linked, key=lambda e: int(e.rsplit("E", 1)[1]))
    if unlinked and not allow_unlinked:
        err.append(f"{len(unlinked)} example(s) of {vid} are linked by no item: {', '.join(unlinked)}. "
                   "Link each to the rule it shows, or pass --allow-unlinked to list them under '## Unlinked examples'.")
    if err:
        print(f"DELTA NOT APPLIED, {len(err)} problem(s):")
        for e in err:
            print("  -", e)
        sys.exit(1)
    if unlinked:
        m = re.search(r"^## Unlinked examples[ \t]*\n(?P<body>.*?)(?=^END\s*$|\Z)", text, re.M | re.S)
        if not m:
            sys.exit("knowledge.md has no '## Unlinked examples' section to list the unlinked examples in")
        have = EXID.findall(m.group("body"))
        text = text[:m.start("body")] + "\n" + ", ".join(have + unlinked) + "\n\n" + text[m.end("body"):]
    kfile.write_text(text.rstrip("\n") + "\n", encoding="utf-8")

    counts = write_report(base, vid)
    print(f"applied: {counts}. Report: {base / 'additions' / (vid + '.md')}")
    if shown_same:
        print(f"check by hand: {len(shown_same)} SAME pair(s) whose new rule rests on the screen. When the old rule lacks a detail the screen shows, "
              "that detail is now in no rule: add it, with its mark, as a review fix")
        for kn, p in shown_same:
            print(f"  P{p}: {part_items[p][2:]}\n    {kn}: {k[int(kn[1:]) - 1][2:]}")
    folded = [i for i in new if len(i["ps"]) > 1]
    if folded:
        print(f"check by hand: {len(folded)} NEW line(s) fold {sum(len(i['ps']) for i in folded)} rule items of the part file "
              "into one; each must carry every concrete detail of the items it folds: "
              + "; ".join("+".join(f"P{p}" for p in i["ps"]) for i in folded))


main()

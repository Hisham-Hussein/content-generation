"""Handle the frames of a watched video: prepare reader batches, join the screen record.

  python3 -I screen_frames.py take <base_dir> <id> <watch report> <lists dir> [--per 25]
      Copies the frames a saved watch.py report lists to screen/<id>/HH-MM-SS.jpg (the first of several in one second)
      and writes one reader list per batch: <lists dir>/<id>-frames-NN.txt, a line per frame:
      time | image path | what is said around it.
      Then prints every gap of more than 60 seconds between two frames: nothing shown there reaches the base.

  python3 -I screen_frames.py join <base_dir> <id> <reader output> [<reader output> ...]
      Checks that the batches describe every frame exactly once and no moment that is not a frame,
      then writes screen/<id>.md. Frames marked "- Shows: nothing" are left out (prune deletes their images).
      Nothing is written when a check fails.

  python3 -I screen_frames.py cited <base_dir> <id>      the frames quoted by the rules, the examples or knowledge.md
  python3 -I screen_frames.py uncited <base_dir> <id>    the record's blocks that no rule or example quotes
  python3 -I screen_frames.py prune <base_dir> <id>      deletes the images of uncited frames; the record keeps its text
"""
import re, sys, html, shutil, pathlib
sys.dont_write_bytecode = True          # no __pycache__ in the skill folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from screen_record import TIME, secs, stamp, blocks, kb_marks, mark_time, ANY_MARK


def opt(args, name, default):
    if name in args:
        i = args.index(name); v = int(args[i + 1]); del args[i:i + 2]
        return v
    return default


def captions(base, vid):
    """(second, words) of every new caption line, without the rolling repeats."""
    files = sorted((base / "raw").glob(f"{vid}.*.vtt"), key=lambda p: ("-orig" not in p.name, p.name))     # only a hint for the reader
    out, now, prev = [], 0, None
    for line in files[0].read_text(encoding="utf-8").splitlines() if files else []:
        m = re.match(r"(?:(\d+):)?(\d\d):(\d\d)[.,]\d+ -->", line)
        if m:
            now = int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)); continue
        line = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", line))).strip()
        if line and line != prev and not line.startswith(("WEBVTT", "Kind:", "Language:")):
            out.append((now, line)); prev = line
    return out


def take(base, vid, report, lists, per):
    found = {}
    for m in re.finditer(rf"^- `(.+?\.jpg)` \(t=({TIME}), ", report.read_text(encoding="utf-8"), re.M):
        found.setdefault(secs(m.group(2)), pathlib.Path(m.group(1)))     # one frame per second is enough
    if not found: sys.exit(f"{report} lists no frames")
    gone = [str(p) for p in found.values() if not p.exists()]
    if gone: sys.exit(f"{len(gone)} listed frame(s) are not on disk, first: {gone[0]}")
    if (base / "screen" / f"{vid}.md").exists(): sys.exit(f"screen/{vid}.md already exists: this video was watched before")
    kept = sorted(found)
    folder = base / "screen" / vid
    if folder.exists(): shutil.rmtree(folder)
    folder.mkdir(parents=True); lists.mkdir(parents=True, exist_ok=True)
    for old in lists.glob(f"{vid}-frames-*.txt"): old.unlink()
    said, rows = captions(base, vid), []
    for i, t in enumerate(kept):
        dst = folder / f"{stamp(t, '-')}.jpg"
        shutil.copyfile(found[t], dst)
        end = kept[i + 1] if i + 1 < len(kept) else t + 30
        words = " ".join(w for s, w in said if t - 4 <= s < max(end, t + 4)).split()
        rows.append(f"{stamp(t)} | {dst.resolve()} | said: {' '.join(words[:80])}")
    n = 0
    for n, i in enumerate(range(0, len(rows), per), 1):
        (lists / f"{vid}-frames-{n:02d}.txt").write_text("\n".join(rows[i:i + per]) + "\n", encoding="utf-8")
    print(f"{len(kept)} frames in screen/{vid}/ | {n} reader list(s) in {lists}")
    rows = dict(l.split("\t")[:2] for l in (base / "durations.tsv").read_text().splitlines() if "\t" in l) if (base / "durations.tsv").exists() else {}
    end = int(float(rows.get(vid, kept[-1])))
    gaps = [(a, b) for a, b in zip([0] + kept, kept + [end]) if b - a > 60]
    if gaps:
        print(f"{len(gaps)} gap(s) over 60 s without a frame, {sum(b - a for a, b in gaps) / 60:.0f} of {end / 60:.0f} min: " + ", ".join(f"{stamp(a)}-{stamp(b)}" for a, b in gaps))


def join(base, vid, files):
    folder = base / "screen" / vid
    have = {secs(p.stem.replace("-", ":")): p for p in folder.glob("*.jpg")}
    got, err = {}, []
    for f in files:
        text = f.read_text(encoding="utf-8")
        if not re.match(rf"SOURCE:\s*{re.escape(vid)}(?![\w-])", text): err.append(f"{f.name} does not start with 'SOURCE: {vid} | ...'")
        for t, bs in blocks(text).items(): got.setdefault(t, []).extend(bs)
    for t, bs in sorted(got.items()):
        if t not in have: err.append(f"{stamp(t)} is not a frame of this video")
        if len(bs) > 1: err.append(f"{stamp(t)} is described twice")
        if not re.match(r"- Shows:\s*\S", "\n".join(bs[0]).strip()): err.append(f"{stamp(t)} does not start with a '- Shows:' line")
    missing = [t for t in sorted(have) if t not in got]
    if missing: err.append(f"{len(missing)} frame(s) have no block: {', '.join(map(stamp, missing))}")
    if err:
        print(f"NOT JOINED, {len(err)} problem(s):"); [print("  -", e) for e in err]
        sys.exit(1)
    listf = next((f for f in (base / "sources.tsv", base / "videos.tsv") if f.exists()), None)      # older bases keep videos.tsv
    title = next((l.split("\t")[1].strip() for l in (listf.read_text(encoding="utf-8").splitlines() if listf else []) if l.startswith(vid + "\t")), vid)
    out, blank = [f"SOURCE: {vid} | {title}"], 0
    for t, bs in sorted(got.items()):
        body = "\n".join(bs[0]).strip()
        if re.fullmatch(r"- Shows:\s*nothing\.?(\s*- Text:\s*)?", body, re.I): blank += 1; continue
        out.append(f"\n## {stamp(t)}\n- Frame: screen/{vid}/{have[t].name}\n{body}")
    (base / "screen" / f"{vid}.md").write_text("\n".join(out) + "\nEND\n", encoding="utf-8")
    print(f"screen/{vid}.md: {len(got) - blank} moments, {blank} frame(s) with nothing to record left out")


def quoted(base, vid):
    used = set()
    for sub in ("knowledge-parts", "examples"):
        f = base / sub / f"{vid}.md"
        if f.exists(): used |= {mark_time(i) for i in ANY_MARK.findall(f.read_text(encoding="utf-8"))} - {None}
    if (base / "knowledge.md").exists():          # a review fix can add a mark the per-source files do not have
        used |= {t for sid, t in kb_marks((base / "knowledge.md").read_text(encoding="utf-8")) if sid == vid}
    return used


def main():
    a = sys.argv[1:]
    per = opt(a, "--per", 25)
    if len(a) < 3 or a[0] not in ("take", "join", "cited", "uncited", "prune"): sys.exit(__doc__)
    cmd, base, vid, rest = a[0], pathlib.Path(a[1]), a[2], [pathlib.Path(x) for x in a[3:]]
    if cmd == "take":
        if len(rest) != 2: sys.exit(__doc__)
        take(base, vid, *rest, per); return
    if cmd == "join":
        if not rest: sys.exit(__doc__)
        join(base, vid, rest); return
    rec, used, folder = base / "screen" / f"{vid}.md", quoted(base, vid), base / "screen" / vid
    if not rec.exists(): sys.exit(f"no screen/{vid}.md: this video was not watched")
    if cmd == "cited":
        for t in sorted(used): print(stamp(t), folder / f"{stamp(t, '-')}.jpg")
    elif cmd == "uncited":
        left = [(t, " ".join(l for l in b[0] if not l.startswith("- Frame:"))) for t, b in sorted(blocks(rec.read_text(encoding="utf-8")).items()) if t not in used]
        for t, body in left: print(stamp(t), "", " ".join(body.split())[:220])
        print(f"{len(left)} moment(s) of the screen record are quoted by no rule or example")
    else:
        gone = [p for p in folder.glob("*.jpg") if secs(p.stem.replace("-", ":")) not in used]
        for p in gone: p.unlink()
        print(f"deleted {len(gone)} uncited image(s), kept {len(list(folder.glob('*.jpg')))}")


main()

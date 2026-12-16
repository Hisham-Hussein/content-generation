"""Download YouTube auto-captions into <base_dir>/raw/ and write clean text to <base_dir>/transcripts/.

For each video id: skips the download when raw/ already has its captions (raw files are never
overwritten), prefers the creator's own "<lang>" captions when they reach the end of the video, then the machine "<lang>-orig" track, then any "<lang>", converts with vtt2txt.py, and compares
the last caption time with the video's length so a cut-off transcript is caught.
Usage: python3 -I fetch_transcripts.py <base_dir> [--lang en] <video_id> [<video_id> ...]
Prints one line per video: id, track used, words, and how much of the runtime the captions cover.
Runtimes in seconds are kept in <base_dir>/durations.tsv.
When YouTube refuses the connection (429, "not a bot") it prints REFUSED BY YOUTUBE and asks for no further video:
that says nothing about whether captions exist.
Exit code 1 if any video was refused, has no captions or covers less than 95% of its runtime.
"""
import re, sys, time, pathlib, subprocess
args = sys.argv[1:]
lang = "en"
if "--lang" in args:
    i = args.index("--lang"); lang = args[i + 1]; del args[i:i + 2]
base, ids = pathlib.Path(args[0]), args[1:]
raw, out = base / "raw", base / "transcripts"
raw.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
vtt2txt = pathlib.Path(__file__).with_name("vtt2txt.py")
dur_file = base / "durations.tsv"
durs = dict(l.split("\t")[:2] for l in dur_file.read_text().splitlines() if "\t" in l) if dur_file.exists() else {}

def pick(vid):
    orig, plain = raw / f"{vid}.{lang}-orig.vtt", raw / f"{vid}.{lang}.vtt"
    if plain.exists() and (not orig.exists() or written(plain) and whole(plain, vid)): return plain
    return orig if orig.exists() else None

def last_cue(f):
    cues = re.findall(r"--> (\d+):(\d\d):(\d\d)", f.read_text(encoding="utf-8"))
    return max(int(h) * 3600 + int(m) * 60 + int(s) for h, m, s in cues) if cues else 0

def whole(f, vid):
    """The creator's captions reach the end of the video; partial ones lose to the machine track."""
    return not durs.get(vid) or last_cue(f) >= 0.95 * float(durs[vid])

def written(f):
    """Captions the creator wrote: machine captions carry word timings (<c>), and these spell names right."""
    return "<c>" not in f.read_text(encoding="utf-8")

def download(vid):
    cmd = ["yt-dlp", "--no-update", "-q", "--skip-download", "--write-auto-subs", "--sub-langs", f"{lang}-orig,{lang}",
           "--sub-format", "vtt", "--sleep-subtitles", "5", "--no-simulate", "--print", "%(duration)s",
           "-o", str(raw / "%(id)s.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    d = r.stdout.strip().splitlines()
    if d and d[-1].replace(".", "").isdigit(): durs[vid] = d[-1]
    return r

REFUSED = re.compile(r"HTTP Error 429|not a bot", re.I)
failed, stop = [], False
for n, vid in enumerate(ids):
    if not pick(vid):
        if stop: failed.append(vid); print(f"{vid}\tNOT ASKED FOR: YouTube refused an earlier video"); continue
        r = download(vid)
        if not pick(vid) and "not a bot" not in r.stderr:      # a passing 429 or network error: wait, then try once more
            time.sleep(30); r = download(vid)
        if n < len(ids) - 1: time.sleep(3)
    f = pick(vid)
    if not f and REFUSED.search(r.stderr):
        stop = True; failed.append(vid); print(f"{vid}\tREFUSED BY YOUTUBE (not a missing track)\t{r.stderr.strip()[-200:]}"); continue
    if not f:
        failed.append(vid); print(f"{vid}\tNO CAPTIONS in '{lang}'\t{(r.stderr or '').strip()[-200:]}"); continue
    conv = subprocess.run([sys.executable, "-I", str(vtt2txt), str(f), str(out / f"{vid}.txt")], capture_output=True, text=True)
    words = int(re.search(r"(\d+) words", conv.stdout).group(1))
    last = last_cue(f)
    dur = float(durs.get(vid, 0))
    cover = f"{100 * last / dur:.0f}% of {dur / 60:.0f} min" if dur else "runtime unknown"
    track = "orig" if f.name.endswith("-orig.vtt") else f"{lang} (the creator's own)" if (raw / f"{vid}.{lang}-orig.vtt").exists() else f"{lang} (no {lang}-orig track)"
    low = bool(dur) and last / dur < 0.95
    if low: failed.append(vid)
    print(f"{vid}\t{track}\t{words} words\tcaptions cover {cover}{'  <-- CUT OFF' if low else ''}")
dur_file.write_text("".join(f"{k}\t{v}\n" for k, v in durs.items()))
sys.exit(1 if failed else 0)

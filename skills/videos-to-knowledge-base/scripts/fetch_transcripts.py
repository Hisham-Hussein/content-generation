"""Download YouTube auto-captions into <base_dir>/raw/ and write clean text to <base_dir>/transcripts/.

For each video id: skips the download when raw/ already has its captions (raw files are never
overwritten), prefers the "<lang>-orig" track over "<lang>", converts with vtt2txt.py, and compares
the last caption time with the video's length so a cut-off transcript is caught.
Usage: python3 -I fetch_transcripts.py <base_dir> [--lang en] <video_id> [<video_id> ...]
Prints one line per video: id, track used, words, and how much of the runtime the captions cover.
Runtimes in seconds are kept in <base_dir>/durations.tsv.
Exit code 1 if any video has no captions or covers less than 95% of its runtime.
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
    for name in (f"{vid}.{lang}-orig.vtt", f"{vid}.{lang}.vtt"):
        if (raw / name).exists(): return raw / name
    return None

def download(vid):
    cmd = ["yt-dlp", "--no-update", "-q", "--skip-download", "--write-auto-subs", "--sub-langs", f"{lang}-orig,{lang}",
           "--sub-format", "vtt", "--sleep-subtitles", "5", "--no-simulate", "--print", "%(duration)s",
           "-o", str(raw / "%(id)s.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    d = r.stdout.strip().splitlines()
    if d and d[-1].replace(".", "").isdigit(): durs[vid] = d[-1]
    return r

failed = []
for n, vid in enumerate(ids):
    if not pick(vid):
        r = download(vid)
        if not pick(vid):                      # usually HTTP 429: wait, then try once more
            time.sleep(30); r = download(vid)
        if n < len(ids) - 1: time.sleep(3)
    f = pick(vid)
    if not f:
        failed.append(vid); print(f"{vid}\tNO CAPTIONS in '{lang}'\t{(r.stderr or '').strip()[-200:]}"); continue
    conv = subprocess.run([sys.executable, "-I", str(vtt2txt), str(f), str(out / f"{vid}.txt")], capture_output=True, text=True)
    words = int(re.search(r"(\d+) words", conv.stdout).group(1))
    cues = re.findall(r"--> (\d+):(\d\d):(\d\d)", f.read_text(encoding="utf-8"))
    last = max(int(h) * 3600 + int(m) * 60 + int(s) for h, m, s in cues) if cues else 0
    dur = float(durs.get(vid, 0))
    cover = f"{100 * last / dur:.0f}% of {dur / 60:.0f} min" if dur else "runtime unknown"
    track = "orig" if f.name.endswith("-orig.vtt") else f"{lang} (no {lang}-orig track)"
    low = bool(dur) and last / dur < 0.95
    if low: failed.append(vid)
    print(f"{vid}\t{track}\t{words} words\tcaptions cover {cover}{'  <-- CUT OFF' if low else ''}")
dur_file.write_text("".join(f"{k}\t{v}\n" for k, v in durs.items()))
sys.exit(1 if failed else 0)

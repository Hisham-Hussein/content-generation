"""Bring a written source (PDF, EPUB, Markdown or plain text) into a base as one or more sources.

  python3 -I ingest_text.py <base_dir> <file> --id <id> [--title "<title>"] --list
      Shows how the file would be split, with word counts, and writes nothing.

  python3 -I ingest_text.py <base_dir> <file> --id <id> [--title "<title>"]
                            [--whole | --only "5-12,14" | --pages "1-30=Title; 31-64=Title"]
      Copies the original to raw/<id>.<ext> (never edited afterwards), writes the clean text of each
      part to transcripts/<part id>.txt, a location map to transcripts/<part id>.map.tsv, and adds
      one row per part to sources.tsv (id, title, kind, where it came from).

How a file is split into sources:
  - EPUB: one source per chapter, from the book's own table of contents. Front and back matter
    (cover, copyright, contents, dedication, index, notes, bibliography ...) and parts under 300
    words are left out unless --only names them.
  - PDF: one source, or one per top-level bookmark when the PDF has bookmarks and is over 25,000
    words. --pages splits it by page ranges you give. --whole forces one source.
  - Markdown: one source, or one per top-level "# " heading when over 25,000 words.
  - Plain text: one source.
Part ids are <id>-01, <id>-02, ... in reading order; an unsplit file keeps <id>.

Cleaning: PDF lines that repeat at the top or bottom of most pages (running headers, footers,
page numbers) are dropped and words hyphenated across a line break are joined. Nothing else is
reworded: the text stays the author's, so quotes can be checked against it.

The location map lists, for the word a page or heading starts at, a label such as "p. 12" or
"Chapter 3 > The Rule of Reciprocation". find_in_transcript.py prints that label with each hit.
"""
import re, sys, html, shutil, zipfile, pathlib, textwrap, posixpath, collections
from html.parser import HTMLParser

LIMIT = 25000
MATTER = re.compile(r"^\s*(cover|title\s*page|half\s*title|copyright|contents|table of contents|dedication|epigraph|"
                    r"acknowledge?ments?|about the (author|publisher)|also by|index|notes|endnotes|references|bibliography|"
                    r"praise|credits|permissions|colophon|newsletter|further reading)\b", re.I)


def norm_ws(s):
    return re.sub(r"\s+", " ", html.unescape(s).replace("\xa0", " ")).strip()


class Blocks(HTMLParser):
    """HTML -> list of (kind, text): kind is 'h' for a heading, 'p' for any other block of text."""
    BLOCK = {"p", "div", "li", "blockquote", "tr", "section", "article", "br", "h1", "h2", "h3", "h4", "h5", "h6", "dd", "dt", "figcaption", "pre"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.buf, self.skip, self.head = [], [], 0, False

    def flush(self):
        t = norm_ws("".join(self.buf)); self.buf = []
        if t:
            self.out.append(("h" if self.head else "p", t))

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "head"):
            self.skip += 1
        if tag in self.BLOCK:
            self.flush(); self.head = bool(re.fullmatch(r"h[1-6]", tag))

    def handle_endtag(self, tag):
        if tag in ("script", "style", "head"):
            self.skip = max(0, self.skip - 1)
        if tag in self.BLOCK:
            self.flush(); self.head = False

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)


def html_blocks(text):
    p = Blocks(); p.feed(text); p.flush()
    return p.out


def read_epub(path):
    """-> (book title, [unit]); a unit is {'title', 'blocks': [(kind, text)]}, one per table-of-contents entry."""
    z = zipfile.ZipFile(path)
    names = set(z.namelist())
    if "META-INF/encryption.xml" in names:
        enc = z.read("META-INF/encryption.xml").decode("utf-8", "replace")
        locked = [u for u in re.findall(r'URI="([^"]+)"', enc) if not re.search(r"\.(otf|ttf|woff2?)$", u, re.I)]
        if locked:
            sys.exit("This EPUB is copy-protected (DRM): its text is encrypted and cannot be read. Nothing done.")
    opf_path = re.search(r'full-path="([^"]+)"', z.read("META-INF/container.xml").decode()).group(1)
    opf = z.read(opf_path).decode("utf-8", "replace")
    root = posixpath.dirname(opf_path)
    tm = re.search(r"<dc:title[^>]*>([^<]+)", opf)
    items = {}
    for m in re.finditer(r"<item\b[^>]*>", opf):
        i, h = re.search(r'\bid="([^"]+)"', m.group(0)), re.search(r'\bhref="([^"]+)"', m.group(0))
        if i and h:
            items[i.group(1)] = posixpath.normpath(posixpath.join(root, html.unescape(h.group(1))))
    spine = [items[i] for i in re.findall(r'<itemref\b[^>]*idref="([^"]+)"', opf) if i in items]
    # table of contents: file -> first title pointing at it (EPUB 2 toc.ncx, else EPUB 3 nav)
    toc = collections.OrderedDict()
    ncx = next((n for n in names if n.lower().endswith(".ncx")), None)
    if ncx:
        t = z.read(ncx).decode("utf-8", "replace")
        for m in re.finditer(r"(?s)<navPoint\b.*?<text>(.*?)</text>.*?<content\b[^>]*src=\"([^\"]+)\"", t):
            f = posixpath.normpath(posixpath.join(posixpath.dirname(ncx), html.unescape(m.group(2)).split("#")[0]))
            toc.setdefault(f, norm_ws(re.sub(r"<[^>]+>", "", m.group(1))))
    else:
        nav = next((p for p in items.values() if p in names and b"epub:type=\"toc\"" in z.read(p)), None)
        if nav:
            for m in re.finditer(r'(?s)<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', z.read(nav).decode("utf-8", "replace")):
                f = posixpath.normpath(posixpath.join(posixpath.dirname(nav), html.unescape(m.group(1)).split("#")[0]))
                toc.setdefault(f, norm_ws(re.sub(r"<[^>]+>", "", m.group(2))))
    units = []
    for f in spine:
        if f not in names:
            continue
        blocks = html_blocks(z.read(f).decode("utf-8", "replace"))
        if f in toc or not units:
            first_h = next((t for k, t in blocks if k == "h"), None)
            units.append({"title": toc.get(f) or first_h or posixpath.basename(f), "blocks": blocks})
        else:                                   # a file with no contents entry continues the chapter before it
            units[-1]["blocks"] += blocks
    return (norm_ws(tm.group(1)) if tm else path.stem), units


def read_pdf(path):
    """-> ([page text], [(level-1 bookmark title, first page index)])"""
    try:
        import fitz
        doc = fitz.open(str(path))
        pages = [p.get_text() for p in doc]
        marks = [(t, p - 1) for lvl, t, p in doc.get_toc() if lvl == 1 and p >= 1]
    except ImportError:
        import subprocess
        pages = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True, check=True).stdout.split("\f")
        marks = []
    if sum(len(p.split()) for p in pages) < 50 * max(1, len(pages)) / 5:
        sys.exit("This PDF has almost no text layer (it is probably scanned images). It needs OCR first. Nothing done.")
    return pages, marks


def clean_pdf_pages(pages):
    """Drop running headers/footers; return one list of lines per page."""
    lines = [[l.strip() for l in p.splitlines() if l.strip()] for p in pages]
    key = lambda l: re.sub(r"\d+", "#", l.lower())
    seen = collections.Counter()
    for pl in lines:
        for l in set(map(key, pl[:4] + pl[-3:])):
            seen[l] += 1
    drop = {l for l, n in seen.items() if len(pages) >= 4 and n >= 0.6 * len(pages)}
    out = [[l for i, l in enumerate(pl) if not ((i < 4 or i >= len(pl) - 3) and key(l) in drop)] for pl in lines]
    return out, sorted(drop)


def join_lines(lines):
    text = ""
    for l in lines:
        if text.endswith("-") and re.search(r"[a-z]-$", text) and l[:1].islower():
            text = text[:-1] + l                 # a word hyphenated across the line break
        else:
            text += (" " if text else "") + l
    return text


def build(segments):
    """segments: [(label or None, text)] -> (wrapped text, [(word index, label)], word count)"""
    words, marks = [], []
    for label, text in segments:
        w = text.split()
        if label and w and (not marks or marks[-1][1] != label):
            marks.append((len(words), label))
        words += w
    return textwrap.fill(" ".join(words), 100, break_long_words=False, break_on_hyphens=False) + "\n", marks, len(words)


def parse_ranges(s, n):
    keep = set()
    for part in s.split(","):
        a, _, b = part.strip().partition("-")
        keep |= set(range(int(a), int(b or a) + 1))
    bad = [k for k in keep if not 1 <= k <= n]
    if bad:
        sys.exit(f"--only names part(s) {sorted(bad)} but there are {n}")
    return keep


def main():
    a = sys.argv[1:]
    opt = {}
    for flag in ("--id", "--title", "--only", "--pages"):
        if flag in a:
            i = a.index(flag); opt[flag] = a[i + 1]; del a[i:i + 2]
    listing, whole = "--list" in a, "--whole" in a
    a = [x for x in a if x not in ("--list", "--whole")]
    if len(a) != 2 or "--id" not in opt or not re.fullmatch(r"[A-Za-z0-9][\w-]*", opt["--id"]):
        sys.exit(__doc__ + "\n--id is required: letters, digits, '-' and '_' only.")
    base, src, sid = pathlib.Path(a[0]), pathlib.Path(a[1]), opt["--id"]
    ext = src.suffix.lower()
    parts = []                                   # [{'title', 'segments': [(label, text)], 'keep': bool, 'why': str}]
    if ext == ".epub":
        book, units = read_epub(src)
        title = opt.get("--title") or book
        for u in units:
            segs, label = [], u["title"]
            for kind, text in u["blocks"]:
                if kind == "h" and norm_ws(text).lower() != u["title"].lower():
                    label = f"{u['title']} > {text}"
                segs.append((label, text))
            n = sum(len(t.split()) for _, t in segs)
            why = "front or back matter" if MATTER.match(u["title"]) else ("under 300 words" if n < 300 else "")
            parts.append({"title": u["title"], "segments": segs, "keep": not why, "why": why})
        kind = "epub"
    elif ext == ".pdf":
        pages, marks = read_pdf(src)
        cleaned, dropped = clean_pdf_pages(pages)
        title = opt.get("--title") or src.stem
        total = sum(len(" ".join(p).split()) for p in cleaned)
        if "--pages" in opt:
            ranges = []
            for chunk in opt["--pages"].split(";"):
                r, _, t = chunk.strip().partition("=")
                x, _, y = r.strip().partition("-")
                ranges.append((int(x) - 1, int(y or x), t.strip() or f"pages {r.strip()}"))
        elif marks and total > LIMIT and not whole:
            ranges = [(p, (marks[i + 1][1] if i + 1 < len(marks) else len(pages)), t) for i, (t, p) in enumerate(marks)]
            if marks[0][1] > 0:
                ranges.insert(0, (0, marks[0][1], "Front matter"))
        else:
            ranges = [(0, len(pages), title)]
        for x, y, t in ranges:
            segs = [(f"p. {i + 1}", join_lines(cleaned[i])) for i in range(x, min(y, len(pages))) if cleaned[i]]
            n = sum(len(s.split()) for _, s in segs)
            why = "front or back matter" if (len(ranges) > 1 and MATTER.match(t)) else ("under 300 words" if len(ranges) > 1 and n < 300 else "")
            parts.append({"title": t, "segments": segs, "keep": not why, "why": why})
        kind = "pdf"
        if dropped:
            print("dropped as running header/footer:", "; ".join(dropped)[:300])
    elif ext in (".md", ".markdown", ".txt", ".text"):
        raw = src.read_text(encoding="utf-8", errors="replace")
        title = opt.get("--title") or src.stem
        md = ext in (".md", ".markdown")
        chunks, cur, label = [], [], None
        tops = [m.group(1).strip() for m in re.finditer(r"^# (.+)$", raw, re.M)] if md else []
        split = md and len(tops) > 1 and len(raw.split()) > LIMIT and not whole
        segs, ptitle = [], title
        for para in re.split(r"\n\s*\n", raw):
            para = para.strip()
            if not para:
                continue
            h = re.match(r"(#{1,6}) +(.+)$", para.splitlines()[0]) if md else None
            if h:
                if split and len(h.group(1)) == 1:
                    if segs:
                        chunks.append((ptitle, segs))
                    segs, ptitle = [], h.group(2).strip()
                label = h.group(2).strip()
                para = "\n".join(para.splitlines()[1:]).strip()
                if not para:
                    continue
            segs.append((label, norm_ws(para)))
        chunks.append((ptitle, segs))
        if not md:                               # plain text has no headings: number the paragraphs
            chunks = [(t, [(f"para {i + 1}", s) for i, (_, s) in enumerate(sg)]) for t, sg in chunks]
        parts = [{"title": t, "segments": sg, "keep": True, "why": ""} for t, sg in chunks]
        kind = "markdown" if md else "text"
    else:
        sys.exit(f"Unsupported file type '{ext}'. Supported: .pdf .epub .md .txt")

    if "--only" in opt:
        keep = parse_ranges(opt["--only"], len(parts))
        for i, p in enumerate(parts, 1):
            p["keep"], p["why"] = i in keep, ("" if i in keep else "not in --only")
    if whole and len(parts) > 1:
        merged = [s for p in parts if p["keep"] for s in p["segments"]]
        parts = [{"title": title, "segments": merged, "keep": True, "why": ""}]
    kept = [p for p in parts if p["keep"]]
    many = len(kept) > 1 or (len(parts) > 1)
    n_kept = 0
    for i, p in enumerate(parts, 1):
        p["text"], p["marks"], p["words"] = build(p["segments"])
        if p["keep"]:
            n_kept += 1
            p["id"] = f"{sid}-{n_kept:02d}" if many else sid
    print(f"{src.name}: {len(parts)} part(s), {len(kept)} kept, {sum(p['words'] for p in kept)} words kept")
    for i, p in enumerate(parts, 1):
        big = "   <-- over 25,000 words: split it (--pages for a PDF) before reading" if p["keep"] and p["words"] > LIMIT else ""
        print(f"  {i:3d}  {p.get('id', '(left out: ' + p['why'] + ')'):<28}{p['words']:7d} words  {p['title'][:70]}{big}")
    if listing:
        print("nothing written (--list)")
        return
    if not kept:
        sys.exit("No part kept. Nothing written.")
    for d in ("raw", "transcripts"):
        (base / d).mkdir(parents=True, exist_ok=True)
    raw_copy = base / "raw" / f"{sid}{ext}"
    if not raw_copy.exists():
        shutil.copyfile(src, raw_copy)
    listf = base / "sources.tsv"
    if not listf.exists() and (base / "videos.tsv").exists():
        listf = base / "videos.tsv"              # a base made before sources.tsv keeps its list file
    have = {l.split("\t")[0] for l in listf.read_text(encoding="utf-8").splitlines()} if listf.exists() else set()
    rows = []
    for p in kept:
        (base / "transcripts" / f"{p['id']}.txt").write_text(p["text"], encoding="utf-8")
        (base / "transcripts" / f"{p['id']}.map.tsv").write_text("".join(f"{w}\t{l}\n" for w, l in p["marks"]), encoding="utf-8")
        full = p["title"] if (not many or p["title"] == title) else f"{title}: {p['title']}"
        if p["id"] not in have:
            rows.append(f"{p['id']}\t{full}\t{kind}\traw/{raw_copy.name}\n")
    with listf.open("a", encoding="utf-8") as f:
        f.writelines(rows)
    print(f"written: raw/{raw_copy.name}, {len(kept)} transcript(s) with location maps, {len(rows)} new row(s) in {listf.name}")


main()

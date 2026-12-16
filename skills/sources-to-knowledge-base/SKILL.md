---
name: sources-to-knowledge-base
description: "Use when YouTube videos (links, a playlist or a channel), course transcripts, PDFs, Markdown or text files, or a book (EPUB or PDF) should become a lessons knowledge base of precise rules backed by the source's own examples, or when a new source should be added to a base that already exists. Triggers: 'build a knowledge base from this video / course / PDF / book', 'study this creator's videos', 'which of these videos or modules are worth my time', 'add this to the <topic> base', 'what does this add to what I have', 'turn this course or book into lessons for Anki cards or for a writing skill', 'videos-to-knowledge-base', 'watch this tutorial and build a base from it'. Not for a marketing strategist's talk audited against the iSemantics strategy (ingest-marketing-master), and not for making the Anki cards themselves (source-to-anki-cards)."
---

# Sources to knowledge base

Turns messy source material into a clean, deduplicated knowledge base: precise rules, each tied to
the sources that teach it and to the source's own examples, all traceable to the original text.
Sources are YouTube videos, written transcripts and documents (PDF, Markdown, plain text) and books
(EPUB or PDF). A YouTube video can be taken from its transcript alone or also watched, so that what is only shown counts too. Two things read the result later: `source-to-anki-cards` (rules and examples become
flashcards that point back to a timestamp, page or chapter) and skills built from the base. Both can
only use what is written down exactly and can be traced, so nothing here is invented.

Invocation: `/content-generation:sources-to-knowledge-base <links | playlist | channel | files> [topic] [purpose]`

`$S` below is the path of this skill's `scripts/` folder, and `<base>` is the base's folder. Run every
script as `python3 -I $S/<script>`. Do not build skills or Anki cards in the same run.

## 1. Settle six things first

Take each from the request when it is there; ask Hisham only for what is missing, in one question.

| What | Notes |
|------|-------|
| **Base** | Read `~/knowledge-bases/INDEX.md` (no such file means no bases yet). A base on this topic exists → this run adds to it (section 6). None → new base at `~/knowledge-bases/<topic-in-kebab-case>/`. Two plausible matches, or a request to add with no match → ask. Hisham may name any other folder (the Kallaway sections live in the content-engine repo). |
| **Sources** | Videos: get each id and title with `yt-dlp --no-update --flat-playlist --print "%(id)s | %(title)s | %(duration_string)s" "<url>"`; the same command lists a playlist or a channel. Files: give each a short id in kebab-case (`cfb-1`, `influence`); a book's chapters become `<id>-01`, `<id>-02`, … More than 15 sources → show the list and ask which ones, because each source costs several reader runs. |
| **Purpose** | One or two sentences on what the base is for (who will apply it, to make what). It goes into every brief, so it decides what counts as a rule worth keeping. |
| **Tags** | Default none. Use tags only when a rule can apply in one setting and not another and the purpose needs them told apart (Kallaway: `video`, `text`, `both`). Give each tag a one-line meaning. |
| **Transcript only, or watch** | YouTube videos only. Default: transcript only. With `watch`, the skill also looks at the video's frames, so what is shown but never said (settings, code, prompts, file names, a layout) gets into the base with its own evidence (section 4c). Hisham decides; never start watching unasked. When the request does not say, read each video's title, description and chapters and ask with a recommendation per video and one reason: watch for a tutorial, build or demo done on screen; transcript for a talk, interview or advice to camera. For a playlist or channel ask once, listing the videos you would watch. Watching uses the `watch` skill at its own saved detail setting (`WATCH_DETAIL` in `~/.config/watch/.env`, normally `balanced`: up to 100 frames, so at most 4 reader runs) and downloads the video. Say that when you ask, and change the detail only when Hisham names another one. |
| **Book or not** | A book (a published non-fiction book, as EPUB or PDF) follows section 5b: its stories are summarized and the base may be at most 25% of the book's length. Videos, course transcripts and ordinary documents are not books: their examples stay verbatim and there is no size cap. A dense book (science, mathematics, programming, a reference work) is a book with `Size cap: none`; Hisham says so, never guess it from the title. |

For an existing base, purpose, tags, headings and size cap come from its `base.md` and are not asked again.

## 2. Which path

| Situation | Path |
|-----------|------|
| New base, one source | Sections 4 then 5. No pick step. |
| New base, several sources that overlap (a creator's videos on one subject, several talks or books on one subject) | Sections 4, then 4b (pick the fewest sources covering at least 90% of the ideas), then 5 on the picked sources only. |
| New base, several sources that follow one another (the modules of one course, the parts of one series) | Sections 4 then 5 on all of them: each part teaches its own material, so there is nothing to pick. When unsure whether they overlap, run 4b; a pick that keeps every source answers it. |
| New base, one book | Sections 4 then 5, with the book rules of 5b. Every chapter is used: chapters of one book are not picked among. |
| A base exists, new source(s) | Section 6: only what is new is merged in. Works the same however the base began. |

## 3. The base folder and the ground rules

```
<base>/
  base.md             purpose, tags, size cap, headings, log of runs (the base's memory: read it first)
  sources.tsv         every source considered: id<TAB>title[<TAB>kind<TAB>origin], no header row
                      (a base made before this name keeps its videos.tsv)
  picked.tsv          the sources the base is built from: id<TAB>title
  raw/                captions or original files as received; never edited
  transcripts/        clean text per source; <id>.map.tsv gives the page or heading of written sources
  durations.tsv       each video's runtime in seconds
  extraction/         per-source idea lists
  screen/<id>.md      watched videos only: what each recorded moment shows, with its exact on-screen text
  screen/<id>/        the frames that rules or examples cite, HH-MM-SS.jpg
  coverage-map.md, synthesis.md      only when sources were picked from several
  knowledge-parts/    per-source rules, each with a verbatim quote
  examples/           per-source examples;  examples.md = all of them, IDs <source>-E<n>
  knowledge.md        the merged rules: - [tag] statement (src: id, id) [ex: id-E3, ...]
  additions/<id>.md   what a source added later brought
  review-N.md, knowledge.pre-review-N.md, knowledge.pre-add-<id>.md
```

`base.md`:
```
# <Topic> knowledge base
Purpose: <one or two sentences>
Speakers: <names of speakers or authors>
Tags: none            (or: Tags: video, text, both)
Tag meanings: <tag = meaning; ...>        (only with tags)
Size cap: none        (a book: Size cap: 25%)

## Headings
## Principles: <what goes here>
...
## Worked examples: <what goes here>

## Log
- <date> created from <N> source(s): <ids>. <rules> rules, <examples> examples.
```
The scripts read the first line and the `Tags:` and `Size cap:` lines, so keep those exactly in this form.

Ground rules:
- **Roles.** You orchestrate and verify. A cheaper reader model does the heavy reading through the `opencode` skill: model `opencode-go/deepseek-v4.1-flash`, effort `low` (the delta pass in section 6 uses `high`). Load that skill and run `OPENCODE_SEAT_MODEL=opencode-go/deepseek-v4.1-flash $R check` once. If OpenCode is not ready or hits its usage limit, stop and ask Hisham; do not quietly do the reading yourself.
- **Running the reader.** Every pass is `--read`, started from `<base>`, one prompt file per run, absolute paths in every prompt. The briefs are in `references/briefs.md`: fill their slots and keep the output formats word for word, because the scripts parse them. Keep prompt files, logs and `--last-message` outputs in the session scratchpad. Run every reader pass in the background, per-source passes in parallel: a pass over a long source or a merge can take more than ten minutes. A run that ends at once with "model unavailable" was not started: run it again (it happens when several start close together, sometimes to a whole parallel batch at once, and spacing the starts does not prevent it). Check each run's exit code before saving its output.
- **Saving a pass.** `python3 -I $S/save_output.py <last-message file> <base>/<target file>`. It drops the reader's chatter and refuses output with no `END` line (saved files keep their `END` line). A refusal, or runner exit code 5, means the output was cut off: run that pass again fresh.
- **Raw first.** The captions or the original file are saved before anything is transformed, and `raw/` is never edited.
- **Nothing invented.** Every rule and example traces to a transcript or, in a watched video, to a moment of its screen record. Reader output is a claim until a script or your own check confirms it.
- **Only picked sources teach.** The base is never built from a skipped source.
- **YouTube refuses** ("429", "not a bot", or `REFUSED BY YOUTUBE` from the script) at any step, listing, captions or video: YouTube is limiting this connection, sometimes because another job here is calling it (`pgrep -ax yt-dlp` lists them). Stop every YouTube call, do not retry, and tell Hisham. It does not mean that the video has no captions, so do not offer paid transcription for it. Never sign in, pay for a download service or switch a video to transcript only without Hisham's word.
- **Spot-checking.** `python3 -I $S/find_in_transcript.py <base>/transcripts[/<id>.txt] "<phrase>" [words of context]` prints each hit with the words around it and, for a written source, its page or heading. It ignores case, punctuation and line breaks. Use it and not grep: a phrase can run across lines, and older transcripts are one very long line.

## 4. Sources, transcripts, ideas (every path)

1. **Source list and clean text.** For a new base, first write `base.md` with what is known so far (headings come in section 5).
   - **Videos.** Add `id<TAB>title<TAB>video<TAB><link>` rows to `<base>/sources.tsv` (`videos.tsv` in an older base that has no `sources.tsv`), then `python3 -I $S/fetch_transcripts.py <base> <id> [<id> ...]`. It saves the captions to `raw/`, writes `transcripts/<id>.txt`, and prints the word count and how much of the runtime the captions cover. A video reported as `NO CAPTIONS` or `CUT OFF` stops here: tell Hisham (transcribing audio costs money, so ask first). It may save both an `en-orig` and an `en` caption file; it reads `en` when the creator wrote those captions and they reach the end of the video, and `en-orig` (machine captions) otherwise. Note in the log line when it prints `no en-orig track`. For another language pass `--lang <code>`.
   - **Files (PDF, EPUB, Markdown, text).** `python3 -I $S/ingest_text.py <base> <file> --id <id> [--title "<title>"] --list` shows how the file would be split and what would be left out; the same command without `--list` writes it: the original to `raw/`, clean text to `transcripts/`, a location map beside it, and the rows in `sources.tsv`. An EPUB is split into its chapters, and its front and back matter (contents, copyright, notes, bibliography, index, acknowledgments) is left out; check the listing and correct it with `--only "<part numbers>"` when a real chapter was left out or a non-chapter kept. A part over 25,000 words is too long for one reader run: split a PDF with `--pages "1-30=Title; 31-64=Title"`; cut any other over-long file into parts at a natural break and ingest each part with its own id. (A video transcript that long is rare; tell Hisham.) The script stops on a copy-protected EPUB and on a scanned PDF with no text; tell Hisham.
2. **Idea extraction.** One reader run per source (brief 1) → `extraction/<id>.md`. You need these lists yourself: they tell you what the sources teach, which decides the headings.

### 4b. Pick the sources (new base, several overlapping sources)

3. **Coverage map.** One reader run over all extraction files (brief 2) → `coverage-map.md`.
4. **Pick.** `python3 -I $S/select_sources.py <base>/coverage-map.md <base>/sources.tsv`.
   - Its "N concepts" must equal the number of `C<n>` lines in the map. If not, fix the map's format and rerun.
   - Take the shortest prefix of the pick order that reaches at least 90%. Write `picked.tsv` (`id<TAB>title`) in `sources.tsv` order.
   - Work out the leftover concepts yourself: those no picked source teaches at the required depth, which is min(2, the best depth any source gives that concept).
   - Spot-check 5–6 concept-to-source credits in the transcripts.
5. **`synthesis.md`:** a table of what to watch or read (source, ideas it adds, cumulative %, minutes from `durations.tsv` for videos or word count for text); the leftover concepts as short bullets to read instead; the skipped sources; the checks done and not done.

With one source, one book, or the parts of one course, `picked.tsv` is every source and there is no coverage map or synthesis.

### 4c. Watch a video (only the videos Hisham chose to watch)

Do this after step 2 and, when there is a pick step, after the pick and only for picked videos; always before the headings and the knowledge pass. A video whose rules are already in `knowledge.md` from its transcript only cannot be watched afterwards: say so.

a. **Frames.** Load the `watch:watch` skill, but use only its setup check and its `watch.py`: this section replaces its steps for reading the frames, answering and cleaning up. Then, with a scratchpad folder `<work>` per video:
   ```
   python3 <watch skill>/scripts/watch.py "<link>" --resolution 1024 --no-whisper --out-dir <work> > <work>/report.md
   python3 -I $S/screen_frames.py take <base> <id> <work>/report.md <work>/lists
   ```
   Run `watch.py` in the background. Give it no `--detail`, `--timestamps` or `--fps`: its saved setting decides how many frames, and you add none. (Hisham named another detail: pass that as `--detail`.) 1024 is the width the watch skill gives for reading on-screen text. Do not open the frames it lists: `take` copies them to `screen/<id>/` and writes one list per reader run.
   - The report's `Frames:` line says how many frames were chosen. On a long video it also warns that coverage is sparse: pass that on in your report to Hisham, with the frame count, because something shown only between two frames is not in the base.
   - `take` prints the gaps of over 60 seconds. Scrolling or typing inside one program is no scene change, so a screen tutorial can have long ones. When the speaker describes something on screen during a gap (read the transcript there), ask Hisham before the screen pass: leave it, or add frames in those gaps only. Add them only on Hisham's yes: run `watch.py` again on the file it downloaded (`<work>/download/`), with a new `--out-dir`, `--timestamps <seconds, one every 20 to 30 in those gaps>` and `--max-frames <frames in the first report + number of timestamps>` (without it the added frames push out others), then `take` on the new report. With no answer possible, keep the default and name the gaps in the report.
   - `watch.py` also takes a local video file in place of the link, for when the download is refused (section 3).
b. **Screen pass.** One reader run per list (brief 9), in parallel → `save_output.py` → `<work>/out-NN.md`.
c. **Join.** `python3 -I $S/screen_frames.py join <base> <id> <work>/out-*.md` checks that every frame is described once and writes `screen/<id>.md`. On a refusal rerun the list it names.
d. **Check the reading.** Open 8 frames spread over the video, with code, numbers or settings on them, beside their blocks. Correct a wrong block by hand from its frame; rerun a list only when most of it is wrong, because a second reading makes new mistakes. Whenever anyone later finds text in a frame that the record lacks or has wrong, correct the record first, then the rule.
e. **Keys.** Look at the image of every moment whose text holds `[secret]`, and at the moments beside it: cover each key, token, password or database address with a filled box (`ffmpeg -vf drawbox=...:t=fill`, or PIL). The record hides them, the images do not, and the base is kept under git.

From here the source has two bodies of evidence. Spoken words are quoted as always; what is only on screen is quoted as `[screen 12:34] "exact text"` in the per-source files and marked `[screen <id> 12:34]` in `knowledge.md`.

## 5. Build the base (new base)

6. **Design the headings.** From the extraction lists (and the screen record of a watched video), choose 5–10 headings that fit what these sources teach, plus a final `Worked examples` heading that does not count toward the 5–10. Always include Principles, Failure modes, Process and Worked examples. Write each as `## Heading: what goes here` under `## Headings` in `base.md`. Every run uses the same headings.
   - Kallaway's hooks base, as a model: Principles: why X works (mechanisms to respect); Formulas and frameworks: named structures, every step in order, what each step must achieve; [topic-specific headings]; Failure modes: name, how to spot it, the fix; Process: step-by-step method; Worked examples: everything the source shows, verbatim, with what makes each work or fail.
7. **Knowledge pass.** With no pick step, first write `picked.tsv`: every row of `sources.tsv`, as `id<TAB>title`. Then one reader run per picked source (brief 3) → `knowledge-parts/<id>.md`. A watched video whose transcript and screen record together pass about 25,000 words (`wc -w`) is too long for one run: cut both at the same spoken break into parts below that size, run briefs 3 and 4 on each part with the same headings, then join the parts under one set of headings and number the examples through.
8. **Examples pass.** One reader run per picked source (brief 4; for a book, brief 4b), after that source's knowledge pass, since it reads the rules file → `examples/<id>.md`. Run step 9's quote and density checks on a rules file before starting its examples pass, so a redone rules file does not leave the examples pointing at rules that are gone.
9. **Verify both.** For every file in `knowledge-parts/` and `examples/`: `python3 -I $S/check_quotes.py <file> <base>/transcripts`.
   - Look up every CLOSE and MISSING quote the script prints (a quote marked `[sic-fixed]` is printed as CLOSE without being compared, so look each one up too). A quote that is in the transcript with slightly different words (a dropped filler word, a changed word): correct it to the transcript's exact words. A template with slots: accept. A quote stitched from real fragments: look up each fragment and put `...` at each gap, which the script then checks piece by piece. A quote cut short at an inner double quotation mark: change the inner marks to single quotes. Anything else is not in the transcript: remove the item.
   - In a watched video the script also prints `screen quotes: N found, M missing`. M must be 0. A screen quote must match its moment exactly, capitals, signs and punctuation included; `it is at <time>` means the time is wrong, so correct it. Text that is in no moment: open the frame; if the frame shows it, correct the record, otherwise remove the item.
   - In a watched video, read the rules that end in a spoken quote only: every name, number, code and link in the statement must have been said. One that is only on screen needs its `[screen T] "text"` as well.
   - Open the frames yourself: `python3 -I $S/screen_frames.py cited <base> <id>` lists the images that rules and examples rest on. Look at every one up to 40; beyond that, every one behind a number, setting, command or code, plus 30 others. The script only proves that a quote matches the record; this proves the record matches the video.
   - Check nothing shown was missed: `python3 -I $S/screen_frames.py uncited <base> <id>` lists the recorded moments nothing quotes. A moment that teaches something no rule holds: add the rule or example by hand with its `[screen T]` quote.
   - Find unchecked lines. In a `knowledge-parts/` file the script checks lines ending in `— "quote"`: the script lists every rule item it could not check. Each must be a template with slots; anything else has a broken ending (text after the closing quote, an unreadable character): repair the line and rerun. Worked examples items need no quote, as they are also in `examples/`. In an `examples/` file it checks each quoted span of the `- Example:`, `- Quote:` and before/after lines, so the total can exceed the number of blocks: there, make sure every block has a checked quote (a book's "Also named" block has none). Reformat or remove anything else and rerun.
   - Check the rules are not restated or fragmented: `python3 -I $S/check_size.py <base> --parts` lists each source's rule items per 1,000 words of text. Above about 20, the reader has written the same idea under several headings or split one idea into several lines: run that source's knowledge pass again, quoting the number and brief 3's "one item per idea" paragraph in the prompt, then its examples pass, and verify both again.
   - Check the examples are complete (not for a book, whose examples are chosen): compare the count with the transcript's mentions of "example", "for instance", "let's say". Where a source looks low, read those passages yourself. A missing example: add the block by hand, verbatim, at the end of the file with the next E number, or extend a block that was cut short (mark any gap with `...`), then rerun `check_quotes.py`; if several are missing, rerun the examples pass.
10. **`examples.md`.** `python3 -I $S/build_examples.py <base>`.
11. **Merge.** One reader run (brief 5) → `knowledge.md`. When the picked sources' rules files together hold more than about 900 rule items (count them after step 9), split the build: before step 10, cut `picked.tsv` down to the first sources up to that size, build `examples.md` and merge those, and get `RESULT: OK`; then bring in each remaining source with section 6 steps C–F, where step C appends it to `picked.tsv`. No review per source: one review of the whole base at the end, with brief 7. Then `python3 -I $S/check_merge.py <base>`: read each rule item it prints, and put back every screen mark it lists as lost. A repeat folded into another rule is fine; a distinct rule with no home was dropped: put a few back by hand (the statement without its quote, with `(src: <id>) [ex: none]`, under its heading), and rerun the merge only when many are missing, because a rerun drops different ones. Then `python3 -I $S/check_knowledge.py <base>`: it must end `RESULT: OK` with `never linked: []`. If not, give the reader the check output and rerun the merge, or fix small gaps by hand. An example may sit under `## Unlinked examples` only after you or the review have confirmed in the transcript that it illustrates no rule (a view count, a remark about the speaker); the check then ends `RESULT: OK (with declared unlinked examples)`.
12. **Independent review** (section 7), then finish (section 8).

### 5b. A book

A non-fiction book is mostly stories, studies and repetition around a small number of ideas, so copying every example verbatim would give a base nearly as long as the book. For a book:

- **The cap.** Rules plus examples may be at most 25% of the book's text as ingested (front and back matter already removed). It is a ceiling, not a target: a repetitive book that comes out at 10% is right at 10%, and nothing is padded. `Size cap: 25%` in `base.md`; `Size cap: none` for a dense book.
- **Rules stay complete.** One line each, as for any source. Tell the knowledge pass the chapter's word count and that its rules should take well under a tenth of it (brief 3's book line), because the rules of a video base alone run to about a quarter of the source. A short chapter (an introduction, an epilogue) may run higher; what counts is the book's total.
- **Examples are summarized, and chosen.** Brief 4b: each story or study becomes a two- or three-sentence summary in plain words plus one short verbatim quote that anchors it to the page and can be checked. A rule taught through stories keeps its one or two strongest; any further ones are only named, in one "Also named" block per rule. Many rules have no story of their own and end `[ex: none]`, which is right for a book. The budget in the prompt is about 10% of the chapter, and it is a limit, not a length to reach.
- **Measure before the merge.** After step 9 and before `examples.md` is built: `python3 -I $S/check_size.py <base> --parts` (add `--prefix <book id>` when the base also holds other sources). It estimates the merged size from the per-chapter files. Over the cap → have the reader redo the examples pass for the chapters with the highest share in the per-source table, with a word budget stated in the prompt, and verify those files again. Trim here, while example IDs are not yet linked from anywhere. Never delete a distinct rule to fit. If the rules alone are over the cap, stop and tell Hisham: that book is denser than the cap assumes.
- **Measure again** after the merge (`check_size.py` without `--parts`) and after the review fixes. Over the cap after the merge, on a first build and before the review: redo the examples pass of the heaviest chapters with a smaller budget, verify them, `python3 -I $S/build_examples.py <base> --rebuild`, and run the merge again, because the redone files have new example numbers. After the review, or in a base that already existed, example IDs are fixed: shorten example summaries by hand instead (section 7).
- **Merging a long book.** The merge of a whole book is one large run and its result varies: check that `knowledge.md` kept the rule items (`check_size.py` prints the count; compare it with the `--parts` count, and expect a fall of a quarter at most for a book that repeats itself). A much larger fall means distinct rules were folded or dropped: run the merge again, or use step 11's split for more than about 900 items. The count cannot show one or two dropped rules; step 11's `check_merge.py` does.
- **Report the share** (rules %, examples %, total %) in the log line and to Hisham.

## 6. Add a source to an existing base

Read `base.md` first. If the source is already in `picked.tsv`, say so and stop. A base built before this skill has no `base.md`: write one from what is there (headings from the `## ` lines of a `knowledge-parts/` file, tags from the items in `knowledge.md`, purpose from Hisham) before going on.

Several new sources at once (including the chapters of a book): run steps A–B for all of them in parallel, then C–G one source at a time, so each source's report says what it added to everything before it. For a book added to an existing base, review once after its last chapter, not per chapter: give brief 8 every chapter's delta file, `additions/` file, rules file and examples file, and the first chapter's `knowledge.pre-add-<id>.md` as the base before the book.

A. **Text and ideas.** Section 4, steps 1–2, for the new source, then section 4c if Hisham chose to watch it. This works in a base whose earlier videos were transcript only. Read its idea list against the base's headings. If five or more of its ideas are about a subject no heading's "what goes here" note covers, add a heading for that subject to `base.md` and an empty `## <Heading>` to `knowledge.md` (before Failure modes), and tell Hisham in the report. The 5–10 limit is for designing a new base; a base that grows may pass it. Do this now: once step D has frozen the copy, a heading that is not in it cannot receive new rules.
B. **Knowledge pass and examples pass** for the new source with the base's own headings, tags and purpose (briefs 3 and 4, or 4b for a book), then verify both files (step 9). A book added to a base that has no size cap of its own is still held to section 5b: before step C, `python3 -I $S/check_size.py <base> --parts --prefix <book id> --cap 25`, and trim as 5b says; run it again without `--parts` after step F of the last chapter and after the review. Note the book's cap in the log line.
C. **Register it.** Append the source to `picked.tsv`, then `python3 -I $S/build_examples.py <base>`: it appends the new source's examples and leaves the existing ones untouched, so existing example IDs stay valid.
D. **Freeze and number.** `python3 -I $S/apply_delta.py prepare <base> <id>`, then make the numbered copies the reader works from: `grep -n '' <base>/knowledge.pre-add-<id>.md > <scratchpad>/K.txt` and `grep -n '' <base>/knowledge-parts/<id>.md > <scratchpad>/P.txt`.
E. **Delta pass.** One reader run at effort `high` (brief 6). It sorts every rule of the new source into SAME (already in the base: the existing rule gains this source), REFINE (the existing rule gains a concrete detail (something shown on screen counts), or the sources disagree and both views are kept) or NEW. Save it to the scratchpad with `save_output.py`.
F. **Apply.** `python3 -I $S/apply_delta.py apply <base> <id> <delta file>`. The script, not the reader, edits `knowledge.md`. It refuses the whole delta unless every rule of the new source is accounted for, no existing rule loses a source, a tag, an example link or a screen mark, and every example of the new source is linked. On a refusal, give the reader the problem list and rerun the delta (`--session` continues the same run), or fix a few lines of the delta by hand. Use `--allow-unlinked` only for examples you have checked illustrate no rule. When the script lists SAME pairs whose new rule rests on the screen, compare each pair: a setting, command or value the old rule lacks is lost unless you write it, with its mark, as a fix in the review file of step G. When the script lists NEW lines that fold several of the source's rule items into one, compare each with the items it folds, and write any lost detail as a fix in the review file of step G (section 7), not by editing `knowledge.md`. Then `python3 -I $S/check_knowledge.py <base>` must end `RESULT: OK`. The apply step also writes `additions/<id>.md`.
   - This is why the base is not rebuilt from all the parts: earlier review fixes live in `knowledge.md`, and a rebuild would lose them.
G. **Independent review** of the addition (section 7, brief 8), then finish (section 8).

## 7. Independent review

Never present your own re-read as the check. Spawn a fresh agent (`subagent_type: general-purpose`, `model: opus`) that reads files and edits nothing: brief 7 for a first build, brief 8 for an addition. Give it the absolute path of every input and leave out the brief's lines that do not apply (tags, coverage map, book). Then:

1. Verify its main findings yourself in the transcripts with `find_in_transcript.py`. Reject the ones the transcript does not support, with the reason.
2. Copy `knowledge.md` to `<base>/knowledge.pre-review-N.md` (N = next free number). This is the file the reviewer's line numbers refer to.
3. Save the accepted fixes to `<base>/review-N.md`: a short header (who reviewed, what was checked and not checked), then one block per fix in the format `apply_review.py` documents: `## Line <n>: REPLACE` (or `DELETE`, or `INSERT AFTER`), `Was:` the line word for word, `New:` the full new line, `Why:` the transcript evidence. Copy each `Was:` from the pre-review copy by its line number, never by retyping; with dozens of fixes, write the file with a small script. To move a line, DELETE it and INSERT AFTER its new neighbour. A fix must not leave an example linked to no rule: move the link to the rule the example does show, or list the example under `## Unlinked examples`. Removing a source from a rule it does not teach is a valid REPLACE.
4. Apply them: `python3 -I $S/apply_review.py <base> <N>`. It checks every `Was:` against the pre-review copy and writes nothing unless all fixes are valid. Neither you nor the reader edits `knowledge.md` freehand.
   If the reviewer names findings without an exact fix (it ran out of room), send it a follow-up asking for the lines and apply them as `review-<N+1>.md` the same way.
5. Read `diff knowledge.pre-review-N.md knowledge.md` yourself and rerun `check_knowledge.py` (and `check_size.py` for a book).
6. A finding about an example itself (a summary that says more than its passage, a wrong quote): correct the block by hand in both `examples/<id>.md` and `examples.md`, keeping its `E<n>` number, note it in the header of `review-N.md`, and rerun `check_quotes.py` on that file. An example's `Illustrates` line names the rule as worded before the merge and is not updated; the `[ex: ...]` links in `knowledge.md` are what counts.
7. After an addition: `python3 -I $S/apply_delta.py report <base> <id>` (once per chapter id for a book) rewrites `additions/<id>.md` so it describes the base as it stands after the fixes.

## 8. Finish

- **Images.** For each watched video, after the review fixes: `python3 -I $S/screen_frames.py prune <base> <id>` deletes the frames nothing cites; the record keeps their text.
- **`base.md`:** one log line for this run (date, sources, counts, the review file; which videos were watched; for a book, the size share). After an addition, also add any new speaker or author to `Speakers:`.
- **`~/knowledge-bases/INDEX.md`:** one line per base: `- [<topic>](<folder>/base.md) — <purpose in a few words>; <N> source(s); <speakers>`. Create the file, and `git init` the folder, the first time. Update the base's line (source count, speakers) after an addition. A base kept elsewhere gets a line with its absolute path.
- **Commit.** In `~/knowledge-bases` (a local repo with no remote) commit the run. In any other repo, ask first.
- **Report to Hisham, at most 3 lines:**
  - New base, one source: rule and example counts; what the checks covered and what they did not; the path.
  - New base, several sources: how many to watch or read out of the total and the % covered; rule and example counts; what the checks covered and did not.
  - New base, a book: rule and example counts and the base's size as a share of the book; what the checks covered and did not; the path.
  - Added source: how many of its rules were new, refined and already known; the main new things in one line; the path of `additions/<id>.md`.

## Common mistakes

| Mistake | Instead |
|---------|---------|
| Rebuilding `knowledge.md` from all parts when a source is added | Sections 6D–F. A rebuild loses earlier review fixes and changes rules nobody asked to change. |
| Letting the reader edit `knowledge.md` during an addition, or editing it freehand after a review | The reader writes a delta and `apply_delta.py` edits; review fixes go through `apply_review.py`. |
| Gluing a new source onto a rule it does not teach, because the subject is the same | Same goal by a different method is a NEW rule, or a REFINE that names both sources' methods. |
| Dropping the older source when two sources teach one rule | The rule keeps every source. `apply_delta.py` refuses a delta that loses one. |
| Copying a book's stories out in full, or cutting rules to get under the cap | Section 5b: summarize and choose the examples; rules are never cut to fit. |
| Summarizing the examples of a video or a course transcript to save space | Only books are summarized. Elsewhere examples stay verbatim; removing repeats is the cleanup. |
| Changing a format "slightly" in a brief | Formats are parsed by the scripts and read by `source-to-anki-cards`; keep them exact. |
| Accepting a MISSING quote because it sounds right | Look it up with `find_in_transcript.py`. Not in the transcript and not a template → remove the item. |
| Rewriting or renumbering existing examples | `build_examples.py` only appends; IDs that `knowledge.md` links to must not move. `--rebuild` is for a first build before its review, followed by a new merge. |
| A base larger than its sources | The knowledge pass restated or fragmented the rules. Step 9's density check catches it before the merge; redo that pass. |
| Quoting what the screen shows as if it was said | `[screen 12:34] "text"`. Without the mark the quote is compared with the transcript and fails. |
| Switching a video to transcript only because the download failed | Say so and let Hisham choose. The base must not look watched when it was not. |
| Calling the run done after your own re-read | Scripts first, then the independent review, then report what neither covered. |

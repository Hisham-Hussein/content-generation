---
name: videos-to-knowledge-base
description: "Use when one or more YouTube videos (links, a playlist or a channel) should become a lessons knowledge base of precise rules backed by the speaker's verbatim examples, or when a video should be added to a base that already exists. Triggers: 'build a knowledge base from this video', 'study this creator's videos', 'which of these videos are worth watching', 'add this video to the <topic> base', 'what does this video add to what I have', 'turn this course into lessons for Anki cards or for a writing skill'. Not for a marketing strategist's talk audited against the iSemantics strategy (ingest-marketing-master), and not for making the Anki cards themselves (source-to-anki-cards)."
---

# Videos to knowledge base

Turns YouTube videos into a knowledge base: precise rules, each tied to the videos that teach it
and to the speaker's own verbatim examples, all traceable to the raw captions. Two things read the
result later: `source-to-anki-cards` (rules and examples become flashcards, timestamps come from the
raw caption files) and skills built from the base. Both can only use what is written down exactly
and can be traced, which is why nothing here is summarized loosely or invented.

Invocation: `/content-generation:videos-to-knowledge-base <links | playlist | channel> [topic] [purpose]`

`$S` below is the path of this skill's `scripts/` folder, and `<base>` is the base's folder. Run every
script as `python3 -I $S/<script>`. Do not build skills or Anki cards in the same run.

## 1. Settle four things first

Take each from the request when it is there; ask Hisham only for what is missing, in one question.

| What | Notes |
|------|-------|
| **Base** | Read `~/knowledge-bases/INDEX.md` (no such file means no bases yet). A base on this topic exists → this run adds to it (section 6). None → new base at `~/knowledge-bases/<topic-in-kebab-case>/`. Two plausible matches, or a request to add with no match → ask. Hisham may name any other folder (the Kallaway sections live in the content-engine repo). |
| **Videos** | Get each video's id and title with `yt-dlp --no-update --flat-playlist --print "%(id)s<TAB>%(title)s<TAB>%(duration_string)s" "<url>"`; the same command lists a playlist or a channel. More than 15 videos → show the list and ask which ones, because each video costs several reader runs. |
| **Purpose** | One or two sentences on what the base is for (who will apply it, to make what). It goes into every brief, so it decides what counts as a rule worth keeping. |
| **Tags** | Default none. Use tags only when a rule can apply in one setting and not another and the purpose needs them told apart (Kallaway: `video`, `text`, `both`). Give each tag a one-line meaning. |

For an existing base, purpose, tags and headings come from its `base.md` and are not asked again.

## 2. Which path

| Situation | Path |
|-----------|------|
| New base, one video | Sections 4 then 5. No watch list. |
| New base, several videos | Sections 4, then 4b (pick the fewest videos covering at least 90% of the ideas), then 5 on the picked videos only. |
| A base exists, new video(s) | Section 6: only what is new is merged in. Works the same whether the base began with one video or several. |

## 3. The base folder and the ground rules

```
<base>/
  base.md             purpose, tags, headings, log of runs (the base's memory: read it first)
  videos.tsv          every video considered: id<TAB>title, no header row
  picked.tsv          the videos the base is built from, same format
  raw/                captions as downloaded; never edited (card timestamps come from these)
  transcripts/        clean text
  durations.tsv       each video's runtime in seconds
  extraction/         per-video idea lists
  coverage-map.md, synthesis.md      only when videos were picked from several
  knowledge-parts/    per-video rules, each with a verbatim quote
  examples/           per-video examples;  examples.md = all of them, IDs <video>-E<n>
  knowledge.md        the merged rules: - [tag] statement (src: id, id) [ex: id-E3, ...]
  additions/<id>.md   what a video added later brought
  review-N.md, knowledge.pre-review-N.md, knowledge.pre-add-<id>.md
```

`base.md`:
```
# <Topic> knowledge base
Purpose: <one or two sentences>
Speakers: <names>
Tags: none            (or: Tags: video, text, both)
Tag meanings: <tag = meaning; ...>        (only with tags)

## Headings
## Principles: <what goes here>
...
## Worked examples: <what goes here>

## Log
- <date> created from <N> video(s): <ids>. <rules> rules, <examples> examples.
```
The scripts read the `Tags:` line and the first line, so keep those two exactly in this form.

Ground rules:
- **Roles.** You orchestrate and verify. A cheaper reader model does the heavy reading through the `opencode` skill: model `opencode-go/deepseek-v4.1-flash`, effort `low` (the delta pass in section 6 uses `high`). Load that skill and run `OPENCODE_SEAT_MODEL=opencode-go/deepseek-v4.1-flash $R check` once. If OpenCode is not ready or hits its usage limit, stop and ask Hisham; do not quietly do the reading yourself.
- **Running the reader.** Every pass is `--read`, started from `<base>`, one prompt file per run, absolute paths in every prompt. The briefs are in `references/briefs.md`: fill their slots and keep the output formats word for word, because the scripts parse them. Keep prompt files, logs and `--last-message` outputs in the session scratchpad. Run per-video passes in parallel in the background.
- **Saving a pass.** `python3 -I $S/save_output.py <last-message file> <base>/<target file>`. It drops the reader's chatter and refuses output with no `END` line (saved files keep their `END` line). A refusal, or runner exit code 5, means the output was cut off: run that pass again fresh.
- **Raw first.** Captions are saved before anything is transformed, and `raw/` is never edited.
- **Nothing invented.** Every rule and example traces to a transcript. Reader output is a claim until a script or your own check confirms it.
- **Only picked videos teach.** The base is never built from a skipped video.
- **Spot-checking.** `python3 -I $S/find_in_transcript.py <base>/transcripts[/<id>.txt] "<phrase>" [words of context]` prints each hit with the words around it, ignoring case, punctuation and line breaks. Use it and not grep: a phrase can run across lines, and older transcripts are one very long line.

## 4. Videos, transcripts, ideas (every path)

1. **Video list.** Write or extend `<base>/videos.tsv` (`id<TAB>title`, the 11-character id). For a new base, write `base.md` with what is known so far (headings come in section 5).
2. **Transcripts.** `python3 -I $S/fetch_transcripts.py <base> <id> [<id> ...]`. It saves the captions to `raw/`, writes `transcripts/<id>.txt`, and prints the word count and how much of the runtime the captions cover. A video with no captions or a cut-off transcript stops here: tell Hisham (transcribing audio costs money, so ask first). It may save both an `en-orig` and an `en` caption file to `raw/`; it reads `en-orig` when there is one. If it used the plain `en` track because there was no `en-orig`, note that in the log line. For another language pass `--lang <code>`.
3. **Idea extraction.** One reader run per video (brief 1) → `extraction/<id>.md`. You need these lists yourself: they tell you what the videos teach, which decides the headings.

### 4b. Pick the videos (new base, several videos)

4. **Coverage map.** One reader run over all extraction files (brief 2) → `coverage-map.md`.
5. **Pick.** `python3 -I $S/select_videos.py <base>/coverage-map.md <base>/videos.tsv`.
   - Its "N concepts" must equal the number of `C<n>` lines in the map. If not, fix the map's format and rerun.
   - Take the shortest prefix of the pick order that reaches at least 90%. Write `picked.tsv` in `videos.tsv` order.
   - Work out the leftover concepts yourself: those no picked video teaches at the required depth, which is min(2, the best depth any video gives that concept).
   - Spot-check 5–6 concept-to-video credits in the transcripts.
6. **`synthesis.md`:** a watch table (video link, ideas it adds, cumulative %, minutes from `durations.tsv`); the leftover concepts as short bullets to read instead of watching; the skipped videos; the checks done and not done.

With one video, `picked.tsv` is that video and there is no coverage map or synthesis.

## 5. Build the base (new base)

7. **Design the headings.** From the extraction lists, choose 5–10 headings that fit what these videos teach, plus a final `Worked examples` heading that does not count toward the 5–10. Always include Principles, Failure modes, Process and Worked examples. Write each as `## Heading: what goes here` under `## Headings` in `base.md`. Every run uses the same headings.
   - Kallaway's hooks base, as a model: Principles: why X works (mechanisms to respect); Formulas and frameworks: named structures, every step in order, what each step must achieve; [topic-specific headings]; Failure modes: name, how to spot it, the fix; Process: step-by-step method; Worked examples: everything the speaker shows, verbatim, with what makes each work or fail.
8. **Knowledge pass.** One reader run per picked video (brief 3) → `knowledge-parts/<id>.md`.
9. **Examples pass.** One reader run per picked video (brief 4), after that video's knowledge pass, since it reads the rules file → `examples/<id>.md`.
10. **Verify both.** For every file in `knowledge-parts/` and `examples/`: `python3 -I $S/check_quotes.py <file> <base>/transcripts`.
    - Look up every CLOSE and MISSING quote the script prints (a quote marked `[sic-fixed]` is printed as CLOSE without being compared, so look each one up too). A quote that is in the transcript with slightly different words (a dropped filler word, a changed word): correct it to the transcript's exact words. A template with slots, or a quote stitched from real fragments (look up each fragment): accept. Anything else is not in the transcript: remove the item.
    - Find unchecked lines. In a `knowledge-parts/` file the script checks lines ending in `— "quote"`: compare FOUND + CLOSE + MISSING with the file's item count. An unchecked item must be a worked example that is also in `examples/`, or a template. In an `examples/` file it checks each quoted span of the `- Example:` and before/after lines, so the total can exceed the number of blocks: there, make sure every block has a quoted `- Example:` line. Reformat or remove anything else and rerun.
    - Check the examples are complete: compare the count with the transcript's mentions of "example", "for instance", "let's say". Where a video looks low, read those passages yourself.
11. **`examples.md`.** `python3 -I $S/build_examples.py <base>`.
12. **Merge.** One reader run (brief 5) → `knowledge.md`. Then `python3 -I $S/check_knowledge.py <base>`: it must end `RESULT: OK` with `never linked: []`. If not, give the reader the check output and rerun the merge, or fix small gaps by hand. An example may sit under `## Unlinked examples` only after you or the review have confirmed in the transcript that it illustrates no rule (a view count, a remark about the speaker); the check then ends `RESULT: OK (with declared unlinked examples)`.
13. **Independent review** (section 7), then finish (section 8).

## 6. Add a video to an existing base

Read `base.md` first. If the video is already in `picked.tsv`, say so and stop. A base built before this skill has no `base.md`: write one from what is there (headings from the `## ` lines of a `knowledge-parts/` file, tags from the items in `knowledge.md`, purpose from Hisham) before going on.

Several new videos at once: run steps A–B for all of them in parallel, then C–G one video at a time, so each video's report says what that video added to everything before it.

A. **Transcript and ideas.** Section 4, steps 1–3, for the new video. Read its idea list against the base's headings. If five or more of its ideas are about a subject no heading's "what goes here" note covers, add a heading for that subject to `base.md` and an empty `## <Heading>` to `knowledge.md` (before Failure modes), and tell Hisham in the report. Do this now: once step D has frozen the copy, a heading that is not in it cannot receive new rules.
B. **Knowledge pass and examples pass** for the new video with the base's own headings, tags and purpose (briefs 3 and 4), then verify both files (step 10).
C. **Register it.** Append the video to `picked.tsv`, then `python3 -I $S/build_examples.py <base>`: it appends the new video's examples and leaves the existing ones untouched, so existing example IDs stay valid.
D. **Freeze and number.** `python3 -I $S/apply_delta.py prepare <base> <id>`, then make the numbered copies the reader works from: `grep -n '' <base>/knowledge.pre-add-<id>.md > <scratchpad>/K.txt` and `grep -n '' <base>/knowledge-parts/<id>.md > <scratchpad>/P.txt`.
E. **Delta pass.** One reader run at effort `high` (brief 6). It sorts every rule of the new video into SAME (already in the base: the existing rule gains this source), REFINE (the existing rule gains a concrete detail, or the videos disagree and both views are kept) or NEW. Save it to the scratchpad with `save_output.py`.
F. **Apply.** `python3 -I $S/apply_delta.py apply <base> <id> <delta file>`. The script, not the reader, edits `knowledge.md`. It refuses the whole delta unless every rule of the new video is accounted for, no existing rule loses a source, a tag or an example link, and every example of the new video is linked. On a refusal, give the reader the problem list and rerun the delta (`--session` continues the same run), or fix a few lines of the delta by hand. Use `--allow-unlinked` only for examples you have checked illustrate no rule. When the script lists NEW lines that fold several of the video's rule items into one, compare each with the items it folds and restore any lost detail before the review. Then `python3 -I $S/check_knowledge.py <base>` must end `RESULT: OK`. The apply step also writes `additions/<id>.md`.
   - This is why the base is not rebuilt from all the parts: earlier review fixes live in `knowledge.md`, and a rebuild would lose them.
G. **Independent review** of the addition (section 7, brief 8), then finish (section 8).

## 7. Independent review

Never present your own re-read as the check. Spawn a fresh agent (`subagent_type: general-purpose`, `model: opus`) that reads files and edits nothing: brief 7 for a first build, brief 8 for an addition. Give it the absolute path of every input and leave out the brief's lines that do not apply (tags, coverage map). Then:

1. Verify its main findings yourself in the transcripts with `find_in_transcript.py`. Reject the ones the transcript does not support, with the reason.
2. Copy `knowledge.md` to `<base>/knowledge.pre-review-N.md` (N = next free number). This is the file the reviewer's line numbers refer to.
3. Save the accepted fixes to `<base>/review-N.md`: a short header (who reviewed, what was checked and not checked), then one block per fix in the format `apply_review.py` documents: `## Line <n>: REPLACE` (or `DELETE`, or `INSERT AFTER`), `Was:` the line word for word, `New:` the full new line, `Why:` the transcript evidence. A fix must not leave an example linked to no rule: move the link to the rule the example does show, or list the example under `## Unlinked examples`.
4. Apply them: `python3 -I $S/apply_review.py <base> <N>`. It checks every `Was:` against the pre-review copy and writes nothing unless all fixes are valid. Neither you nor the reader edits `knowledge.md` freehand.
5. Read `diff knowledge.pre-review-N.md knowledge.md` yourself and rerun `check_knowledge.py`.
6. After an addition: `python3 -I $S/apply_delta.py report <base> <id>` rewrites `additions/<id>.md` so it describes the base as it stands after the fixes.

## 8. Finish

- **`base.md`:** one log line for this run (date, videos, counts, the review file). After an addition, also add any new speaker to `Speakers:`.
- **`~/knowledge-bases/INDEX.md`:** one line per base: `- [<topic>](<folder>/base.md) — <purpose in a few words>; <N> video(s); <speakers>`. Create the file, and `git init` the folder, the first time. Update the base's line (video count, speakers) after an addition. A base kept elsewhere gets a line with its absolute path.
- **Commit.** In `~/knowledge-bases` (a local repo with no remote) commit the run. In any other repo, ask first.
- **Report to Hisham, at most 3 lines:**
  - New base, one video: rule and example counts; what the checks covered and what they did not; the path.
  - New base, several videos: how many videos to watch out of the total and the % covered; rule and example counts; what the checks covered and did not.
  - Added video: how many of its rules were new, refined and already known; the main new things in one line; the path of `additions/<id>.md`.

## Common mistakes

| Mistake | Instead |
|---------|---------|
| Rebuilding `knowledge.md` from all parts when a video is added | Sections 6D–F. A rebuild loses earlier review fixes and changes rules nobody asked to change. |
| Letting the reader edit `knowledge.md` during an addition, or editing it freehand after a review | The reader writes a delta and `apply_delta.py` edits; review fixes go through `apply_review.py`. |
| Gluing a new video onto a rule it does not teach, because the subject is the same | Same goal by a different method is a NEW rule, or a REFINE that names both videos' methods. |
| Dropping the older source when two videos teach one rule | The rule keeps every source. `apply_delta.py` refuses a delta that loses one. |
| Changing a format "slightly" in a brief | Formats are parsed by the scripts and read by `source-to-anki-cards`; keep them exact. |
| Accepting a MISSING quote because it sounds right | Look it up with `find_in_transcript.py`. Not in the transcript and not a template → remove the item. |
| Rewriting or renumbering existing examples | `build_examples.py` only appends; IDs that `knowledge.md` links to must not move. |
| Calling the run done after your own re-read | Scripts first, then the independent review, then report what neither covered. |

# Briefs for the reader and the reviewer

Each brief is the body of one prompt file. Fill every `{SLOT}`, write absolute paths, and keep the
"Output, exactly" block word for word: the scripts parse those formats.

Slots used throughout:
- `{PURPOSE}`: the Purpose line of `base.md`.
- `{TAGS}`: the base's tags with their meanings, e.g. `video = visuals, on-screen text, delivery, editing; text = written posts only; both = any medium`. Empty when `Tags: none`.
- `[tag] `: write it in item formats only when the base has tags; drop it (and its trailing space) when it has none.
- `{HEADINGS}`: the lines under `## Headings` in `base.md`.
- `{S}`: the absolute path of this skill's `scripts/` folder.

Add to the end of every reader brief: "Read each file in full before you write. (When the brief has a
transcript: it is <N> words (say the number), and an older one may be a single very long line that
your file tool cuts off, so check you have reached its last words.) Your final message is the file itself: start with the
first line of the output format and end with END. No preface, no closing remarks, no code fences."

## Contents
1. Idea extraction (per video)
2. Coverage map (several videos)
3. Knowledge pass (per video)
4. Examples pass (per video)
5. Merge (first build)
6. Delta (adding a video)
7. Review of a first build
8. Review of an addition

## 1. Idea extraction (per video)

Reads: `transcripts/<id>.txt`. Saved to: `extraction/<id>.md`.

> Context: {one video: "this list decides the headings of a knowledge base and will later be compared with other videos on the topic" | adding to a base: "this list will be read against the headings of an existing knowledge base on {TOPIC}, to see what this video covers that the base does not" | several videos: "these N videos on {TOPIC} overlap heavily; your list will be compared with the others to find which videos are worth watching"}, so completeness and precision matter more than style.
>
> Extract every distinct idea the video teaches, split into single-point ideas. Skip intros, sponsor reads, calls to subscribe, stories that teach nothing, and repeats.
>
> Each idea gets:
> - a category: PRINCIPLE, FRAMEWORK, TACTIC, MISTAKE, LIST, PROCESS or EXAMPLE-ONLY;
> - a one-line actionable statement, using the speaker's names for named things;
> - a depth: 1 passing, 2 explained, 3 explained with worked examples;
> - a verbatim quote of at most 15 words.
>
> Output, exactly:
> ```
> VIDEO: <id> | <title>
> SUMMARY: <2 sentences>
> IDEAS:
> N. [CATEGORY][depth] statement — "quote"
> END
> ```

## 2. Coverage map (several videos)

Reads: every `extraction/*.md`. Saved to: `coverage-map.md`.

> Merge all the extraction files into distinct concepts. Group only ideas that teach the same action. Ignore EXAMPLE-ONLY items unless that example is the only place the concept is taught. Every other idea must land in some concept. For each concept, list every video that teaches it, with its highest depth there.
>
> Output, exactly:
> ```
> CONCEPTS:
> C<n> | name | statement | id:depth, id:depth
> VIDEO-NOTES:
> <id> | what only this video does, or "nothing unique"
> END
> ```
> Concept lines are plain text, not a table: no space after the colon in `id:depth`, no trailing `|`. One VIDEO-NOTES line per video.

## 3. Knowledge pass (per video)

Reads: `transcripts/<id>.txt`. Saved to: `knowledge-parts/<id>.md`.

> This knowledge base is for: {PURPOSE}. Whoever uses it, a person learning from flashcards or an AI skill doing the work, can only apply what is written down precisely: rules, steps in order, templates with slots, settings and numbers, checklists and real examples. Be exhaustive within this video. Invent nothing: write only the steps, fixes, names, numbers and reasons the speaker states. A process has the steps the speaker gives and no more; a failure mode whose fix the speaker never states gets no fix; a heading the video says nothing about stays empty. Don't summarize the speaker's stories. Fix obvious caption mis-hearings in restatements, never in quotes.
>
> Use exactly these headings, in this order, each written as `## Heading: what goes here`:
> {HEADINGS}
>
> Item format, one line per item, no sub-bullets: `- [tag] statement — "verbatim quote, max 20 words"`. The line ends exactly like that: an em dash, straight double quotes, nothing after them.
> {when the base has tags: "Tags: {TAGS}. Give each item the narrowest tag that is true."}
> Under Worked examples, the verbatim example is the statement, then a colon and the speaker's explanation; the quote is optional there.
>
> Output, exactly:
> ```
> SOURCE: <id> | <title>
> <the headings with their items>
> END
> ```

## 4. Examples pass (per video)

Reads: `transcripts/<id>.txt` and `knowledge-parts/<id>.md`. Saved to: `examples/<id>.md`.

> Abstract rules alone produce bland work; the speaker's examples teach judgment. Collect EVERY example the speaker gives, verbatim, in order: lines and scripts, prompts, commands and settings, numbers used, demonstrations walked through on screen, stories told to make a point, before/after versions (including the speaker's own drafts), other people's and brands' work, and the results cited. Link each one to the rule it illustrates. NEVER invent, complete, paraphrase into existence or "improve" an example. If the speaker only half-states one, record only what is said. If in doubt, leave it out. Mark caption fixes [sic-fixed]. Walk the whole transcript from start to end.
>
> Output, exactly: `SOURCE: <id> | <title>`, then one block per example, then `END`. Each block has these fields, with these exact names and no others (leave out `Tag` when the base has no tags, and `Shown on screen` when nothing is described):
> ```
> ### E<n>
> - Example: "<verbatim>"      (before/after: - Before: "<...>" After: "<...>")
> - Tag: <one of the base's tags>          (only when the base has tags)
> - Illustrates: <the rule, type or formula from the rules file>
> - Why it works or fails (the speaker's reasoning, near-verbatim): <...>
> - Result cited: <numbers, or "none">
> - Shown on screen: <...>
> ```

A base built before this skill names the first field `- Hook/text:` and the tag field `- Medium:`.
When adding to such a base, tell the reader to use that base's field names so its files stay alike.

## 5. Merge (first build)

Reads: every `knowledge-parts/*.md` of the picked videos, plus `examples.md`. Saved to: `knowledge.md`.

> Build one knowledge base from the per-video rules files.
> - Keep the headings in order, except Worked examples, using only the part before the colon (e.g. `## Principles`).
> - Merge only items that say the same thing, keeping the most precise wording and ALL their sources. Drop no distinct item. A merged item keeps every concrete detail (numbers, durations, names, conditions) of the items it replaces.
> - {one video: "There is one video, so there is little to merge: fold together only items that repeat each other, and carry every other item over with its wording intact."}
> - Where videos disagree, keep both views in one item, each with its source. Never silently pick one.
> - Keep templates with their slots, and keep each framework's steps in order.
> - One line per item, no sub-bullets.
> - {when the base has tags: "Keep each item's tag. Never widen a tag (e.g. `[video]` to `[both]`)."}
> - Link each item to the example IDs that show it. Every example must be linked at least once, using only IDs that exist in examples.md.
>
> Output, exactly:
> ```
> # {TOPIC} knowledge base
>
> Purpose: {PURPOSE} {when tags: "Tags: {TAGS}."} Where the videos disagree, both views are kept with their source.
>
> ## <Heading>
>
> - [tag] statement (src: id, id) [ex: <id>-E<n>, ...]        (or [ex: none])
>
> ## Unlinked examples
>
> <the IDs, comma-separated, or: none>
>
> END
> ```

## 6. Delta (adding a video)

Reads: `K.txt` (the frozen `knowledge.pre-add-<id>.md` with line numbers), `P.txt` (`knowledge-parts/<id>.md` with line numbers), `examples/<id>.md`. Saved to: the scratchpad, then given to `apply_delta.py`.

> A knowledge base already exists (K.txt). A new video's rules are in P.txt and its examples in examples/<id>.md. Decide, for every rule item in P.txt (every line starting `- ` under every heading except Worked examples), how it relates to the existing base. Line prefixes like `123:` are line numbers: refer to an existing item as K123 and a new one as P45.
>
> - **SAME**: an existing item already teaches this. Someone who knows the existing item would learn nothing new from the new one. The existing item gains this video as a source.
> - **REFINE**: an existing item teaches this, but the new video adds something concrete (a number, a step, a condition, a named tool, a limit) or disagrees with it. Write the full replacement line: keep the existing wording and add the new detail to it. Where the two videos disagree, keep both views in the one item and name the video id next to each view. Keep the tag, every existing source and every existing example link; add this video's id to the sources.
> - **NEW**: no existing item teaches this. Write it as a new item under the existing heading where it belongs.
>
> SAME and REFINE are for the same rule only. If the new video reaches the same goal by a different method, tool or setting, that is not the same rule: write it as NEW, or as a REFINE whose line states each video's method next to its video id. Never add this video as a source of something it does not say.
>
> If you are unsure between SAME and NEW, choose NEW: a duplicate is found later by the review, but a wrong SAME silently loses the idea. Several P items may point to one K item, and one P item may be used on more than one line. Every P rule item must be used at least once.
>
> One NEW line per P item. Put two P items on one NEW line only when they repeat each other within this video, and then the line keeps every concrete detail (numbers, names, settings, conditions) of both.
>
> P.txt lines end with `— "quote"`. A statement in your output drops that ending and ends with `(src: ...) [ex: ...]`.
>
> Examples: link every example of the new video (IDs are `<id>-E<n>`, numbered as in examples/<id>.md) to at least one line: in the `ex:` list of a SAME line, or in the `[ex: ...]` of a REFINE or NEW line. Link an example to the rule it was used to teach.
>
> Output, exactly:
> ```
> SOURCE: <id> | <title>
> SAME:
> K<n> <= P<n>, P<n> | ex: <id>-E<n>, <id>-E<n>          (or: ex: none)
> REFINE:
> K<n> <= P<n> | - [tag] full replacement statement (src: <old ids>, <id>) [ex: <old example ids>, <id>-E<n>]
> NEW:
> <Heading name> <= P<n> | - [tag] statement (src: <id>) [ex: <id>-E<n>]          (or [ex: none])
> END
> ```
> Heading names are the `## ` lines of K.txt, without the `## `. One line per item, no sub-bullets. A section with nothing in it keeps its `SAME:`, `REFINE:` or `NEW:` line and has no lines under it.

## 7. Review of a first build

Fresh agent, `subagent_type: general-purpose`, `model: opus`. It reads files only and edits nothing.

Inputs: `knowledge.md`, `examples.md`, `knowledge-parts/`, the transcripts of the picked videos, `picked.tsv`, `base.md`, and `coverage-map.md` when there is one.

> You are reviewing a knowledge base built from video transcripts. Its purpose: {PURPOSE}. Check it against the transcripts, in this order:
> 1. distortions and contradictions: sample at least 60 rules (all of them if there are fewer), weighted toward templates, frameworks, numbers, settings and failure modes;
> 2. items lost in the merge: rules in knowledge-parts/ that knowledge.md no longer carries {and, when there is a coverage map: concepts credited to picked videos at depth 2 or 3 that are missing};
> 3. wrong example links: sample at least 30;
> 4. {when tags: wrong tags;}
> 5. invented content: anything no transcript supports.
>
> To find a phrase with its context: `python3 -I {S}/find_in_transcript.py <transcript or transcripts folder> "<phrase>" [words of context]`.
> Report, in under 1,500 words: for each finding, the line number in knowledge.md, the transcript evidence and the exact fix (the full replacement line, a deletion, or a line to insert; a fix must not leave an example linked to no rule); then a verdict; then what you did not check. Edit nothing.

## 8. Review of an addition

Fresh agent, `subagent_type: general-purpose`, `model: opus`. It reads files only and edits nothing.

Inputs: the delta file, `additions/<id>.md`, `knowledge.pre-add-<id>.md`, the new `knowledge.md`, `knowledge-parts/<id>.md`, `examples/<id>.md`, `examples.md`, the new video's transcript, and the earlier videos' transcripts.

> A new video was added to an existing knowledge base. Its purpose: {PURPOSE}. The delta file says how each of the new video's rules was treated: SAME (an existing rule gained this source), REFINE (an existing rule was reworded to carry a new detail or a disagreement) or NEW. Check, in this order:
> 1. wrong SAME: pairs where the new video's rule says something the existing rule does not, so an idea was lost. Check every SAME pair if there are 40 or fewer, otherwise at least 40;
> 2. missed overlap: NEW rules that repeat a rule already in the base (check every NEW rule against its heading and the neighbouring headings), and NEW lines that fold several P items into one and lost a detail in doing so;
> 3. every REFINE: the old meaning is intact, the added detail is in the new video's transcript, each video is cited only for what it says, and a disagreement or a different method shows both views with their video ids;
> 4. NEW rules against the new video's transcript: distortions and invented content (sample at least 40, all if fewer);
> 5. the new video's example links: sample at least 20;
> 6. {when tags: tags on NEW rules.}
>
> To find a phrase with its context: `python3 -I {S}/find_in_transcript.py <transcript or transcripts folder> "<phrase>" [words of context]`.
> Report, in under 1,500 words: for each finding, the line number in the new knowledge.md, the transcript evidence and the exact fix (the full replacement line, a deletion, or a line to insert; a fix must not leave an example linked to no rule); then a verdict; then what you did not check. Edit nothing.

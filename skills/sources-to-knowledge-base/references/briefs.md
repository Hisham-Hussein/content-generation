# Briefs for the reader and the reviewer

Each brief is the body of one prompt file. Fill every `{SLOT}`, write absolute paths, and keep the
"Output, exactly" block word for word: the scripts parse those formats.

Slots used throughout:
- `{PURPOSE}`: the Purpose line of `base.md`.
- `{TAGS}`: the base's tags with their meanings, e.g. `video = visuals, on-screen text, delivery, editing; text = written posts only; both = any medium`. Empty when `Tags: none`.
- `[tag] `: write it in item formats only when the base has tags; drop it (and its trailing space) when it has none.
- `{HEADINGS}`: the lines under `## Headings` in `base.md`.
- `{S}`: the absolute path of this skill's `scripts/` folder.

"Speaker" in a brief means the speaker or the author; "transcript" means the clean text of any source. For a written source say "author" in the prompt you send; a transcript of speech is a spoken source whatever its file type.

Add to the end of every reader brief: "Read each file in full before you write. (When the brief has a
transcript: it is <N> words (say the number), and an older one may be a single very long line that
your file tool cuts off, so check you have reached its last words.) Your final message is the file itself: start with the
first line of the output format and end with END. No preface, no closing remarks, no code fences."

## Contents
1. Idea extraction (per source)
2. Coverage map (several sources)
3. Knowledge pass (per source)
4. Examples pass (per source); 4b. Examples pass for a book chapter
5. Merge (first build)
6. Delta (adding a source)
7. Review of a first build
8. Review of an addition

## 1. Idea extraction (per source)

Reads: `transcripts/<id>.txt`. Saved to: `extraction/<id>.md`.

> Context: {one source: "this list decides the headings of a knowledge base and will later be compared with other sources on the topic" | adding to a base: "this list will be read against the headings of an existing knowledge base on {TOPIC}, to see what this source covers that the base does not" | several sources: "these N sources on {TOPIC} overlap heavily; your list will be compared with the others to find which are worth watching or reading" | consecutive parts of one course or series: "this is part <n> of <N> of <title>; the lists of all parts together decide the headings of a knowledge base built from the whole course" | a book chapter: "this is part <n> of <N> of the book <title> (<part title>); the lists of all its chapters together decide the headings of a knowledge base built from the whole book"}, so completeness and precision matter more than style.
>
> Extract every distinct idea the source teaches, split into single-point ideas. Skip intros, sponsor reads, calls to subscribe, housekeeping, stories that teach nothing, and repeats.
>
> Each idea gets:
> - a category: PRINCIPLE, FRAMEWORK, TACTIC, MISTAKE, LIST, PROCESS or EXAMPLE-ONLY;
> - a one-line actionable statement, using the speaker's names for named things;
> - a depth: 1 passing, 2 explained, 3 explained with worked examples;
> - a verbatim quote of at most 15 words.
>
> Output, exactly:
> ```
> SOURCE: <id> | <title>
> SUMMARY: <2 sentences>
> IDEAS:
> N. [CATEGORY][depth] statement — "quote"
> END
> ```

## 2. Coverage map (several sources)

Reads: every `extraction/*.md`. Saved to: `coverage-map.md`.

> Merge all the extraction files into distinct concepts. Group only ideas that teach the same action. Ignore EXAMPLE-ONLY items unless that example is the only place the concept is taught. Every other idea must land in some concept. For each concept, list every source that teaches it, with its highest depth there.
>
> Output, exactly:
> ```
> CONCEPTS:
> C<n> | name | statement | id:depth, id:depth
> VIDEO-NOTES:
> <id> | what only this source does, or "nothing unique"
> END
> ```
> Concept lines are plain text, not a table: no space after the colon in `id:depth`, no trailing `|`. One VIDEO-NOTES line per source (the section keeps that name for every kind of source).

## 3. Knowledge pass (per source)

Reads: `transcripts/<id>.txt`. Saved to: `knowledge-parts/<id>.md`.

> This knowledge base is for: {PURPOSE}. Whoever uses it, a person learning from flashcards or an AI skill doing the work, can only apply what is written down precisely: rules, steps in order, templates with slots, settings and numbers, checklists and real examples. Be exhaustive within this source. Invent nothing: write only the steps, fixes, names, numbers and reasons the speaker states. A process has the steps the speaker gives and no more; a failure mode whose fix the speaker never states gets no fix; a heading the source says nothing about stays empty. Don't summarize the speaker's stories. Fix obvious slips of the source (a mis-heard word in captions, a scanning or typing error) in your restatements.
>
> One item per idea, not per sentence: a point the speaker makes over several sentences, or comes back to later, is one item that carries all its details. Put each idea under ONE heading, the one that fits it best, and never write it again under another: a principle is not repeated as a process step, as a failure mode or as a checklist line. A failure mode is listed only when the speaker names a mistake; a process only when the speaker gives steps in an order. Every item must be understandable alone: name its subject in the line, and never point at a neighbouring item with "that", "this question", "the signal" or "step 2". Before you finish, read your list once more and fold together any two items that teach the same thing.
>
> Use exactly these headings, in this order, each written as `## Heading: what goes here`:
> {HEADINGS}
>
> Item format, one line per item, no sub-bullets: `- [tag] statement — "verbatim quote, max 20 words"`. The line ends exactly like that: an em dash, straight double quotes, nothing after them. Quote rules: copy the source's words exactly. Where the source itself has quotation marks inside the passage, write them as single quotes, because a double quote ends the quote. When you skip words, mark the gap with `...` (spaced dots that the source itself prints are not gaps: copy the words on one side of them). Write an inch or seconds mark as `in.` or `sec.`, never as a double quote. Where the source has an obvious slip (a mis-heard word in captions, a scanning or typing error), either quote it as it stands or correct it and put `[sic-fixed]` inside the quote, at its end.
> {when the base has tags: "Tags: {TAGS}. Give each item the narrowest tag that is true."}
> Under Worked examples, the verbatim example is the statement, then a colon and the speaker's explanation; the quote is optional there.
> {a book chapter: "This chapter is <N> words. A book repeats its points and wraps them in stories: write each rule once, in one line, and leave the stories to the examples file. The rules should come to well under a tenth of the chapter's length. A rule is something the reader can apply or must understand to apply the others; skip statements about the book, its author or what a later chapter will cover. Under Worked examples, name each story or study in a few words; do not retell it."}
>
> Output, exactly:
> ```
> SOURCE: <id> | <title>
> <the headings with their items>
> END
> ```

## 4. Examples pass (per source)

Reads: `transcripts/<id>.txt` and `knowledge-parts/<id>.md`. Saved to: `examples/<id>.md`.

> Abstract rules alone produce bland work; the speaker's examples teach judgment. Collect EVERY example the speaker gives, verbatim, in order: lines and scripts, prompts, commands and settings, numbers used, demonstrations walked through on screen, stories told to make a point, before/after versions (including the speaker's own drafts), other people's and brands' work, and the results cited. Link each one to the rule it illustrates. NEVER invent, complete, paraphrase into existence or "improve" an example. If the speaker only half-states one, record only what is said. If in doubt, leave it out. Walk the whole transcript from start to end.
>
> Quote rules: copy the source's words exactly. Where the source itself has quotation marks inside the passage, write them as single quotes, because a double quote ends the quote. When you skip words, mark the gap with `...` (spaced dots that the source itself prints are not gaps: copy the words on one side of them). Write an inch or seconds mark as `in.` or `sec.`, never as a double quote. Where the source has an obvious slip (a mis-heard word in captions, a scanning or typing error), either quote it as it stands or correct it and put `[sic-fixed]` inside the quote, at its end. A before/after pair is one block whose first line holds both versions: `- Example: Before: "<the before version>" After: "<the after version>"`.
>
> Output, exactly: `SOURCE: <id> | <title>`, then one block per example, then `END`. Each block has these fields, with these exact names and no others (leave out `Tag` when the base has no tags; `Shown on screen` is for a video only, and only when the speaker describes what is on screen):
> ```
> ### E<n>
> - Example: "<verbatim>"
> - Tag: <one of the base's tags>          (only when the base has tags)
> - Illustrates: <the rule, type or formula from the rules file>
> - Why it works or fails (the speaker's reasoning, near-verbatim): <...>
> - Result cited: <numbers, or "none">
> - Shown on screen: <...>
> ```

## 4b. Examples pass for a book chapter

Reads: `transcripts/<id>.txt` and `knowledge-parts/<id>.md`. Saved to: `examples/<id>.md`.

> This is one chapter of a book, <N> words long. Books teach each rule through long stories and studies; copied out in full they would make the knowledge base as long as the book. Your examples file may be at most <BUDGET> words (about 10% of the chapter). Most chapters need far less; do not write toward that number. The length follows from the examples chosen below and from nothing else.
>
> Many rules in the rules file are stated without a story, and they get no example. For each rule the chapter teaches through a story, a study or a case, choose the one or two that teach it best (the most concrete, the one the author leans on, a surprising result). Write each as a short summary in your own plain words, two or three sentences: who did what, what happened, and the number if there is one. Then give one verbatim quote of at most 25 words from that passage, so the summary can be traced to the page. Do not use double quotation marks anywhere except around that verbatim quote; inside it, write the book's own quotation marks as single quotes, and where the text has an obvious scanning error, correct it and put `[sic-fixed]` inside the quote, at its end. If the author gives further examples of the same rule, do not write them up: name them in one "Also named" block for that rule.
>
> Invent nothing: every summary states only what the chapter says, and every quote is copied exactly. A rule with no example in this chapter gets none.
>
> Output, exactly: `SOURCE: <id> | <title>`, then the blocks, then `END`. An example block has these fields, with these exact names and no others (leave out `Tag` when the base has no tags):
> ```
> ### E<n>
> - Example: <summary, two or three sentences, no double quotation marks>
> - Quote: "<verbatim, at most 25 words>"
> - Tag: <one of the base's tags>
> - Illustrates: <the rule from the rules file>
> - Why it works or fails (the author's reasoning): <one sentence>
> - Result cited: <numbers, or "none">
> ```
> An "Also named" block:
> ```
> ### E<n>
> - Example: Also named: <the further examples the author gives for this rule, a few words each, separated by semicolons>
> - Illustrates: <the rule from the rules file>
> ```

A base built before this skill names the first field `- Hook/text:` and the tag field `- Medium:`.
When adding to such a base, tell the reader to use that base's field names so its files stay alike.

## 5. Merge (first build)

Reads: every `knowledge-parts/*.md` of the picked sources, plus `examples.md`. Saved to: `knowledge.md`.

> Build one knowledge base from the per-source rules files.
> - Keep the headings in order, except Worked examples, using only the part before the colon (e.g. `## Principles`).
> - The rules files end each item with `— "quote"`: drop that ending. Leave out the items under Worked examples: they are in examples.md already.
> - Merge only items that say the same thing, keeping the most precise wording and ALL their sources. Drop no distinct item, and do not fold two different rules into one line because they share a subject. A merged item keeps every concrete detail (numbers, durations, names, conditions) of the items it replaces.
> - A rule that appears under several headings, in one source or across sources, is kept once, under the heading that fits it best. Every failure mode a source names stays under Failure modes.
> - {one source: "There is one source, so there is little to merge: fold together only items that repeat each other, and carry every other item over with its wording intact."}
> - {a book: "Link an example to the rule its `Illustrates` line names and to any other rule its summary states outright; do not spread it over rules that are only on the same subject."}
> - {a book: "The rules files are the chapters of one book, in order, and every item's source is its chapter id. A book returns to its main ideas in several chapters: merge those repeats into one item that keeps every chapter as a source."}
> - Where sources disagree, keep both views in one item, each with its source. Never silently pick one.
> - Keep templates with their slots, and keep each framework's steps in order.
> - One line per item, no sub-bullets. Every item stands alone: an item that is one step or one member of a numbered list names its list in the line (`Step 2 of the five-step sales pitch: ...`).
> - {when the base has tags: "Keep each item's tag. Never widen a tag (e.g. `[video]` to `[both]`)."}
> - Link each item to the example IDs that show it, and each example to every rule it shows, not just the first. Every example must be linked at least once, using only IDs that exist in examples.md. An example's `Illustrates` line names the rule as its rules file worded it: use it to find the rule.
>
> Output, exactly:
> ```
> # {TOPIC} knowledge base
>
> Purpose: {PURPOSE} {when tags: "Tags: {TAGS}."} Where the sources disagree, both views are kept with their source.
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

## 6. Delta (adding a source)

Reads: `K.txt` (the frozen `knowledge.pre-add-<id>.md` with line numbers), `P.txt` (`knowledge-parts/<id>.md` with line numbers), `examples/<id>.md`. Saved to: the scratchpad, then given to `apply_delta.py`.

> A knowledge base already exists (K.txt). A new source's rules are in P.txt and its examples in examples/<id>.md. Decide, for every rule item in P.txt (every line starting `- ` under every heading except Worked examples), how it relates to the existing base. Line prefixes like `123:` are line numbers: refer to an existing item as K123 and a new one as P45.
>
> - **SAME**: an existing item already teaches this. Someone who knows the existing item would learn nothing new from the new one. The existing item gains this as a source.
> - **REFINE**: an existing item teaches this, but the new source adds something concrete (a number, a step, a condition, a named tool, a limit) or disagrees with it. Write the full replacement line: keep the existing wording and add the new detail to it. Where the two sources disagree, keep both views in the one item and name the source id next to each view. Keep the tag, every existing source and every existing example link; add this source's id to the sources.
> - **NEW**: no existing item teaches this. Write it as a new item under the existing heading where it belongs.
>
> SAME and REFINE are for the same rule only. If the new source reaches the same goal by a different method, tool or setting, that is not the same rule: write it as NEW, or as a REFINE whose line states each source's method next to its source id. Never add this source as a source of something it does not say.
>
> If you are unsure between SAME and NEW, choose NEW: a duplicate is found later by the review, but a wrong SAME silently loses the idea. Several P items may point to one K item: list them all on that K item's one line (`K12 <= P4, P9 | ...`). A K item appears once, under SAME or under REFINE, never in both and never on two lines. One P item may be used on more than one line. Every P rule item must be used at least once.
>
> One NEW line per P item. Put two P items on one NEW line only when they repeat each other within this source, and then the line keeps every concrete detail (numbers, names, settings, conditions) of both.
>
> P.txt lines end with `— "quote"`. A statement in your output drops that ending and ends with `(src: ...) [ex: ...]`.
>
> Examples: link every example of the new source (IDs are `<id>-E<n>`, numbered as in examples/<id>.md) to at least one line: in the `ex:` list of a SAME line, or in the `[ex: ...]` of a REFINE or NEW line. Link an example to the rule it was used to teach.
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

Inputs: `knowledge.md`, `examples.md`, `knowledge-parts/`, the transcripts of the picked sources, `picked.tsv`, `base.md`, and `coverage-map.md` when there is one.

> You are reviewing a knowledge base built from source texts (video transcripts, documents or book chapters). Its purpose: {PURPOSE}. Check it against the transcripts, in this order:
> 1. distortions and contradictions: sample at least 60 rules (all of them if there are fewer), weighted toward templates, frameworks, numbers, settings and failure modes;
> 2. items lost in the merge: rules in knowledge-parts/ that knowledge.md no longer carries; and rules that say the same thing twice or are split into fragments, with the one line that should replace them {and, when there is a coverage map: concepts credited to picked sources at depth 2 or 3 that are missing};
> 3. wrong example links: sample at least 30;
> 4. {when tags: wrong tags;}
> 5. invented content: anything no transcript supports;
> 6. {a book: example summaries that say more than, or something different from, the passage they summarize: sample at least 30.}
>
> To find a phrase with its context: `python3 -I {S}/find_in_transcript.py <transcript or transcripts folder> "<phrase>" [words of context]`.
> Report, in under 1,500 words: for each finding, the line number in knowledge.md, the transcript evidence and the exact fix (the full replacement line, a deletion, or a line to insert; a fix must not leave an example linked to no rule); then a verdict; then what you did not check. Give exact fixes before commentary; if they do not all fit, say which findings still need their lines. Do not propose changes to the `Illustrates` lines of examples. Edit nothing.

## 8. Review of an addition

Fresh agent, `subagent_type: general-purpose`, `model: opus`. It reads files only and edits nothing.

Inputs: the delta file, `additions/<id>.md`, `knowledge.pre-add-<id>.md`, the new `knowledge.md`, `knowledge-parts/<id>.md`, `examples/<id>.md`, `examples.md`, the new source's transcript, and the earlier sources' transcripts. For a book reviewed once after its last chapter: those files for every chapter id, and the first chapter's `knowledge.pre-add-<id>.md` as the base before the book; say so in the prompt.

> A new source was added to an existing knowledge base. Its purpose: {PURPOSE}. The delta file says how each of the new source's rules was treated: SAME (an existing rule gained this source), REFINE (an existing rule was reworded to carry a new detail or a disagreement) or NEW. Check, in this order:
> 1. wrong SAME: pairs where the new source's rule says something the existing rule does not, so an idea was lost. Check every SAME pair if there are 40 or fewer, otherwise at least 40;
> 2. missed overlap: NEW rules that repeat a rule already in the base (check every NEW rule against its heading and the neighbouring headings), and NEW lines that fold several P items into one and lost a detail in doing so;
> 3. every REFINE: the old meaning is intact, the added detail is in the new source's transcript, each source is cited only for what it says, and a disagreement or a different method shows both views with their source ids;
> 4. NEW rules against the new source's transcript: distortions and invented content (sample at least 40, all if fewer);
> 5. the new source's example links: sample at least 20;
> 6. {when tags: tags on NEW rules;}
> 7. {a book: example summaries that say more than, or something different from, the passage they summarize: sample at least 30.}
>
> To find a phrase with its context: `python3 -I {S}/find_in_transcript.py <transcript or transcripts folder> "<phrase>" [words of context]`.
> Report, in under 1,500 words: for each finding, the line number in the new knowledge.md, the transcript evidence and the exact fix (the full replacement line, a deletion, or a line to insert; a fix must not leave an example linked to no rule); then a verdict; then what you did not check. Edit nothing.

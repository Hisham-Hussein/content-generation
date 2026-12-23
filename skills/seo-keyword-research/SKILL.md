---
name: seo-keyword-research
description: Plans a product's SEO content from real keyword data - pillars, seed keywords, DataForSEO keyword and competitor fetches, relevance scoring, Google's top results for the keywords that matter, and a page plan (one primary keyword per page) saved to the product's Airtable base. Use whenever Hisham wants keyword research, an SEO content plan, a keyword-to-page map, competitor keywords, what ranks on Google for our keywords, "what should we write for SEO", or to refresh or extend an existing keyword plan for any product with a .agents/product-marketing.md, including Arabic / MENA markets, even if he doesn't say "DataForSEO" or "Airtable". Also use it to check a few named keywords in their markets without a full run (a keyword check): "check this keyword", "how hard is X to rank for", "volume of X in Saudi", "what ranks for X".
---

# SEO keyword research

A run turns a product's marketing context into a living keyword plan in its Airtable base: **Pillars → Pages → Keyword Ideas**, plus one run-log row in Search Requests. A script (the content-engine CLI) does every fetch, merge and write; you make every judgment. Re-runs extend the same plan.

## Ground rules

These come from how Hisham works; each has a reason.

- **Money and Airtable need his yes, every time.** DataForSEO calls cost real money, and the base is his live plan. Never pass `--confirm` to `fetch`, `intent`, `results`, `traffic` or `check`, never run `save` or `check --save` without `--dry-run`, and never run `provision`, until Hisham has said yes to that step in this conversation. Show the number (dollars, or rows to create/update) when you ask. One yes covers a whole keyword check (figures, Google's results, traffic, backlinks and page keywords). A later `check --collect` can send paid calls covered by `check --confirm` without a new yes.
- **Never read raw API rows.** Raw responses sit in `<product>/.agents/seo/raw/<runId>/` (Google's results under `results/`, traffic under `traffic/`, backlinks under `backlinks/`, page keywords under `page-keywords/`) and can be thousands of rows; they burn context and invite you to quote numbers out of context. Read only `summary.txt`. For one keyword's full record, its Google results and traffic figures included, use `detail`.
- **Never invent values.** Volume, difficulty, intent, position, competitor ranks, Google's results and traffic figures come from the API or stay empty. Your judgments go only into the plan's own fields (relevance, intent in `claude` mode, page scores, why).
- **Never guess domains or IDs.** Competitor domains, the base ID and record IDs come from Hisham, the summary or a command's output.
- **Short updates.** Hisham isn't an SEO specialist and wants brief answers: what happened, what it costs, what you need from him.

## Running the CLI

Every command goes through the bundled wrapper, which loads content-engine's `.env` (DataForSEO and Airtable secrets live there, never in the product repo) and builds the CLI (quick when nothing changed):

```bash
S=<this skill's directory>/scripts
bash $S/seo.sh <command> --product <absolute path of the product repo> [options]
```

`--product` must be absolute. Each command prints one JSON line on stdout, except `check --confirm`, which prints the figures line first and the final report after it (read the last line for the report); errors go to stderr with exit code 1. Commands:

| Command | What it does | Costs / writes |
|---|---|---|
| `provision` | Creates missing tables and fields in the base, and rewrites any field description that differs from the tool's | Writes schema |
| `pillars` | Lists stored pillars `{id, name, rationale}` | Free read |
| `start --input <file>` | Creates a run, prints `{runId, runDir}` | Local only |
| `fetch --run <id>` | Prints the cost estimate | Free |
| `fetch --run <id> --confirm` | Runs the paid calls; re-running retries only calls not yet ok | **Paid** |
| `merge --run <id>` | Dedupes and folds Arabic variants into `merged.json` | Local only |
| `intent --run <id> [--confirm]` | DataForSEO intent (only in `dataforseo` mode); estimate first | **Paid** with `--confirm` |
| `summary --run <id>` | Writes `summary.txt`, prints its path and counts | Free read |
| `results --run <id>` | Estimate for Google's results: keywords to post (`toPost`) and dollars, plus `pending` / `done` / `failed` tasks and `failedPermanent` (failed keywords never posted again) | Free |
| `results --run <id> --confirm` | Posts a Google results task for each keyword scored 2–3 in `scores.json` with volume above 0 (never one already pending or done), then collects for up to 8 minutes | **Paid** |
| `results --run <id> --collect` | Collects pending tasks only; posts nothing | Free |
| `traffic --run <id> [--plan <file>]` | Estimate for the monthly traffic of the top results of each page's primary keyword | Free |
| `traffic --run <id> [--plan <file>] --confirm` | Runs the traffic calls | **Paid** |
| `detail --run <id> --key <merge key> --market <label>` | One keyword with every source row, its Google results (`results`), traffic figures (`traffic`), Kw. per URL (`kw`: the keywords that URL ranks for) and `notTracked` (URLs DataForSEO doesn't track) | Local only |
| `save --run <id> [--plan <file>] --dry-run` | Validates the plan, prints create/update counts | Free read |
| `save --run <id> [--plan <file>]` | Writes the plan to Airtable | **Writes** |
| `check --input <file>` | Counts the records in the base, then creates the check and prints its `runId`, estimate and record count | Free read |
| `check --run <id> --confirm [--compare]` | Counts again before paying, fetches the check's figures, posts its Google results tasks, collects, then fetches traffic, backlinks and page keywords once no tasks are pending | **Paid** |
| `check --run <id> --collect [--compare]` | Collects pending tasks, then finishes the traffic, backlinks and page keywords calls once none is pending | May send paid calls under the same yes |
| `check --run <id> --save [--compare] [--dry-run]` | Writes the checked keywords, results with backlinks, AI Overview Sources, Page Keywords and a run-log row to Airtable; `--dry-run` prints what it would write | **Writes** / free read |

A market label is `<location_name>/<language_name>` as DataForSEO spells them, e.g. `Egypt/Arabic`, `United Arab Emirates/English`.

## Keyword check

A keyword check looks up a few named keywords in their markets without a full run, Ahrefs Keywords Explorer style: volume, difficulty, CPC, intent and trend, Google's top results with each URL's traffic and Kw., traffic potential, and the results group. It is a run of its own (Run ID `check-…`), so it never touches a run's files.

1. **Write the input file** in a scratch place (e.g. `/tmp/check-input.json`): `{ "keywords": [{ "keyword": "…", "markets": ["Saudi Arabia/Arabic"] }] }`. Spell each keyword as Hisham gave it, since the check reports that spelling. Take the markets from his request, else from the context file's markets; ask when it's unclear. List each keyword once with all its markets: the CLI rejects a keyword named twice, and allows at most 100 keywords in a market.
2. `check --input <file>` creates the check and prints its estimate (`estimate.total` in dollars, at caps, so the real cost is usually lower). It includes backlinks and page keywords. `check --input` counts the records in the base and `--confirm` counts again before the first payment. If the count plus the most this check could add exceeds 45,000, either command stops with `checks stop at 45,000. Nothing was paid.` Tell Hisham and pay nothing. Show Hisham the dollars and ask for his yes. In the same question offer the compare option unless he already asked for it: a free read of his Airtable plan that says which planned page a keyword's results group belongs to.
3. On yes: `check --run <id> --confirm`, plus `--compare` if he said yes to it, with a 600000 ms Bash timeout, since it collects Google's results for up to 8 minutes. Both lines come back at the end: the figures line first, the report on the last line. If the timeout cuts it short, run `--confirm` again (it pays for nothing already recorded) or `--collect`. If `--confirm` stops with `may have been sent`, a request may have been charged with no answer saved. The message names `traffic/call-<n>.intent.json` for traffic, `backlinks/call-<n>.intent.json` for backlinks or `page-keywords/call-<n>.intent.json` for page keywords. Tell Hisham which call to check in the DataForSEO dashboard. Don't re-run on a guess.
4. While the report's `pending` is above 0, run `check --run <id> --collect` (the same `--compare` choice), each with a 600000 ms timeout; Google's first results take about 5 minutes. The loop ends: a task still pending after 3 collects becomes failed, and failed tasks are reported. `unconfirmedPosts` in the output means a results request may have been charged without being recorded: tell Hisham to check the DataForSEO task list. If `--collect` stops with `may have been sent` for a traffic, backlinks or page keywords call, tell Hisham which call to check as in step 3. Don't re-run on a guess.
5. **Present it from the last line's report only**, never from the raw files (`detail` does not work on a check run). Keep it brief, as a table per market when there are more than a few keywords: per keyword and market, volume, KD (null is "no KD", never 0), CPC, intent and trend; the top results with traffic and Kw. per URL, or "not tracked" when `notTracked` (DataForSEO doesn't track that page, not zero traffic); traffic potential (the #1 result's traffic, Ahrefs' definition, "not tracked" when the #1 result is); people also ask; whether Google shows an AI overview, its answer (`aiOverviewText`) and the pages it cites (`aiOverviewSources`: title, URL, site; say when the product's own site is or is not among them); and the results group. Show each keyword's Parent topic (`parentTopic`), the first keyword on the #1 result's list. For each organic result give the number of links to the page (`backlinks`), the number of sites linking to it (`referringDomains`), its page score (`pageScore`) and site score (`siteScore`). These are DataForSEO's scores, not Ahrefs' UR/DR. Leave missing link counts and scores blank and keep zeros. For the top 3 results show the keywords each page ranks for in that market (`pageKeywords`). If `pageKeywordsSkipped` is `not tracked`, say "not tracked". For `http without www`, say "http page without www, no list". With `--compare`, a group's `stored` names the planned keyword it joined, its page and its Results date: say "this keyword belongs to the page you planned for X". List `noData` keywords as "DataForSEO has no data" and `figuresFailed` keywords as "figures call failed (check again to retry)". When `cost.guard` is present, show how many records the base held (`cost.guard.records`) and how many the check could add at most (`cost.guard.bound`). Show the estimate (`cost.estimate`) and actual spend (`cost.spent`) by part, including `backlinks` and `pageKeywords`. Report `stopped` and failed tasks plainly. If any part costs more than its share of the estimate, the check pays nothing more. That includes backlinks and page keywords.
6. **Save only when Hisham asks.** Run `check --run <id> --save --dry-run` (the same `--compare` choice), show him the new and updated rows, the keywords saved with empty figures (`noData`, `figuresFailed`), the `results`, `sources` and Page Keywords (`pageKeywords`) records to create, update and delete, how many SERP Results get new backlinks figures (`backlinksChanged`), the newer lists the save leaves alone (`keptNewerLists`), and the cost, then `check --run <id> --save` after his yes. Saved rows get `check` in Sources, and each keyword's Google results land in the SERP Results table (one record per result with its traffic, Kw. and backlinks) and its AI overview's cited pages in the AI Overview Sources table, both linked to the row. Page Keywords records link to the results for that URL and market. New rows are gap keywords with no relevance or page, so a later run can place them; an existing row keeps its page, relevance and spelling, because the plan owns those.

## The run

### 1. Context and config

1. Find the product repo (usually the current directory; ask if unclear) and read `.agents/product-marketing.md` in full. It gives the product, buyers, markets and competitors.
2. Read `.agents/seo/keyword-research.json`. If it is missing, build it with Hisham:

   ```json
   {
     "airtableBaseId": "appXXXXXXXXXXXXXX",
     "airtableTokenEnv": "<.env variable name>",
     "ownDomain": "example.com",
     "competitorDomains": ["competitor-one.com", "competitor-two.com"],
     "markets": [
       { "location": "Egypt", "language": "Arabic" },
       { "location": "Saudi Arabia", "language": "Arabic" },
       { "location": "United Arab Emirates", "language": "English" }
     ],
     "caps": { "suggestions": 200, "related": 200, "ranked": 200, "site": 200 }
   }
   ```

   Ask for the base ID and the `.env` variable holding its token. Propose competitor domains from the competitors the context file names and get Hisham's confirmation before saving — a wrong domain wastes paid calls on someone else's keywords. Domains are bare and lower case (`example.com`, no `https://` or `www.`). `ownDomain`, `markets` and `caps` are optional; caps default to 200 results per call.
   If `.agents/seo/notes.md` exists, read it too: it holds what is particular to this product's base, such as steps before a save.
3. A new base needs `provision` once (ask first; it adds tables and fields), and so does a base after the tool adds a table or field (e.g. SERP Results, 2026-11-22): a save or check that reports the base is missing one needs the same yes, then `provision`. Its output lists `described` (descriptions it rewrote) and `descriptionDrift` (ones Airtable kept different); neither stops anything. If it exits 1, its `manualMissing` list names fields the API cannot create; give Hisham those names and types to add by hand, then run it again.

### 2. Pillars and seeds

Invoke `marketing-skills:content-strategy` and work from its "Content Pillars and Topic Clusters" and "Keyword Research by Buyer Stage" sections.

- Run `pillars`. On a re-run, reuse stored pillar names exactly (matching is by name), so the plan grows instead of forking.
- Pick 3–5 pillars, each tied to what the product sells.
- **Objective:** every run has one: `launch` (decision and comparison pages first, with awareness basics), `awareness` or `sales`. Take it from Hisham's request, otherwise ask him. It goes in the input file and drives how you score customer impact.
- **Number of blog posts:** ask Hisham how many he wants from this run unless he already said. Step 6 chooses that many.
- Markets come from the config's `markets`, otherwise from the context file; ask only if it doesn't settle them. Run every market they list; never narrow to one country on your own.
- Write seeds per pillar **in each market's language**, spread across buyer stages (awareness, consideration, decision, implementation) with the stage's modifiers ("what is", "best", "vs", "pricing", "how to"). A seed only runs in markets whose language matches its `language`, so an English seed needs an English market.
- Arabic seeds use the words buyers actually type, often colloquial and in the market's own dialect, which differs between Egypt, Saudi Arabia and the UAE (e.g. مشاهير), not formal Modern Standard terms; formal phrasings tend to return near-zero volume.
- Seeds avoid symbols and emoji (letters, digits, spaces and & ' . - + are fine) and stay within 80 characters: Google Ads refuses many other symbols, and one refused seed can fail a whole market's request. `start` refuses such a seed and names it and the character (or the length); rewrite it (usually by dropping the symbol, which doesn't change what people search, or by shortening it) and run `start` again.
- Intent mode: `claude` (you tag intent, free) unless Hisham asks for DataForSEO's intent (`dataforseo`, a second paid step).

**Topic map, before the seeds.** Keyword data only shows what the seeds point at, so a subject nobody seeded is missing from the plan without a trace. Start from the buyer's work instead: list everything the buyer in the context file has to learn, decide or do, from first considering this kind of work to judging its result. Use the goals, jobs, pains and objections in that file, not the product's feature list. Under each step write the subtopics a practitioner would teach a new colleague (for a restaurant opening its first food truck: choosing a pitch, permits, equipment, menu prices, staffing, inspections, measuring a day's takings). Usually 10 to 20 subtopics; merge two that one post would answer. Keep it as a table with the columns Step, Subtopic and Seeds, and show it with the seed table.

Every subtopic gets a seed in each language in the words a buyer would search, or `none:` and the reason it isn't worth looking up. A seed already in the seed table counts.

**Seed table, before the input file.** Put every seed in one table: a row per pillar and language, and these columns:

| Pillar, language | Broad | Awareness | Consideration | Decision | Implementation |
|---|---|---|---|---|---|
| Food delivery permits, English (another product's row) | food truck permit; food truck permit dubai | how to get a food truck permit | none: one authority issues it, nothing to compare | food truck permit cost | food truck permit checklist |

- A seed goes in the stage its own words show: what is / how to / guide (awareness), best / vs / alternatives (consideration), price / reviews / trial (decision), template / example / calculator / steps for using it (implementation), or the same in the market's dialect.
- A bare topic (`food truck permit`) shows no stage: it goes in Broad, which never counts as a filled stage.
- Every stage cell holds a seed, or `none:` and the reason buyers don't search that stage for that pillar. "Enough seeds already" and cost are not reasons.
- Size, because every seed is paid for in each of its markets: one seed per stage cell, two in an Arabic cell when Egypt and the Gulf word it differently; one to three in Broad, the pillar's main word first, then its country or platform versions (`food truck permit dubai`). On top of that, one seed per language for each topic map subtopic no cell covers.

Write the input file from the table (the same seeds, no more and no fewer), outside the product repo (e.g. the session scratchpad):

```json
{
  "markets": [{ "location": "Egypt", "language": "Arabic" }],
  "objective": "launch",
  "intentMode": "claude",
  "seeds": [{ "keyword": "منصة مشاهير", "language": "Arabic", "pillar": "Influencer discovery" }]
}
```

### 3. Fetch (paid)

1. `start --input <file>` → note the `runId`.
2. `fetch --run <id>` → estimate. Show Hisham the topic map and the seed table from step 2 in full, `none:` cells included, then in a few lines the cost as "between $`estimate.minimum` and $`estimate.total`", the number of calls, any `seedsWithoutMarket`. Ask for a yes on the most (`estimate.total`).
3. On yes: `fetch --run <id> --confirm`. Report ok / empty / failed counts and actual cost. If some calls failed, offer one retry (same command; finished calls are skipped).

### 4. Merge and summary

1. `merge --run <id>`. In `dataforseo` mode it also prints `intentEstimate`: ask for a yes, then `intent --run <id> --confirm`, then `merge` is not needed again.
2. `summary --run <id>` → read the file at `path`. Sections: `# notes`, `# keywords` (one tab-separated line per keyword: keyword, merge_key, market, volume, kd, intent, trend_yearly, sources, variants, comp_ranks, position, current_page, results_group), `# pillars`, `# pages` (stored pages with record IDs, status and keywords), `# gap keywords`, `# seed calls`, `# domain calls`, `# failed calls`, `# empty calls`, `# seeds with no market`.
   An empty `comp_ranks` or `position` means "not in that call's capped list", not "does not rank". `results_group` is the merge key of the main keyword of its Google results group, and `-` until step 5 fetches the results.

### 5. Relevance, then Google's results (paid)

Google's top results for a keyword show what kind of page it rewards and which keywords one page can rank for together. They cost money per keyword, so score first and fetch them only for the keywords worth a page.

1. **Score every keyword in the run** (the results step and the save reject scores that skip one):
   - **Relevance 0–3:**
     3 = a buyer of the product would search it and the product serves it directly;
     2 = a buyer plausibly searches it and a page could target it;
     1 = related but probably not a buyer;
     0 = no angle.
     This is a first guess from the keyword's words; Google's first page confirms or lowers it for every blog post (step 6, "Who is searching").
     Only new keywords scored 2–3, and every keyword placed on a page, are saved; the rest stay in the raw files.
   - **Intent** (`claude` mode only): informational, navigational, commercial or transactional, for every keyword. The save needs it on every keyword scored 2–3 and every keyword on a page, and a page may later take a keyword you scored 0–1. In `dataforseo` mode leave intent out.

   Write the scores to `<runDir>/scores.json`: an array of `{mergeKey, market, relevance, intent?}`, one per `# keywords` row, `mergeKey` and `market` copied exactly from the row. The results step picks its keywords from this file and the plan's keywords are assembled from it, so it is the one place scores live. It holds run keywords only; the results step rejects any other.

   **Large runs.** Above roughly 400 keywords, split the scoring so no single context holds thousands of rows:

   ```bash
   node $S/plan-tools.mjs split <runDir>/summary.txt <runDir>/chunks 300
   ```

   Dispatch one helper agent per chunk with: the product context file path, the chunk path, the relevance rubric and intent rule above, the intent mode, and the output path `<runDir>/chunks/scores-NN.json` (an array of `{mergeKey, market, relevance, intent?}`, one per row, `mergeKey` and `market` copied exactly from the row). Then merge the chunks:

   ```bash
   node $S/plan-tools.mjs scores <runDir>/scores.json <runDir>/chunks/scores-*.json
   ```

   It prints `{"keywords": n, "duplicates": [...]}`; `n` should equal the summary's keyword count, or a helper skipped rows. Exit 1 means a keyword was scored twice: keep one entry in the chunk files and merge again. Exit 2 means a usage, read or JSON error: read stderr. When it names a chunk file that is not a JSON array or not valid JSON, dispatch that chunk again.
2. `results --run <id>` → the estimate. If `toPost` is 0, nothing is paid: skip to item 4, collecting first if `pending` is above 0. If the price calls for fewer keywords, never cut by search volume alone: practical how-to searches are small, and a volume cut leaves only the broad words. Keep every topic map subtopic's best keywords first. Otherwise show Hisham the keywords to post and the dollars ($0.0018 a keyword) in a line or two, plus `failedPermanent` when above 0 (keywords DataForSEO refused, which are not posted again), and ask for a yes.
3. On yes: `results --run <id> --confirm`. Run it, and every `--collect`, with a 10-minute Bash timeout (600000 ms): each can collect for 8 minutes.
   - If the output has `stopped`, DataForSEO charged more per keyword than the estimate and nothing more was posted. Report it to Hisham and post nothing more until he decides: the price he said yes to no longer holds. Collecting what was posted stays free.
   - If the command fails with `may already be charged` or `may have been sent before the command stopped`, a request may have created and charged tasks the ledger does not know. Stop and tell Hisham. Every later `results` run, the estimate too, stops on it until the intent file the message names (`results/post-<n>.intent.json`) is deleted; `--collect` still collects and lists such requests in `unconfirmedPosts`. Re-run only after the DataForSEO dashboard's task list shows whether that batch was created, and delete the intent file only on Hisham's yes: if the batch was created, the next `--confirm` pays for those keywords again (up to $0.18 a batch).
   - If `pending` is above 0, run `results --run <id> --collect` (free, posts nothing) until it is 0. A task still pending after its third collect is recorded as failed, so this ends.
   - Report done, failed and `postCostUsd` in a line. Failed keywords are planned from their other data; a later run of this step posts again only temporary failures (its own estimate and yes, cost added), never a refused request (`failedPermanent`). A keyword Google has no results for counts as done, with no results.
4. Re-run `summary --run <id>` and read it again: the `results_group` column is now filled. Its output also counts `resultRows` (keywords with Google results) and `replacedRows` (those where Google sent a poisoned page, unrelated sites in place of the real ones, and DataForSEO took most of the results from Google's Web mode instead; `detail` marks each such result `replaced`). Tell Hisham both numbers in a line.

5. **Complete the topic map.** After saving it to `<runDir>/topics.md` (a run without one: write it now, as step 2 says), read the questions Google shows on the results pages you paid for:

   ```bash
   node $S/plan-tools.mjs questions <runDir>
   ```

   Add a subtopic for each question the buyer would ask at work that the map doesn't answer yet. Then write next to every subtopic the run's keywords scored 2–3 that belong to it, per language (the language the keyword is written in, whatever its market), with their search volume, or `gap` when there are none. Search the run's keywords by the subtopic's various wordings before calling it a gap: scores of 0–1 may hide it. A subtopic whose keywords have no Google results yet can't be judged in step 6: run the results commands (items 2 and 3, own estimate and yes) for its best few keywords with volume.
6. **Look up the gaps.** For each gap, choose one or two wordings per language and prepare one keyword check for all of them (Keyword check, items 1 and 2, without the compare option). Show Hisham the map with its gaps and the price, and ask for his yes. On yes, run it (items 3 and 4), then `check --save` on a further yes, because the plan can only use a keyword that is in this run or in the base. On no, keep the gaps in the map and name them when you show the plan.

### 6. Judgment

This is the part only you can do. Use `marketing-skills:content-strategy` ("Prioritizing Content Ideas", "Searchable vs Shareable", "Content Types") for page scoring and format.

- **Keyword scores come from `scores.json`.** Re-score there when judging the pages changes your view, because the plan's keywords are assembled from it. A keyword you raise to 2–3 has no Google results yet: if it has volume, run step 5's results commands again for it (its own estimate and yes).
- **Pages:** start the clusters from the results groups. Keywords in one group share at least 3 of Google's top results, so one page can usually rank for all of them; a group is a suggestion, not a page. Keywords in one-keyword groups, common in noisy Arabic results, and keywords without results (`-`) are grouped by judgment. Groups never span markets, because Google localises results, so whether countries share a page stays the rule below. Each page gets exactly one primary keyword plus supporting ones, and each keyword sits on at most one page. One page per language serves every market in that language (one Arabic page for Egypt, Saudi Arabia and the UAE); give a country its own page only when the topic exists only there (e.g. Mawthooq, a Saudi licence) or that country's own words have real search volume. When a keyword is weak (relevance 0–1) or locked elsewhere in one market, narrow the page's markets or leave that keyword off. Extend before you add: if a stored page already covers a cluster, list it with its `id` and its full new keyword set; a stored one-country page can be widened to the other markets of its language.
- **Read the results before setting each page:** run `detail` for its primary keyword in each of its markets and read `results`, because Google's top results show what it rewards for that search:
  - the kind of page that ranks (list, tool, guide, product page) sets the content type and what the title may promise. Where nearly all of them are tools, a guide won't rank: plan a tool page if the product can offer one, otherwise leave the keyword out and say so;
  - a broad keyword whose results cover the whole topic suits a hub;
  - forums and social posts in the top results mean easy competition: the check on a KD of 0 or none;
  - the people-also-ask questions are candidate subheadings; note them in "why this page" only when they change the page.
- **Blog posts: draft more than you need.** A blog post is a page that informs: a guide, a how-to, a list, prices explained, statistics. A page that sells the product (landing, product, feature, use case, pricing, comparison, best-tools list) is not a blog post, and the blog post rules don't apply to it. Draft at least one post for every topic map subtopic that has a keyword, and at least twice as many posts as Hisham wants, as far as the keywords scored 2–3 allow, and count the stored planned posts in the run's markets among them. Don't pick a post's primary keyword by search volume. Two wordings of one topic in different results groups have different first pages on Google, so draft one post for each of those groups, even when they look like the same post: only their visits show which wording to write for. Include awareness drafts (what a term means, types, trends, whether the work pays), at least twice as many as their places. "Choosing the blog posts" below merges them and drops the weak ones.
- **Hubs (Corey's hub and spoke, `content-strategy` "Hub and Spoke"):** each pillar with several pages in a language gets one hub page: a comprehensive overview targeting the pillar's broad, short keyword. Its narrower long-tail pages set `hub` to it; a spoke can itself be the hub of narrower pages when the topic has that depth. A page that fits no cluster can stand alone. Existing pages get their hubs when you list them.
- **Re-score the whole backlog:** list every stored page whose status is planned or empty and that has a market in this run, with fresh scores; the save rejects a plan that leaves one out. Pages outside the run's markets keep their scores until a run covers them, so a run across all markets re-scores the whole backlog. Retire a planned page that was merged into another or is obsolete with a drop entry. A keyword on a page whose status is writing or published is locked to that page and role.
- **Page scores:** score each page 1–10 on customer impact (against the run's objective: an awareness run ranks awareness pages higher, a sales run decision pages), content fit and resources. Search potential is computed by the CLI from the page's volume and its primary keyword's difficulty; never set it. Set buyer stage, format and content type, and write "why this page" in one or two plain sentences grounded in the summary's numbers. A blog post's "why" ends with one more sentence: what the post adds ("Choosing the blog posts", item 3).
- **Before saving, three checks:** (1) do the pillars still fit the data? Rename, merge or add pillars (a renamed pillar is new; the old one keeps the pages you don't list). (2) the mix: the dry run prints page counts by buyer stage, intent and format for the top 10 and for all planned pages; compare them with the objective and rebalance customer impact if they don't fit. Corey's 60% searchable, 30% shareable, 10% experimental is a starting ratio, not a rule. (3) Hubs: the dry run's `withoutHub` lists planned pages with no hub that no page has as hub; give each a hub, or keep it standalone only when it fits no cluster.

**Write the plan.** Read `references/plan-format.md` for the exact JSON shape, field values and the save's validation rules. Write your pillars and pages to `<runDir>/judgment.json` (`{runId, notes?, pillars, pages}`), then build the plan from it, in every run, large or small:

```bash
node $S/plan-tools.mjs assemble <runDir>/judgment.json <runDir>/plan.json <runDir>/scores.json
```

This makes the plan's keywords exactly `scores.json`, the scores the results step used, so never write them into the plan by hand. Assemble again after every change to either file.

**Who is searching (every blog post draft, before paying for traffic).** A keyword can sound right and still be searched by other people: fans looking for accounts to follow search the names of the same creators a brand would hire, and people looking for lunch search for the same food trucks an event organiser would book. Visits can't show this, because a page the larger crowd loves gets more of them. Google's first page can, since Google has learned what those searchers want.

1. Dispatch one helper agent to judge it. You wrote the drafts and saw their volumes, so you would defend them. Give it the product context file path, the primary keywords with their markets and nothing else about the drafts (no titles, volumes, visits or opinions), items 2 and 3 below, and the output path `<runDir>/searchers.json`.
2. For each keyword and market, read the first page:

   ```bash
   bash $S/seo.sh detail --product <product> --run <id> --key '<merge key>' --market '<label>' | jq '{organic: [.results.organic[]? | {position, title, url}], questions: .results.peopleAlsoAsk, aiOverview: .results.aiOverviewText, aiOverviewSources: [.results.aiOverviewSources[]? | {title, url}]}'
   ```

   Decide for each result whether it is made for the product's buyer (the person the context file says buys it, doing that job) or for someone else, such as the general public, the suppliers the buyer would hire, students or job seekers. Take the buyer, the suppliers and the field from the context file, never from this skill's examples. Look at what it gives its reader: prices, hiring, comparing and how to run the work serve a buyer; news, entertainment, personal profiles and tag pages serve the general public; "how to become" and "how to apply" serve the supplier. A page that explains a term or the field counts by who it is written for: the buyer when it explains it for people doing the buyer's work (who to hire, how to run it, what it brings a company), someone else when it is a dictionary, an encyclopedia or a page for another trade. When the title and address don't settle it, open the page; if it doesn't open, don't count it for the buyer. Judge the results as they are, never what our own post could say: a post written for buyers doesn't rank where Google serves someone else, and the few who find it aren't buyers.
   Then read the AI overview, Google's own summary of what the searcher wants, and decide who its answer is written for: the buyer doing the work, or someone else. It is one answer that can change, so it settles a mixed page and never overrules a clear one.
3. Give each keyword and market one verdict and write `{mergeKey, market, searcher, buyerUrls, overviewFor, value, reason}` per pair to the output file. `searcher` is the verdict, spelled exactly as below, `buyerUrls` are the results made for the buyer, `overviewFor` is `buyer`, `someone else` or `none` (no overview text), and `reason` is one sentence on what the page and the overview show.

   The page passes with four or more results for the buyer, and fails with none or one. With two or three, the overview decides; without an overview, three pass and two fail.
   - `buyer now`: passes, and most of the buyer results serve choosing a product or supplier;
   - `buyer earlier`: passes, and most of them serve learning or planning. The same person at an earlier stage, not anyone interested in the same field;
   - `someone else`: fails;
   - `no results`: the run holds no Google results for the keyword in that market (none fetched, or the keyword isn't in that market).

   `value` is what a good post on this search is worth to the buyer and the product (Ahrefs' business potential), the same in every market:
   - 3: it helps the buyer do a job the context file says the product does today, so the product is the natural next step. Name that job in `reason`; if you can't, it's 2;
   - 2: it helps the buyer do or decide another part of the same work: planning it (from examples too), its price, who to hire for it, its paperwork, measuring it;
   - 1: awareness. It informs the buyer about the field the product works in: what a term means, types, trends, statistics, whether the work is worth doing. The buyer finds the product early and moves on to the consideration, decision and implementation posts;
   - 0: the topic is outside that field.
4. Apply the verdicts. `someone else` in a market: set the keyword, and the rest of its results group except keywords that passed on their own first page, to relevance 1 in `scores.json` for that market, and take the market off the draft. A draft left with no market is dropped, whatever its volume. `buyer earlier` sets the buyer stage to awareness or consideration, `buyer now` to consideration or decision. `no results` takes nothing off a draft that passed in another market of its language; a draft with no results anywhere can't be judged, so leave it out unless its value is 3 and its subtopic has no other draft. A draft of value 0 is dropped too. If fewer drafts are left than twice the posts Hisham wants, draft more from the keywords still scored 2–3 and have them judged the same way, subtopics without a passing draft first, until you have enough or the keywords run out. Fewer good posts beat filling the number.

**Traffic of the top results (paid).** Once the pages are drafted in `plan.json`:

1. `traffic --run <id>` → the estimate (`estimate` in dollars, `calls`, `urls`, `withoutResults`). Show Hisham the dollars, the URL count and the primary keywords in `withoutResults` (no Google results, so nothing to measure), and ask for a yes.
2. On yes: `traffic --run <id> --confirm`; report `costUsd` and any `failedCalls`. If `traffic` fails with `may have been sent before the command stopped`, a call may have been charged with no answer saved. Stop and tell Hisham. Every later `traffic` run stops on it until the intent file the message names (`traffic/call-<n>.intent.json`) is deleted: delete it only on Hisham's yes, after the DataForSEO dashboard shows whether the call was charged, because the next `--confirm` sends that call again.
3. Read the figures with `detail` (its `traffic` key: estimated monthly visits per top URL; `kw`: the keywords each URL ranks for). A URL in `notTracked` is not tracked by DataForSEO, not 0. The figures choose the blog posts (below). For a page that sells the product they are background only.

A primary in `withoutResults` is judged from its other data; running step 5's results commands after the plan names it fetches its results if it qualifies (scored 2–3, volume above 0). Running `traffic` again after you change a primary pays only for URLs not measured yet.

**Choosing the blog posts.** After the traffic step, in this order:

1. **Count the visits.** Before planning a post, check how many monthly visits the pages on Google's first page get for its primary keyword. Run this for each market of the post, and add the markets together:

   ```bash
   bash $S/seo.sh detail --product <product> --run <id> --key '<merge key>' --market '<label>' | jq '. as $d | {volume: .merged.searchVolume, visits: ([$d.traffic // {} | .[] | numbers] | add), pages: [$d.results.organic[]? | {position, title, url, visits: $d.traffic[.url]}]}'
   ```

   Count only the visits of the pages in the keyword's `buyerUrls` (`searchers.json`): the others come from people who won't buy. Also take out the visits of a page about another or a broader topic, such as a site's homepage: they come from other searches. If fewer than three of the pages left have a visit figure, counted over all the post's markets, DataForSEO doesn't cover them well enough to judge by: use the total search volume of all the post's keywords in all its markets instead, and call it search volume when you show it.
2. **Merge, then choose by value.** Merge the drafts that are one topic in different words: the one with the highest number stays (visits win over search volume), with its primary keyword, and takes the others' keywords as supporting ones. Then choose. Business fit comes before traffic, because posts that help buyers do their work bring customers sooner than popular ones that only inform. Awareness posts are still worth a share: buyers who are only learning find the product through them.
   - Keep about 20% of the posts, rounded, for awareness (value 1): 3 of 15, 6 of 30. Hisham can set another share. The rest are consideration, decision and implementation posts (value 2 or 3). Choose each kind separately by the steps below, so neither pushes the other out. Awareness places that no awareness post earns go to those posts, never the other way round.
   - Put each post under its topic map subtopic. Lists of the same kind for different places or niches are one subtopic.
   - Take the best post of every subtopic: the highest value, then the highest number. Order these by value, then number, and keep them from the top until you have as many as Hisham wants.
   - If places are left, go round the subtopics again for their next best posts, in the same order, until the places or the posts run out. Between posts with the same value and close numbers, take the one with the lower keyword difficulty.
   - Posts under one visit a month count as equal: order them by the search volume of all their keywords. Visits are estimates, and small guides often show none although people do search for them.
   - Drop a post with neither visits nor searches, even if that leaves fewer, unless its value is 3 and it is its subtopic's only post: keep that one, set its format to `both`, and say it has no measured searches. It earns its place in social posts and sales conversations.

   Visits and search volume aren't measured the same way: when that decides which post makes the cut, say so and let Hisham choose. A new post that falls out is left out of `judgment.json`; a stored planned one gets a drop entry. This choice doesn't set the writing order, which stays with priority, and the page scores don't change because of it.
3. **Say what each post adds.** For each kept post, open the top three results of its primary keyword (the next ones when a page doesn't load) and write one sentence on what our post will offer that none of them does: original data, a real product example, a working tool or template, a clearer answer (the information-gain gate in `content-strategy`). It must come from what you read there and from what the context file says the product really has. If there is nothing, drop the post and take the next one in the order. If no result opens, write "not checked: the top results didn't open" instead of guessing.
4. **Ask about the keyword check, in every run.** Prepare one keyword check of every planned page's primary keyword in the page's markets (Keyword check, items 1 and 2, without the compare option); preparing it is free and gives the price. Then stop and ask Hisham, before anything is saved. In one short message give him the posts kept, in priority order, each with its subtopic, value (awareness for 1), who is searching (buyer now or earlier) and number, the subtopics left without a post and why, the posts dropped with their numbers, the drafts dropped because someone else is searching, the price, and what the check would add: which keyword brings the most visits to each of the top three pages on Google, and how many websites link to each page on the first page. If he says no, go to step 7 without it. If he says yes, run it (Keyword check, items 3 and 4), then:
   - **A better wording:** if most of the top pages' visits come from another wording of the same topic, make that wording the post's primary keyword and the old one supporting. A wording in this run needs a score of 2–3 in `scores.json`. A wording that is neither in this run nor in the base has to be saved there before the plan can use it: run a second keyword check of only those wordings, with its own price and yes, then `check --save` on his yes.
   - **Another topic:** if a page's visits come from another topic, take them out of the post's number and go back to item 2.
   - **Links:** between posts with similar numbers, prefer the one whose first-page results have fewer linking websites. Links from hundreds of websites mean a very slim chance of outranking them.

   Tell him only what the check changed in the plan. Don't save the first check yet: rows a newer check saved don't take the run's own figures, so it is saved after the plan (step 7).

### 7. Save

1. Make sure `<runDir>/plan.json` (the default path `save` reads) is assembled from your latest `judgment.json` and `scores.json`.
2. `save --run <id> --dry-run`. Errors are printed one per line; fix `judgment.json` or `scores.json`, assemble again, and repeat until it prints the counts.
3. Show Hisham the counts (pillars, pages, keywords to create / update), the pages to be deleted by name, the blog posts chosen, the mix against the objective, the pages left without a hub and the top pages by priority. Follow any save steps in `.agents/seo/notes.md` before and after. On yes: `save --run <id>`.
4. If a keyword check ran in step 6, offer to save it now (Keyword check, item 6).
5. Finish in at most three short lines: what was saved, the full cost (fetch, intent, results, traffic and any keyword check), anything he must do (e.g. review pages in Airtable).

Besides the plan, the save writes each keyword's Google results from this run: on its Keyword Ideas row the SERP link, people also ask, AI overview and its answer text, results group and results date; in the AI Overview Sources table one record per page the overview cites (order, site, title, URL, domain, quoted text), linked to the row; in the SERP Results table one record per organic result (position, title, URL, domain, market, results date, and for a page's primary keyword the traffic and Kw. once traffic was fetched), linked to the row, so Hisham sorts and filters them like Ahrefs' SERP overview. The dry run's keyword counts include the row changes and its `results` and `sources` count the SERP Results and AI Overview Sources records to create, update and delete. A keyword with no result this run (not fetched, or its task failed) keeps its stored results fields and records, so a re-run never blanks them. The run's logged cost adds the results and traffic costs to fetch and intent.

Saving the same plan twice changes nothing, so a re-run of `save` after an interruption is safe.

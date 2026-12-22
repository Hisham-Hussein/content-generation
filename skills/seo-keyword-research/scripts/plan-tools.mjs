#!/usr/bin/env node
// Helpers for the plan. No command judges anything; they only move rows and JSON.
//
//   split <summary.txt> <out dir> [rows per chunk = 300]
//     Writes the "# keywords" section of summary.txt as keywords-01.tsv, keywords-02.tsv, ...
//     (each with the header line), and prints {"chunks": n, "keywords": total}.
//
//   scores <out scores.json> <scores-*.json ...>
//     Each scores file = an array of {mergeKey, market, relevance, intent?}. Concatenates them
//     in order into one array at <out> and prints {"keywords": n, "duplicates": [...]};
//     exits 1 (the file is still written) when a mergeKey|market is scored twice.
//
//   assemble <judgment.json> <out plan.json> <scores.json ...>
//     judgment.json = {runId, notes?, pillars, pages}; the scores files are read as by scores
//     (normally the one scores.json). Writes the plan the CLI's save reads and prints
//     {"keywords": n, "duplicates": [...]}; exits 1 when a keyword is scored twice.
//
//   questions <run dir>
//     Prints one line per distinct "people also ask" question on the saved Google results of the
//     keywords scored 2-3 in <run dir>/scores.json: how many results pages show it, the languages
//     of their markets, and the question, tab-separated, most shown first.
//
// Any usage, read or JSON error exits 2, with the reason (and the file, for JSON) on stderr.
import { mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';

const [command, ...args] = process.argv.slice(2);

async function split(summaryPath, outDir, size = '300') {
  const perChunk = Number.parseInt(size, 10);
  if (!Number.isInteger(perChunk) || perChunk < 1) throw new Error('rows per chunk must be a positive integer');
  const lines = (await readFile(summaryPath, 'utf8')).split('\n');
  const start = lines.indexOf('# keywords');
  if (start === -1) throw new Error('summary has no "# keywords" section');
  const header = lines[start + 1];
  const rows = [];
  for (let i = start + 2; i < lines.length && lines[i] !== '' && !lines[i].startsWith('# '); i++) {
    if (lines[i] !== '(none)') rows.push(lines[i]);
  }
  await mkdir(outDir, { recursive: true });
  let chunks = 0;
  for (let i = 0; i < rows.length; i += perChunk) {
    chunks += 1;
    const name = `keywords-${String(chunks).padStart(2, '0')}.tsv`;
    await writeFile(join(outDir, name), `${[header, ...rows.slice(i, i + perChunk)].join('\n')}\n`, 'utf8');
  }
  console.log(JSON.stringify({ chunks, keywords: rows.length }));
}

// Reads one JSON file; a parse error names the file, so the caller knows which one to write again.
async function readJsonFile(path) {
  const text = await readFile(path, 'utf8');
  try {
    return JSON.parse(text);
  } catch (error) {
    throw new Error(`${path} is not valid JSON: ${error.message}`);
  }
}

// Reads the scores files in order; returns every entry and the mergeKey|market keys seen twice.
async function readScores(command, scorePaths) {
  if (scorePaths.length === 0) throw new Error(`${command} needs at least one scores file`);
  const keywords = [];
  const seen = new Map();
  for (const path of scorePaths) {
    const entries = await readJsonFile(path);
    if (!Array.isArray(entries)) throw new Error(`${path} must contain a JSON array`);
    for (const entry of entries) {
      const key = `${entry.mergeKey}|${entry.market}`;
      seen.set(key, (seen.get(key) ?? 0) + 1);
      keywords.push(entry);
    }
  }
  const duplicates = [...seen].filter(([, count]) => count > 1).map(([key]) => key);
  return { keywords, duplicates };
}

async function scores(outPath, scorePaths) {
  const { keywords, duplicates } = await readScores('scores', scorePaths);
  await writeFile(outPath, `${JSON.stringify(keywords, null, 2)}\n`, 'utf8');
  console.log(JSON.stringify({ keywords: keywords.length, duplicates }));
  if (duplicates.length > 0) process.exitCode = 1;
}

async function assemble(judgmentPath, outPath, scorePaths) {
  const { keywords, duplicates } = await readScores('assemble', scorePaths);
  const judgment = await readJsonFile(judgmentPath);
  const plan = {
    runId: judgment.runId,
    ...(judgment.notes === undefined ? {} : { notes: judgment.notes }),
    pillars: judgment.pillars ?? [],
    keywords,
    pages: judgment.pages ?? [],
  };
  await writeFile(outPath, `${JSON.stringify(plan, null, 2)}\n`, 'utf8');
  console.log(JSON.stringify({ keywords: keywords.length, duplicates }));
  if (duplicates.length > 0) process.exitCode = 1;
}

async function questions(runDir) {
  const { keywords } = await readScores('questions', [join(runDir, 'scores.json')]);
  const wanted = new Set(keywords.filter(entry => entry.relevance >= 2).map(entry => `${entry.mergeKey}|${entry.market}`));
  const found = new Map();
  const dir = join(runDir, 'results');
  for (const name of (await readdir(dir)).filter(file => file.endsWith('.json')).sort()) {
    const body = await readJsonFile(join(dir, name));
    for (const task of Array.isArray(body?.tasks) ? body.tasks : []) {
      const tag = task?.data?.tag;
      if (!wanted.has(tag)) continue;
      for (const item of (task.result ?? []).flatMap(result => result?.items ?? [])) {
        if (item?.type !== 'people_also_ask') continue;
        for (const { title } of item.items ?? []) {
          if (typeof title !== 'string' || title.trim() === '') continue;
          const entry = found.get(title.trim()) ?? { tags: new Set(), languages: new Set() };
          entry.tags.add(tag);
          entry.languages.add(tag.slice(tag.lastIndexOf('/') + 1));
          found.set(title.trim(), entry);
        }
      }
    }
  }
  const rows = [...found].sort((a, b) => b[1].tags.size - a[1].tags.size || a[0].localeCompare(b[0]));
  for (const [question, { tags, languages }] of rows) console.log(`${tags.size}\t${[...languages].sort().join(',')}\t${question}`);
}

try {
  if (command === 'split') await split(args[0], args[1], args[2]);
  else if (command === 'scores') await scores(args[0], args.slice(1));
  else if (command === 'assemble') await assemble(args[0], args[1], args.slice(2));
  else if (command === 'questions' && args.length === 1) await questions(args[0]);
  else throw new Error('usage: plan-tools.mjs split <summary.txt> <out dir> [size] | scores <scores.json> <scores-*.json...> | assemble <judgment.json> <plan.json> <scores.json...> | questions <run dir>');
} catch (error) {
  console.error(`plan-tools: ${error.message}`);
  process.exitCode = 2;
}

/** Verify the editorial snapshot. --sources checks pre-existing local texts,
 * never downloads documents and never modifies the review or source hashes. */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { reviewFor } from '../src/data/research/index.ts';
import { demoFor } from '../src/data/paper-experiments.ts';
import { equationKeys } from '../src/data/paper-keys/index.ts';
import { sequenceFor } from '../src/data/paper-sequences.ts';
import { stepSolutions } from '../src/data/paper-solutions/index.ts';
import { evidenceChecks } from '../src/data/paper-evidence/index.ts';
import { predictions } from '../src/data/paper-predictions/index.ts';
import { claimFor } from '../src/lib/paper-claim.ts';
import { preparePrediction } from '../src/lib/paper-prediction.ts';
import { evidenceTrail } from '../src/lib/paper-portable.ts';
import papers from '../src/data/papers.json' with { type: 'json' };

const dir = 'editorial/learning-studio/paper-reviews/';
const records = JSON.parse(readFileSync(dir + 'manifest.json', 'utf8')).items;
const digest = (bytes) => createHash('sha256').update(bytes).digest('hex');
const book = new Map(papers.map((p) => [p.id, p]));
assert.equal(records.length, 200);
assert.equal(new Set(records.map((r) => r.id)).size, 200);
const primaryByURL = new Map(records.map((r) => [r.original, r.id]));
const counts = {
  original: 0,
  companion: 0,
  up: 0,
  same: 0,
  down: 0,
  A: 0,
  B: 0,
  reported: 0,
  example: 0,
};
const links = new Set();
const ids = new Set(),
  textCache = new Map();
const sources = process.argv.includes('--sources');

function verifySource(id, expected) {
  assert.ok(book.has(id) && /^[a-z0-9-]+$/.test(id), String(id));
  if (!textCache.has(id)) textCache.set(id, digest(readFileSync('.paper-text/' + id + '.txt')));
  assert.equal(textCache.get(id), expected, id + ' local text changed');
}

function snapshot(entry) {
  const id = entry.id,
    r = reviewFor.get(id),
    p = book.get(id),
    demo = demoFor.get(id);
  const path = sequenceFor.get(id);
  const problem = predictions[id],
    inference = evidenceChecks[id],
    response = stepSolutions[id];
  assert.ok(r && p && problem && inference && response && path, id + ' missing practice material');
  assert.equal(r.fullText ?? p.url, entry.original, id + ' original edition');
  assert.equal(r.next.url, entry.companion.url, id + ' related edition');
  assert.equal(!!entry.primaryTextSHA256, !!entry.companionTextSHA256, id + ' partial text record');
  assert.equal(Boolean(entry.primaryTextSHA256), !!r.model, id + ' reviewed batch');
  const companion = primaryByURL.get(entry.companion.url);
  if (entry.primaryTextSHA256 && sources) {
    verifySource(id, entry.primaryTextSHA256);
    verifySource(companion, entry.companionTextSHA256);
    assert.notEqual(companion, id, 'companion is the same paper');
    counts.original++;
    counts.companion++;
    links.add(companion);
  }
  const [en, zh] = ['en', 'zh'].map((lang) => {
    const task = preparePrediction(r, demo, problem, lang);
    const quiz = claimFor(id, inference, lang);
    const citations = evidenceTrail(p, lang);
    assert.equal(quiz.choices[quiz.target], inference.claim[lang]);
    assert.equal(quiz.reason, inference.why[lang]);
    assert.equal(citations.filter((c) => c.limit).length, 1);
    assert.equal(citations.length, p[lang].found.length + 1);
    assert.equal(task.comparison.length, 3);
    return {
      key: quiz.target ? 'B' : 'A',
      direction: task.direction,
      settings: task.values.map((v) => [v.url, v.value]),
      steps: task.comparison.map((c) => c.cells.map((v) => v.text)),
      sources: citations.map((c) => [c.primary.href, c.other?.href]),
    };
  });
  assert.deepEqual(en, zh, id + ' settings, intermediate results, keys or evidence differ');
  counts[en.direction]++;
  counts[en.key]++;
  counts[r.comparison.kind]++;
  const materials = [
    id,
    equationKeys[id],
    path.sequence.id,
    path.index,
    path.step,
    path.sequence.mission,
    path.sequence.answer,
    problem,
    en,
    inference,
    response,
    entry.textSHA256,
    entry.contextSHA256,
  ];
  const practiceSHA256 = digest(JSON.stringify(materials));
  assert(!ids.has(practiceSHA256));
  ids.add(practiceSHA256);
  return {
    id,
    route: path.sequence.id,
    step: path.index + 1,
    pair: [problem.a, problem.b],
    change: en.direction,
    claim: en.key,
    comparison: r.comparison.kind,
    practiceSHA256,
  };
}

const items = records.map(snapshot);
const charts = JSON.parse(readFileSync(dir + 'chart-pages.json', 'utf8'));
const positions = JSON.parse(readFileSync('src/data/paper-chart-pages.json', 'utf8'));
assert.equal(charts.schema, 1);
assert.equal(charts.status, 'ai-self-check');
assert.equal(charts.items.length, counts.reported);
const chartIDs = new Set();
const recorded = JSON.parse(readFileSync(dir + 'chart-cells.json', 'utf8'));
const tasks = JSON.parse(readFileSync('src/data/paper-chart-questions.json', 'utf8'));
assert.equal(recorded.status, 'ai-self-check');
assert.equal(recorded.schema, 1);
const cells = new Map(recorded.items.map((v) => [v.id, v]));
assert.equal(cells.size, recorded.items.length);
assert.equal(cells.size, counts.reported);
assert.deepEqual([...cells.keys()].sort(), Object.keys(tasks).sort());
let cellCount = 0;
let checkedText = 0,
  sheetCount = 0;
for (const c of charts.items) {
  const paper = reviewFor.get(c.id);
  assert.ok(!chartIDs.has(c.id) && paper?.comparison.kind === 'reported', c.id);
  chartIDs.add(c.id);
  const ref = cells.get(c.id);
  assert.ok(ref, c.id + ' missing chart measurements');
  assert.deepEqual(
    ref.values,
    paper.comparison.rows.map((row) => row[1]),
    c.id + ' reported values',
  );
  assert.equal(ref.source, c.source, c.id + ' chart copy');
  assert.equal((ref.cells ?? ref.observations).length, ref.values.length);
  assert.equal(
    ref.exerciseSHA256,
    digest(JSON.stringify([paper.comparison, tasks[c.id]])),
    c.id + ' chart and exercise need checking',
  );
  cellCount += ref.values.length;
  assert.equal(c.source, paper.fullText ?? book.get(c.id).url, c.id + ' chart edition');
  assert.ok(!c.source.includes('#') && /^https:\/\//.test(c.source), c.id);
  assert.deepEqual(c.pages, positions[c.id], c.id + ' chart pages');
  assert.ok(
    c.pages.length && c.pages.every((v, i) => Number.isSafeInteger(v) && v > (c.pages[i - 1] ?? 0)),
  );
  sheetCount += c.pages.length;
  if (c.textSHA256) {
    if (sources) {
      verifySource(c.id, c.textSHA256);
      checkedText++;
    }
  } else assert.ok(['pdf-figure-and-text', 'pdf-text'].includes(c.method));
}
assert.equal(Object.keys(positions).length, chartIDs.size);
assert.equal(cellCount, 519);
if (sources) {
  assert.equal(counts.original, 179);
  assert.equal(counts.companion, 179);
}
// The candidate is output for a scoped diff. Updating the evidence ledger
// requires editorial review. There is deliberately no write/update option.
if (process.argv.includes('--candidate')) process.stdout.write(JSON.stringify(items));
else {
  const audit = JSON.parse(readFileSync(dir + 'practice.json', 'utf8'));
  assert.equal(audit.schema, 1);
  assert.equal(audit.status, 'ai-self-check');
  assert.equal(audit.items.length, items.length);
  for (const [i, item] of items.entries())
    assert.deepEqual(item, audit.items[i], item.id + ' recheck changed practice before release');
  console.log(
    'Practice records',
    items.length,
    JSON.stringify(counts),
    'charted values',
    cellCount,
    'chart PDF targets',
    sheetCount,
    'chart text digests checked',
    checkedText,
    sources ? 'distinct companion texts ' + links.size : 'source cache not requested',
  );
}

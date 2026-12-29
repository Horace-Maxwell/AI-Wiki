// Use --list to inspect paired prompts. Add --reviewed to reject a missing,
// stale or unexamined observation. Always review the meaning in context.
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { research } from '../src/data/research/index.ts';
import { paperSequences } from '../src/data/paper-sequences.ts';
import { equationKeys } from '../src/data/paper-keys/index.ts';
import { equationNotes } from '../src/data/paper-lines/index.ts';
import { stepSolutions } from '../src/data/paper-solutions/index.ts';
import { predictions } from '../src/data/paper-predictions/index.ts';
import { evidenceChecks } from '../src/data/paper-evidence/index.ts';
import { readFileSync } from 'node:fs';
const ledger = JSON.parse(
  readFileSync('editorial/learning-studio/paper-reviews/numeric-pairs.json', 'utf8'),
);
assert.equal(ledger.schema, 1);
const pending = new Set(Object.keys(ledger.pairs));
const changed = [];
const coverage = new Set();
const papers = JSON.parse(readFileSync('src/data/papers.json', 'utf8'));
const out = [];
function walk(o, key, name) {
  if (!o || typeof o !== 'object') return;
  if (Object.hasOwn(o, 'en') || Object.hasOwn(o, 'zh')) {
    assert.equal(typeof o.en, 'string', name + ' ' + key + ' en');
    assert.equal(typeof o.zh, 'string', name + ' ' + key + ' zh');
    out.push([name, key, o.en, o.zh]);
  } else for (const [k, v] of Object.entries(o)) walk(v, key ? key + '.' + k : k, name);
}
for (const r of research) {
  const k = r.id;
  for (const [field, set] of Object.entries({
    study: r,
    answer: stepSolutions[k],
    predict: predictions[k],
    evidence: evidenceChecks[k],
  }))
    walk(set, field, k);
}
for (const v of paperSequences) walk(v, 'path', v.id);
function short(x, y, field, id) {
  assert.equal(typeof x, typeof y, id + ' ' + field);
  if (typeof x === 'string') out.push([id, field, x, y]);
  else if (x == null || y == null) assert.equal(x, y, id + ' ' + field);
  else if (x && y && typeof x === 'object' && typeof y === 'object') {
    assert.deepEqual(Object.keys(x).sort(), Object.keys(y).sort(), id + ' ' + field);
    for (const k of Object.keys(x)) short(x[k], y[k], field + '.' + k, id);
  }
}
for (const p of papers) short(p.en, p.zh, 'brief', p.id);
for (const { id } of research) {
  assert.equal(equationNotes[id].en.length, equationNotes[id].zh.length, id);
  for (const [glyph, en, zh] of equationKeys[id]) out.push([id, 'key.' + glyph, en, zh]);
  for (const [i, en] of equationNotes[id].en.entries())
    out.push([id, 'formula.' + i, en, equationNotes[id].zh[i]]);
}
for (const [id, c] of Object.entries(
  JSON.parse(readFileSync('src/data/paper-chart-questions.json', 'utf8')),
))
  walk(c, 'question', id);
const byKey = new Map();
const groups = {};
const magnitudes = (s) =>
  [...s.matchAll(/\d+(?:,\d{3})*(?:\.\d+)?/g)]
    .map(([n]) => Number(n.replaceAll(',', '')))
    .sort((a, b) => a - b);
const tokens = (s) =>
  [...s.matchAll(/[-−]?\d+(?:,\d{3})*(?:\.\d+)?%?/g)]
    .map(([n]) => n.replace('−', '-').replaceAll(',', ''))
    .sort();
const alerts = { digits: 0, signOrPercent: 0 };
for (const [id, field, en, zh] of out) {
  const name = id + ' ' + field;
  assert.ok(en?.trim() && zh?.trim(), name);
  assert.ok(!byKey.has(name), name);
  byKey.set(name, [en, zh]);
  const kind = field.split('.')[0];
  coverage.add(id + ' ' + kind);
  groups[kind] = (groups[kind] ?? 0) + 1;
  const tag =
    magnitudes(en).join('|') !== magnitudes(zh).join('|')
      ? 'digits'
      : tokens(en).join('|') !== tokens(zh).join('|')
        ? 'signOrPercent'
        : null;
  if (tag) {
    alerts[tag]++;
    const observation = ledger.pairs[name];
    pending.delete(name);
    const digest = createHash('sha256')
      .update(JSON.stringify([en, zh]))
      .digest('hex');
    const matches =
      observation?.flag === tag && observation?.sha256 === digest && observation?.note?.trim();
    if (!matches) changed.push(name);
    if (process.argv.includes('--list'))
      console.log(tag, name, '\n EN', en, '\n ZH', zh, '\n', matches || 'Review required.');
  }
}
assert.equal(papers.length, research.length);
assert.deepEqual(new Set(papers.map((p) => p.id)), new Set(research.map((p) => p.id)));
for (const { id } of research)
  for (const field of ['study', 'brief', 'key', 'formula', 'answer', 'predict', 'evidence']) {
    assert.ok(coverage.has(id + ' ' + field), id + ' ' + field);
  }
// These specific nouns disambiguate comparisons in the source reading guides.
function checkClue(name, en, zh = en) {
  const pair = byKey.get(name);
  assert.ok(pair && pair[0].includes(en) && pair[1].includes(zh), name + ' ' + en);
}
for (const model of ['T5-large', 'T5-small'])
  checkClue('fast-inference-transformers-speculative-decoding study.interpretation', model);
checkClue('finetuned-language-models-are-zero study.experiment', 'Table 1', '表 1');
for (const i of [1, 2]) checkClue('language-models-are-few-shot brief.read.' + i + '.why', 'GPT-3');
checkClue('measuring-massive-multitask-language-understanding brief.read.2.why', 'GPT-3');
console.log('Paired fields', byKey.size, groups);
console.log('Review prompts (use --list for context)', alerts);
console.log('Changed or new', changed.length, 'Removed', pending.size);
if (changed.length || pending.size) {
  console.warn('Review the bilingual text before editing the observations.', {
    changed,
    removed: [...pending],
  });
  if (process.argv.includes('--reviewed')) process.exitCode = 1;
}
console.log(
  'Inspect units, repeated mentions, word numbers and hyphens in context. This scan cannot establish semantic equivalence.',
);

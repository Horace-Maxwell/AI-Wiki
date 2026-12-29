/** Recompute the two-language frame inventory. No file writes. --inspect
 * prints candidate rows for review, without claiming the editorial check. */
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { research } from '../src/data/research/index.ts';
import { paperLens } from '../src/data/paper-visuals/index.ts';
import { demoFor } from '../src/data/paper-experiments.ts';
import { predictions } from '../src/data/paper-predictions/index.ts';
import { preparePrediction } from '../src/lib/paper-prediction.ts';
import { comparisonFrame } from '../src/lib/paper-frame.ts';
import { derivation } from '../src/lib/paper-portable.ts';
import { drawPaper } from '../src/lib/paper-pictures/index.ts';
import { studioFrame } from '../src/lib/paper-pictures/studios.ts';
import { readNote } from '../src/lib/paper-picture.ts';
import { makePlot } from '../src/lib/change-plot.ts';
import { paperModeCount, paperFocusCount } from '../src/lib/paper-equations.ts';

const steps = [0, 1, 2];
const languages = ['en', 'zh'];
const items = [],
  patterns = {};
let states = 0;
function encode(marks, shapeOnly = false) {
  return JSON.stringify(
    marks.filter((m) => m.kind !== 'label'),
    (key, v) => {
      if (shapeOnly && ['tone', 'solid', 'stroke', 'ring', 'dash'].includes(key)) return;
      return typeof v === 'number' ? Number(v.toFixed(4)) : v;
    },
  );
}
for (const review of research) {
  const { id, model } = review,
    demo = demoFor.get(id);
  const kind = demo?.kind ?? paperLens(id, 'en').kind;
  const hash = createHash('sha256');
  // Exclude differences in the last place across JS math runtimes.
  const bind = (record) =>
    hash.update(
      JSON.stringify(record, (_, v) => (typeof v === 'number' ? Number(v.toPrecision(11)) : v)) +
        '\n',
    );
  const task = languages.map((lang) => preparePrediction(review, demo, predictions[id], lang));
  const changes = task[0].comparison.map((s) => Number(!s.stable)).join('');
  const values = (q) => q.comparison.map((s) => s.cells.map((c) => [c.text, c.href]));
  assert.deepEqual(values(task[0]), values(task[1]), id);
  assert.equal(task[0].values.length, 2);
  for (const { url } of task[0].values) {
    const math = languages.map((lang) =>
      derivation(review, demo, lang, url).map((p) => p.equations),
    );
    assert.deepEqual(math[0], math[1], id);
    assert(math[0].length > 0);
    bind([url, math[0]]);
    for (const k of steps) {
      const [a, b] = languages.map((lang) => comparisonFrame(review, demo, lang, url, k));
      assert.equal(encode(a.marks), encode(b.marks), id);
      assert.notEqual(a.note, b.note, id);
    }
  }
  let settings = 0;
  const compare = (state, draw) => {
    const distinct = new Set();
    for (const k of steps) {
      const [a, b] = languages.map((l) => draw(l, k));
      assert.equal(encode(a.marks), encode(b.marks), id + ' ' + state);
      distinct.add(encode(a.marks, true));
      assert(a.note.trim() && b.note.trim() && a.note !== b.note, id);
      bind([state, k, a.marks, a.note, b.marks, b.note]);
    }
    assert.equal(distinct.size, 3, id + ' ' + state);
    settings++;
  };
  if (model) {
    for (const row of model.rows)
      compare(row, (lang, k) => {
        const lens = paperLens(id, lang);
        return { marks: drawPaper(lens.kind, lang, row, k), note: readNote(lens.notes[k], row) };
      });
  } else {
    for (const { x, n } of makePlot(demo, 0, 0).points) {
      for (let mode = 0; mode < paperModeCount(kind); mode++)
        for (let focus = 0; focus < paperFocusCount(kind, n); focus++)
          compare([x, mode, focus], (lang, k) => studioFrame(kind, x, lang, k, mode, focus));
    }
  }
  assert(settings >= 2, id);
  states += settings;
  patterns[changes] = (patterns[changes] ?? 0) + 1;
  items.push({ id, kind, settings, changes, sha256: hash.digest('hex') });
}
assert.equal(items.length, new Set(items.map((item) => item.id)).size);
assert.equal(items.length, 200);
if (process.argv.includes('--inspect')) {
  for (const item of items) console.log(JSON.stringify(item));
} else {
  const checked = JSON.parse(
    readFileSync('editorial/learning-studio/paper-reviews/steps.json', 'utf8'),
  );
  assert.equal(checked.items.length, items.length);
  for (const [i, item] of items.entries()) assert.deepEqual(item, checked.items[i], item.id);
}
console.error(
  'Checked',
  items.length,
  'papers',
  states,
  'settings',
  states * 6,
  'frames',
  patterns,
);

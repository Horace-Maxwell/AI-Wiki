/**
 * Build the inputs for the optional print companion from the same records
 * as the readers. Run from the repository root. Never fetch fonts or papers.
 * node --import tsx scripts/paper-print-input.mjs path/to/tmp/pdfs
 */
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { chromium } from '@playwright/test';
import katex from 'katex';
import assert from 'node:assert/strict';
import papers from '../src/data/papers.json' with { type: 'json' };
import { reviewFor } from '../src/data/research/index.ts';
import { paperSequences } from '../src/data/paper-sequences.ts';
import { stepSolutions } from '../src/data/paper-solutions/index.ts';
import { equationNotes } from '../src/data/paper-lines/index.ts';
import { sourceById } from '../src/data/sources.ts';
import { demoFor } from '../src/data/paper-experiments.ts';
import { predictions } from '../src/data/paper-predictions/index.ts';
import { claimFor } from '../src/lib/paper-claim.ts';
import { evidenceChecks } from '../src/data/paper-evidence/index.ts';
import { preparePrediction } from '../src/lib/paper-prediction.ts';
import { chartQuestion } from '../src/lib/paper-chart-question.ts';
import { chartSources } from '../src/lib/paper-chart-pages.ts';
import { chartRecipes } from '../src/data/paper-chart-recipes.ts';
import { paperFormula } from '../src/lib/paper-formula.ts';
import { comparisonFrame } from '../src/lib/paper-frame.ts';
import { derivation, evidenceRows } from '../src/lib/paper-portable.ts';
import { contrast } from '../src/lib/research-comparison.ts';
const out = process.argv[2];
assert(out, 'Pass a dedicated working directory');
const root = resolve(out);
mkdirSync(root, { recursive: true });
const byID = new Map(papers.map((p) => [p.id, p]));
const eqs = [];
function equation(tex) {
  if (!tex) return null;
  const index = eqs.indexOf(tex);
  if (index >= 0) return index;
  eqs.push(tex);
  return eqs.length - 1;
}
const sheet = {};
const seen = new Set();
for (const lang of ['en', 'zh']) {
  sheet[lang] = paperSequences.map(({ id, label, title, mission, answer, reading }) => ({
    id,
    label: label[lang],
    title: title[lang],
    mission: mission[lang],
    answer: answer[lang],
    papers: reading.map((step) => {
      const { id } = step;
      assert(!seen.has(lang + '/' + id));
      seen.add(lang + '/' + id);
      const p = byID.get(id),
        r = reviewFor.get(id),
        solution = stepSolutions[id],
        plot = r.comparison;
      const trial = preparePrediction(r, demoFor.get(id), predictions[id], lang);
      const q = chartQuestion(r, lang),
        ev = evidenceRows(plot, lang);
      const [a, b] = q?.pair ?? plot.pair;
      const delta = contrast(plot, a, b);
      const original = r.fullText ?? p.url;
      const sources = chartSources(id, original, lang);
      const check = evidenceChecks[id];
      const alternative = r.next.url;
      assert(original.startsWith('https://') || original.startsWith('http://'));
      assert(alternative.startsWith('https://') || alternative.startsWith('http://'));
      assert.equal(!!q, sources.pages.length > 0);
      const name = sourceById.get(p.source)?.authors;
      const paper = {
        id,
        year: p.year,
        title: p.title,
        alias: step.alias[lang],
        authors: name,
        edition: r.edition,
        question: r.question[lang],
        baseline: r.baseline[lang],
        idea: p[lang].one,
        mechanism: r.mechanism[lang],
        equation: equation(paperFormula(r.formula, lang)),
        notes: equationNotes[id][lang],
        prompt: trial.prompt,
        why: trial.why,
        input: trial.input,
        output: trial.output,
        settings: trial.values.map((v) => v.x),
        percentages: trial.values[0].y.endsWith('%'),
        runs: trial.values.map(({ url }) => ({
          steps: trial.comparison.map(
            (_, k) => comparisonFrame(r, demoFor.get(id), lang, url, k).note,
          ),
          parts: derivation(r, demoFor.get(id), lang, url).map((part) => ({
            name: part.title,
            math: part.equations.map(equation),
          })),
        })),
        direction: trial.direction,
        calculation: trial.comparison.map((row) => [row.label, ...row.cells.map((c) => c.text)]),
        example: r.walk[lang],
        experiment: r.experiment[lang],
        interpretation: r.interpretation[lang],
        caveat: r.caveat[lang],
        goal: step.goal[lang],
        answer: solution.answer[lang],
        math: equation(solution.math),
        claim: claimFor(id, check, lang),
        claimReason: check.why[lang],
        checks: r.checks.map((row) => row.map((v) => v[lang])),
        evidence: {
          reported: !!q,
          title: plot.title[lang],
          metric: plot.metric[lang],
          unit: plot.unit,
          label: ev.key,
          direction: ev.direction,
          source: plot.at[lang],
          rows: ev.rows,
          pair: [a, b],
          difference: delta.toFixed(plot.precision),
          gapUnit: ev.unit.trim(),
          ask: q?.ask,
          find: q?.find,
          why: q?.why ?? chartRecipes[id].why[lang],
          ...sources,
        },
        primary: original,
        locations: r.locations[lang],
        companion: alternative,
        further: r.next.lesson[lang],
        nextTitle: r.next.title,
        where: r.next.where[lang],
      };
      assert(
        paper.equation !== null &&
          paper.notes.length > 0 &&
          paper.calculation.length === 3 &&
          paper.checks.length >= 2,
      );
      return paper;
    }),
  }));
}
assert.equal(seen.size, 400);
writeFileSync(join(root, 'sheets.json'), JSON.stringify(sheet));
console.log(
  'Ready for typesetting',
  seen.size,
  'localized papers',
  eqs.length,
  'distinct display expressions',
);
if (process.argv.includes('--data-only')) process.exit(0);
// The document includes only KaTeX markup from checked-in input. Every formula
// stays vector-based in print. Embed a subset of the local fonts in the PDF.
const katexRoot = 'node_modules/katex/dist';
const css = readFileSync(join(katexRoot, 'katex.min.css'), 'utf8').replace(
  /src:url\((fonts\/KaTeX_[\w-]+\.woff2)\) format\("woff2"\)[^}]+/g,
  (_, font) =>
    'src:url(data:font/woff2;base64,' +
    readFileSync(join(katexRoot, font)).toString('base64') +
    ') format("woff2")',
);
assert(!/url\((?!data:)/.test(css));
const html = eqs
  .map(
    (tex) =>
      '<section><div>' +
      katex.renderToString(tex, {
        throwOnError: true,
        trust: false,
        strict: 'error',
        output: 'html',
        displayMode: true,
      }) +
      '</div></section>',
  )
  .join('');
const b = await chromium.launch();
const missed = [];
try {
  const page = await b.newPage({ offline: true });
  await page.route('**/*', (route) => {
    missed.push(route.request().url());
    return route.abort();
  });
  await page.emulateMedia({ media: 'print' });
  await page.setContent(
    '<!doctype html><meta charset="utf-8"><style>' +
      css +
      '@page{size:1800px 900px;margin:0}body,html{margin:0;padding:0}section{width:1800px;height:900px;display:flex;align-items:center;justify-content:center;break-after:page}section:last-child{break-after:auto}div{flex:none;color:#102147;font-size:27px}.katex-display{margin:0}</style>' +
      html,
  );
  const boxes = await page.evaluate(async () => {
    await document.fonts.ready;
    return [...document.querySelectorAll('section')].map((s) => {
      const rect = s.getBoundingClientRect();
      const eq = s.querySelector('.katex-html');
      if (!eq || s.querySelector('.katex-error')) throw Error('Empty formula');
      const all = [eq, ...eq.querySelectorAll('span.base')]
        .map((e) => e.getBoundingClientRect())
        .filter((r) => r.width > 0 || r.height > 0);
      return [
        Math.min(...all.map((r) => r.left)) - rect.x - 4,
        Math.min(...all.map((r) => r.top)) - rect.y - 4,
        Math.max(...all.map((r) => r.right)) - rect.x + 4,
        Math.max(...all.map((r) => r.bottom)) - rect.y + 4,
      ].map((v) => v * 0.75);
    });
  });
  boxes.forEach((v, i) =>
    assert(
      v[0] >= 0 && v[1] >= 0 && v[2] < 1350 && v[3] < 675 && v[2] > v[0] && v[3] > v[1],
      eqs[i] + ' ' + v.join(','),
    ),
  );
  await page.pdf({
    path: join(root, 'equations.pdf'),
    preferCSSPageSize: true,
    printBackground: true,
    tagged: true,
  });
  assert.deepEqual(missed, []);
  writeFileSync(join(root, 'equations.json'), JSON.stringify({ eqs, boxes }));
  console.log('Rendered', boxes.length, 'formulas', missed.length, 'network requests');
} finally {
  await b.close();
}

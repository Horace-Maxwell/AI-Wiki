import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import katex from 'katex';
import { chartRecipes } from '../src/data/paper-chart-recipes';
import chartPages from '../src/data/paper-chart-pages.json';
import { equationKeys } from '../src/data/paper-keys';
import { equationNotes } from '../src/data/paper-lines';
import { mainLines, paperFormula } from '../src/lib/paper-formula';
import { paperLens } from '../src/data/paper-visuals';
import { recipes } from '../src/data/paper-python';
import { paperProgram } from '../src/lib/paper-python';
import { traceMath } from '../src/lib/paper-trace';
import { demoFor } from '../src/data/paper-experiments';
import { evidenceChecks } from '../src/data/paper-evidence';
import { stepSolutions } from '../src/data/paper-solutions';
import { paperSequences, sequenceFor } from '../src/data/paper-sequences';
import { predictions } from '../src/data/paper-predictions';
import { preparePrediction } from '../src/lib/paper-prediction';
import type { Bilingual, PaperGuide, Source } from '../src/lib/types';
import type { Review } from '../src/data/research/review';

type RecordOfCheck = {
  id: string;
  paperSource: string;
  checked: string;
  reviewer: string;
  status: 'ai-self-check';
  method: string;
  original: string;
  companion: { url: string; authors: string; year: number };
  notes: string;
  textSHA256: string;
  contextSHA256: string;
};
export type ResearchManifest = { schema: 1; items: RecordOfCheck[] };
const hex = (v: string) => createHash('sha256').update(v).digest('hex');

/** Includes the two language summaries, bibliography entry, topic associations and worked example. */
export const contextDigest = (p: PaperGuide, s: Source) =>
  hex(JSON.stringify([p, s, demoFor.get(p.id) ?? null]));
export const textDigest = (id: string) => {
  if (!/^[a-z0-9-]+$/.test(id)) throw Error('Invalid review id');
  return hex(readFileSync(`src/data/research/${id}.ts`, 'utf8').replaceAll('\r\n', '\n'));
};

/** Make mismatches visible and never count a record that failed the gate.
 * This ties the editorial evidence to the checked files. It cannot judge a translation. */
export function inspectResearch(
  reviews: Review[],
  papers: PaperGuide[],
  sources: Source[],
  ledger: ResearchManifest,
) {
  const errors: string[] = [];
  const checked = new Set<string>();
  const listed = new Set<string>();
  const sourceById = new Map(sources.map((s) => [s.id, s]));
  const paperById = new Map(papers.map((p) => [p.id, p]));
  const safe = (url: string) => {
    try {
      const dest = new URL(url);
      return dest.protocol === 'https:' && !dest.username && !dest.password;
    } catch {
      return false;
    }
  };
  if (ledger.schema !== 1 || ledger.items.length !== reviews.length)
    errors.push('Unexpected research ledger version or size');
  if (Object.keys(chartRecipes).some((id) => !paperById.has(id)))
    errors.push('Unknown paper in chart derivations');
  const pagesById: Record<string, number[]> = chartPages;
  if (Object.keys(pagesById).some((id) => !paperById.has(id)))
    errors.push('Unknown paper in chart page references');
  const routeIds = new Set(paperSequences.map((s) => s.id));
  if (
    routeIds.size !== paperSequences.length ||
    paperSequences.flatMap((s) => s.reading).length !== sequenceFor.size
  )
    errors.push('Repeated paper path or paper on multiple paths');
  for (const r of reviews) {
    const before = errors.length;
    const require = (ok: unknown, key: string) => {
      if (!ok) errors.push(`Research ${r.id}: ${key}`);
    };
    const present = (s?: string) =>
      typeof s === 'string' && s.trim().length > 0 && !/[\x60]|(?:TODO|FIXME)\b/i.test(s);
    const both = (v: Bilingual | undefined, name: string, allowLiteral = false) => {
      const english = v?.en,
        chinese = v?.zh;
      require(present(english) && present(chinese), name + ' missing or unfinished');
      if (!allowLiteral)
        require(english !== chinese &&
          /\p{Script=Han}/u.test(chinese ?? '') &&
          /[a-z]/i.test(english ?? ''), name + ' translation');
    };
    const p = paperById.get(r.id);
    const source = p && sourceById.get(p.source);
    const row = ledger.items.filter((item) => item.id === r.id);
    const entry = row[0];
    require(!listed.has(r.id) && row.length === 1, 'duplicate or missing record');
    listed.add(r.id);
    require(!!p && !!source && !!entry, 'paper or source link');
    if (!p || !entry || !source) continue;
    require(p.source === entry.paperSource &&
      !!source.authors &&
      p.url === source.url &&
      p.topics.length > 0 &&
      !!p.year, 'bibliography');
    require(entry.original === (r.fullText ?? p.url) &&
      safe(entry.original) &&
      present(r.edition), 'edition');
    require(entry.companion.url === r.next.url &&
      safe(r.next.url) &&
      r.next.url !== entry.original &&
      r.next.url !== p.url &&
      !!r.next.title &&
      !!entry.companion.authors &&
      Number.isInteger(entry.companion.year) &&
      entry.companion.year <= Number(entry.checked.slice(0, 4)), 'companion paper');
    if (r.next.guide)
      require(paperById.has(r.next.guide) && r.id !== r.next.guide, 'related guide');
    require(entry.status === 'ai-self-check' &&
      present(entry.reviewer) &&
      present(entry.method) &&
      present(entry.notes) &&
      /^\d{4}-\d{2}-\d{2}$/.test(entry.checked) &&
      !Number.isNaN(Date.parse(entry.checked)) &&
      Number(entry.checked.slice(0, 4)) >= p.year, 'review provenance');
    require(textDigest(r.id) === entry.textSHA256, 'changed text, recheck before publication');
    require(contextDigest(p, source) ===
      entry.contextSHA256, 'changed bibliography, demo or short guide');
    for (const key of [
      'baseline',
      'mechanism',
      'walk',
      'experiment',
      'interpretation',
      'caveat',
      'locations',
      'question',
    ] as const)
      both(r[key], key);
    const meanings=equationKeys[r.id]??[];
    require(meanings.length>=3&&new Set(meanings.map(v=>v[0])).size===meanings.length,'equation key');
    for(const [term,en,zh]of meanings) {
      require(/^\p{L}+$/u.test(term),'equation key symbol');
      both({en,zh},'meaning of '+term);
    }
    both(r.next.where, 'companion locator');
    both(r.next.lesson, 'follow-up');
    require(r.checks.length >= 2, 'missing questions');
    for (const [question, answer] of r.checks) {
      both(question, 'question');
      both(answer, 'answer');
    }
    require(new Set(r.checks.map(([q]) => q.en)).size === r.checks.length, 'repeated question');
    require(present(r.formula), 'formula');
    try {
      const walkthrough = equationNotes[r.id];
      const n = mainLines(r.formula);
      for (const locale of ['en', 'zh'] as const) {
        require(walkthrough?.[locale]?.length === n, locale + ' equation note coverage');
        katex.renderToString(paperFormula(r.formula, locale), {
          displayMode: true,
          strict: 'error',
          trust: false,
          throwOnError: true,
        });
      }
      if (walkthrough)
        for (let line = 0; line < n; line++)
          both({ en: walkthrough.en[line]!, zh: walkthrough.zh[line]! }, 'equation note ' + line);
    } catch {
      require(false, 'invalid equation');
    }
    const info = sequenceFor.get(r.id),
      solution = stepSolutions[r.id];
    both(info?.sequence.title, 'sequence question');
    both(info?.sequence.label, 'sequence name');
    both(info?.sequence.mission, 'sequence challenge');
    both(info?.sequence.answer, 'sequence solution');
    both(info?.step.goal, 'reading question');
    both(info?.step.alias, 'paper alias', true);
    both(solution?.answer, 'path answer');
    if (solution?.math) {
      try {
        katex.renderToString(solution.math, {
          displayMode: true,
          strict: 'error',
          throwOnError: true,
          trust: false,
        });
      } catch {
        require(false, 'path equation');
      }
    }
    const quiz = evidenceChecks[r.id];
    both(quiz?.claim, 'supported inference');
    both(quiz?.overreach, 'unsupported inference');
    both(quiz?.why, 'evidence check reasoning');
    if (quiz)
      for (const lang of ['en', 'zh'] as const)
        require(quiz.claim[lang] !== quiz.overreach[lang], lang +
          ' indistinguishable alternatives');
    const task = predictions[r.id];
    both(task?.prompt, 'prediction');
    both(task?.why, 'prediction explanation');
    if (task) {
      try {
        const runs = (['en', 'zh'] as const).map((locale) =>
          preparePrediction(r, demoFor.get(r.id), task, locale),
        );
        const [en, zh] = runs;
        require(en!.direction === zh!.direction &&
          JSON.stringify(en!.values) ===
            JSON.stringify(zh!.values), 'different prediction results');
        for (const run of runs) {
          require(run.comparison.length === 3 &&
            run.comparison.every(
              (step) =>
                present(step.label) &&
                step.cells.length === 2 &&
                step.cells.every((cell) => present(cell.text)),
            ), 'incomplete prediction walkthrough');
        }
      } catch {
        require(false, 'unavailable prediction input or ambiguous result');
      }
    }
    const model = r.model;
    require(Boolean(model) !== demoFor.has(r.id), 'exactly one interactive model');
    if (model) {
      const lens = paperLens(r.id, 'en'),
        translated = paperLens(r.id, 'zh');
      const recipe = recipes[r.id];
      require(lens &&
        translated &&
        lens.kind === translated.kind &&
        lens.notes.length === 3 &&
        translated.notes.length === 3, 'missing illustration or step');
      const slots = (s: string) => (s.match(/@[xabc]/g) ?? []).sort().join('');
      if (lens && translated)
        for (let k = 0; k < 3; k++) {
          const en = lens.notes[k] ?? '',
            zh = translated.notes[k] ?? '';
          both({ en, zh }, 'diagram caption ' + k);
          require(slots(en) === slots(zh), 'caption variables ' + k);
        }
      require(recipe &&
        recipe.names.length === 4 &&
        recipe.expressions.length === 3, 'Python program');
      if (recipe) {
        try {
          const program = (l: 'en' | 'zh') =>
            paperProgram(model, recipe, model.start, l)
              .split('\n')
              .filter((line) => !line.startsWith('#'))
              .join('\n');
          require(program('en') === program('zh'), 'different code between locales');
        } catch {
          require(false, 'invalid Python example');
        }
      }
      both(model.title, 'interactive question');
      both(model.input, 'dial');
      both(model.note, 'assumptions');
      require(['argument', 'proof', 'experiment', 'system'].includes(model.mode), 'study type');
      require(model.steps.length === 3 &&
        model.rows.length >= 3 &&
        !!model.rows[model.start], 'model size');
      require(new Set(model.rows.map((row) => row[3])).size > 1, 'input never affects the result');
      for (const [s, step] of model.steps.entries()) {
        both(step.label, 'step ' + s);
        require(present(step.tex) &&
          !(/@[ab]/.test(step.tex) && s === 0) &&
          !(/@b/.test(step.tex) && s === 1), 'step ordering');
        for (const [i, row] of model.rows.entries()) {
          require(row.length === 4 &&
            row.every(Number.isFinite) &&
            (!i || row[0]! > model.rows[i - 1]![0]!), 'invalid row');
          try {
            const tex = traceMath(model, s, i);
            require(!tex.includes('@'), 'unfilled variable');
            katex.renderToString(tex, { strict: 'error', trust: false, throwOnError: true });
          } catch {
            require(false, 'invalid substitution ' + s + ' / ' + i);
          }
        }
      }
    }
    const { title, at, metric, unit, kind, direction, precision, rows, pair } = r.comparison;
    const recipe = chartRecipes[r.id];
    require(!!recipe === (kind === 'example'), 'worked rows belong to teaching comparisons only');
    if (recipe) {
      both(recipe.why, 'how to derive the rows');
      require(recipe.math.length === rows.length && recipe.code.includes('values ='),
        'missing arithmetic or code for chart rows');
      for (const expr of [...recipe.math, ...(recipe.rule ? [recipe.rule] : [])]) {
        try {
          katex.renderToString(expr, { throwOnError: true, strict: 'error', trust: false });
        } catch { require(false, 'invalid arithmetic in teaching chart'); }
      }
    }
    const pages = pagesById[r.id];
    require(kind === 'reported' ? !!pages?.length &&
      pages.every((n, i) => Number.isSafeInteger(n) && n > (pages[i - 1] ?? 0)) :
      !pages, 'a page reference belongs to every reported chart and only reported charts');
    for (const [label, value] of Object.entries({ title, at, metric })) both(value, label);
    require((kind === 'reported' || kind === 'example') &&
      ['lower', 'higher', 'neutral'].includes(direction) &&
      rows.length >= 2, 'comparison semantics');
    require(Number.isInteger(precision) &&
      precision >= 0 &&
      precision <= 6, 'comparison precision');
    require(pair.length === 2 &&
      pair[0] !== pair[1] &&
      pair.every((i) => Number.isInteger(i) && rows[i]), 'starting pair');
    for (const [name, v] of rows) {
      both(name, 'row caption', true);
      require(Number.isFinite(v) &&
        Math.abs(v * 10 ** precision - Math.round(v * 10 ** precision)) < 1e-7, 'printed value');
      if (unit === '%') require(v >= 0 && v <= 100, 'percentage bounds');
    }
    for (const locale of ['en', 'zh'] as const)
      require(new Set(rows.map(([name]) => name[locale])).size === rows.length, 'duplicate ' +
        locale +
        ' label');
    if (errors.length === before) checked.add(r.id);
    else checked.delete(r.id);
  }
  for (const record of ledger.items)
    if (!listed.has(record.id)) errors.push('Orphan research record ' + record.id);
  for (const id of Object.keys(evidenceChecks))
    if (!listed.has(id)) errors.push('Orphan evidence check ' + id);
  for (const id of Object.keys(predictions))
    if (!listed.has(id)) errors.push('Orphan paper prediction ' + id);
  for (const id of new Set([...Object.keys(stepSolutions), ...sequenceFor.keys()]))
    if (!listed.has(id)) errors.push('Orphan reading path step ' + id);
  return { errors, count: checked.size };
}

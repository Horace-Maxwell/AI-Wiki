/** Evidence and derivations shared by the two downloadable editions. */
import type { Locale, PaperGuide } from './types';
import { chartRecipes } from '../data/paper-chart-recipes';
import type { Review } from '../data/research/review';
import type { PaperDemo } from '../data/paper-experiments';
import { evidenceLink, readingCopy } from './paper-route';
import { placeIn } from './paper-location';
import { readTrace, traceMath } from './paper-trace';
import { readStudio } from './paper-lab-url';
import { paperSolution } from './paper-equations';
import { paperLens } from '../data/paper-visuals';
import { readNote } from './paper-picture';
import { contrast, rangeOf } from './research-comparison';

export function evidenceTrail(p: PaperGuide, lang: Locale) {
  const zh = lang === 'zh';
  return [...p[lang].found, p[lang].limits].map((claim, i) => {
    const { at, page, href } = evidenceLink(p, i);
    const other = readingCopy(p.id, i);
    const number = (n?: number | null) => (n ? (zh ? ` · PDF 第 ${n} 页` : ` · PDF p. ${n}`) : '');
    return {
      claim,
      limit: i === p[lang].found.length,
      primary: { href, label: placeIn(lang, at) + number(page) },
      other: other && {
        href: other.url,
        label:
          (other.preprint ? (zh ? '预印本' : 'Preprint') : zh ? '阅读副本' : 'Reading copy') +
          number(other.page),
      },
    };
  });
}

export function derivation(r: Review, demo: PaperDemo | undefined, lang: Locale, url: string) {
  const qs = url.split('#')[0]!;
  if (r.model) {
    const m = r.model,
      { index } = readTrace(m, qs);
    const lens = paperLens(r.id, lang)!;
    return m.steps.map((s, i) => ({
      title: s.label[lang],
      note: readNote(lens.notes[i]!, m.rows[index]!),
      equations: [traceMath(m, i, index)],
    }));
  }
  if (!demo) throw new Error('Missing example ' + r.id);
  const s = readStudio(demo, qs);
  return paperSolution(demo.kind, s.value, s.mode, s.focus).map((part) => ({
    title: part[lang],
    note: '',
    equations: [part.rule, part.value],
  }));
}

export function evidenceRows(plot: Review['comparison'], lang: Locale) {
  const t = (en: string, zh: string) => (lang === 'zh' ? zh : en);
  const range = rangeOf(plot);
  const [a, b] = plot.pair;
  const gap = contrast(plot, a, b);
  const unit = plot.unit === '%' ? t(' percentage points', ' 个百分点') : plot.unit;
  const key =
    plot.kind === 'reported'
      ? t('Reported in the paper', '论文报告值')
      : t('Teaching comparison', '教学对照');
  const direction =
    plot.direction === 'neutral'
      ? t('Compare the magnitudes', '比较数值大小')
      : plot.direction === 'higher'
        ? t('Higher is better', '越高越好')
        : t('Lower is better', '越低越好');
  return {
    range,
    key,
    direction,
    unit,
    gap,
    a,
    b,
    rows: plot.rows.map(([name, value], i) => ({
      name: name[lang],
      i,
      value,
      printed: value.toFixed(plot.precision),
    })),
  };
}

/** A second comparison, separate from the teaching slider. Subtract integers
 * in units of the last printed place to match the web chart exactly. */
export function evidenceProgram(review: Review, lang: Locale) {
  const plot = review.comparison;
  const recipe = chartRecipes[review.id];
  if (Boolean(recipe) !== (plot.kind === 'example'))
    throw Error('Mismatched chart type ' + review.id);
  const { a, b, key, rows } = evidenceRows(plot, lang);
  const scale = 10 ** plot.precision;
  const unit = plot.unit === '%' ? ' pp' : plot.unit;
  return [
    '# ' + key + ' · ' + plot.metric[lang],
    ...rows.map(({ name, i, printed }) => `# ${i + 1} · ${name} · ${printed}${plot.unit}`),
    '# ' +
      (lang === 'en'
        ? 'Change the two row numbers below. The first row is 1.'
        : '修改下面两行的行号。第一行的编号是 1。'),
    `reference_row = ${a + 1}`,
    `comparison_row = ${b + 1}`,
    ...(recipe
      ? [
          recipe.code,
          lang === 'en'
            ? '# Round each row once, then subtract in units of the last digit.'
            : '# 每行先舍入一次，再按末位的单位相减。',
          `last_place = [round(v * ${scale}) for v in values]`,
        ]
      : [`last_place = [${rows.map((r) => Math.round(r.value * scale)).join(', ')}]`]),
    `assert 1 <= reference_row <= ${rows.length}`,
    `assert 1 <= comparison_row <= ${rows.length}`,
    `difference = (last_place[comparison_row - 1] - last_place[reference_row - 1]) / ${scale}`,
    ...(recipe
      ? [
          `printed = [format(n / ${scale}, ".${plot.precision}f") for n in last_place]`,
          `print(printed, "·", reference_row, "→", comparison_row, format(difference, ".${plot.precision}f") + ${JSON.stringify(unit)})`,
        ]
      : [
          `print(reference_row, "→", comparison_row, format(difference, ".${plot.precision}f") + ${JSON.stringify(unit)})`,
        ]),
  ].join('\n');
}

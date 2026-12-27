import { describe, it, expect } from 'vitest';
import { renderToString } from 'katex';
import { lessonOrder } from '../src/data/lessons';
import { lessonTraces } from '../src/data/lesson-traces';
import { variation } from '../src/lib/lesson-knobs';
import { recallAlt } from '../src/lib/recall-alt';
import { readWalkLink, walkLink } from '../src/lib/open-guide';
import { attend } from '../src/lib/lesson-llm';
import { backprop, bendyFit } from '../src/lib/lesson-nets';
import { routeExample } from '../src/data/guide-routes';
import { labs } from '../src/data/labs';
import { experiments } from '../src/data/experiment-guides';
import { runLab } from '../src/lib/lab-engine';

const rows = lessonOrder.map(({ lesson }) => lesson.id);
const setting = (id: string, i?: number) => variation(id, 'en', i);
const shown = (id: string, i?: number) => {
  const item = setting(id, i).picture;
  if (item.type === 'bars' || item.type === 'slots' || item.type === 'flow') return item.values;
  throw Error(item.type);
};
const rendered = (id: string, i?: number) => setting(id, i).readout;
const parseTex = (s: string) =>
  renderToString(s, {
    strict: 'error',
    throwOnError: true,
    trust: false,
    maxExpand: 300,
    maxSize: 15,
  });

describe('One worked example and an independently adjustable case per lesson', () => {
  it('covers every published lesson and translates every step, question and rationale', () => {
    expect(Object.keys(lessonTraces).sort()).toEqual([...rows].sort());
    expect(rows).toHaveLength(45);
    const queries = new Set<string>();
    let count = 0;
    for (const id of rows) {
      const trace = lessonTraces[id]!;
      expect(trace.steps).toHaveLength(3);
      for (const step of trace.steps) {
        if (step.math) {
          expect(parseTex(step.math)).toContain('<math');
          count++;
        }
        expect(Boolean(step.math)).not.toBe(Boolean(step.code));
      }
      for (const entry of [trace.ask, trace.answer, ...trace.steps.map((s) => s.explanation)]) {
        expect(entry.en.trim()).toMatch(/[A-Za-z]/);
        expect(entry.zh.trim()).toMatch(/\p{Script=Han}/u);
        expect(entry.en).not.toMatch(/(?:undefined|NaN|placeholder|TODO)\b/);
      }
      queries.add(trace.ask.en);
      queries.add(trace.ask.zh);
    }
    expect(queries.size).toBe(rows.length * 2);
    expect(count).toBeGreaterThan(80);
  });
  it('uses identical scales in both languages including both ends and invalid inputs', () => {
    let count = 0;
    for (const id of rows) {
      const original = setting(id);
      for (const bad of [-1, Infinity, -Infinity, original.last + 1, NaN, 0.5]) {
        expect(setting(id, bad).index, id).toBe(original.index);
      }
      const states = new Set<string>();
      for (let i = 0; i <= original.last; i++) {
        const en = setting(id, i),
          zh = variation(id, 'zh', i);
        expect(en.index).toBe(i);
        expect(zh.last).toBe(original.last);
        expect(zh.index).toBe(i);
        expect(en.picture.type).toBe(zh.picture.type);
        for (const item of [en, zh]) {
          const d = item.picture;
          const alt = recallAlt(d, en === item ? 'en' : 'zh', true);
          expect(alt.length).toBeGreaterThan(3);
          expect([alt, item.setting, item.handle, item.readout].join(' '), id).not.toMatch(
            /undefined|NaN|Infinity|null/,
          );
          if (d.type === 'bars') {
            expect(Math.min(...d.values), id).toBeGreaterThanOrEqual(0);
            expect(Math.max(...d.values), id).toBeLessThanOrEqual(d.limit + 1e-10);
            expect(d.labels.length).toBe(d.values.length);
            if (d.percent && !['memory', 'probability'].includes(id))
              expect(d.values.reduce((a, b) => a + b, 0)).toBeCloseTo(1, 10);
          }
          if (d.type === 'curve') {
            expect(d.f(d.x)).toBeGreaterThanOrEqual(d.min);
            expect(d.f(d.x)).toBeLessThanOrEqual(d.max);
            expect(d.x).toBeGreaterThanOrEqual(d.low);
            expect(d.x).toBeLessThanOrEqual(d.high);
          }
        }
        if ('values' in en.picture && 'values' in zh.picture && en.picture.type === 'bars')
          expect(zh.picture.values).toEqual(en.picture.values);
        states.add(recallAlt(en.picture, 'en', true) + en.readout);
        count++;
      }
      expect(states.size, id).toBeGreaterThan(1);
    }
    expect(count).toBe(341);
  });
  it('checks calculations against the observations and the elementary rules', () => {
    expect(rendered('what-ai-does')).toContain('1.6 cups');
    expect(shown('first-code', 10)).toEqual(['30', '3', '90']);
    expect(shown('variables', 4)).toEqual(['3', '30', '60']);
    expect(shown('variables', 5)).toEqual(['3', '30', '90']);
    expect(rendered('lists', 0)).toContain('91');
    expect(rendered('lists', 6)).toContain('IndexError');
    expect(shown('decisions')).toEqual(['25', 'False', 'True']);
    expect(shown('loops', 5).at(-1)).toBe('105');
    expect(shown('functions', 3).at(-1)).toBe('84');
    expect(shown('counting-words', 0)).toEqual(['the', 'cat', '2']);
    expect(rendered('errors', 0)).toContain('NameError');
    expect(shown('errors', 1).at(-1)).toBe('84');
    expect(shown('numpy')).toEqual(['30', '45', '60', '75', '90']);
    expect(shown('functions-graphs')).toEqual([6, 5, 4]);
    expect(rendered('slope', 0)).toContain('10 to 7');
    expect(rendered('derivatives', 0)).toContain('6.01');
    expect(shown('chain-rule')).toEqual(['2', '6', '36']);
    expect(shown('many-knobs')[1]).toBeCloseTo(3.2);
    expect(shown('vectors').at(-1)).toBe('[6, 4]');
    expect(shown('dot-product', 0)).toEqual([17, 9]);
    expect(shown('dot-product')).toEqual([13, 21]);
    expect(shown('matrices').at(-1)).toBe('14');
    expect(shown('exp-log', 1).at(-1)).toBe('2.00148');
    expect(shown('probability', 5)[0]).toBe(0.5);
    expect(rendered('fit-a-line')).toContain('50 cups');
    expect(shown('loss')).toEqual([4, 16, 10]);
    expect(rendered('gradient-descent', 6)).toContain('8.142');
    expect(shown('yes-or-no')).toEqual([0.5, 0.5]);
    for (let i = 0; i < 9; i++) expect(shown('softmax', i)).toEqual(shown('softmax', 0));
    expect(bendyFit(1).test).toBeLessThan(bendyFit(6).test);
    expect(shown('neuron', 1).at(-1)).toBe('95');
    const a = setting('activation').picture;
    if (a.type !== 'curve') throw Error('activation');
    expect([a.f(2), a.f(3), a.f(4)]).toEqual([1, 2, 1]);
    expect([0, 1, 2, 3].map((i) => shown('layers', i).at(-1))).toEqual(['0', '1', '1', '0']);
    expect(shown('backprop', 2)).toEqual(['21', '1', '1']);
    expect(rendered('backprop')).toContain('64');
    expect(rendered('backprop')).toContain('48');
    const error = (a: number, b: number) => (2 * a * b - 20) ** 2;
    const eps = 1e-5;
    for (let i = 0; i < 9; i++) {
      const w = 3 + i / 4,
        g = backprop(2, 3, w, 20);
      expect(g.dW1).toBeCloseTo((error(3 + eps, w) - error(3 - eps, w)) / (2 * eps), 6);
      expect(g.dW2).toBeCloseTo((error(3, w + eps) - error(3, w - eps)) / (2 * eps), 6);
    }
    expect(shown('training-loop', 10)).not.toEqual(shown('training-loop', 0));
    expect(
      [0, 1, 2, 3].map((i) => {
        const d = setting('images', i).picture;
        return d.type === 'grid' ? d.value : '';
      }),
    ).toEqual(['0', '3', '3', '0']);
    expect(shown('sequences').at(-1)).toBe(0.125);
    expect(shown('next-word')).toEqual([0.4, 0.6]);
    expect(shown('tokens')).toEqual([1, 3, 4]);
    expect(shown('embeddings')).toEqual([18, 14, 9]);
    expect(rendered('attention')).toContain('[0.667, 0.667]');
    expect(shown('qkv')).toEqual(attend(1).weights);
    expect(rendered('qkv')).toContain('[1.196, 2.413]');
    for (let i = 0; i <= 6; i++) {
      const b = 1 / (1 + Math.exp((3 - (1 + i)) / Math.SQRT2));
      expect(shown('qkv', i)[1]).toBeCloseTo(b, 12);
    }
    expect(shown('no-peeking')).toEqual([0.5, 0.5, 0, 0]);
    expect(shown('transformer-block', 5)).toEqual(['2', '2', '0', '1']);
    expect(shown('sampling', 1)[2]).toBeLessThan(Number(shown('sampling', 7)[2]));
    expect(shown('train-tiny-gpt')).toEqual([7.622, 4.392, 3.841]);
    expect(setting('train-tiny-gpt', 14).setting).toBe('14000');
    expect(rendered('chat-assistant', 2)).toContain('12');
    expect(shown('using-llms')[0]).toBe(15);
    expect(rendered('using-llms', 3)).toContain('delivery charge');
    expect(rendered('limits')).toContain('60.4');
  });
  it('matches the two actual runs of every lab, including text outcomes and ties', () => {
    expect(labs).toHaveLength(24);
    for (const { id } of labs) {
      const exp = experiments[id]!;
      const pairs = exp.trials.map((pair) => runLab(id, ...pair));
      expect(parseTex(exp.formula)).toContain('<math');
      expect(pairs[0]!.stats.map((a) => a.label)).toEqual(pairs[1]!.stats.map((a) => a.label));
      expect(exp.words.en.trialNames.length).toBe(2);
      expect(exp.words.zh.trialNames.length).toBe(2);
      for (const r of pairs)
        for (const item of r.stats) {
          if (typeof item.value === 'number') expect(Number.isFinite(item.value)).toBe(true);
          else expect(['yes', 'no']).toContain(item.value);
        }
    }
  });
});

describe('Guide navigation', () => {
  it('shares only the fixed diagram, frame or setting, preserving the original page on a language change', () => {
    const origin = 'https://example.org/en/learn/qkv/?personal=mine#practice';
    const s = { page: 'example', step: 2, setting: 0 } as const;
    const safe = new URL(walkLink(origin, s));
    expect(safe.search).toBe('?walk=example&walkStep=3&dial=0');
    expect(safe.hash).toBe('');
    expect(readWalkLink(safe)).toEqual(s);
    const selection = new URL(
      walkLink('https://example.org/zh/learn/practice/?part=math', { page: 'start' }, true),
    );
    expect(selection.searchParams.get('part')).toBe('math');
    const local = new URL(walkLink(origin, s, true));
    expect(local.pathname).toBe('/zh/learn/qkv/');
    expect(local.searchParams.get('personal')).toBe('mine');
    expect(local.hash).toBe('#practice');
    const pair = { page: 'compare', first: 1, second: 0, diagram: 1 } as const;
    expect(readWalkLink(new URL(walkLink(origin, pair)))).toEqual(pair);
    const q = (x: string) => readWalkLink(new URL('https://example.org/?walk=' + x));
    expect(q('unknown')).toBeUndefined();
    expect(q('start&dial=1.5&walkStep=-1&frames=1.99999&diagram=Infinity')).toEqual({
      page: 'start',
    });
  });
  it('uses distinct examples across the index, library, routes and recovery page', () => {
    const views = [
      '',
      'catalogue',
      'courses',
      'edition',
      'explainers',
      'graph',
      'history',
      'labs',
      'learn',
      'learn/practice',
      'learning',
      'papers',
      'paths',
      'projects',
      'sources',
      'visuals',
      'words',
      '404.html',
    ];
    for (const locale of ['en', 'zh'] as const) {
      const examples = views.map((key) => routeExample(key, locale));
      expect(new Set(examples.map((x) => x.idea)).size).toBe(views.length);
      expect(new Set(examples.map((x) => x.ask)).size).toBe(views.length);
      for (const x of examples)
        for (const s of x.stops) expect(s.href.startsWith('/' + locale + '/')).toBe(true);
    }
  });
});

describe('Work for the current setting', () => {
  it('keeps all 341 substitutions bilingual, finite and distinct within a lesson', () => {
    const counts = { math: 0, python: 0, dialogue: 0 };
    for (const id of rows) {
      const states = new Set<string>();
      for (let i = 0; i <= setting(id).last; i++) {
        const { work } = setting(id, i);
        const chinese = variation(id, 'zh', i).work;
        counts[work.kind]++;
        expect(JSON.stringify(work), id).not.toMatch(/\b(?:undefined|NaN|Infinity|null)\b/);
        if (work.kind === 'math') {
          for (const line of [work.rule, work.value].filter(Boolean)) {
            expect(parseTex(line!), id).toContain('<math');
          }
        }
        if (work.kind === 'dialogue' && chinese.kind === 'dialogue') {
          expect(work.code.match(/[0-9]+/g)).toEqual(chinese.code.match(/[0-9]+/g));
          expect(chinese.code).toContain('用户');
        } else expect(work, id).toEqual(chinese);
        states.add(JSON.stringify(work));
      }
      expect(states.size, id).toEqual(setting(id).last + 1);
    }
    expect(counts).toEqual({ math: 272, python: 66, dialogue: 3 });
  });
  it('ties the selected scores and derivatives to the displayed result', () => {
    const result = (id: string, k: number) => {
      const work = setting(id, k).work;
      if (work.kind !== 'math') throw Error(id);
      return [work.rule, work.value].join('\n');
    };
    for (let k = 0; k <= 6; k++) {
      const pair = result('qkv', k);
      const weight = 1 / (1 + Math.exp((2 - k) / Math.SQRT2));
      const weighted = [2 - weight, 3 * weight].map((n) => Number(n.toFixed(3)));
      expect(pair).toContain('1+2\\cdot ' + k / 2 + '=' + (k + 1));
      expect(pair).toContain(String(Number(weight.toFixed(5))));
      expect(pair).toContain('(' + weighted.join(',') + ')');
      expect(pair.includes('\\approx')).toBe(k !== 2);
    }
    for (let k = 0; k <= 8; k++) {
      const w = 3 + k / 4,
        miss = 6 * w - 20;
      const pair = result('backprop', k);
      expect(pair).toContain('=(' + 6 * w + '-20)^2=' + miss ** 2);
      expect(pair).toContain('=(' + 4 * w * miss + ',' + 12 * miss + ')');
    }
    expect(result('sampling', 0)).toContain('0.000329');
    expect(result('no-peeking', 1)).toContain('0.5,0.5,0,0');
    expect(result('using-llms', 3)).toContain('0+15+1=16');
    expect(result('train-tiny-gpt', 14)).toContain('7.622-3.841=3.781');
  });
});

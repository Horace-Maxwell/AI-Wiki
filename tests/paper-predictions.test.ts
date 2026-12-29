import { describe, expect, it } from 'vitest';
import { research, reviewFor } from '../src/data/research';
import { predictions } from '../src/data/paper-predictions';
import { demoFor, paperExperiments } from '../src/data/paper-experiments';
import { preparePrediction } from '../src/lib/paper-prediction';
import { readTrace, traceValue } from '../src/lib/paper-trace';
import { paperStart, paperModeCount, paperFocusCount } from '../src/lib/paper-equations';
import { readStudio, readStudioPart, studioURL } from '../src/lib/paper-lab-url';
import { makePlot } from '../src/lib/change-plot';
import { emptyProgress, parseProgress } from '../src/lib/progress';
import { initialShelf, shelves } from '../src/lib/study-progress';

const byId = (id: string, l: 'en' | 'zh' = 'en') =>
  preparePrediction(reviewFor.get(id)!, demoFor.get(id), predictions[id]!, l);
const digits = (s: string) =>
  s
    .replaceAll(',', '')
    .match(/\d+(?:\.\d+)?/g)
    ?.sort() ?? [];
const num = (s: string) => Number(s.replace('−', '-').replaceAll(',', '').replace('%', ''));
const search = (s: string) => new URL(s, 'https://example.org/').search;

describe('Predict before trying the paper calculation', () => {
  it('pairs distinct questions and reasons with one real model in both languages', () => {
    expect(Object.keys(predictions).sort()).toEqual(research.map((p) => p.id).sort());
    for (const locale of ['en', 'zh'] as const)
      for (const field of ['prompt', 'why'] as const)
        expect(new Set(Object.values(predictions).map((q) => q[field][locale])).size).toBe(
          research.length,
        );
    for (const { id } of research) {
      const en = byId(id),
        cn = byId(id, 'zh');
      expect(en.prompt, id).toMatch(/\?$/);
      expect(cn.prompt, id).toMatch(/？$/);
      for (const key of ['prompt', 'why', 'output', 'input'] as const) {
        expect(digits(en[key]), id + ' ' + key).toEqual(digits(cn[key]));
        expect(en[key].trim(), id).not.toBe('');
        expect(cn[key].trim(), id).not.toBe('');
      }
      expect(en.values, id).toEqual(cn.values);
      expect(
        en.comparison.map((s) => s.cells),
        id,
      ).toEqual(cn.comparison.map((s) => s.cells));
      expect(en.direction, id).toBe(cn.direction);
      expect(en.values[0]!.x, id).not.toBe(en.values[1]!.x);
      expect(en.comparison, id).toHaveLength(3);
      expect(en.comparison.at(-1)!.stable, id).toBe(en.direction === 'same');
    }
  });

  it('uses a common zero and routes every printed value to the same input and operation', () => {
    for (const { id, model: t } of research) {
      const task = byId(id),
        q = predictions[id]!;
      const outputs: number[] = [];
      for (const [j, setting] of task.values.entries()) {
        const x = j === 0 ? q.a : q.b;
        expect(num(setting.x), id).toBeCloseTo(x, 6);
        expect(setting.marker, id).toBeGreaterThanOrEqual(0);
        expect(setting.marker, id).toBeLessThanOrEqual(100);
        expect(setting.left, id).toBe(Math.min(task.origin, setting.marker));
        expect(setting.width, id).toBeCloseTo(Math.abs(task.origin - setting.marker), 10);
        expect(task.comparison[2]!.cells[j]!.text, id).toBe(setting.y);
        if (t) {
          const { index, step } = readTrace(t, search(setting.url));
          const row = t.rows[index]!;
          expect([row[0], step], id).toEqual([x, 2]);
          for (const [k, r] of task.comparison.entries()) {
            const cell = r.cells[j]!;
            expect(r.label, id).toBe(t.steps[k]!.label.en);
            expect(cell.text.replace('−', '-'), id).toBe(traceValue(row[k + 1]!));
            expect(readTrace(t, search(cell.href!)), id).toEqual({ index, step: k });
          }
          outputs.push(row[3]!);
        } else {
          const e = demoFor.get(id)!;
          const { value, mode, focus } = readStudio(e, search(setting.url));
          const { metric, valueAt } = makePlot(e, mode, focus);
          const measured = valueAt(value);
          expect(measured.x, id).toBe(x);
          task.comparison.forEach((step, k) => {
            const href = step.cells[j]!.href;
            expect(href, id).toMatch(/#studio-steps$/);
            expect(readStudioPart(search(href)), id).toBe(k);
            expect(readStudio(e, search(href)), id).toEqual({ value, mode, focus });
          });
          expect(
            task.comparison.every((s) => Number.isFinite(num(s.cells[j]!.text))),
            id,
          ).toBe(true);
          expect(
            Math.abs(num(setting.y) - measured.y * (metric.unit === 'probability' ? 100 : 1)),
            id,
          ).toBeLessThan(metric.unit === 'probability' ? 0.050001 : 0.000051);
          outputs.push(measured.y);
        }
      }
      const delta = outputs[1]! - outputs[0]!;
      expect(task.direction, id).toBe(Math.abs(delta) < 1e-12 ? 'same' : delta > 0 ? 'up' : 'down');
    }
  });
  it('anchors signs, exact ties and changes of units to hand calculations', () => {
    const cases: [string, number, number][] = [
      ['switch-transformers', 0, 3],
      ['outrageously-large-neural-networks', 4, (6 * Math.exp(2) + 2) / (1 + Math.exp(2))],
      ['attention-all-you-need', 2 + 2 / (1 + Math.exp(-0.5)), 2 + 2 / (1 + Math.exp(-0.5))],
      ['image-worth-16x16-words', 197 ** 2, 785 ** 2],
      ['efficient-memory-management-large-language', 1, 6],
      ['q-learning', 3.3, 4.6],
      ['fast-inference-transformers-speculative-decoding', 90, 90],
      ['roformer', 1, -1],
      ['graphcast', 0, (100 * (Math.sqrt(32.5) - 5)) / 5],
      ['deepseek-r1', Math.sqrt(7), 0],
      ['robust-speech-recognition-large-scale', 100, 120],
      ['gender-shades', 5, 16.25],
    ];
    for (const [id, start, then] of cases) {
      const { values } = byId(id);
      expect(values[0]!.value, id).toBeCloseTo(start, 5);
      expect(values[1]!.value, id).toBeCloseTo(then, 5);
    }
    expect(byId('flashattention').direction).toBe('same');
    const attention = byId('attention-all-you-need');
    expect(attention.comparison[0]!.cells.map((c) => c.text)).toEqual(['0', '0']);
    const center = byId('semi-supervised-classification-graph-convolutional');
    expect(center.comparison[1]!.cells.map((c) => c.text)).toEqual(['0', '1']);
    const q = predictions['switch-transformers']!;
    for (const bad of [q.b, NaN, Infinity, -100])
      expect(() =>
        preparePrediction(reviewFor.get('switch-transformers')!, undefined, { ...q, a: bad }, 'zh'),
      ).toThrow();
  });

  it('round trips URL settings for every studio position, mask, tile and pixel', () => {
    for (const e of paperExperiments) {
      const start = paperStart(e);
      for (const bad of ['-1', '1.5', '0', '001', 'NaN', 'Infinity', '9999', '3x', '']) {
        expect(readStudio(e, '?sample=' + bad + '&mode=2&focus=3'), e.kind).toEqual(start);
      }
      for (const { n: value } of makePlot(e, start.mode, start.focus).points)
        for (let mode = 0; mode < paperModeCount(e.kind); mode++)
          for (let focus = 0; focus < paperFocusCount(e.kind, value); focus++) {
            const url = studioURL('https://example.org/?rows=4-2#research', e, {
              value,
              mode,
              focus,
            });
            expect(url.hash).toBe('#try');
            expect(url.searchParams.get('rows')).toBe('4-2');
            expect(readStudio(e, url.search), e.kind).toEqual({ value, mode, focus });
          }
    }
  });

  it('keeps v1 exports readable and namespaces similarly named articles, papers and lessons', () => {
    const prior = emptyProgress();
    expect(parseProgress(prior)).toEqual(prior);
    const read = parseProgress({ ...prior, paperRead: ['q-learning', 'q-learning'] });
    expect(initialShelf(read)).toBe('read');
    const state = parseProgress({
      ...read,
      read: ['q-learning'],
      bookmarks: ['q-learning'],
      paperBookmarks: ['q-learning'],
      paperChecks: { 'q-learning': false },
    });
    expect(initialShelf(state)).toBe('saved');
    const library = shelves(state, {
      'papers/q-learning': 'Q paper',
      'wiki/q-learning': 'Q topic',
    });
    expect(library.saved).toEqual(['papers/q-learning', 'wiki/q-learning']);
    expect(library.read).toEqual(library.saved);
    expect(state.quizzes).toEqual({});
    expect(state.paperChecks).toEqual({ 'q-learning': false });
    expect(parseProgress(JSON.parse(JSON.stringify(state)))).toEqual(state);
    for (const bad of [
      { paperBookmarks: ['../foo'] },
      { paperRead: ['<html>'] },
      { paperChecks: { abc: 0 } },
      { paperChecks: true },
      { paperBookmarks: 'id' },
    ])
      expect(() => parseProgress({ ...prior, ...bad })).toThrow();
  });
});

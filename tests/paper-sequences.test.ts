import { describe, expect, it } from 'vitest';
import papers from '../src/data/papers.json';
import katex from 'katex';
import { fromHtml } from 'hast-util-from-html';
import { stepSolutions } from '../src/data/paper-solutions';
import { notation } from '../src/lib/notation';
import { paperSequences, sequenceFor } from '../src/data/paper-sequences';
import { reviewFor } from '../src/data/research';
import { predictions } from '../src/data/paper-predictions';

function checkArguments(html: string, id: string) {
  const arity: Record<string, number> = {
    msub: 2,
    msup: 2,
    mfrac: 2,
    mroot: 2,
    munder: 2,
    mover: 2,
    msubsup: 3,
    munderover: 3,
  };
  const check = (node: { tagName?: string; children?: unknown[] }) => {
    if (node.tagName && Object.hasOwn(arity, node.tagName))
      expect(node.children?.length, id + ' ' + node.tagName).toBe(arity[node.tagName]);
    for (const child of node.children ?? []) check(child as typeof node);
  };
  check(fromHtml(html, { fragment: true }));
}
const digits = (word: string) => word.match(/\d+(?:\.\d+)?/g)?.sort() ?? [];
describe('Question-led paper sequences', () => {
  it('reaches every guide exactly once through a stable path and position', () => {
    expect(paperSequences).toHaveLength(32);
    expect(new Set(paperSequences.map((s) => s.id)).size).toEqual(paperSequences.length);
    const steps = paperSequences.flatMap((s) => s.reading);
    expect(steps.map((s) => s.id).sort()).toEqual(papers.map((p) => p.id).sort());
    expect(sequenceFor.size).toEqual(papers.length);
    for (const seq of paperSequences) {
      expect(seq.id).toMatch(/^[a-z]+$/);
      expect(seq.reading.length).toBeGreaterThanOrEqual(3);
      expect(seq.reading.length).toBeLessThanOrEqual(9);
      expect(Boolean(seq.warmup)).toBe(Boolean(seq.warmupLabel));
      if (seq.warmup) expect(seq.warmup).toBe('attention-all-you-need');
      for (const [i, step] of seq.reading.entries()) {
        const found = sequenceFor.get(step.id)!;
        expect(found.index).toBe(i);
        expect(found.sequence).toBe(seq);
        expect(found.step).toBe(step);
        expect(reviewFor.has(step.id)).toBe(true);
        expect(predictions[step.id]).toBeDefined();
      }
    }
  });
  it('has one bilingual worked response, target and accessible calculation when appropriate', () => {
    const items = Object.entries(stepSolutions);
    expect(items.map(([id]) => id).sort()).toEqual(papers.map((p) => p.id).sort());
    expect(items.filter(([, v]) => v.math).length).toBe(178);
    for (const l of ['en', 'zh'] as const)
      expect(new Set(items.map(([, s]) => s.answer[l])).size).toBe(items.length);
    for (const [id, { answer, math, to }] of items) {
      expect(digits(answer.zh), id).toEqual(digits(answer.en));
      expect(answer.zh, id).toMatch(/\p{Script=Han}/u);
      expect(answer.en.split(' ').length, id).toBeGreaterThan(12);
      expect(answer.en, id).not.toContain('undefined');
      const model = reviewFor.get(id)!.model;
      if (to === 'model' || to === 'try') expect(to, id).toBe(model ? 'model' : 'try');
      if (to === 'qkv') expect(id).toBe('attention-all-you-need');
      if (math) {
        expect(notation(math).length, id).toBeGreaterThan(0);
        const html = katex.renderToString(math, {
          displayMode: true,
          strict: 'error',
          throwOnError: true,
          trust: false,
          output: 'htmlAndMathml',
        });
        checkArguments(html, id);
        expect(html, id).toContain('<math');
        expect(html, id).toContain('application/x-tex');
      }
    }
  });
  it('keeps the questions, challenges, solutions and numbers paired', () => {
    for (const locale of ['en', 'zh'] as const) {
      for (const field of ['label', 'title', 'mission', 'answer'] as const)
        expect(new Set(paperSequences.map((s) => s[field][locale])).size).toBe(
          paperSequences.length,
        );
      const steps = paperSequences.flatMap((s) => s.reading);
      for (const field of ['alias', 'goal'] as const)
        expect(new Set(steps.map((s) => s[field][locale])).size).toBe(steps.length);
    }
    for (const s of paperSequences) {
      const fields = [
        s.title,
        s.mission,
        s.answer,
        s.label,
        ...s.reading.flatMap((t) => [t.goal, t.alias]),
      ];
      for (const copy of fields) {
        expect(copy.en.trim()).toBeTruthy();
        expect(copy.zh.trim()).toBeTruthy();
        expect(digits(copy.en), copy.en).toEqual(digits(copy.zh));
      }
      for (const q of [s.title, s.mission, ...s.reading.map((t) => t.goal)]) {
        expect(q.en, q.en).toMatch(/\?/);
        expect(q.zh, q.en).toMatch(/？/);
        expect(q.zh, q.en).toMatch(/\p{Script=Han}/u);
      }
      expect(s.answer.en.split(/\s+/).length).toBeGreaterThan(25);
      expect(s.answer.zh.length).toBeGreaterThan(40);
    }
  });
});

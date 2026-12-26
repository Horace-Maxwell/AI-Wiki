import { readFileSync } from 'node:fs';
import { describe, it, expect } from 'vitest';
import { demos, demoFromUrl, matchesDemo } from '../src/data/demos';
import { explainers } from '../src/data/explainers';
import { reading } from '../src/data/demo-reading';
import { topicById } from '../src/lib/catalogue';
import { demoNote } from '../src/lib/demo-notes';
import { demoPython } from '../src/lib/demo-python';
import * as run from '../src/lib/demo-calculations';

const cats = run.catExample();
describe('interactive explainer gallery', () => {
  it('gives every full guide a distinct navigable preview with a real topic', () => {
    expect(demos.map((d) => d.id)).toEqual(explainers.map((e) => e.id));
    expect(demos.length).toBe(14);
    for (const entry of demos) {
      expect(topicById.has(entry.topic), entry.id + ' ' + entry.topic).toBe(true);
      expect(entry.start).toBeGreaterThanOrEqual(0);
      for (const language of ['en', 'zh'] as const) {
        const lines = reading[entry.id]!.map((p) => p[language]);
        expect(lines).toHaveLength(3);
        expect(lines.every((s) => s.length > 15)).toBe(true);
      }
      expect(entry.start).toBeLessThan(entry.end);
    }
  });
  it('finds titles, acronyms and descriptions in either language and bounds URLs', () => {
    for (const [text, id] of [
      ['gpt', 'train-gpt'],
      ['kv cache', 'kv-cache'],
      ['反向', 'backpropagation'],
      ['CNN', 'convolution'],
      ['kNN', 'classic'],
    ]) {
      expect(
        demos.filter((d) => matchesDemo(d, text!)).map((d) => d.id),
        text,
      ).toContain(id);
    }
    expect(demoFromUrl(new URLSearchParams('demo=kv-cache&frame=2'))).toEqual({ index: 1, at: 2 });
    for (const bad of ['-1', '4', '3.1', 'NaN', '1e2', '99999999999999999999999999'])
      expect(demoFromUrl(new URLSearchParams('demo=kv-cache&frame=' + bad))).toEqual({
        index: 1,
        at: 0,
      });
  });
  it('generates a localized explanation and matching Python body at each stop', () => {
    const code = readFileSync('public/examples/tiny-gpt.py', 'utf-8');
    for (const { id, end } of demos)
      for (let at = 0; at <= end; at++) {
        for (const zh of [false, true]) {
          const note = demoNote(id, at, zh, cats);
          expect(note.length).toBeGreaterThan(9);
          expect(note).not.toMatch(/NaN|undefined|Infinity/);
          expect(/[\u4e00-\u9fff]/.test(note)).toBe(zh);
        }
        const body = demoPython(id, at, cats, code);
        expect(body).toContain('print(');
        expect(body).not.toContain('undefined');
      }
  });
  it('uses the six-line model with normalized probabilities and actual per-token loss', () => {
    expect(cats.data.train.length).toBe(6);
    expect(cats.epochs.length).toBe(25);
    for (const e of cats.epochs) expect(e.sleeps + e.runs + e.rest).toBeCloseTo(1, 12);
    expect(cats.epochs[5]!.train).toBeCloseTo(1.1263807323, 8);
    expect(cats.epochs[24]!.sleeps).toBeCloseTo(0.9133270826, 8);
  });
  it('checks all head counts and the two ways zip can hide a shape error', () => {
    for (const at of [0, 1, 2, 3]) {
      const h = run.sharedHeads(at);
      expect(h.bytes).toBe(2 ** (25 - at));
      expect(new Set(h.map).size).toBe(h.heads);
    }
    expect([0, 1, 2, 3].map((i) => run.dotTrial(i).valid)).toEqual([true, false, false, true]);
    expect([0, 1, 2, 3].map((i) => run.dotTrial(i).dot)).toEqual([23, 23, 23, 0]);
  });
  it('holds K and V still and changes just one query coordinate', () => {
    const a = run.queryTrial(0),
      b = run.queryTrial(8);
    expect(a.k).toEqual(b.k);
    expect(a.v).toEqual(b.v);
    expect(run.queryTrial(4).weights).toEqual([0.5, 0.5]);
    expect(a.weights[0]).toBeCloseTo(b.weights[1]!, 10);
  });
  it('follows a single update, a complete stride-one scan and a memory impulse', () => {
    const trial = run.weightTrial(5);
    expect(trial.old.dW1).toBe(-3);
    expect(trial.next).toBe(0.65);
    expect(trial.after.loss).toBeCloseTo(0.0025, 12);
    expect(Array.from({ length: 9 }, (_, i) => run.filterTrial(i).out)).toEqual([
      0, 3, 3, 1, 2, 2, 2, 1, 1,
    ]);
    expect(run.recallTrial(10).a).toBe(1 / 1024);
    expect(run.recallTrial(10).b).toBeCloseTo(0.9 ** 10, 12);
  });
  it('has a majority switch, three possible game outcomes and a change of reward preference', () => {
    expect([0, 1, 2, 3].map((i) => run.voteTrial(i).blue)).toEqual([0, 2, 2, 4]);
    expect(run.movesForX.map((_, i) => run.gameTrial(i).value)).toEqual([-1, 1, 1, 0, -1]);
    expect(run.returnTrial(6).later).toBeLessThan(4);
    expect(run.returnTrial(7).later).toBeGreaterThan(4);
  });
  it('couples the noise draws and checks the edge cases for evidence, rates and descent', () => {
    for (const at of [0, 1, 6, 12]) {
      const frame = run.ringTrial(at);
      frame.points.forEach((p, i) => {
        expect(p.nx).toBe(run.ringTrial(0).points[i]!.nx);
        expect(Math.hypot(p.x, p.y)).toBeLessThan(4);
        if (at === 12) expect(p.x).toBe(p.nx);
      });
    }
    expect(run.noteTrial(3).hasEvidence).toBe(false);
    expect(run.filterMail(0).after).toBeCloseTo(18 / 67, 10);
    expect(run.rateTrial(1).b.x).toBeCloseTo(-2.08, 10);
    expect(run.rateTrial(12).b.loss).toBeGreaterThan(4);
  });
});
